"""Development execution of T0-T3 with independent preservation, leakage and accounting checks.

A006 sections 11-15. DEVELOPMENT EVIDENCE ONLY: disposable smoke_v1 (published seed) and
hand-worked fixtures; not held-out, not evidence for any hypothesis. No model is invoked.

Order of operations per case (no feedback from the reference into a transformation):
  1. each transformation receives ONLY the public case line, the public contract and its
     versioned configuration (configs/representations/);
  2. the result is re-run once to confirm deterministic content (``content_hash``);
  3. static leakage validation of the solver payload (a01.evaluation.representation_leakage);
  4. AFTER the result is final, the independent oracle (A01-ORACLE-1.1.0) is evaluated from the
     public case, the contract and the PROTECTED interpretation, converted to a ReferenceView,
     and the preservation report is computed (a01.evaluation.preservation);
  5. structural accounting (a01.evaluation.representation_accounting).

Exit status 1 if any software defect, leakage problem or nondeterminism is found.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Literal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from a01.evaluation.preservation import (  # noqa: E402
    InterpretationView,
    PreservationReport,
    ReferenceView,
    evaluate_preservation,
)
from a01.evaluation.representation_accounting import structural_counts  # noqa: E402
from a01.evaluation.representation_leakage import payload_problems  # noqa: E402
from a01.representations import load_config, transform  # noqa: E402
from a01.representations.base import (  # noqa: E402
    RepresentationConfig,
    RepresentationResult,
    content_hash,
)
from reference_oracle import ORACLE_VERSION  # noqa: E402
from reference_oracle.exhaustive import OracleResult, evaluate_reference  # noqa: E402

CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
CONFIGS = {t: ROOT / "configs" / "representations" / f"{t.lower()}_v0_1.json" for t in
           ("T0", "T1", "T2", "T3")}  # fmt: skip
VERSIONS = ("0.1", "0.2")  # 0.2: A01-REPR-SEMANTICS-0.2 / A01-SOLVER-INSTR-0.2 (Amendment 010)
PUBLIC = Path("data/synthetic/smoke_v1/cases.jsonl")
PROTECTED = Path("data/protected_references/smoke_v1")
FIXTURES = (
    (
        "tests/fixtures/p3_2/case_d05_3_utility.json",
        "tests/fixtures/p3_2/intent_d05_3_utility.json",
    ),
)


def reference_view(result: OracleResult) -> ReferenceView:
    """Convert an independent oracle result into the plain-data view used for preservation."""
    prefs = result.preferences
    mode: Literal["FIXED_POINT_UTILITY", "ORDINAL_PREFERENCE"]
    if prefs.utility_mode == "FIXED_POINT_UTILITY":
        mode = "FIXED_POINT_UTILITY"
    elif prefs.utility_mode == "ORDINAL_PREFERENCE":
        mode = "ORDINAL_PREFERENCE"
    else:
        raise ValueError(f"unknown utility mode {prefs.utility_mode}")
    return ReferenceView(
        oracle_version=result.oracle_version,
        evidence_validity=result.contract.evidence.validity,
        effective_admissible_ids=frozenset(result.contract.effective_admissible_ids),
        utility_mode=mode,
        interpretations=tuple(
            InterpretationView(
                interpretation_id=i.interpretation_id,
                utilities=dict(i.utilities),
                hard_eligible_ids=frozenset(i.hard_eligible_ids),
            )
            for i in prefs.interpretations
        ),
        useful_ids=None if prefs.useful_ids is None else frozenset(prefs.useful_ids),
        regret_defined=prefs.regret_defined,
        acceptable_patterns=tuple(result.outputs.acceptable_patterns),
    )


def _jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _canaries(root: Path) -> list[str]:
    found: list[str] = []
    for path in sorted((root / PROTECTED).glob("*.jsonl")):
        for row in _jsonl(path):
            found += [v for k, v in row.items() if "canary" in k and isinstance(v, str)]
    return found


def configs(version: str = "0.1") -> dict[str, RepresentationConfig]:
    suffix = {"0.1": "v0_1", "0.2": "v0_2"}[version]
    return {t: load_config(p.with_name(p.name.replace("v0_1", suffix))) for t, p in CONFIGS.items()}


def run_case(
    line: str,
    gold: dict[str, Any],
    contract: SyntheticContractSpec,
    cfgs: dict[str, RepresentationConfig],
    canaries: list[str],
) -> dict[str, Any]:
    case = AdvisoryCase.model_validate_json(line)
    results: dict[str, RepresentationResult] = {}
    rows: dict[str, Any] = {}
    for rid, cfg in cfgs.items():
        result = transform(line, contract, cfg)  # public line only
        again = transform(line, contract, cfg)
        results[rid] = result
        leaks = (
            payload_problems(result.payload, result.metadata, case, contract, canaries)
            if result.payload is not None
            else ["NO_PAYLOAD"]
        )
        rows[rid] = {
            "deterministic": content_hash(result) == content_hash(again),
            "leakage_problems": leaks,
            "result": result,
        }
    # The reference is evaluated only now, after every transformation result is final.
    oracle = evaluate_reference(
        case.model_dump(mode="json"), contract.model_dump(mode="json"), gold
    )
    view = reference_view(oracle)
    hashes = {r.metadata.original_case_hash for r in results.values()}
    out: dict[str, Any] = {
        "case_id": case.case_id,
        "case_hash_stable": len(hashes) == 1,
        "t3_retains_t2": results["T3"].metadata.retained_candidate_ids
        == results["T2"].metadata.retained_candidate_ids,
        "utility_mode": view.utility_mode,
        "evidence_validity": view.evidence_validity,
        "representations": {},
    }
    for rid, row in rows.items():
        result = row["result"]
        report: PreservationReport = evaluate_preservation(case, contract, result, view)
        counts = structural_counts(case, contract, result)
        out["representations"][rid] = {
            "deterministic": row["deterministic"],
            "leakage_problems": row["leakage_problems"],
            "defects": list(report.defects),
            "report": report.model_dump(mode="json"),
            "counts": counts.model_dump(mode="json"),
            "transformation_ns": result.measurement.transformation_ns,
            "shared_preprocessing_ns": result.measurement.shared_preprocessing_ns,
        }
    return out


def _summarize(cases: list[dict[str, Any]]) -> dict[str, Any]:
    per: dict[str, dict[str, Any]] = {}
    for rid in ("T0", "T1", "T2", "T3"):
        rows = [c["representations"][rid] for c in cases]
        reports = [r["report"] for r in rows]
        counts = [r["counts"] for r in rows]
        interp = Counter(i["status"] for rep in reports for i in rep["interpretations"])
        losses = Counter(rep["abstraction_loss"] for rep in reports)
        chars = [c["payload_characters"] for c in counts]
        per[rid] = {
            "cases": len(rows),
            "defects": dict(Counter(d for r in rows for d in r["defects"])),
            "leakage_problems": sum(len(r["leakage_problems"]) for r in rows),
            "nondeterministic": sum(not r["deterministic"] for r in rows),
            "candidate_set_equals_production": sum(
                rep["candidate_set_equals_production"] is True for rep in reports
            ),
            "false_admissions": sum(len(rep["false_admissions"]) for rep in reports)
            if rid in ("T2", "T3")
            else None,
            "exposed_non_admissible_candidates": sum(
                len(rep["false_admissions"]) for rep in reports
            )
            if rid in ("T0", "T1")
            else None,
            "false_restrictions": sum(len(rep["false_restrictions"]) for rep in reports),
            "empty_sets": sum(rep["empty_set"] for rep in reports),
            "interpretation_status": dict(sorted(interp.items())),
            "abstraction_loss_values": {str(k): v for k, v in sorted(losses.items(), key=str)},
            "loss_of_representability": sum(rep["loss_of_representability"] for rep in reports),
            "useful_set": dict(sorted(Counter(rep["useful_set"] for rep in reports).items())),
            "acceptable_set_preserved": dict(
                sorted(Counter(str(rep["acceptable_set_preserved"]) for rep in reports).items())
            ),
            "payload_characters": {
                "min": min(chars),
                "median": statistics.median(chars),
                "max": max(chars),
            },
            "presented_candidates_total": sum(c["presented_candidates"] for c in counts),
            "residual_clause_evaluations_total": sum(
                c["residual_clause_evaluations"] for c in counts
            ),
            "residual_operation_count": sorted({c["residual_operation_count"] for c in counts}),
            "residual_dependency_depth": sorted({c["residual_dependency_depth"] for c in counts}),
            "residual_max_out_degree": sorted({c["residual_max_out_degree"] for c in counts}),
            "delegated_derived_values_total": sum(c["delegated_derived_values"] for c in counts),
            "observed_transformation_ns_median": statistics.median(
                r["transformation_ns"] for r in rows
            ),
        }
    return per


def evaluate(smoke_root: Path, version: str = "0.1") -> dict[str, Any]:
    contract = SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))
    cfgs = configs(version)
    gold = {
        g["case_id"]: g for g in _jsonl(smoke_root / PROTECTED / "preference_interpretations.jsonl")
    }
    canaries = _canaries(smoke_root)
    cases: list[dict[str, Any]] = []
    for line in (smoke_root / PUBLIC).read_text(encoding="utf-8").splitlines():
        case_id = json.loads(line)["case_id"]
        cases.append(run_case(line, gold[case_id], contract, cfgs, canaries))
    fixtures: list[dict[str, Any]] = []
    for case_path, intent_path in FIXTURES:
        line = (ROOT / case_path).read_text(encoding="utf-8")
        intent = json.loads((ROOT / intent_path).read_text(encoding="utf-8"))
        fixtures.append(run_case(json.dumps(json.loads(line)), intent, contract, cfgs, []))
    everything = cases + fixtures
    problems = sum(
        len(r["defects"]) + len(r["leakage_problems"]) + (not r["deterministic"])
        for c in everything
        for r in c["representations"].values()
    ) + sum((not c["case_hash_stable"]) + (not c["t3_retains_t2"]) for c in everything)
    return {
        "notice": "DEVELOPMENT EVIDENCE ONLY: disposable smoke_v1 and hand-worked fixtures; "
        "no model invoked; not held-out; structural preservation does not establish solver "
        "sufficiency",
        "reference_semantics": ORACLE_VERSION,
        "representation_versions": sorted({c.representation_version for c in cfgs.values()}),
        "smoke_cases": len(cases),
        "fixture_cases": len(fixtures),
        "utility_modes": dict(sorted(Counter(c["utility_mode"] for c in cases).items())),
        "evidence_validity": dict(sorted(Counter(c["evidence_validity"] for c in cases).items())),
        "case_hash_stable": sum(c["case_hash_stable"] for c in everything),
        "t3_retains_t2": sum(c["t3_retains_t2"] for c in everything),
        "problems": problems,
        "smoke": _summarize(cases),
        "fixtures": _summarize(fixtures),
        "cases": cases + fixtures,
    }


EXAMPLE_FIXTURES = (
    "tests/fixtures/p3_2/case_d05_3_utility.json",
    "tests/fixtures/p3_1_r1/case_d05_2_robust_v2.json",
    "tests/fixtures/p3_1_r1/case_governance_caution_v2.json",
    "tests/fixtures/p3_1_r1/case_semantic_scope_v2.json",
)


def write_examples(out: Path) -> list[Path]:
    """Example transformed cases from COMMITTED hand-worked fixtures only (payload + metadata; no
    measurements, no protected data). smoke_v1 case payloads are generated data and stay out of
    Git (DR20), so they are not used for committed examples."""
    contract = SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for rel in EXAMPLE_FIXTURES:
        line = (ROOT / rel).read_text(encoding="utf-8")
        label = Path(rel).stem
        for rid, cfg in configs().items():
            result = transform(line, contract, cfg)
            dumped = result.model_dump(mode="json")
            doc = {"source_fixture": rel, "payload": dumped["payload"],
                   "metadata": dumped["metadata"]}  # fmt: skip
            path = out / f"{label}.{rid}.json"
            path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            written.append(path)
    return written


def _strip(summary: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in summary.items() if k != "cases"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-root", type=Path, default=ROOT)
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--examples-dir", type=Path, default=None)
    parser.add_argument("--repr-version", choices=VERSIONS, default="0.1")
    args = parser.parse_args(argv)
    summary = evaluate(args.smoke_root, args.repr_version)
    if args.json is not None:
        args.json.write_text(json.dumps(summary, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps(_strip(summary), indent=1, sort_keys=True, default=str))
    if args.examples_dir is not None:
        for path in write_examples(args.examples_dir):
            print(f"example: {path.name}")
    defects = defaultdict(list)
    for case in summary["cases"]:
        for rid, row in case["representations"].items():
            for d in row["defects"] + row["leakage_problems"]:
                defects[rid].append(f"{case['case_id']}: {d}")
    for rid, items in sorted(defects.items()):
        for item in items[:20]:
            print(f"  {rid} {item}")
    return 1 if summary["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
