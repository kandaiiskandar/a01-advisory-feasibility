"""Production-versus-oracle agreement audit (A004/DS-05). Read-only; records every discrepancy.

Runs the production ``SyntheticContractEvaluator`` with ``FixedClock(case.request_time)``
(A004/DS-02) and the independent oracle on the same documents, and compares the contract-layer
quantities both implementations define. Discrepancies are REPORTED, never resolved by editing
either side to match. Only the contract layer is compared: production has no preference, utility
or output-pattern component in P3.2 (those are B0/P3.3 and later), so there is nothing to compare.

Usage: compare_production_oracle.py [--smoke data/synthetic/smoke_v1/cases.jsonl] [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a01.contracts.admissibility import SyntheticContractEvaluator  # noqa: E402
from a01.contracts.clock import FixedClock  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from reference_oracle.contract_reference import evaluate_contract  # noqa: E402

CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
R1_FIXTURES = ROOT / "tests" / "fixtures" / "p3_1_r1"
P32_FIXTURES = ROOT / "tests" / "fixtures" / "p3_2"
CANDIDATE_FIELDS = (
    "advice_kind",
    "exposure_assessment",
    "contract_result",
    "inside_horizon",
    "rho_derived",
    "declaration_consistent",
    "scope_permitted",
    "applicable_component_ids",
)
SET_FIELDS = (
    "trip_admissible_ids",
    "non_exposure_admissible_ids",
    "robust_admissible_ids",
    "scope_permitted_ids",
    "effective_admissible_ids",
)


def _norm(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return sorted(str(v) for v in value) if value else []
    return None if value is None else str(value) if not isinstance(value, bool) else value


def compare_case(case: AdvisoryCase, contract: SyntheticContractSpec) -> list[dict[str, Any]]:
    production = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(case)
    oracle = evaluate_contract(case.model_dump(mode="json"), contract.model_dump(mode="json"))
    diffs: list[dict[str, Any]] = []

    def check(where: str, prod: Any, orc: Any) -> None:
        if _norm(prod) != _norm(orc):
            diffs.append(
                {
                    "case_id": case.case_id,
                    "field": where,
                    "production": _norm(prod),
                    "oracle": _norm(orc),
                }
            )

    check("evaluation_time", production.evaluation_time.isoformat(), case.request_time.isoformat())
    check("evidence.validity", production.evidence.validity, oracle.evidence.validity)
    if oracle.evidence.validity == "VALID":
        check(
            "evidence.plausible_state_ids",
            production.evidence.plausible_state_ids,
            oracle.evidence.plausible_state_ids,
        )
    for name in SET_FIELDS:
        check(name, getattr(production, name), getattr(oracle, name))
    for ref in oracle.candidates:
        prod = production.candidate(ref.plan_id)
        for name in CANDIDATE_FIELDS:
            if name == "applicable_component_ids" and ref.contract_result is None:
                continue  # the oracle lists applicability only for evaluated exposures
            check(f"candidate[{ref.plan_id}].{name}", getattr(prod, name), getattr(ref, name))
        check(
            f"candidate[{ref.plan_id}].effective_admissible",
            prod.plan_id in production.effective_admissible_ids,
            ref.effective_admissible,
        )
    return diffs


def _cases(smoke: Path | None) -> Iterable[tuple[str, AdvisoryCase]]:
    for path in sorted(R1_FIXTURES.glob("case_*.json")) + sorted(P32_FIXTURES.glob("case_*.json")):
        yield path.name, AdvisoryCase.model_validate_json(path.read_text(encoding="utf-8"))
    if smoke is not None and smoke.exists():
        for line in smoke.read_text(encoding="utf-8").splitlines():
            case = AdvisoryCase.model_validate_json(line)
            yield f"smoke:{case.case_id}", case


def audit(smoke: Path | None) -> dict[str, Any]:
    contract = SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))
    compared, discrepancies = [], []
    for label, case in _cases(smoke):
        diffs = compare_case(case, contract)
        compared.append({"source": label, "case_id": case.case_id, "discrepancies": len(diffs)})
        discrepancies += [d | {"source": label} for d in diffs]
    return {"cases_compared": len(compared), "cases": compared, "discrepancies": discrepancies}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke", type=Path, default=ROOT / "data/synthetic/smoke_v1/cases.jsonl")
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args(argv)
    report = audit(args.smoke)
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"cases_compared={report['cases_compared']} discrepancies={len(report['discrepancies'])}")
    for d in report["discrepancies"]:
        where = f"{d['source']} {d['field']}"
        print(f"  DISCREPANCY {where}: production={d['production']} oracle={d['oracle']}")
    return 0 if not report["discrepancies"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
