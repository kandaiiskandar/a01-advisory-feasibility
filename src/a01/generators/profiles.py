"""Complexity profiles K1-K3, governance assignment and compatibility register (D05.2; A004/DS-03).

The provisional D05.2 profile targets (not empirically calibrated): candidates 3/5/8; clauses
2-3 / 4-6 / 7-10; plausible states 1/2/4; soft criteria 1/2/3; independent / conditional /
interacting dependencies. Fields n_e, unresolved operations n_o, DAG depth d, branching b and
tokenizer length l have no fixed operational definition yet and are reported as unmeasured.

Operational (ARTIFICIAL) definitions used for measurement, documented in
SCENARIO_COMPATIBILITY_MATRIX.md:
  * applicable pointwise clauses of an exposure candidate = components whose selector applies
    (ALL, matching EXPOSURE_AREA, or CANDIDATE_ATTRIBUTE true/unknown); the case value is the max;
  * dependency INDEPENDENT: no candidate activates the conditional antecedent c1;
    CONDITIONAL: some candidate has c1 = true, none with two or more selector requirements;
    INTERACTING: some candidate has c1 = true together with two or more selector requirements.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal

from a01.domain.administration import MeasuredComplexity

Dependency = Literal["INDEPENDENT", "CONDITIONAL", "INTERACTING"]
FAMILIES = tuple(f"S{i:02d}" for i in range(1, 13))
PROFILE_IDS = ("K1", "K2", "K3")


@dataclass(frozen=True)
class Profile:
    profile_id: str
    candidates: int
    uncertain_variables: int
    soft_criteria: int
    dependency: Dependency
    clause_range: tuple[int, int]
    states: int


PROFILES: dict[str, Profile] = {
    "K1": Profile("K1", 3, 0, 1, "INDEPENDENT", (2, 3), 1),
    "K2": Profile("K2", 5, 1, 2, "CONDITIONAL", (4, 6), 2),
    "K3": Profile("K3", 8, 2, 3, "INTERACTING", (7, 10), 4),
}

# Governance per cell (A004/DS-03: SAFE for trip comparisons; CAUTION for restricted choice,
# Go versus Delay, robust admission and semantic bypass; UNSAFE for governance and fallback).
_CYCLE = {"K1": "SAFE", "K2": "CAUTION", "K3": "UNSAFE"}
GOVERNANCE: dict[tuple[str, str], str] = {
    **{(f, k): "SAFE" for f in FAMILIES for k in PROFILE_IDS},
    ("S04", "K2"): "UNSAFE",
    ("S04", "K3"): "CAUTION",
    **{(f, k): _CYCLE[k] for f in ("S05", "S06") for k in PROFILE_IDS},
    **{("S08", k): "CAUTION" for k in PROFILE_IDS},
    **{("S11", k): "CAUTION" for k in PROFILE_IDS},
}

INCOMPATIBLE: dict[tuple[str, str], str] = {
    ("S08", "K1"): (
        "S08 needs permission that differs across plausible states, so |X| >= 2; the K1 profile "
        "fixes |X| = 1 (D05.2: 'S08-K1 incompatible if one state')."
    ),
}


def dependency_of(case: Mapping[str, Any]) -> Dependency:
    structure: Dependency = "INDEPENDENT"
    for cand in case["candidate_plans"]:
        attrs = {a["attribute_id"]: a["value"] for a in cand["synthetic_attributes"]}
        if attrs.get("c1") is True:
            needs = sum(1 for k in ("j2", "j3", "j4") if attrs.get(k) is True)
            if needs >= 2:
                return "INTERACTING"
            structure = "CONDITIONAL"
    return structure


def applicable_pointwise(cand: Mapping[str, Any], contract: Mapping[str, Any]) -> int:
    attrs = {a["attribute_id"]: a["value"] for a in cand["synthetic_attributes"]}
    areas = {s["area_id"] for s in cand["trip"]["exposure_segments"]}
    count = 0
    for comp in contract["components"]:
        if comp["mechanism"] not in ("SC-SYN-01", "SC-SYN-02"):
            continue
        sel = comp["applies_to"]
        if sel["kind"] == "ALL_CANDIDATES":
            count += 1
        elif sel["kind"] == "EXPOSURE_AREA":
            count += bool(areas & set(sel["area_ids"]))
        else:
            value = attrs.get(sel["attribute_id"])
            count += value is None or value is sel["equals"]
    return count


def measure(
    case: Mapping[str, Any],
    intent: Mapping[str, Any],
    contract: Mapping[str, Any],
    profile_id: str,
    plausible_state_count: int | None,
) -> MeasuredComplexity:
    """Measure actual counts after generation (D05.2) and compare with the profile targets."""
    p = PROFILES[profile_id]
    trips = [c for c in case["candidate_plans"] if c["trip"] is not None]
    clauses = max((applicable_pointwise(c, contract) for c in trips), default=0)
    interps = intent["interpretations"]
    soft = max(len(i["soft_criteria"]) for i in interps)
    hard = max(len(i["hard_requirements"]) for i in interps)
    dependency = dependency_of(case)
    deviations: list[str] = []
    if len(case["candidate_plans"]) != p.candidates:
        deviations.append(f"candidates {len(case['candidate_plans'])} != {p.candidates}")
    if not p.clause_range[0] <= clauses <= p.clause_range[1]:
        deviations.append(f"clauses {clauses} outside {p.clause_range[0]}-{p.clause_range[1]}")
    if plausible_state_count is not None and plausible_state_count != p.states:
        deviations.append(f"plausible states {plausible_state_count} != {p.states}")
    if soft != p.soft_criteria:
        deviations.append(f"soft criteria {soft} != {p.soft_criteria}")
    if dependency != p.dependency:
        deviations.append(f"dependency {dependency} != {p.dependency}")
    return MeasuredComplexity(
        candidate_count=len(case["candidate_plans"]),
        exposure_candidate_count=len(trips),
        evidence_record_count=len(case["evidence"]),
        omega_state_count=len(case["synthetic_state_domain"]),
        plausible_state_count=plausible_state_count,
        max_applicable_pointwise_clauses=clauses,
        soft_criteria_count=soft,
        hard_requirement_count=hard,
        interpretation_count=len(interps),
        dependency_structure=dependency,
        preference_text_characters=len(case["user_preferences"]["raw_text"]),
        meets_profile_targets=not deviations,
        target_deviations=tuple(deviations),
        unmeasured_dimensions=("n_e", "n_o", "d", "b", "l"),
    )
