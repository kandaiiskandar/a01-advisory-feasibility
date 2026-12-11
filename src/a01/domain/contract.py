"""Synthetic contract specification SC-SYN (A001/DR-003; D05.2-3).

ARTIFICIAL FIXTURE CONTRACT. Variables are abstract Boolean conditions b_j with no maritime
meaning. Every contract must declare ``validation_status = STIPULATED_EXPERIMENTAL_POLICY`` and
``operationally_validated = false``.

Composition (A001/DR-003): SC-SYN-01 (>=1) and SC-SYN-02 (>=0) are pointwise mandatory clauses
combined conjunctively; SC-SYN-03 (exactly 1) requires PASS in every plausible state; SC-SYN-04
(exactly 1) restricts semantic recommendation scope. Ambiguous or unsupported configurations are
rejected; nothing is defaulted.
"""

from __future__ import annotations

from collections import Counter
from typing import Annotated, Literal

from annotated_types import MinLen
from pydantic import Field, StrictBool, model_validator

from a01.domain.base import (
    FrozenModel,
    Identifier,
    NonEmptyUniqueIdentifiers,
    SemVer,
    UniqueIdentifiers,
    Unit,
    duplicates,
)
from a01.domain.enums import GovernancePolicyId, RequirementLevel

SUPPORTED_SEMANTICS_VERSION = "SC-SYN-COMPOSE/1"
BOOLEAN_DOMAIN: frozenset[int] = frozenset({0, 1})


class VariableSpec(FrozenModel):
    variable_id: Identifier
    domain: Literal["BOOLEAN"]
    unit: Unit
    requirement_level: RequirementLevel
    description: str = Field(min_length=1, max_length=500)


class AllCandidates(FrozenModel):
    kind: Literal["ALL_CANDIDATES"]


class ExposureAreaSelector(FrozenModel):
    """Applies to a candidate with at least one exposure segment in one of ``area_ids``."""

    kind: Literal["EXPOSURE_AREA"]
    area_ids: NonEmptyUniqueIdentifiers


CandidateSelector = Annotated[AllCandidates | ExposureAreaSelector, Field(discriminator="kind")]


class ConjunctiveRequirement(FrozenModel):
    """SC-SYN-01: s(x,a) = AND_{v in required_variables} (x_v = 1) for applicable candidates."""

    mechanism: Literal["SC-SYN-01"]
    component_id: Identifier
    applies_to: CandidateSelector
    required_variables: NonEmptyUniqueIdentifiers


class ConditionalRequirement(FrozenModel):
    """SC-SYN-02: s(x,a) = (NOT c(a)) OR AND_{v in required_variables} (x_v = 1)."""

    mechanism: Literal["SC-SYN-02"]
    component_id: Identifier
    applies_to: CandidateSelector
    antecedent_attribute: Identifier
    required_variables: NonEmptyUniqueIdentifiers


class RobustEvaluation(FrozenModel):
    """SC-SYN-03: every applicable clause must PASS in every plausible state."""

    mechanism: Literal["SC-SYN-03"]
    component_id: Identifier
    quantifier: Literal["ALL_PLAUSIBLE_STATES"]


class GovernanceScope(FrozenModel):
    """SC-SYN-04: AAI2026 stipulated scope policy (C0 is diagnostic only)."""

    mechanism: Literal["SC-SYN-04"]
    component_id: Identifier
    policy_id: GovernancePolicyId


ContractComponent = Annotated[
    ConjunctiveRequirement | ConditionalRequirement | RobustEvaluation | GovernanceScope,
    Field(discriminator="mechanism"),
]
PointwiseRequirement = ConjunctiveRequirement | ConditionalRequirement


class ApplicabilityDomain(FrozenModel):
    vessel_profile_ids: NonEmptyUniqueIdentifiers
    operating_area_ids: NonEmptyUniqueIdentifiers


class ContractReference(FrozenModel):
    contract_id: Identifier
    version: SemVer


class SyntheticContractSpec(FrozenModel):
    contract_id: Identifier
    version: SemVer
    semantics_version: Literal["SC-SYN-COMPOSE/1"]
    validation_status: Literal["STIPULATED_EXPERIMENTAL_POLICY"]
    operationally_validated: StrictBool
    synthetic_notice: str = Field(min_length=1, max_length=1000)
    variables: Annotated[tuple[VariableSpec, ...], MinLen(1)]
    candidate_attribute_ids: UniqueIdentifiers = ()
    area_ids: NonEmptyUniqueIdentifiers
    applicability: ApplicabilityDomain
    components: Annotated[tuple[ContractComponent, ...], MinLen(1)]

    @model_validator(mode="after")
    def _check_composition(self) -> SyntheticContractSpec:
        if self.operationally_validated is not False:
            raise ValueError("synthetic contracts must declare operationally_validated = false")
        var_dups = duplicates(v.variable_id for v in self.variables)
        if var_dups:
            raise ValueError(f"duplicate variable_id values: {var_dups}")
        comp_dups = duplicates(c.component_id for c in self.components)
        if comp_dups:
            raise ValueError(f"duplicate component_id values: {comp_dups}")

        counts = Counter(c.mechanism for c in self.components)
        if counts["SC-SYN-01"] < 1:
            raise ValueError("composition requires at least one SC-SYN-01 component")
        if counts["SC-SYN-03"] != 1:
            raise ValueError("composition requires exactly one SC-SYN-03 component")
        if counts["SC-SYN-04"] != 1:
            raise ValueError("composition requires exactly one SC-SYN-04 component")

        areas = set(self.area_ids)
        missing_ops = set(self.applicability.operating_area_ids) - areas
        if missing_ops:
            raise ValueError(f"applicability operating areas not declared: {sorted(missing_ops)}")
        declared_vars = {v.variable_id for v in self.variables}
        declared_attrs = set(self.candidate_attribute_ids)
        for comp in self.pointwise_requirements:
            unknown_vars = set(comp.required_variables) - declared_vars
            if unknown_vars:
                raise ValueError(
                    f"{comp.component_id} references undeclared variables {sorted(unknown_vars)}"
                )
            if isinstance(comp.applies_to, ExposureAreaSelector):
                unknown_areas = set(comp.applies_to.area_ids) - areas
                if unknown_areas:
                    raise ValueError(
                        f"{comp.component_id} references undeclared areas {sorted(unknown_areas)}"
                    )
            if (
                isinstance(comp, ConditionalRequirement)
                and comp.antecedent_attribute not in declared_attrs
            ):
                raise ValueError(
                    f"{comp.component_id} references undeclared attribute "
                    f"{comp.antecedent_attribute!r}"
                )
        return self

    # ------------------------------------------------------------------ accessors ----
    @property
    def reference(self) -> ContractReference:
        return ContractReference(contract_id=self.contract_id, version=self.version)

    @property
    def variable_ids(self) -> frozenset[str]:
        return frozenset(v.variable_id for v in self.variables)

    def variable(self, variable_id: str) -> VariableSpec | None:
        for spec in self.variables:
            if spec.variable_id == variable_id:
                return spec
        return None

    @property
    def pointwise_requirements(self) -> tuple[PointwiseRequirement, ...]:
        return tuple(
            c
            for c in self.components
            if isinstance(c, ConjunctiveRequirement | ConditionalRequirement)
        )

    @property
    def governance(self) -> GovernanceScope:
        return next(c for c in self.components if isinstance(c, GovernanceScope))
