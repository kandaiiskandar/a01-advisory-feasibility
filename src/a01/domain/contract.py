"""Synthetic contract specification SC-SYN, semantics ``SC-SYN-COMPOSE/2`` (A001-A003; D05.2-3).

ARTIFICIAL FIXTURE CONTRACT. Variables are abstract Boolean conditions b_j with no maritime
meaning. Every contract must declare ``validation_status = STIPULATED_EXPERIMENTAL_POLICY`` and
``operationally_validated = false``.

Composition (A001/DR-003, frozen in A003):
* SC-SYN-01 (>=1) and SC-SYN-02 (>=0) are pointwise mandatory clauses, combined conjunctively,
  for **exposure-authorizing** candidates;
* SC-SYN-03 (exactly 1) requires PASS in every plausible state;
* SC-SYN-04 (exactly 1) restricts the *derived* semantic recommendation scope;
* ``non_exposure_advice`` is the explicit rule for unscheduled Delay (A003/OD-1); it is not a
  vacuous conjunction;
* ``scope_derivation_rule`` and ``evidence_consistency_policy`` name the frozen derivation rule
  and the P-03 evidence policy.

Clause applicability selectors (P-07 as amended by A003/OD-4) are exactly ``ALL_CANDIDATES``,
``EXPOSURE_AREA`` and ``CANDIDATE_ATTRIBUTE``; there is no expression language. Ambiguous or
unsupported configurations are rejected; nothing is defaulted.
"""

from __future__ import annotations

import re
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
from a01.domain.enums import GovernancePolicyId, NonExposureAdviceSupport, RequirementLevel

SUPPORTED_SEMANTICS_VERSION = "SC-SYN-COMPOSE/2"
SCOPE_DERIVATION_RULE = "SCOPE-DERIVE/1"
EVIDENCE_CONSISTENCY_POLICY = "STRICT_ALL_EVIDENCE_CONSISTENCY"

#: Heuristic guard (A003/OD-4): selector attributes must not *name* protected or gold content.
#: It cannot prove an attribute is innocuous; fixture review remains necessary.
PROTECTED_NAME_PATTERN = re.compile(
    r"admiss|permit|prohibit|gold|expect|accept|utility|useful|safe|reference|label|answer",
    re.IGNORECASE,
)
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


class CandidateAttributeSelector(FrozenModel):
    """Applies iff the candidate's immutable synthetic attribute ``attribute_id`` equals ``equals``.

    The attribute must be a contract-declared *selector* attribute; binding requires every
    candidate to give it a definite Boolean value (never null). It is part of the original case,
    so a solver's output cannot change it.
    """

    kind: Literal["CANDIDATE_ATTRIBUTE"]
    attribute_id: Identifier
    equals: StrictBool


CandidateSelector = Annotated[
    AllCandidates | ExposureAreaSelector | CandidateAttributeSelector,
    Field(discriminator="kind"),
]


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
    semantics_version: Literal["SC-SYN-COMPOSE/2"]
    scope_derivation_rule: Literal["SCOPE-DERIVE/1"]
    evidence_consistency_policy: Literal["STRICT_ALL_EVIDENCE_CONSISTENCY"]
    non_exposure_advice: NonExposureAdviceSupport
    validation_status: Literal["STIPULATED_EXPERIMENTAL_POLICY"]
    operationally_validated: StrictBool
    synthetic_notice: str = Field(min_length=1, max_length=1000)
    variables: Annotated[tuple[VariableSpec, ...], MinLen(1)]
    condition_attribute_ids: UniqueIdentifiers = ()
    selector_attribute_ids: UniqueIdentifiers = ()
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
        declared_attrs = set(self.condition_attribute_ids)
        selector_attrs = set(self.selector_attribute_ids)
        shared = declared_attrs & selector_attrs
        if shared:
            raise ValueError(f"attributes cannot be both condition and selector: {sorted(shared)}")
        protected = sorted(a for a in selector_attrs if PROTECTED_NAME_PATTERN.search(a))
        if protected:
            raise ValueError(f"selector attribute names suggest protected content: {protected}")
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
                isinstance(comp.applies_to, CandidateAttributeSelector)
                and comp.applies_to.attribute_id not in selector_attrs
            ):
                raise ValueError(
                    f"{comp.component_id} selects on undeclared selector attribute "
                    f"{comp.applies_to.attribute_id!r}"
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
    def attribute_ids(self) -> frozenset[str]:
        return frozenset(self.condition_attribute_ids) | frozenset(self.selector_attribute_ids)

    @property
    def supports_unscheduled_delay(self) -> bool:
        return self.non_exposure_advice is NonExposureAdviceSupport.UNSCHEDULED_DELAY_SUPPORTED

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
