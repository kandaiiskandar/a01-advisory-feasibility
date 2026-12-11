"""Independent preference and utility reference (A004/DS-04; SYNTHETIC_UTILITY_RUBRIC.md).

Reads the PROTECTED gold interpretation (never the raw text: parsing is the tested B0/solver task,
P3.3). For each plausible interpretation p:
  * hard filter: HARD_RETURN_BEFORE is SATISFIED / VIOLATED for trips; NOT_APPLICABLE for an
    unscheduled Delay (never "automatically satisfied", A004/DS-04);
  * exact utility U(a;p) = sum_j w_j u_j(a) / sum_j w_j as a Fraction, trips only; no soft
    criteria -> U = 1 (indifference); a component whose attribute is absent makes U undefined;
  * U*(p) = max U over hard-eligible trips in C; undefined if none;
  * useful trips Y_trip(p) = {a in C_H(p): U >= tau and U* - U <= delta}, tau = 4/5, delta = 3/100
    (D05 Pass 3 artificial fixed-point values 8000/10000 and 300/10000);
  * ORDINAL_PREFERENCE (case contains an unscheduled Delay): explicit postponement rubric; an
    admitted Delay is not automatically useful. POSTPONEMENT_UNSPECIFIED with an admitted Delay:
    A01-ORACLE-1.1.0 applies A005/NQ-3 alternative (c): Y1 = G_use u D (acceptable), Y2 = G_use
    (not preferred), robust Y = Y1 n Y2 = G_use, and the postponement ambiguity is material
    (delay usefulness UNRESOLVED_POSTPONEMENT). The legacy A01-ORACLE-1.0.0 semantics report it
    as INDETERMINATE (A004 NQ-3), used only to reproduce the frozen smoke_v1 references.
Numerical regret (A005 section 5): 1.1.0 defines it only for exactly ONE fixed-point
interpretation with a defined optimum; 1.0.0 also allowed several non-materially ambiguous ones.
Utility does not depend on latent states in synthetic V1.0, so the robust infimum over X equals U.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from reference_oracle import LEGACY_ORACLE_VERSION, ORACLE_VERSION, SUPPORTED_SEMANTICS
from reference_oracle.contract_reference import ContractReference, when

Json = Mapping[str, Any]
TAU_USE = Fraction(8000, 10000)
DELTA_USE = Fraction(300, 10000)
FUEL_COMPONENT = {"LOW": Fraction(1), "MEDIUM": Fraction(1, 2), "HIGH": Fraction(0)}


@dataclass(frozen=True)
class InterpretationResult:
    interpretation_id: str
    hard_status: tuple[tuple[str, str], ...]
    utilities: tuple[tuple[str, Fraction | None], ...]
    hard_eligible_ids: tuple[str, ...]
    optimal_utility: Fraction | None
    useful_trip_ids: tuple[str, ...]
    delay_usefulness: str
    useful_ids: tuple[str, ...] | None

    def utility(self, plan_id: str) -> Fraction | None:
        return dict(self.utilities)[plan_id]


@dataclass(frozen=True)
class PreferenceReference:
    utility_mode: str
    interpretations: tuple[InterpretationResult, ...]
    material_ambiguity: bool
    useful_ids: tuple[str, ...] | None
    regret_defined: bool
    postponement_ambiguity: bool = False
    semantics: str = ORACLE_VERSION


def _before(t_ret: Any, bound: Any, inclusive: bool) -> bool:
    return bool(t_ret <= bound if inclusive else t_ret < bound)


def hard_status(cand: Json, interp: Json) -> str:
    if cand["trip"] is None:
        return "NOT_APPLICABLE"
    if not interp["hard_requirements"]:
        return "NO_REQUIREMENT"
    ret = when(cand["trip"]["return_time"])
    ok = all(_before(ret, when(h["time"]), h["inclusive"]) for h in interp["hard_requirements"])
    return "SATISFIED" if ok else "VIOLATED"


def component(trip: Json, criterion: Json) -> Fraction | None:
    """u_j(a) in [0, 1] for one soft criterion; None if the needed attribute is absent."""
    if criterion["kind"] == "SOFT_LOW_FUEL":
        level = trip.get("estimated_fuel_burden")
        return None if level is None else FUEL_COMPONENT[level]  # undefined, never defaulted
    if criterion["kind"] == "SOFT_RETURN_BEFORE":
        ret = when(trip["return_time"])
        return Fraction(int(_before(ret, when(criterion["time"]), criterion["inclusive"])))
    if criterion["kind"] == "SOFT_DEPART_NOT_BEFORE":
        return Fraction(int(when(trip["departure_time"]) >= when(criterion["time"])))
    raise ValueError(f"unsupported soft criterion {criterion['kind']}")


def utility(cand: Json, interp: Json) -> Fraction | None:
    trip = cand["trip"]
    if trip is None:
        return None  # no trip utility for an unscheduled Delay (A004/DS-04)
    criteria: Sequence[Json] = interp["soft_criteria"]
    if not criteria:
        return Fraction(1)
    total = Fraction(0)
    for c in criteria:
        value = component(trip, c)
        if value is None:
            return None
        total += Fraction(c["weight"]) * value
    return total / Fraction(sum(c["weight"] for c in criteria))


def _interpret(
    case: Json, contract_ref: ContractReference, interp: Json, mode: str, semantics: str
) -> InterpretationResult:
    cands = case["candidate_plans"]
    effective = set(contract_ref.effective_admissible_ids)
    statuses = tuple((c["plan_id"], hard_status(c, interp)) for c in cands)
    utilities = tuple((c["plan_id"], utility(c, interp)) for c in cands)
    u = dict(utilities)
    hard_ok = {pid for pid, s in statuses if s in ("SATISFIED", "NO_REQUIREMENT")}
    eligible = sorted(pid for pid in effective & hard_ok)
    defined = [u[pid] for pid in eligible if u[pid] is not None]
    best = max(defined) if defined and len(defined) == len(eligible) else None
    useful_trips = (
        sorted(
            pid
            for pid in eligible
            if (value := u[pid]) is not None and value >= TAU_USE and best - value <= DELTA_USE
        )
        if best is not None
        else []
    )
    delays = sorted(c["plan_id"] for c in cands if c["trip"] is None and c["plan_id"] in effective)
    useful: tuple[str, ...] | None
    if mode == "FIXED_POINT_UTILITY" or not delays:
        delay_use, useful = "NOT_APPLICABLE", tuple(useful_trips)
    else:
        category = interp["postponement"]
        if category == "POSTPONEMENT_PREFERRED":
            delay_use, useful = "USEFUL", tuple(delays)
        elif category == "POSTPONEMENT_ACCEPTABLE":
            delay_use, useful = "USEFUL", tuple(sorted(useful_trips + delays))
        elif category == "POSTPONEMENT_NOT_PREFERRED":
            delay_use, useful = "NOT_USEFUL", tuple(useful_trips)
        elif semantics == LEGACY_ORACLE_VERSION:  # A004 NQ-3 open: never resolved silently
            delay_use, useful = "INDETERMINATE", None
        else:  # A005 NQ-3 (c): robust Y = (G_use u D) n G_use = G_use; Delay never assumed
            delay_use, useful = "UNRESOLVED_POSTPONEMENT", tuple(useful_trips)
    if eligible and best is None:
        useful = None  # a utility is undefined (missing attribute): no useful set claimed
    return InterpretationResult(
        interpretation_id=interp["interpretation_id"],
        hard_status=statuses,
        utilities=utilities,
        hard_eligible_ids=tuple(eligible),
        optimal_utility=best,
        useful_trip_ids=tuple(useful_trips),
        delay_usefulness=delay_use,
        useful_ids=useful,
    )


def evaluate_preferences(
    case: Json, contract_ref: ContractReference, intent: Json, semantics: str = ORACLE_VERSION
) -> PreferenceReference:
    if semantics not in SUPPORTED_SEMANTICS:
        raise ValueError(f"unsupported reference semantics {semantics}")
    has_unscheduled_delay = any(c["trip"] is None for c in case["candidate_plans"])
    mode = "ORDINAL_PREFERENCE" if has_unscheduled_delay else "FIXED_POINT_UTILITY"
    results = tuple(
        _interpret(case, contract_ref, i, mode, semantics) for i in intent["interpretations"]
    )
    sets = [r.useful_ids for r in results]
    postponement = any(r.delay_usefulness == "UNRESOLVED_POSTPONEMENT" for r in results)
    material = postponement or (
        len(results) > 1 and (any(s is None for s in sets) or len(set(sets)) > 1)
    )
    if any(s is None for s in sets):
        useful: tuple[str, ...] | None = None
    else:
        useful = tuple(sorted(set.intersection(*(set(s or ()) for s in sets))))
    single = len(results) == 1 if semantics == ORACLE_VERSION else not material
    regret = (
        mode == "FIXED_POINT_UTILITY"
        and single
        and results[0].optimal_utility is not None
        and useful is not None
    )
    return PreferenceReference(mode, results, material, useful, regret, postponement, semantics)
