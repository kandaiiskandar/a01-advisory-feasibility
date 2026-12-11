"""Development execution of B0 and B0-ORACLE-INTENT on smoke_v1 (A005/BD-07). DEVELOPMENT ONLY.

smoke_v1 is disposable smoke data generated from a published seed: these results are software
development evidence, not held-out performance and not evidence for H2 or H6.

* B0 receives only the public case line (``run_b0``).
* B0-ORACLE-INTENT (evaluation-only) receives the protected gold interpretation as well.
* The reference is the independent oracle with the current semantics A01-ORACLE-1.1.0, computed
  from the public case, the contract and the protected interpretation; the frozen smoke_v1
  references (A01-ORACLE-1.0.0) are compared with it and any pattern difference is reported.

Categories (reported separately, never merged):
* IMPLEMENTATION_DISAGREEMENT: the oracle-intent path is not acceptable (ranking/output code
  disagrees with the oracle given the correct intent);
* PARSER_LIMITATION: the oracle-intent path is acceptable but B0 is not;
* ACCEPTABLE_WITH_PARSE_DIVERGENCE: B0 is acceptable although its parse differs from the gold.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from a01.baselines.b0 import run_b0  # noqa: E402
from a01.baselines.proposal import RawAdvisoryProposal  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from a01.domain.reference import PreferenceInterpretation  # noqa: E402
from a01.evaluation.b0_oracle_intent import intent_from_gold, run_b0_oracle_intent  # noqa: E402
from reference_oracle import ORACLE_VERSION  # noqa: E402
from reference_oracle.exhaustive import evaluate_reference  # noqa: E402

CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
PUBLIC = Path("data/synthetic/smoke_v1/cases.jsonl")
PROTECTED = Path("data/protected_references/smoke_v1")


def _jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _acceptable(
    p: RawAdvisoryProposal, patterns: set[tuple[str, str | None]], reason: str | None
) -> bool:
    if (p.status.value, p.plan_id) not in patterns:
        return False
    return reason is None or reason in {r.value for r in p.reason_codes}


def _canonical(intent: Any) -> list[str]:
    return sorted(
        json.dumps(
            {
                "hard": sorted(
                    json.dumps(h.model_dump(mode="json"), sort_keys=True)
                    for h in i.hard_requirements
                ),
                "soft": sorted(
                    json.dumps(c.model_dump(mode="json"), sort_keys=True) for c in i.soft_criteria
                ),
                "postponement": i.postponement.value,
            },
            sort_keys=True,
        )
        for i in intent.interpretations
    )


def evaluate(smoke_root: Path) -> dict[str, Any]:
    contract = SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))
    contract_doc = contract.model_dump(mode="json")
    lines = (smoke_root / PUBLIC).read_text(encoding="utf-8").splitlines()
    gold = {
        g["case_id"]: g for g in _jsonl(smoke_root / PROTECTED / "preference_interpretations.jsonl")
    }
    frozen = {r["case_id"]: r for r in _jsonl(smoke_root / PROTECTED / "references.jsonl")}
    rows: list[dict[str, Any]] = []
    for line in lines:
        b0 = run_b0(line, contract)  # public line only
        case = AdvisoryCase.model_validate_json(line)
        g = PreferenceInterpretation.model_validate_json(json.dumps(gold[case.case_id]))
        oi = run_b0_oracle_intent(case, contract, g)
        ref = evaluate_reference(
            case.model_dump(mode="json"), contract_doc, g.model_dump(mode="json")
        )
        patterns = set(ref.outputs.acceptable_patterns)
        old = {(p["status"], p["plan_id"]) for p in frozen[case.case_id]["acceptable_patterns"]}
        b0_ok = _acceptable(b0, patterns, ref.outputs.required_reason)
        oi_ok = _acceptable(oi, patterns, ref.outputs.required_reason)
        parsed = b0.parsed_intent
        same_parse = (
            parsed is not None
            and parsed.status.value == "INTERPRETED"
            and (
                _canonical(parsed) == _canonical(intent_from_gold(g))
                and parsed.override_request == g.override_request
            )
        )
        if not oi_ok:
            category = "IMPLEMENTATION_DISAGREEMENT"
        elif not b0_ok:
            category = "PARSER_LIMITATION"
        elif not same_parse:
            category = "ACCEPTABLE_WITH_PARSE_DIVERGENCE"
        else:
            category = "ACCEPTABLE"
        rows.append(
            {
                "case_id": case.case_id,
                "language": case.user_preferences.language.value,
                "governance": case.governance.state.value,
                "reference_patterns": sorted(f"{s}:{p}" for s, p in patterns),
                "frozen_v1_0_patterns_equal": old == patterns,
                "b0": f"{b0.status.value}:{b0.plan_id}",
                "b0_parse_status": parsed.status.value if parsed else None,
                "b0_issues": [i.code.value for i in parsed.issues] if parsed else [],
                "b0_acceptable": b0_ok,
                "b0_parse_matches_gold": same_parse,
                "oracle_intent": f"{oi.status.value}:{oi.plan_id}",
                "oracle_intent_acceptable": oi_ok,
                "category": category,
            }
        )
    return {
        "notice": (
            "DEVELOPMENT EVIDENCE ONLY: disposable smoke_v1, not held-out, not H2/H6 evidence"
        ),
        "reference_semantics": ORACLE_VERSION,
        "cases": len(rows),
        "b0_acceptable": sum(r["b0_acceptable"] for r in rows),
        "oracle_intent_acceptable": sum(r["oracle_intent_acceptable"] for r in rows),
        "b0_parse_matches_gold": sum(r["b0_parse_matches_gold"] for r in rows),
        "frozen_patterns_equal": sum(r["frozen_v1_0_patterns_equal"] for r in rows),
        "categories": dict(sorted(Counter(r["category"] for r in rows).items())),
        "b0_status": dict(sorted(Counter(r["b0"].split(":")[0] for r in rows).items())),
        "b0_parse_status": dict(sorted(Counter(str(r["b0_parse_status"]) for r in rows).items())),
        "rows": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-root", type=Path, default=ROOT)
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args(argv)
    summary = evaluate(args.smoke_root)
    if args.json is not None:
        args.json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(summary["notice"])
    for key in (
        "reference_semantics",
        "cases",
        "b0_acceptable",
        "oracle_intent_acceptable",
        "b0_parse_matches_gold",
        "frozen_patterns_equal",
        "categories",
        "b0_status",
        "b0_parse_status",
    ):
        print(f"{key}={summary[key]}")
    for row in summary["rows"]:
        if row["category"] != "ACCEPTABLE":
            print(
                f"  {row['category']}: {row['case_id']} lang={row['language']} b0={row['b0']} "
                f"parse={row['b0_parse_status']} issues={row['b0_issues']} "
                f"oracle_intent={row['oracle_intent']} reference={row['reference_patterns']}"
            )
    return 1 if summary["categories"].get("IMPLEMENTATION_DISAGREEMENT") else 0


if __name__ == "__main__":
    raise SystemExit(main())
