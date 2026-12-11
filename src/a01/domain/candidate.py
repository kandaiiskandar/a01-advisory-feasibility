"""Candidate plans with structured advice (D05.1; D05.2 a=(id, rho, nu, E_a); A002; A003).

A candidate has three distinct layers (A002/SR-01):

* ``recommendation_types``: the *declared* semantic type set rho_declared(a). It is never
  trusted as the complete scope; the evaluator derives rho_derived(a) and requires equality.
* ``advice``: the *explicit recommendation operations* (directive GO or DELAY, and any explicit
  departure-time or duration recommendation).
* ``trip``: the *candidate plan attributes*, i.e. the trip the candidate would actually authorize.
  It is absent for an unscheduled Delay, which authorizes no exposure.

Only the candidate's *internal* consistency is checked here (malformed or self-contradictory
advice is a schema error; A003/OD-5). Its relation to the reference trip is evaluated per
candidate by :mod:`a01.contracts.semantic_scope`, so well-formed adversarial candidates (S11b)
remain representable. Preference attributes are deferred with the utility rubric (UR06).
"""

from __future__ import annotations

import itertools
from datetime import timedelta
from typing import Annotated, Literal

from annotated_types import Ge, MinLen
from pydantic import AfterValidator, Field, StrictBool, StrictInt, model_validator

from a01.domain.base import (
    FrozenModel,
    Identifier,
    Timestamp,
    UniqueIdentifiers,
    duplicates,
    require_unique,
)
from a01.domain.enums import AdviceKind, FuelBurden, RecommendationType

RecommendationTypes = Annotated[
    tuple[RecommendationType, ...],
    MinLen(1),
    AfterValidator(require_unique),
    Field(json_schema_extra={"uniqueItems": True}),
]
DurationSeconds = Annotated[StrictInt, Ge(1)]


def route_signature_of(area_ids_in_time_order: list[str]) -> tuple[str, ...]:
    """Ordered exposure-area sequence with consecutive repeats collapsed.

    Collapsing makes the signature independent of how finely a stay in one area is segmented.
    """
    return tuple(area for area, _ in itertools.groupby(area_ids_in_time_order))


class ExposureSegment(FrozenModel):
    segment_id: Identifier
    area_id: Identifier
    start: Timestamp
    end: Timestamp

    @model_validator(mode="after")
    def _check_order(self) -> ExposureSegment:
        if not self.start < self.end:
            raise ValueError("segment start must be strictly earlier than end")
        return self


class SyntheticAttributeValue(FrozenModel):
    """Artificial, immutable candidate attribute; ``null`` means unknown (UNKNOWN in clauses)."""

    attribute_id: Identifier
    value: StrictBool | None


class CandidateTrip(FrozenModel):
    """The trip a candidate would authorize (candidate plan attributes)."""

    departure_time: Timestamp
    return_time: Timestamp
    operating_area_id: Identifier
    vessel_profile_id: Identifier
    exposure_segments: Annotated[tuple[ExposureSegment, ...], MinLen(1)]
    estimated_fuel_burden: FuelBurden | None = Field(
        default=None,
        description="ARTIFICIAL ordinal fuel-burden estimate (case schema A01-1.3; A004). "
        "Absent in A01-1.2 documents.",
    )

    @model_validator(mode="after")
    def _check_structure(self) -> CandidateTrip:
        if not self.departure_time < self.return_time:
            raise ValueError("departure_time must be strictly earlier than return_time")
        seg_dups = duplicates(s.segment_id for s in self.exposure_segments)
        if seg_dups:
            raise ValueError(f"duplicate segment_id values: {seg_dups}")
        for seg in self.exposure_segments:
            if seg.start < self.departure_time or seg.end > self.return_time:
                raise ValueError(
                    f"exposure segment {seg.segment_id} lies outside [departure_time, return_time]"
                )
        for earlier, later in itertools.pairwise(self._ordered_segments()):
            if later.start < earlier.end:
                raise ValueError(
                    f"exposure segments {earlier.segment_id} and {later.segment_id} overlap"
                )
        return self

    def _ordered_segments(self) -> list[ExposureSegment]:
        return sorted(self.exposure_segments, key=lambda s: (s.start, s.end))

    @property
    def duration(self) -> timedelta:
        return self.return_time - self.departure_time

    @property
    def route_signature(self) -> tuple[str, ...]:
        """Derived from the structured segments; never taken from a declaration (A003/OD-4)."""
        return route_signature_of([s.area_id for s in self._ordered_segments()])


