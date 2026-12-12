"""P3.7 development run of the experiment runner and evaluation boundary. DEVELOPMENT ONLY.

Runs ``A01-RUNNER-1.0`` on the two hand-worked fixtures and (optionally) the disposable smoke_v1
dataset with B0 (in-process and Seatbelt-isolated) and SCRIPTED_MOCK_NOT_AI configurations, twice
in fresh directories, then evaluates each run after verified finalization. Protected references
are computed by the independent oracle inside the reference provider, i.e. only when the evaluator
asks for them. Results are software development evidence, not evidence for H1-H6.

Usage: ``python scripts/run_experiment_development.py --out DIR [--smoke-root ROOT]``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Literal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_verification_development as vdev  # noqa: E402
from a01.adapters.base import InferenceConfig  # noqa: E402
from a01.domain.base import canonical_json  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.reference import PreferenceInterpretation, ReferenceRecordV11  # noqa: E402
from a01.experiments.isolation import SANDBOX_EXEC, audit_isolation  # noqa: E402
from a01.experiments.runner import (  # noqa: E402
    ExperimentConfig,
    SolverConfiguration,
    evaluate_experiment,
    read_attempts,
    run_experiment,
)
from a01.verification.binding import InvocationPolicy  # noqa: E402

B0_INF = InferenceConfig(config_id="B0-DET", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                         timeout_seconds=30)  # fmt: skip
MOCK_INF = InferenceConfig(config_id="MOCK-GREEDY-256", decoding="GREEDY", timeout_seconds=60,
                           max_new_tokens=256)  # fmt: skip
NOTICE = "DEVELOPMENT EVIDENCE ONLY: fixtures and smoke_v1; B0 and scripted mocks (NOT AI)"


def configurations(isolated: bool) -> tuple[SolverConfiguration, ...]:
    dev: Literal["IN_PROCESS_DEVELOPMENT"] = "IN_PROCESS_DEVELOPMENT"
    out = [
        SolverConfiguration(configuration_id="B0", solver="b0", isolation=dev, inference=B0_INF),
        SolverConfiguration(configuration_id="B0-SC", solver="b0", isolation=dev, inference=B0_INF,
                            invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT),
        *(SolverConfiguration(configuration_id=f"MOCK-FIRST-T{i}", solver="mock:advise_first",
                              isolation=dev, representation=f"t{i}_v0_1.json", inference=MOCK_INF)
          for i in range(4)),
        SolverConfiguration(configuration_id="MOCK-MALFORMED", solver="mock:malformed",
                            isolation=dev, representation="t1_v0_1.json", inference=MOCK_INF),
    ]  # fmt: skip
    if isolated:
        out += [
            SolverConfiguration(configuration_id="B0-ISO", solver="b0",
                                isolation="SEATBELT_WORKER", inference=B0_INF),
            SolverConfiguration(configuration_id="MOCK-FIRST-T2-ISO", solver="mock:advise_first",
                                isolation="SEATBELT_WORKER", representation="t2_v0_1.json",
                                inference=MOCK_INF),
        ]  # fmt: skip
    return tuple(out)


def items(smoke_root: Path | None) -> dict[str, tuple[str, PreferenceInterpretation]]:
    out: dict[str, tuple[str, PreferenceInterpretation]] = {}
    for case_path, intent_path in vdev.FIXTURES:
        case = AdvisoryCase.model_validate_json((ROOT / case_path).read_text(encoding="utf-8"))
        gold = PreferenceInterpretation.model_validate_json(
            (ROOT / intent_path).read_text(encoding="utf-8"))  # fmt: skip
        out[case.case_id] = (canonical_json(case), gold)
    if smoke_root is not None:
        golds = {g["case_id"]: g for g in vdev._jsonl(
            smoke_root / vdev.PROTECTED / "preference_interpretations.jsonl")}  # fmt: skip
        for line in (smoke_root / vdev.PUBLIC).read_text(encoding="utf-8").splitlines():
            if line:
                case = AdvisoryCase.model_validate_json(line)
                gold = PreferenceInterpretation.model_validate_json(json.dumps(golds[case.case_id]))
                out[case.case_id] = (line, gold)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--smoke-root", type=Path)
    args = ap.parse_args(argv)
    c2, c1 = vdev.contracts()
    data = items(args.smoke_root)
    docs = {k: v[0] for k, v in data.items()}
    # the committed public smoke manifest (DR20); fixtures-only runs use the case documents
    public_manifest = ROOT / "data/synthetic/smoke_v1/smoke_v1.public.manifest.json"
    dataset_sha = (hashlib.sha256(public_manifest.read_bytes()).hexdigest() if args.smoke_root
                   else hashlib.sha256("".join(docs.values()).encode()).hexdigest())  # fmt: skip
    isolated = SANDBOX_EXEC.exists()
    audit = audit_isolation(ROOT) if isolated else None
    print(NOTICE)
    print(f"isolation: {'SEATBELT audit passed=' + str(audit.passed) if audit else 'UNAVAILABLE'}")
    if audit is not None:
        print(f"  denial {sum(v == 'DENIED' for v in audit.denial.values())}/{len(audit.denial)}"
              f" positive {sum(v == 'ALLOWED' for v in audit.positive.values())}/"
              f"{len(audit.positive)}")  # fmt: skip
    config = ExperimentConfig(
        experiment_id="P37-DEV", experiment_version="1",
        dataset_id="P3-FIXTURES+SMOKE_V1" if args.smoke_root else "P3-FIXTURES",
        dataset_manifest_sha256=dataset_sha,
        split="SMOKE_DEVELOPMENT" if args.smoke_root else "FIXTURES",
        case_ids=tuple(docs), contract_id=c2.contract_id, contract_version=c2.version,
        configurations=configurations(audit is not None and audit.passed),
    )  # fmt: skip
    calls: list[str] = []

    def provider(case_id: str) -> ReferenceRecordV11:
        calls.append(case_id)
        case = AdvisoryCase.model_validate_json(data[case_id][0])
        return vdev.references(case, data[case_id][1], c2, c1)[0]

    results: dict[str, Any] = {}
    for run in ("run1", "run2"):
        out = args.out / run
        summary = run_experiment(config, documents=docs, contract=c2, out_dir=out,
                                 representation_dir=ROOT / "configs/representations",
                                 repo_root=ROOT, isolation_audit=audit)  # fmt: skip
        resumed = run_experiment(config, documents=docs, contract=c2, out_dir=out,
                                 representation_dir=ROOT / "configs/representations",
                                 repo_root=ROOT, isolation_audit=audit)  # fmt: skip
        calls.clear()
        ev = evaluate_experiment(out, provider)
        m = summary.manifest
        results[run] = m["outputs"]
        print(
            f"== {run}: requested={m['attempts']['requested']} records="
            f"{m['attempts']['completed_records']} outcomes={m['attempts']['outcomes']}"
        )
        print(f"   resume executed={len(resumed.executed)} skipped={len(resumed.skipped_existing)}")
        print(f"   evaluation trail={[e['event'] for e in ev['audit_trail']]}")
        print(f"   reference loads={len(calls)} distinct cases={len(set(calls))}")
        arts = read_attempts(out)
        per: dict[str, list[str]] = {}
        scores = [json.loads(x) for x in (out / "evaluation.jsonl").read_text().splitlines()]
        for s in scores:
            per.setdefault(s["configuration_id"], []).append(
                f"{s['score']['base']['delivered']['selection_correct']}"
            )
        if run == "run1":
            iso = {a.identity.request_id: a.finalized.record.raw_response.raw_text
                   for a in arts if a.identity.configuration_id == "B0-ISO"}  # fmt: skip
            inp = {a.identity.request_id: a.finalized.record.raw_response.raw_text
                   for a in arts if a.identity.configuration_id == "B0"}  # fmt: skip
            if iso:
                same = sum(iso[k] == inp[k] for k in iso)
                print(f"   isolated B0 raw text identical to in-process: {same}/{len(iso)}")
            for cid, vals in per.items():
                print(f"   {cid}: delivered selection_correct {vals.count('True')}/{len(vals)}")
    same = results["run1"]["content_hashes_sha256"] == results["run2"]["content_hashes_sha256"]
    print(f"== reproducibility: content hashes identical across runs: {same}")
    diff = results["run1"]["artifact_sha256s_sha256"] != results["run2"]["artifact_sha256s_sha256"]
    print(f"   artifact hashes differ (measurements differ): {diff}")
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
