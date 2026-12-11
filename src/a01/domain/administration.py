"""Administrative case metadata (A001/DR-001, DR-005). NEVER solver-facing.

Distinguishes ``scenario_family_id`` (broad S01-S12 category), ``template_group_id`` (shared
logical/generation template), ``parent_group_id`` (original scenario and its controlled variants)
and ``case_id``. Partition assignment is deliberately absent: splitting is not implemented in
P3.1 (A001/DR-001) and will be added with P3.2.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StrictInt, StringConstraints, model_validator

from a01.domain.base import FrozenModel, Identifier
from a01.domain.enums import Track

ScenarioFamilyId = Annotated[str, StringConstraints(pattern=r"^S(0[1-9]|1[0-2])$")]
ComplexityProfileId = Annotated[str, StringConstraints(pattern=r"^K[1-3]$")]


class SourceProvenance(FrozenModel):
    kind: Literal["HAND_WORKED_FIXTURE", "SYNTHETIC_GENERATOR"]
    generator_version: Identifier | None = None
    seed: Annotated[StrictInt, Field(ge=0)] | None = None

    @model_validator(mode="after")
    def _check_kind(self) -> SourceProvenance:
        generated = self.kind == "SYNTHETIC_GENERATOR"
        if generated and (self.generator_version is None or self.seed is None):
            raise ValueError("generated cases require generator_version and seed")
        if not generated and (self.generator_version is not None or self.seed is not None):
            raise ValueError("hand-worked fixtures must not declare generator_version or seed")
        return self


class CaseAdministration(FrozenModel):
    schema_version: Literal["A01-ADMIN-1.0"]
    case_id: Identifier
    track: Track
    scenario_family_id: ScenarioFamilyId
    template_group_id: Identifier
    parent_group_id: Identifier
    complexity_profile_id: ComplexityProfileId | None = None
    source_provenance: SourceProvenance