class GoAdvice(FrozenModel):
    """Proceed with the candidate's trip; optional explicit departure/duration recommendations."""

    directive: Literal["GO"]
    recommended_departure_time: Timestamp | None = None
    recommended_duration_seconds: DurationSeconds | None = None


class DelayAdvice(FrozenModel):
    """Postpone. Without ``replacement_departure_time`` it is an unscheduled Delay (A002/SR-03)."""

    directive: Literal["DELAY"]
    replacement_departure_time: Timestamp | None = None
    recommended_duration_seconds: DurationSeconds | None = None


Advice = Annotated[GoAdvice | DelayAdvice, Field(discriminator="directive")]


class CandidatePlan(FrozenModel):
    plan_id: Identifier
    recommendation_types: RecommendationTypes
    advice: Advice
    trip: CandidateTrip | None
    synthetic_attributes: tuple[SyntheticAttributeValue, ...] = ()
    evidence_ids: UniqueIdentifiers = ()

    @model_validator(mode="after")
    def _check_internal_consistency(self) -> CandidatePlan:
        attr_dups = duplicates(a.attribute_id for a in self.synthetic_attributes)
        if attr_dups:
            raise ValueError(f"duplicate attribute_id values: {attr_dups}")
        advice, trip = self.advice, self.trip
        if isinstance(advice, GoAdvice):
            if trip is None:
                raise ValueError("GO advice requires a trip")
            if (
                advice.recommended_departure_time is not None
                and advice.recommended_departure_time != trip.departure_time
            ):
                raise ValueError("recommended_departure_time contradicts trip.departure_time")
        elif advice.replacement_departure_time is None:  # unscheduled Delay
            if trip is not None:
                raise ValueError("an unscheduled DELAY must not authorize a trip")
            if advice.recommended_duration_seconds is not None:
                raise ValueError("an unscheduled DELAY must not recommend a duration")
        else:  # scheduled Delay
            if trip is None:
                raise ValueError("a scheduled DELAY requires the replacement trip")
            if advice.replacement_departure_time != trip.departure_time:
                raise ValueError("replacement_departure_time contradicts trip.departure_time")
        duration = advice.recommended_duration_seconds
        if (
            duration is not None
            and trip is not None
            and timedelta(seconds=duration) != trip.duration
        ):
            raise ValueError("recommended_duration_seconds contradicts the trip's elapsed time")
        return self

    # ------------------------------------------------------------------ derived views ----
    @property
    def advice_kind(self) -> AdviceKind:
        if isinstance(self.advice, GoAdvice):
            return AdviceKind.GO
        if self.advice.replacement_departure_time is None:
            return AdviceKind.UNSCHEDULED_DELAY
        return AdviceKind.SCHEDULED_DELAY

    @property
    def authorizes_exposure(self) -> bool:
        return self.trip is not None

    @property
    def recommendation_type_set(self) -> frozenset[RecommendationType]:
        return frozenset(self.recommendation_types)

    @property
    def exposure_area_ids(self) -> frozenset[str]:
        if self.trip is None:
            return frozenset()
        return frozenset(s.area_id for s in self.trip.exposure_segments)

    def attribute(self, attribute_id: str) -> SyntheticAttributeValue | None:
        for attr in self.synthetic_attributes:
            if attr.attribute_id == attribute_id:
                return attr
        return None
