"""Administrative case metadata (A001/DR-001, DR-005). NEVER solver-facing.

Distinguishes ``scenario_family_id`` (broad S01-S12 category), ``template_group_id`` (shared
logical/generation template), ``parent_group_id`` (original scenario and its controlled variants)
and ``case_id``. ``A01-ADMIN-1.0`` (P3.1) has no partition. ``A01-ADMIN-1.1`` (P3.2, A004/DS-08)
adds the leakage-control ``partition``, the ``leakage_component_id`` (connected component of related
groups) and the measured complexity; the scenario family, profile, seed and partition are
administrative and must never reach a solver.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StrictBool, StrictInt, StringConstraints, model_validator

from a01.domain.base import FrozenModel, Identifier
from a01.domain.enums import Partition, Track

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


Count = Annotated[StrictInt, Field(ge=0)]


class MeasuredComplexity(FrozenModel):
    """Actual counts measured after generation (D05.2 "Measure actual counts after generation").

    Dimensions whose definition is not yet fixed (D05.2 n_o unresolved reference operations, d
    longest DAG path, b branching, l tokenizer length) are listed in ``unmeasured_dimensions``
    rather than estimated.
    """

    candidate_count: Count
    exposure_candidate_count: Count
    evidence_record_count: Count
    omega_state_count: Count
    plausible_state_count: Count | None
    max_applicable_pointwise_clauses: Count
    soft_criteria_count: Count
    hard_requirement_count: Count
    interpretation_count: Count
    dependency_structure: Literal["INDEPENDENT", "CONDITIONAL", "INTERACTING"]
    preference_text_characters: Count
    meets_profile_targets: StrictBool
    target_deviations: tuple[str, ...] = ()
    unmeasured_dimensions: tuple[str, ...] = ("n_o", "d", "b", "l")


class CaseAdministration(FrozenModel):
    schema_version: Literal["A01-ADMIN-1.0", "A01-ADMIN-1.1"]
    case_id: Identifier
    track: Track
    scenario_family_id: ScenarioFamilyId
    template_group_id: Identifier
    parent_group_id: Identifier
    complexity_profile_id: ComplexityProfileId | None = None
    source_provenance: SourceProvenance
    partition: Partition | None = None
    leakage_component_id: Identifier | None = None
    measured_complexity: MeasuredComplexity | None = None

    @model_validator(mode="after")
    def _check_version(self) -> CaseAdministration:
        v11 = (self.partition, self.leakage_component_id)
        if self.schema_version == "A01-ADMIN-1.0":
            if any(x is not None for x in (*v11, self.measured_complexity)):
                raise ValueError("A01-ADMIN-1.0 has no partition, component or complexity fields")
        elif any(x is None for x in v11):
            raise ValueError("A01-ADMIN-1.1 requires partition and leakage_component_id")
        return self
