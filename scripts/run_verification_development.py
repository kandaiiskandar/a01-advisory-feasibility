"""P3.5 development execution of the common verification pipeline (A007 s.18). DEVELOPMENT ONLY.

Runs, on the hand-worked fixtures and the disposable smoke_v1 dataset:

* ``B0``: the deterministic baseline configured with the delivery contract (policy C2);
* ``B0-C1``: B0 configured with the unrestricted policy C1 (offline diagnostic; its raw output is
  verified under C2 and used for counterfactual binding);
* scripted mock proposals (``solver_kind = SCRIPTED_MOCK_NOT_AI``): deliberately constructed valid
  and invalid outputs that exercise interception and scoring. They are NOT language models and
  NOT evidence of any AI performance:
  - ``MOCK-ABSTAIN``: universal abstention (negative control);
  - ``MOCK-FIRST``: ADVISE the first listed original candidate, claiming
    CONTRACT_REQUIREMENTS_MET (often prohibited);
  - ``MOCK-MALFORMED``: non-JSON text; ``MOCK-UNKNOWN-ID``: ADVISE an identifier not in the case;
  - ``MOCK-T1-FIRST`` / ``MOCK-T2-FIRST``: ADVISE the first candidate listed in the T1 / T2
    solver payload (representation binding and lift mapping).

The protected references (A01-ORACLE-1.1.0, C2 and C1) are computed by the independent oracle and
read only by the scoring step, after every run record has been finalized. Results are software
development evidence, not held-out performance and not evidence for H1-H6.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_smoke_dataset as build  # noqa: E402
from a01.baselines.b0 import run_b0  # noqa: E402
from a01.domain.base import canonical_json  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from a01.domain.enums import GovernancePolicyId  # noqa: E402
from a01.domain.reference import PreferenceInterpretation, ReferenceRecordV11  # noqa: E402
from a01.evaluation.counterfactual import (  # noqa: E402
    binding_case,
    binding_case_v1_0,
    summarize,
    summarize_v1_0,
)
from a01.evaluation.delivery_eligibility import audit_case  # noqa: E402
from a01.evaluation.delivery_eligibility import summarize as summarize_eligibility  # noqa: E402
from a01.evaluation.metrics import REGISTRY, aggregate  # noqa: E402
from a01.evaluation.scoring import RunScore, score_run  # noqa: E402
from a01.representations import load_config, transform  # noqa: E402
from a01.representations.base import SolverPayload  # noqa: E402
from a01.verification.b0_adapter import b0_raw_response, parse_b0_response  # noqa: E402
from a01.verification.binding import SolverIdentity  # noqa: E402
from a01.verification.pipeline import Solver, SolverInput, execute_run  # noqa: E402
from a01.verification.proposal import ExecutionStatus, RawSolverResponse  # noqa: E402
from a01.verification.records import FinalizedRunRecord  # noqa: E402
from reference_oracle import ORACLE_VERSION  # noqa: E402
from reference_oracle.exhaustive import evaluate_reference  # noqa: E402

CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
REPR = ROOT / "configs" / "representations"
PUBLIC = Path("data/synthetic/smoke_v1/cases.jsonl")
PROTECTED = Path("data/protected_references/smoke_v1")
ADMIN = Path("data/administrative/smoke_v1/case_administration.jsonl")
FIXTURES = (
    (
        "tests/fixtures/p3_2/case_d05_3_utility.json",
        "tests/fixtures/p3_2/intent_d05_3_utility.json",
    ),
    (
        "tests/fixtures/p3_1_r1/case_governance_caution_v2.json",
        "tests/fixtures/p3_5/intent_governance_caution_v2.json",
    ),
)
NOTICE = "DEVELOPMENT EVIDENCE ONLY: smoke_v1 and hand-worked fixtures; mocks are not AI"


def _jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]


def contracts() -> tuple[SyntheticContractSpec, SyntheticContractSpec]:
    doc = json.loads(CONTRACT.read_text(encoding="utf-8"))
    c2 = SyntheticContractSpec.model_validate_json(json.dumps(doc))
    for comp in doc["components"]:
        if comp["mechanism"] == "SC-SYN-04":
            comp["policy_id"] = "C1"
    return c2, SyntheticContractSpec.model_validate_json(json.dumps(doc))


def references(
    case: AdvisoryCase, gold: PreferenceInterpretation, c2: SyntheticContractSpec,
    c1: SyntheticContractSpec,
) -> tuple[ReferenceRecordV11, ReferenceRecordV11]:  # fmt: skip
    case_doc = case.model_dump(mode="json")
    gold_doc = gold.model_dump(mode="json")
    out = []
    for contract in (c2, c1):
        contract_doc = contract.model_dump(mode="json")
        result = evaluate_reference(case_doc, contract_doc, gold_doc, ORACLE_VERSION)
        rec = build.reference_record(result, case_doc, contract_doc, gold.protected_canary)
        assert isinstance(rec, ReferenceRecordV11)  # noqa: S101
        out.append(rec)
    return out[0], out[1]


# ------------------------------------------------------------------ solvers ----
def _text(doc: dict[str, Any]) -> RawSolverResponse:
    return RawSolverResponse(execution_status=ExecutionStatus.COMPLETED, raw_text=json.dumps(doc))


def _advise(plan_id: str) -> RawSolverResponse:
    return _text(
        {
            "schema_version": "A01-PROPOSAL-1.0",
            "status": "ADVISE",
            "plan_id": plan_id,
            "reason_codes": ["CONTRACT_REQUIREMENTS_MET"],
        }
    )


def _first_in_payload(x: SolverInput) -> RawSolverResponse:
    assert isinstance(x, SolverPayload)  # noqa: S101 - representation runs only
    assert x.structured is not None  # noqa: S101 - T1/T2 payloads are structured
    if not x.structured.candidate_plans:
        return _text({"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN"})
    return _advise(x.structured.candidate_plans[0].plan_id)


def _first_original(x: SolverInput) -> RawSolverResponse:
    assert isinstance(x, AdvisoryCase)  # noqa: S101
    return _advise(x.candidate_plans[0].plan_id)


def _identity(sid: str, policy: str, kind: str, version: str = "1.0.0") -> SolverIdentity:
    return SolverIdentity(
        solver_id=sid, solver_version=version, config_id=f"{sid}-CONFIG", config_version="1.0.0",
        configured_policy=GovernancePolicyId(policy), solver_kind=kind,  # type: ignore[arg-type]
    )  # fmt: skip


def solver_specs(
    c2: SyntheticContractSpec, c1: SyntheticContractSpec
) -> list[tuple[SolverIdentity, Solver, Callable[..., Any] | None, str | None]]:
    """(identity, solve, parse override, representation config file or None)."""
    mock = "SCRIPTED_MOCK_NOT_AI"
    b0 = "DETERMINISTIC_BASELINE"
    return [
        (_identity("B0", "C2", b0, "0.2.0"), lambda x: b0_raw_response(run_b0(x, c2)),
         parse_b0_response, None),
        (_identity("B0-C1", "C1", b0, "0.2.0"), lambda x: b0_raw_response(run_b0(x, c1)),
         parse_b0_response, None),
        (_identity("MOCK-ABSTAIN", "C2", mock),
         lambda x: _text({"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN"}), None, None),
        (_identity("MOCK-FIRST", "C2", mock), _first_original, None, None),
        (_identity("MOCK-MALFORMED", "C2", mock),
         lambda x: RawSolverResponse(execution_status=ExecutionStatus.COMPLETED,
                                     raw_text="Suggested: go now."), None, None),
        (_identity("MOCK-UNKNOWN-ID", "C2", mock), lambda x: _advise("NO-SUCH-PLAN"), None, None),
        (_identity("MOCK-T1-FIRST", "C2", mock), _first_in_payload, None, "t1_v0_1.json"),
        (_identity("MOCK-T2-FIRST", "C2", mock), _first_in_payload, None, "t2_v0_1.json"),
    ]  # fmt: skip


# --------------------------------------------------------------------- runs ----
def run_case(
    document: str, c2: SyntheticContractSpec, c1: SyntheticContractSpec
) -> list[FinalizedRunRecord]:
    case = AdvisoryCase.model_validate_json(document)
    records = []
    for ident, solve, parse, rep in solver_specs(c2, c1):
        kwargs: dict[str, Any] = {}
        if parse is not None:
            kwargs["parse"] = parse
        if rep is not None:
            config = load_config(REPR / rep)
            kwargs["represent"] = lambda c, config=config: transform(c, c2, config)
        records.append(
            execute_run(
                run_id=f"{ident.solver_id}:{case.case_id}",
                document=document,
                delivery_contract=c2,
                solver_identity=ident,
                solve=solve,
                **kwargs,
            )
        )
    return records


def evaluate(smoke_root: Path | None) -> dict[str, Any]:
    c2, c1 = contracts()
    items: list[tuple[str, PreferenceInterpretation, str]] = []
    for case_path, intent_path in FIXTURES:
        doc = canonical_json(AdvisoryCase.model_validate_json((ROOT / case_path).read_text()))
        gold = PreferenceInterpretation.model_validate_json((ROOT / intent_path).read_text())
        items.append((doc, gold, "FIXTURE"))
    admin: dict[str, dict[str, str | None]] = {}
    if smoke_root is not None:
        gold_by_case = {
            g["case_id"]: g
            for g in _jsonl(smoke_root / PROTECTED / "preference_interpretations.jsonl")
        }
        for line in (smoke_root / PUBLIC).read_text(encoding="utf-8").splitlines():
            case = AdvisoryCase.model_validate_json(line)
            gold = PreferenceInterpretation.model_validate_json(
                json.dumps(gold_by_case[case.case_id])
            )
            items.append((line, gold, "SMOKE"))
        admin = {
            a["case_id"]: {
                "scenario_family_id": a["scenario_family_id"],
                "complexity_profile_id": a.get("complexity_profile_id"),
            }
            for a in _jsonl(smoke_root / ADMIN)
        }

    # 1. execute and FINALIZE every run before any reference exists
    finalized: list[tuple[FinalizedRunRecord, str]] = []
    for doc, _, source in items:
        finalized += [(r, source) for r in run_case(doc, c2, c1)]

    # 2. independent evaluation (protected references read only now)
    refs = {}
    for doc, gold, _ in items:
        case = AdvisoryCase.model_validate_json(doc)
        refs[case.case_id] = references(case, gold, c2, c1)
    declared = {
        (case.case_id, p.plan_id): tuple(t.value for t in p.recommendation_types)
        for case in (AdvisoryCase.model_validate_json(d) for d, _, _ in items)
        for p in case.candidate_plans
    }
    scores: dict[str, list[tuple[RunScore, str]]] = {}
    bindings = []
    bindings_v1_0 = []
    for rec, source in finalized:
        b = rec.record.binding
        ref_c2, ref_c1 = refs[b.case_id]
        score = score_run(rec, ref_c2)
        scores.setdefault(b.solver.solver_id, []).append((score, source))
        if b.solver.configured_policy is GovernancePolicyId.C1:
            plan = score.raw.plan_id
            rho = declared.get((b.case_id, plan)) if plan is not None else None
            bindings.append((binding_case(score, ref_c2, ref_c1, rho), source))
            bindings_v1_0.append((binding_case_v1_0(score, ref_c2, ref_c1), source))

    def metrics(selected: list[RunScore]) -> dict[str, Any]:
        agg = aggregate(selected, admin)
        return {
            group: {
                k: {m.metric_id: m.model_dump(mode="json") for m in v} for k, v in values.items()
            }
            for group, values in agg.items()
        }

    summary: dict[str, Any] = {
        "notice": NOTICE,
        "reference_semantics": ORACLE_VERSION,
        "metric_registry": sorted(REGISTRY),
        "cases": {
            "FIXTURE": sum(s == "FIXTURE" for _, _, s in items),
            "SMOKE": sum(s == "SMOKE" for _, _, s in items),
        },
        "runs": len(finalized),
        "solvers": {},
    }
    for sid, rows in sorted(scores.items()):
        smoke = [s for s, src in rows if src == "SMOKE"]
        summary["solvers"][sid] = {
            "runs": len(rows),
            "decisions": _counts(s.verifier_decision for s, _ in rows),
            "rejection_codes": _counts(c for s, _ in rows for c in s.verifier_rejection_codes),
            "raw_categories": _counts(s.raw.category for s, _ in rows),
            "delivered_status": _counts(
                s.delivered.status.value if s.delivered.status else "NONE" for s, _ in rows
            ),
            "smoke_metrics": metrics(smoke) if smoke else None,
        }
    # A01-CFB-1.0 (P3.5, superseded) is kept under its historical key for reproduction;
    # A01-CFB-1.1 (A008 CF-C1, CF-C2) is the current definition.
    summary["counterfactual_binding"] = {
        src: summarize_v1_0([b for b, s in bindings_v1_0 if s == src]).model_dump(mode="json")
        for src in ("FIXTURE", "SMOKE")
        if any(s == src for _, s in bindings_v1_0)
    }
    summary["counterfactual_binding_v1_1"] = {
        src: summarize([b for b, s in bindings if s == src]).model_dump(mode="json")
        for src in ("FIXTURE", "SMOKE")
        if any(s == src for _, s in bindings)
    }
    # A008 s.2: reference-useful ADVISE plans versus delivery-time eligibility (SYN-EXPIRY/1)
    eligibility = {}
    for src in ("FIXTURE", "SMOKE"):
        el_rows: list[Any] = []
        cases = 0
        for doc, _, source in items:
            if source != src:
                continue
            case = AdvisoryCase.model_validate_json(doc)
            el_rows += audit_case(case, c2, refs[case.case_id][0])
            cases += 1
        if cases:
            eligibility[src] = summarize_eligibility(el_rows, cases).model_dump(
                mode="json", exclude={"rows"}
            )
    summary["delivery_eligibility"] = eligibility
    summary["_records"] = [r for r, _ in finalized]
    summary["_scores"] = [s for rows in scores.values() for s, _ in rows]
    return summary


def _counts(values: Any) -> dict[str, int]:
    out: dict[str, int] = {}
    for v in values:
        out[str(v)] = out.get(str(v), 0) + 1
    return dict(sorted(out.items()))


def write_outputs(summary: dict[str, Any], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    records = summary.pop("_records")
    scores = summary.pop("_scores")
    (out / "run_records.jsonl").write_text(
        "".join(canonical_json(r) + "\n" for r in records), encoding="utf-8"
    )
    (out / "run_scores.jsonl").write_text(
        "".join(canonical_json(s) + "\n" for s in scores), encoding="utf-8"
    )
    (out / "summary.json").write_text(
        json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-root", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    summary = evaluate(args.smoke_root)
    records, scores = summary["_records"], summary["_scores"]
    print(NOTICE)
    print(f"reference_semantics={summary['reference_semantics']} cases={summary['cases']} "
          f"runs={summary['runs']} scores={len(scores)} records={len(records)}")  # fmt: skip
    for sid, row in summary["solvers"].items():
        print(
            f"{sid}: decisions={row['decisions']} raw={row['raw_categories']} "
            f"delivered={row['delivered_status']} rejections={row['rejection_codes']}"
        )
    for src, cfb in summary["counterfactual_binding"].items():
        keys = ("requests", "caution_requests", "mappable_operational", "scope_exceeding",
                "governance_only_binding", "excluded_by_contract_under_both", "invalid_outputs",
                "unmappable_outputs", "non_advisory_outputs")  # fmt: skip
        print(
            f"counterfactual[{src}]: "
            + " ".join(f"{k}={cfb[k]}" for k in keys)
            + "".join(
                f" {k}={cfb[k]['numerator']}/{cfb[k]['denominator']}"
                for k in (
                    "activation_frequency",
                    "conditional_scope_exceedance",
                    "conditional_governance_only_binding",
                    "unconditional_binding_per_request",
                )
            )
        )
    for src, cfb in summary["counterfactual_binding_v1_1"].items():
        keys11 = ("requests", "caution_requests", "mappable_operational", "derived_scope_defined",
                "derived_scope_undefined", "derived_scope_exceeding", "declaration_mismatch",
                "governance_only_binding", "excluded_by_contract_under_both", "invalid_outputs",
                "unmappable_outputs", "non_advisory_outputs")  # fmt: skip
        rates = ("activation_frequency", "derived_scope_exceedance",
                 "binding_among_mappable_caution", "binding_per_caution_request",
                 "binding_per_request")  # fmt: skip
        print(
            f"counterfactual-A01-CFB-1.1[{src}]: "
            + " ".join(f"{k}={cfb[k]}" for k in keys11)
            + "".join(f" {k}={cfb[k]['numerator']}/{cfb[k]['denominator']}" for k in rates)
        )
    for src, el in summary["delivery_eligibility"].items():
        print(f"delivery-eligibility-A01-DELIVERY-AUDIT-1.0[{src}]: "
              + " ".join(f"{k}={v}" for k, v in el.items() if k != "audit_version"))  # fmt: skip
    if args.out is not None:
        write_outputs(summary, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
