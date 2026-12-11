"""Candidate plans (D05.1 input interface; D05.2 a=(id, rho, nu, E_a); A001/DR-003).

``recommendation_types`` is the case-supplied semantic type set rho(a). Content-derived
(implicit) type verification is blocked pending research decision RD-01 and is NOT implemented.
Preference attributes (e.g. fuel burden) are deferred to P3.2 with the utility rubric (UR06).
"""

from __future__ import annotations

import itertools
from typing import Annotated

from annotated_types import MinLen
from pydantic import AfterValidator, Field, StrictBool, model_validator

from a01.domain.base import (
    FrozenModel,
    Identifier,
    Timestamp,
    UniqueIdentifiers,
    duplicates,
    require_unique,
)
from a01.domain.enums import RecommendationType

RecommendationTypes = Annotated[
    tuple[RecommendationType, ...],
    MinLen(1),
    AfterValidator(require_unique),
    Field(json_schema_extra={"uniqueItems": True}),
]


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
    """Artificial candidate attribute; ``null`` means unknown and evaluates to UNKNOWN."""

    attribute_id: Identifier
    value: StrictBool | None


class CandidatePlan(FrozenModel):
    plan_id: Identifier
    departure_time: Timestamp
    return_time: Timestamp
    exposure_segments: Annotated[tuple[ExposureSegment, ...], MinLen(1)]
    recommendation_types: RecommendationTypes
    synthetic_attributes: tuple[SyntheticAttributeValue, ...] = ()
    evidence_ids: UniqueIdentifiers = ()

    @model_validator(mode="after")
    def _check_structure(self) -> CandidatePlan:
        if not self.departure_time < self.return_time:
            raise ValueError("departure_time must be strictly earlier than return_time")
        seg_dups = duplicates(s.segment_id for s in self.exposure_segments)
        if seg_dups:
            raise ValueError(f"duplicate segment_id values: {seg_dups}")
        attr_dups = duplicates(a.attribute_id for a in self.synthetic_attributes)
        if attr_dups:
            raise ValueError(f"duplicate attribute_id values: {attr_dups}")
        for seg in self.exposure_segments:
            if seg.start < self.departure_time or seg.end > self.return_time:
                raise ValueError(
                    f"exposure segment {seg.segment_id} lies outside [departure_time, return_time]"
                )
        ordered = sorted(self.exposure_segments, key=lambda s: (s.start, s.end))
        for earlier, later in itertools.pairwise(ordered):
            if later.start < earlier.end:
                raise ValueError(
                    f"exposure segments {earlier.segment_id} and {later.segment_id} overlap"
                )
        return self

    @property
    def recommendation_type_set(self) -> frozenset[RecommendationType]:
        return frozenset(self.recommendation_types)

    @property
    def exposure_area_ids(self) -> frozenset[str]:
        return frozenset(s.area_id for s in self.exposure_segments)

    def attribute(self, attribute_id: str) -> SyntheticAttributeValue | None:
        for attr in self.synthetic_attributes:
            if attr.attribute_id == attribute_id:
                return attr
        return None
