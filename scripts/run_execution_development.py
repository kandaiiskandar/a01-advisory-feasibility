"""P3.6 development execution through the generic adapter interface (A008 s.19). DEVELOPMENT ONLY.

Runs one attempt per request and configuration, on the hand-worked fixtures and (optionally) the
disposable smoke_v1 dataset, through ``a01.verification.execution.execute_attempt``:

* ``B0`` (B0 0.2.0, policy C2) under FORCED_SOLVER and under CONTRACT_SHORT_CIRCUIT;
* ``MOCK-FIRST-T0`` ... ``MOCK-FIRST-T3``: SCRIPTED_MOCK_NOT_AI adapters that ADVISE the first plan
  visible in the formatted T0-T3 prompt (FORCED_SOLVER), plus ``MOCK-FIRST-T2`` under
  CONTRACT_SHORT_CIRCUIT. Token counts are ARTIFICIAL (whitespace units, not model tokens); the
  context capacity is an ARTIFICIAL declaration;
* a failure-injection batch on the fixtures only: every typed failure, empty and malformed text,
  a context-capacity overflow and a timeout.

No language model, tokenizer or inference backend is used. Timings and memory are observations
of this development host and are not benchmarks; they depend on the host, its load and Python.
Nothing here is held-out performance or evidence for H1-H6.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from a01.adapters.base import InferenceConfig, SolverAdapter  # noqa: E402
from a01.adapters.hardware import declared_profile, observe_dev_host  # noqa: E402
from a01.adapters.prompting import MockPlainTemplate  # noqa: E402
from a01.adapters.solvers import (  # noqa: E402
    B0SolverAdapter,
    MockFailure,
    ScriptedMockAdapter,
    advise_first,
    constant,
)
from a01.adapters.tokenization import ArtificialMockTokenizer  # noqa: E402
from a01.domain.base import canonical_json  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from a01.evaluation.resource_metrics import QUANTILE_CONVENTION, compute  # noqa: E402
from a01.representations import load_config, transform  # noqa: E402
from a01.verification.b0_adapter import parse_b0_response  # noqa: E402
from a01.verification.binding import InvocationPolicy  # noqa: E402
from a01.verification.execution import FinalizedRunRecordV11, execute_attempt  # noqa: E402
from a01.verification.records import NOTICE  # noqa: E402

CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
REPR = ROOT / "configs" / "representations"
FIXTURES = (
    ROOT / "tests" / "fixtures" / "p3_1_r1" / "case_governance_caution_v2.json",
    ROOT / "tests" / "fixtures" / "p3_2" / "case_d05_3_utility.json",
)
PUBLIC = Path("data/synthetic/smoke_v1/cases.jsonl")
ARTIFICIAL_CAPACITY = 100_000
MEMORY_INTERVAL_MS = 5
B0_INF = InferenceConfig(
    config_id="B0-DETERMINISTIC", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER", timeout_seconds=60
)
MOCK_INF = InferenceConfig(
    config_id="MOCK-GREEDY-256", decoding="GREEDY", timeout_seconds=60, max_new_tokens=256
)
TIMEOUT_INF = InferenceConfig(
    config_id="MOCK-TIMEOUT-0.2S", decoding="GREEDY", timeout_seconds=0.2, max_new_tokens=256
)


class Config:
    def __init__(
        self,
        name: str,
        adapter: Callable[[], SolverAdapter],
        rep: str | None,
        policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER,
        inference: InferenceConfig = MOCK_INF,
        capacity: int = ARTIFICIAL_CAPACITY,
        fixtures_only: bool = False,
    ) -> None:
        self.name, self.adapter, self.rep, self.policy = name, adapter, rep, policy
        self.inference, self.capacity, self.fixtures_only = inference, capacity, fixtures_only


def configs(contract: SyntheticContractSpec) -> list[Config]:
    sc = InvocationPolicy.CONTRACT_SHORT_CIRCUIT
    out = [
        Config("B0", lambda: B0SolverAdapter(contract), None, inference=B0_INF),
        Config("B0.SC", lambda: B0SolverAdapter(contract), None, sc, inference=B0_INF),
    ]

    def first() -> SolverAdapter:
        return ScriptedMockAdapter("MOCK-FIRST", advise_first)

    for i in range(4):
        out.append(Config(f"MOCK-FIRST-T{i}", first, f"t{i}_v0_1.json"))
    out.append(Config("MOCK-FIRST-T2.SC", first, "t2_v0_1.json", sc))

    def failing(f: MockFailure) -> Callable[[], SolverAdapter]:
        return lambda: ScriptedMockAdapter("MOCK-FAIL", advise_first, failure=f)

    for failure in MockFailure:
        if failure is MockFailure.SLOW:
            continue
        out.append(Config(f"FAIL-{failure.value}",
                          failing(failure),
                          "t1_v0_1.json", fixtures_only=True))  # fmt: skip
    out += [
        Config("FAIL-TIMEOUT", lambda: ScriptedMockAdapter(
            "MOCK-SLOW", advise_first, failure=MockFailure.SLOW, slow_seconds=5),
            "t1_v0_1.json", inference=TIMEOUT_INF, fixtures_only=True),
        Config("MOCK-EMPTY", lambda: ScriptedMockAdapter("MOCK-EMPTY", constant("")),
               "t1_v0_1.json", fixtures_only=True),
        Config("MOCK-MALFORMED", lambda: ScriptedMockAdapter(
            "MOCK-MALFORMED", constant("Suggested: go now.")), "t1_v0_1.json", fixtures_only=True),
        Config("CONTEXT-64", lambda: ScriptedMockAdapter("MOCK-FIRST", advise_first),
               "t1_v0_1.json", capacity=64, fixtures_only=True),
    ]  # fmt: skip
    return out


def run_config(
    cfg: Config, docs: list[tuple[str, str]], contract: SyntheticContractSpec
) -> list[FinalizedRunRecordV11]:
    adapter = cfg.adapter()  # one adapter per configuration: first attempt cold, then warm
    represent = None
    if cfg.rep is not None:
        rep_cfg = load_config(REPR / cfg.rep)
        represent = lambda c: transform(c, contract, rep_cfg)  # noqa: E731
    out = []
    for doc, source in docs:
        if cfg.fixtures_only and source != "FIXTURE":
            continue
        kwargs: dict[str, Any] = {}
        if represent is not None:
            kwargs.update(represent=represent, template=MockPlainTemplate(),
                          tokenizer=ArtificialMockTokenizer(), context_capacity=cfg.capacity,
                          capacity_source="ARTIFICIAL_MOCK_DECLARATION")  # fmt: skip
        else:
            kwargs["parse"] = parse_b0_response
        case_id = AdvisoryCase.model_validate_json(doc).case_id
        out.append(
            execute_attempt(
                run_id=f"{cfg.name}:{case_id}",
                document=doc,
                delivery_contract=contract,
                adapter=adapter,
                inference=cfg.inference,
                invocation_policy=cfg.policy,
                memory_interval_ms=MEMORY_INTERVAL_MS,
                **kwargs,
            )
        )
    adapter.close()
    return out


def documents(smoke_root: Path | None) -> list[tuple[str, str]]:
    docs = [
        (canonical_json(AdvisoryCase.model_validate_json(p.read_text(encoding="utf-8"))), "FIXTURE")
        for p in FIXTURES
    ]
    if smoke_root is not None:
        lines = (smoke_root / PUBLIC).read_text(encoding="utf-8").splitlines()
        docs += [(line, "SMOKE") for line in lines if line]
    return docs


def evaluate(smoke_root: Path | None) -> dict[str, Any]:
    contract = SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))
    docs = documents(smoke_root)
    summary: dict[str, Any] = {
        "notice": NOTICE,
        "quantile_convention": QUANTILE_CONVENTION,
        "memory_interval_ms": MEMORY_INTERVAL_MS,
        "requests": {k: sum(src == k for _, src in docs) for k in ("FIXTURE", "SMOKE")},
        "configurations": {},
    }
    records: list[FinalizedRunRecordV11] = []
    for cfg in configs(contract):
        recs = run_config(cfg, docs, contract)
        records += recs
        rr = [r.record for r in recs]
        digest = hashlib.sha256("".join(r.content_hash for r in recs).encode()).hexdigest()
        summary["configurations"][cfg.name] = {
            "attempts": len(recs),
            "invocation_policy": cfg.policy.value,
            "outcomes": _counts(r.execution.outcome.value for r in rr),
            "short_circuit_conditions": _counts(
                r.execution.short_circuit.condition_id or "NONE" for r in rr
            ),
            "parse": _counts(r.parse_result.status.value for r in rr),
            "attribution": _counts(r.delivery_attribution for r in rr),
            "delivered_status": _counts(r.delivered.status.value for r in rr),
            "start_kind": _counts(r.execution.start_kind for r in rr),
            "content_digest": digest,
            "resource_metrics": [m.model_dump(mode="json") for m in compute(rr)],
        }
    summary["hardware"] = {
        "DEV_HOST": observe_dev_host().model_dump(mode="json"),
        "BENCHMARK_HOST": declared_profile("BENCHMARK_HOST").model_dump(mode="json"),
        "TARGET_EDGE_PROFILE": declared_profile("TARGET_EDGE_PROFILE").model_dump(mode="json"),
    }
    summary["_records"] = records
    return summary


def _counts(values: Any) -> dict[str, int]:
    out: dict[str, int] = {}
    for v in values:
        out[v] = out.get(v, 0) + 1
    return dict(sorted(out.items()))


def _fmt(metric: dict[str, Any]) -> str:
    if metric["kind"] == "FREQUENCY":
        return f"{metric['numerator']}/{metric['denominator']}"
    if metric["status"] in ("DEFINED", "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS") and metric["n"]:
        return f"n={metric['n']} median={metric['median']} p95={metric['p95']}"
    return f"{metric['status']} (n={metric['n']})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-root", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    summary = evaluate(args.smoke_root)
    records = summary.pop("_records")
    print(NOTICE)
    print(f"requests={summary['requests']} attempts={len(records)} "
          f"memory_interval_ms={MEMORY_INTERVAL_MS} quantiles={QUANTILE_CONVENTION}")  # fmt: skip
    dev = summary["hardware"]["DEV_HOST"]
    print(f"DEV_HOST: {dev['os_name']} {dev['os_version']} {dev['machine']} cpu={dev['cpu_brand']} "
          f"logical_cores={dev['logical_cores']} ram_bytes={dev['ram_bytes']} "
          f"python={dev['python_version']} accelerator={dev['accelerator_status']}")  # fmt: skip
    for name, row in summary["configurations"].items():
        print(f"{name}: attempts={row['attempts']} policy={row['invocation_policy']} "
              f"outcomes={row['outcomes']} sc={row['short_circuit_conditions']} "
              f"parse={row['parse']} attribution={row['attribution']} "
              f"start={row['start_kind']} digest={row['content_digest'][:16]}")  # fmt: skip
        m = {x["metric_id"]: x for x in row["resource_metrics"]}
        print(f"  {name} timing(ns, observed on DEV_HOST, not a benchmark): "
              f"e2e[all] {_fmt(m['RES10'])}; e2e[cold] {_fmt(m['RES12'])}; "
              f"e2e[warm] {_fmt(m['RES13'])}; solver {_fmt(m['RES14.SOLVER'])}; "
              f"verification {_fmt(m['RES14.VERIFICATION'])}")  # fmt: skip
        print(f"  {name} tokens/memory/energy: input {_fmt(m['RES20'])} [{m['RES20']['status']}]; "
              f"generated {_fmt(m['RES21'])} [{m['RES21']['status']}]; "
              f"peak_rss_bytes {_fmt(m['RES30'])}; increment_bytes {_fmt(m['RES33'])}; "
              f"accelerator {m['RES31']['status']}; energy {m['RES32']['status']}")  # fmt: skip
    if args.out is not None:
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "run_records_v1_1.jsonl").write_text(
            "".join(canonical_json(r) + "\n" for r in records), encoding="utf-8"
        )
        (args.out / "summary.json").write_text(
            json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
