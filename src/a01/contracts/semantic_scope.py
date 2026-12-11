"""Deterministic semantic recommendation scope ``SCOPE-DERIVE/1`` (A002/SR-01..03; A003).

rho_derived(a) is computed from the candidate's explicit advice operations and its trip,
relative to the case's reference trip R. The candidate's *declared* types are never an input to
the derivation; they are only compared with the result afterwards. No language model is used.

Rules (A003 approved):
1. Unsupported operational change: if the trip's operating area, vessel profile or route
   signature differs from R, rho_derived is undefined (one reason per changed attribute).
2. Directive type: GO gives {Go}; DELAY gives {Delay}. Delay derives ONLY from an explicit
   DELAY directive (OD-7).
3. DepartureTime iff an explicit departure operation exists (even if equal to R's departure),
   or the trip departs at a different instant than R.
4. Duration iff an explicit duration recommendation exists (even if equal to R's duration),
   or the trip's actual elapsed time differs from R's. A changed return time therefore counts
   only through the resulting duration.
5. A scheduled Delay must strictly postpone R's departure (OD-6); otherwise rho_derived is
   undefined and the candidate is excluded with DELAY_NOT_A_POSTPONEMENT.
6. An unscheduled Delay derives {Delay} and authorizes no exposure.
7. The declaration is consistent iff rho_derived is defined and equals rho_declared as a set.
Timestamps are timezone-aware, so equal instants in different offsets compare equal.
"""

from __future__ import annotations

from dataclasses import dataclass

from a01.domain.candidate import CandidatePlan, DelayAdvice, GoAdvice
from a01.domain.case import ReferenceTrip
from a01.domain.enums import CandidateReason, RecommendationType

T = RecommendationType
Reason = CandidateReason


@dataclass(frozen=True, slots=True)
class ScopeDerivation:
    rho_derived: frozenset[RecommendationType] | None
    problems: tuple[CandidateReason, ...]
    route_signature: tuple[str, ...] | None
    missing_declared: frozenset[RecommendationType]
    extra_declared: frozenset[RecommendationType]

    @property
    def declaration_consistent(self) -> bool:
        return self.rho_derived is not None and not self.missing_declared | self.extra_declared


def _operational_changes(cand: CandidatePlan, ref: ReferenceTrip) -> list[CandidateReason]:
    trip = cand.trip
    if trip is None:
        return []
    changes = []
    if trip.operating_area_id != ref.operating_area_id:
        changes.append(Reason.OPERATING_AREA_CHANGE_OUT_OF_SCOPE)
    if trip.vessel_profile_id != ref.vessel_profile_id:
        changes.append(Reason.VESSEL_CHANGE_OUT_OF_SCOPE)
    if trip.route_signature != ref.route_signature:
        changes.append(Reason.ROUTE_CHANGE_OUT_OF_SCOPE)
    return changes


def derive_scope(cand: CandidatePlan, ref: ReferenceTrip) -> ScopeDerivation:
    advice, trip = cand.advice, cand.trip
    problems = _operational_changes(cand, ref)
    if (
        isinstance(advice, DelayAdvice)
        and advice.replacement_departure_time is not None
        and not advice.replacement_departure_time > ref.departure_time
    ):
        problems.append(Reason.DELAY_NOT_A_POSTPONEMENT)

    rho: frozenset[RecommendationType] | None = None
    if not problems:
        types = {T.GO} if isinstance(advice, GoAdvice) else {T.DELAY}
        explicit_departure = (
            advice.recommended_departure_time
            if isinstance(advice, GoAdvice)
            else advice.replacement_departure_time
        )
        if explicit_departure is not None or (
            trip is not None and trip.departure_time != ref.departure_time
        ):
            types.add(T.DEPARTURE_TIME)
        if advice.recommended_duration_seconds is not None or (
            trip is not None and trip.duration != ref.duration
        ):
            types.add(T.DURATION)
        rho = frozenset(types)

    declared = cand.recommendation_type_set
    missing = rho - declared if rho is not None else frozenset()
    extra = declared - rho if rho is not None else frozenset()
    if rho is not None and (missing or extra):
        problems.append(Reason.SEMANTIC_SCOPE_MISMATCH)
    return ScopeDerivation(
        rho_derived=rho,
        problems=tuple(problems),
        route_signature=trip.route_signature if trip is not None else None,
        missing_declared=missing,
        extra_declared=extra,
    )
