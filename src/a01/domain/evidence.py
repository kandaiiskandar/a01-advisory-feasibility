"""Evidence records (D04 section 4.1; D05.1; A001/DR-002, DR-004).

A synthetic record states the set of values an artificial variable may take according to that
record (a singleton for a point value). Whether a value lies in the variable's domain, whether the
unit matches, and whether the record is current are *evaluation* questions (well-formed but
unusable evidence), not schema errors.
"""

from __future__ import annotations

from typing import Annotated

from annotated_types import MinLen
from pydantic import AfterValidator, Field, StrictInt, model_validator

from a01.domain.base import FrozenModel, Identifier, Timestamp, Unit, require_unique
from a01.domain.enums import QualityFlag

EvidenceValues = Annotated[
    tuple[StrictInt, ...],
    MinLen(1),
    AfterValidator(require_unique),
    Field(json_schema_extra={"uniqueItems": True}),
]


class EvidenceRecord(FrozenModel):
    evidence_id: Identifier
    variable_id: Identifier
    values: EvidenceValues = Field(
        description="Nonempty set of plausible values for the variable according to this record."
    )
    unit: Unit
    observed_at: Timestamp | None = None
    issued_at: Timestamp
    valid_from: Timestamp
    valid_until: Timestamp = Field(description="Exclusive end of the half-open validity interval.")
    area_id: Identifier
    source_id: Identifier
    quality_flag: QualityFlag
    version: Identifier

    @model_validator(mode="after")
    def _check_time_relationships(self) -> EvidenceRecord:
        if not self.valid_from < self.valid_until:
            raise ValueError("valid_from must be strictly earlier than valid_until")
        if self.observed_at is not None and self.observed_at > self.issued_at:
            raise ValueError("observed_at must not be later than issued_at")
        return self
