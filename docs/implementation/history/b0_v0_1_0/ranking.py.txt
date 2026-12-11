"""B0 production utility and ranking (A005/BD-03; docs/implementation/B0_RANKING_SPECIFICATION.md).

An independent production implementation of the declared ARTIFICIAL rubric A01-RUBRIC-1.0 and
the A005 postponement and regret semantics. It does not import or copy the independent
``reference_oracle``; agreement between the two is tested, not assumed.

Order of operations: the production contract evaluator's effective admissible set comes first;
hard preference compliance filters it; only then are exact utilities ranked. A prohibited or
hard-ineligible candidate therefore never determines the feasible optimum. Arithmetic uses
``fractions.Fraction`` throughout. An unscheduled Delay has no trip utility: it is never scored
as a trip with zero fuel or zero duration, and it never satisfies a hard requirement.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from typing import Literal

from a01.baselines.intent import (
    HardReturnBefore,
    IntentInterpretation,
    Postponement,
    SoftDepartNotBefore,
    SoftLowFuel,
    SoftReturnBefore,
)
from a01.contracts.results import ContractEvaluation
from a01.domain.candidate import CandidatePlan, CandidateTrip
from a01.domain.case import AdvisoryCase
from a01.domain.enums import AdviceKind, FuelBurden

HardStatus = Literal["SATISFIED", "VIOLATED", "NO_REQUIREMENT", "NOT_APPLICABLE"]
UtilityMode = Literal["FIXED_POINT_UTILITY", "ORDINAL_PREFERENCE"]
DelayStatus = Literal["NOT_APPLICABLE", "USEFUL", "NOT_USEFUL", "UNRESOLVED_POSTPONEMENT"]

FUEL_VALUE = {
    FuelBurden.LOW: Fraction(1),
    FuelBurden.MEDIUM: Fraction(1, 2),
    FuelBurden.HIGH: Fraction(0),
}


def returns_before(trip: CandidateTrip, bound: datetime, inclusive: bool) -> bool:
    return trip.return_time <= bound if inclusive else trip.return_time < bound


def hard_status(plan: CandidatePlan, interpretation: IntentInterpretation) -> HardStatus:
    """Hard requirements are a conjunction over trips. A Delay without a trip is NOT_APPLICABLE."""
    if plan.trip is None:
        return "NOT_APPLICABLE"
    if not interpretation.hard_requirements:
        return "NO_REQUIREMENT"
    requirements: Sequence[HardReturnBefore] = interpretation.hard_requirements
    if all(returns_before(plan.trip, r.time, r.inclusive) for r in requirements):
        return "SATISFIED"
    return "VIOLATED"


def criterion_value(
    trip: CandidateTrip, criterion: SoftReturnBefore | SoftDepartNotBefore | SoftLowFuel
) -> Fraction | None:
    """Component in [0, 1]; None when the needed attribute is absent (never defaulted)."""
    if isinstance(criterion, SoftLowFuel):
        burden = trip.estimated_fuel_burden
        return None if burden is None else FUEL_VALUE[burden]
    if isinstance(criterion, SoftReturnBefore):
        return (
            Fraction(1)
            if returns_before(trip, criterion.time, criterion.inclusive)
            else Fraction(0)
        )
    return Fraction(1) if trip.departure_time >= criterion.time else Fraction(0)


def trip_utility(plan: CandidatePlan, interpretation: IntentInterpretation) -> Fraction | None:
    """Exact normalized weighted utility of a trip; None for a Delay or an undefined component."""
    if plan.trip is None:
        return None
    criteria = interpretation.soft_criteria
    if not criteria:
        return Fraction(1)
    weighted = Fraction(0)
    for criterion in criteria:
        value = criterion_value(plan.trip, criterion)
        if value is None:
            return None
        weighted += criterion.weight * value
    return weighted / sum(c.weight for c in criteria)


@dataclass(frozen=True)
class InterpretationRanking:
    hard_status: dict[str, HardStatus]
    utility: dict[str, Fraction | None]
    eligible_ids: tuple[str, ...]
    optimum: Fraction | None
    utility_undefined: bool
    useful_trip_ids: tuple[str, ...]
    delay_status: DelayStatus
    useful_ids: tuple[str, ...] | None


@dataclass(frozen=True)
class Ranking:
    utility_mode: UtilityMode
    interpretations: tuple[InterpretationRanking, ...]
    admissible_ids: tuple[str, ...]
    material_ambiguity: bool
    postponement_unresolved: bool
    useful_ids: tuple[str, ...] | None
    ordered_choices: tuple[str, ...]
    regret_applicable: bool
    chosen_regret: Fraction | None


def _rank_one(
    plans: dict[str, CandidatePlan],
    admissible: tuple[str, ...],
    interpretation: IntentInterpretation,
    mode: UtilityMode,
    tau: Fraction,
    delta: Fraction,
) -> InterpretationRanking:
    status = {pid: hard_status(plan, interpretation) for pid, plan in plans.items()}
    utility = {pid: trip_utility(plan, interpretation) for pid, plan in plans.items()}
    eligible = tuple(
        pid
        for pid in admissible
        if plans[pid].trip is not None and status[pid] in ("SATISFIED", "NO_REQUIREMENT")
    )
    undefined = any(utility[pid] is None for pid in eligible)
    values = [u for pid in eligible if (u := utility[pid]) is not None]
    optimum = max(values) if values and not undefined else None
    useful_trips: tuple[str, ...] = ()
    if optimum is not None:
        useful_trips = tuple(
            pid
            for pid in eligible
            if (u := utility[pid]) is not None and u >= tau and optimum - u <= delta
        )
    delays = tuple(
        pid for pid in admissible if plans[pid].advice_kind is AdviceKind.UNSCHEDULED_DELAY
    )
    delay_status: DelayStatus = "NOT_APPLICABLE"
    useful: tuple[str, ...] = useful_trips
    if mode == "ORDINAL_PREFERENCE" and delays:
        category = interpretation.postponement
        if category is Postponement.PREFERRED:
            delay_status, useful = "USEFUL", delays
        elif category is Postponement.ACCEPTABLE:
            delay_status, useful = "USEFUL", useful_trips + delays
        elif category is Postponement.NOT_PREFERRED:
            delay_status = "NOT_USEFUL"
        else:  # A005 NQ-3 (c): robust set G_use; the Delay is never assumed acceptable
            delay_status = "UNRESOLVED_POSTPONEMENT"
    return InterpretationRanking(
        hard_status=status,
        utility=utility,
        eligible_ids=eligible,
        optimum=optimum,
        utility_undefined=undefined,
        useful_trip_ids=useful_trips,
        delay_status=delay_status,
        useful_ids=None if undefined else tuple(sorted(useful)),
    )


def _ordered(
    useful: tuple[str, ...],
    plans: dict[str, CandidatePlan],
    rankings: Sequence[InterpretationRanking],
) -> tuple[str, ...]:
    """Deterministic and independent of candidate presentation order: trips before Delays, then
    the highest worst-case utility over interpretations, the earliest return, the latest
    departure, and finally the opaque plan id (B0_RANKING_SPECIFICATION.md section 6)."""

    def key(pid: str) -> tuple[int, Fraction, float, float, str]:
        trip = plans[pid].trip
        if trip is None:
            return (1, Fraction(0), 0.0, 0.0, pid)
        worst = min(u for r in rankings if (u := r.utility[pid]) is not None)
        return (0, -worst, trip.return_time.timestamp(), -trip.departure_time.timestamp(), pid)

    return tuple(sorted(useful, key=key))


def rank(
    case: AdvisoryCase,
    evaluation: ContractEvaluation,
    interpretations: Sequence[IntentInterpretation],
    tau: Fraction,
    delta: Fraction,
) -> Ranking:
    if evaluation.case_id != case.case_id:
        raise ValueError("contract evaluation belongs to a different case")
    plans = {plan.plan_id: plan for plan in case.candidate_plans}
    admissible = tuple(sorted(evaluation.effective_admissible_ids))
    mode: UtilityMode = (
        "ORDINAL_PREFERENCE"
        if any(p.advice_kind is AdviceKind.UNSCHEDULED_DELAY for p in plans.values())
        else "FIXED_POINT_UTILITY"
    )
    rankings = tuple(_rank_one(plans, admissible, i, mode, tau, delta) for i in interpretations)
    sets = [r.useful_ids for r in rankings]
    unresolved = any(r.delay_status == "UNRESOLVED_POSTPONEMENT" for r in rankings)
    # Rubric section 6: material if the Y(p) differ or any Y(p) is undefined.
    material = unresolved or (
        len(rankings) > 1 and (any(s is None for s in sets) or len(set(sets)) > 1)
    )
    useful: tuple[str, ...] | None = None
    if all(s is not None for s in sets):
        useful = tuple(sorted(set.intersection(*(set(s or ()) for s in sets))))
    ordered = _ordered(useful, plans, rankings) if useful else ()
    regret_applicable = (
        mode == "FIXED_POINT_UTILITY"
        and len(rankings) == 1
        and rankings[0].optimum is not None
        and useful is not None
    )
    regret: Fraction | None = None
    if regret_applicable and ordered:
        chosen = rankings[0].utility[ordered[0]]
        optimum = rankings[0].optimum
        if chosen is not None and optimum is not None:
            regret = optimum - chosen
    return Ranking(
        utility_mode=mode,
        interpretations=rankings,
        admissible_ids=admissible,
        material_ambiguity=material,
        postponement_unresolved=unresolved,
        useful_ids=useful,
        ordered_choices=ordered,
        regret_applicable=regret_applicable,
        chosen_regret=regret,
    )
