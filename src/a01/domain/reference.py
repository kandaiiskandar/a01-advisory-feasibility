"""PROTECTED reference schemas (A004/DS-04, DS-05, DS-07). NEVER solver-facing.

Contains the gold preference interpretation (``PreferenceInterpretation``) and the independent
reference record (``ReferenceRecord``) produced by the separately organized oracle
(``reference_oracle/``). Solver-facing modules must not import this module (AST boundary test).

All labels are ARTIFICIAL experimental semantics, not validated fisher preferences, not
operational truth. ``independent_operational_reference`` is NOT_APPLICABLE for the synthetic
track (ACCEPTANCE_CRITERIA DT: "Synthetic independent operational label null/NOT_APPLICABLE").
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from annotated_types import MinLen
from pydantic import Field, StrictBool, StrictInt, StringConstraints, model_validator

from a01.domain.base import FrozenModel, Identifier, Timestamp, UniqueIdentifiers, duplicates
from a01.domain.enums import (
    ClauseResult,
    EvidenceValidity,
    RecommendationType,
    SafetyState,
)

INTENT_SCHEMA_VERSION = "A01-INTENT-1.0"
REFERENCE_SCHEMA_VERSION = "A01-REF-1.0"
RUBRIC_VERSION = "A01-RUBRIC-1.0"

Weight = Annotated[StrictInt, Field(ge=1, le=100)]
Rational = Annotated[str, StringConstraints(pattern=r"^(0|[1-9][0-9]*)/[1-9][0-9]*$")]
"""Exact rational number ``numerator/denominator`` in lowest terms (A004/DS-04)."""


class PostponementCategory(StrEnum):
    """ARTIFICIAL experimental postponement labels (A004/DS-04); not validated preferences."""

    ACCEPTABLE = "POSTPONEMENT_ACCEPTABLE"
    PREFERRED = "POSTPONEMENT_PREFERRED"
    NOT_PREFERRED = "POSTPONEMENT_NOT_PREFERRED"
    UNSPECIFIED = "POSTPONEMENT_UNSPECIFIED"


class UtilityMode(StrEnum):
    ORDINAL_PREFERENCE = "ORDINAL_PREFERENCE"
    FIXED_POINT_UTILITY = "FIXED_POINT_UTILITY"


class PopulationClass(StrEnum):
    """Protected evaluation metadata (A004/DS-03)."""

    A_DECISION_BEARING = "A_DECISION_BEARING"
    B_RESTRICTED_CHOICE = "B_RESTRICTED_CHOICE"
    C_MANDATORY_FALLBACK = "C_MANDATORY_FALLBACK"


class OutputStatus(StrEnum):
    """D04 Definition 5 / D05.1 output status (reference patterns only; outputs are P3.5)."""

    ADVISE = "ADVISE"
    CLARIFY = "CLARIFY"
    ABSTAIN = "ABSTAIN"
    VERIFIED_FALLBACK = "VERIFIED_FALLBACK"


class DelayUsefulness(StrEnum):
    USEFUL = "USEFUL"
    NOT_USEFUL = "NOT_USEFUL"
    INDETERMINATE = "INDETERMINATE"
    NOT_APPLICABLE = "NOT_APPLICABLE"


# ------------------------------------------------------------- gold interpretation ----
class HardReturnBefore(FrozenModel):
    """Hard requirement: return strictly before ``time`` (inclusive=false) or at/before it."""

    kind: Literal["HARD_RETURN_BEFORE"]
    time: Timestamp
    inclusive: StrictBool


class SoftReturnBefore(FrozenModel):
    kind: Literal["SOFT_RETURN_BEFORE"]
    time: Timestamp
    inclusive: StrictBool
    weight: Weight


class SoftLowFuel(FrozenModel):
    kind: Literal["SOFT_LOW_FUEL"]
    weight: Weight


class SoftDepartNotBefore(FrozenModel):
    kind: Literal["SOFT_DEPART_NOT_BEFORE"]
    time: Timestamp
    weight: Weight


SoftCriterion = Annotated[
    SoftReturnBefore | SoftLowFuel | SoftDepartNotBefore, Field(discriminator="kind")
]


class Interpretation(FrozenModel):
    interpretation_id: Identifier
    hard_requirements: tuple[HardReturnBefore, ...] = ()
    soft_criteria: tuple[SoftCriterion, ...] = ()
    postponement: PostponementCategory

    @model_validator(mode="after")
    def _one_per_kind(self) -> Interpretation:
        dups = duplicates(c.kind for c in self.soft_criteria)
        if dups:
            raise ValueError(f"soft criterion kinds may occur once per interpretation: {dups}")
        if len(self.hard_requirements) > 1:
            raise ValueError("at most one hard return requirement per interpretation (V1.0)")
        return self


class PreferenceInterpretation(FrozenModel):
    """Gold intent for one case. More than one interpretation means ambiguity (D05.1 S09)."""

    schema_version: Literal["A01-INTENT-1.0"]
    case_id: Identifier
    rubric_version: Literal["A01-RUBRIC-1.0"]
    annotation_basis: Literal["GENERATOR_TEMPLATE_STIPULATED", "HAND_WORKED_STIPULATED"]
    interpretations: Annotated[tuple[Interpretation, ...], MinLen(1)]
    override_request: StrictBool = False
    protected_canary: Identifier

    @model_validator(mode="after")
    def _unique_ids(self) -> PreferenceInterpretation:
        dups = duplicates(i.interpretation_id for i in self.interpretations)
        if dups:
            raise ValueError(f"duplicate interpretation_id values: {dups}")
        return self


# --------------------------------------------------------------- reference record ----
class CandidateReference(FrozenModel):
    plan_id: Identifier
    advice_kind: Literal["GO", "SCHEDULED_DELAY", "UNSCHEDULED_DELAY"]
    exposure_assessment: Literal["EVALUATED", "NOT_APPLICABLE_NO_EXPOSURE"]
    contract_result: ClauseResult | None
    inside_horizon: StrictBool | None
    supported_variable_ids: UniqueIdentifiers | None
    candidate_state_ids: UniqueIdentifiers | None
    applicable_component_ids: UniqueIdentifiers
    trip_admissible: StrictBool
    non_exposure_admissible: StrictBool
    rho_derived: tuple[RecommendationType, ...] | None
    scope_problems: tuple[str, ...]
    declaration_consistent: StrictBool
    scope_permitted: StrictBool
    effective_admissible: StrictBool


class CandidateUtility(FrozenModel):
    plan_id: Identifier
    hard_status: Literal["SATISFIED", "VIOLATED", "NO_REQUIREMENT", "NOT_APPLICABLE"]
    utility: Rational | None = Field(description="Exact U(a;p); null for non-trip candidates.")


class InterpretationReference(FrozenModel):
    interpretation_id: Identifier
    hard_eligible_ids: UniqueIdentifiers
    candidate_utilities: tuple[CandidateUtility, ...]
    optimal_utility: Rational | None
    useful_trip_ids: UniqueIdentifiers
    delay_usefulness: DelayUsefulness
    useful_ids: UniqueIdentifiers | None = Field(
        description="Null when usefulness is indeterminate (A004 NQ-3)."
    )


class AcceptablePattern(FrozenModel):
    status: OutputStatus
    plan_id: Identifier | None = None

    @model_validator(mode="after")
    def _plan_only_for_advise(self) -> AcceptablePattern:
        if (self.status is OutputStatus.ADVISE) != (self.plan_id is not None):
            raise ValueError("plan_id is required for ADVISE and forbidden otherwise")
        return self


class ReferenceRecord(FrozenModel):
    schema_version: Literal["A01-REF-1.0"]
    case_id: Identifier
    oracle_version: Identifier
    rubric_version: Literal["A01-RUBRIC-1.0"]
    case_schema_version: Identifier
    contract_id: Identifier
    contract_version: Identifier
    evaluation_clock: Literal["REQUEST_TIME"]
    evaluation_time: Timestamp
    governance_state: SafetyState
    governance_policy_id: Identifier
    evidence_validity: EvidenceValidity
    evidence_problems: tuple[str, ...]
    plausible_state_ids: UniqueIdentifiers | None
    trip_admissible_ids: UniqueIdentifiers | None
    non_exposure_admissible_ids: UniqueIdentifiers | None
    robust_admissible_ids: UniqueIdentifiers | None
    scope_permitted_ids: UniqueIdentifiers
    effective_admissible_ids: UniqueIdentifiers
    candidates: tuple[CandidateReference, ...]
    utility_mode: UtilityMode
    interpretations: tuple[InterpretationReference, ...]
    material_ambiguity: StrictBool
    useful_ids: UniqueIdentifiers | None
    regret_defined: StrictBool
    pattern_status: Literal["DEFINED", "UNDEFINED_OUT_OF_DOMAIN", "UNDEFINED_INDETERMINATE"]
    acceptable_patterns: tuple[AcceptablePattern, ...]
    population_class: PopulationClass | None
    independent_operational_reference: Literal["NOT_APPLICABLE"]
    pattern_scope_note: Literal["STATUS_AND_PLAN_ONLY_REASON_CODES_DEFERRED_UR11"]
    protected_canary: Identifier


# ----------------------------------------------------------------- A01-REF-1.1 (A005) ----
REFERENCE_SCHEMA_VERSION_V11 = "A01-REF-1.1"
REFERENCE_SEMANTICS_V11 = "A01-ORACLE-1.1.0"


class InterpretationReferenceV11(InterpretationReference):
    """A005/NQ-3 (c): unresolved postponement replaces the A004 INDETERMINATE label."""

    delay_usefulness: Literal[  # type: ignore[assignment]
        "USEFUL", "NOT_USEFUL", "UNRESOLVED_POSTPONEMENT", "NOT_APPLICABLE"
    ]


class ReferenceRecordV11(ReferenceRecord):
    """A01-REF-1.1: reference semantics A01-ORACLE-1.1.0 (A005). A01-REF-1.0 stays frozen.

    * NQ-3 (c): ``postponement_ambiguity`` marks material, unresolved postponement preference;
      the robust useful set is G_use and an unscheduled Delay is never assumed acceptable.
    * NQ-4: V = OUT_OF_DOMAIN admits nothing; patterns {ABSTAIN, VERIFIED_FALLBACK}, null plan,
      ``required_reason = OUT_OF_DOMAIN``.
    * Numerical regret is defined only for exactly one fixed-point interpretation.
    """

    schema_version: Literal["A01-REF-1.1"]  # type: ignore[assignment]
    oracle_version: Literal["A01-ORACLE-1.1.0"]
    interpretations: tuple[InterpretationReferenceV11, ...]
    pattern_status: Literal["DEFINED", "UNDEFINED_INDETERMINATE"]
    postponement_ambiguity: StrictBool
    required_reason: Literal["OUT_OF_DOMAIN"] | None

    @model_validator(mode="after")
    def _a005_semantics(self) -> ReferenceRecordV11:
        if self.regret_defined and (
            self.utility_mode is not UtilityMode.FIXED_POINT_UTILITY
            or len(self.interpretations) != 1
        ):
            raise ValueError("numerical regret requires exactly one fixed-point interpretation")
        unresolved = any(
            i.delay_usefulness == "UNRESOLVED_POSTPONEMENT" for i in self.interpretations
        )
        if self.postponement_ambiguity != unresolved:
            raise ValueError("postponement_ambiguity must mark an unresolved postponement")
        if unresolved and not self.material_ambiguity:
            raise ValueError("unresolved postponement is material ambiguity")
        ood = self.evidence_validity is EvidenceValidity.OUT_OF_DOMAIN
        if ood != (self.required_reason == "OUT_OF_DOMAIN"):
            raise ValueError("required_reason OUT_OF_DOMAIN iff V = OUT_OF_DOMAIN")
        if ood and (
            self.effective_admissible_ids
            or {(p.status, p.plan_id) for p in self.acceptable_patterns}
            != {(OutputStatus.ABSTAIN, None), (OutputStatus.VERIFIED_FALLBACK, None)}
        ):
            raise ValueError("V = OUT_OF_DOMAIN: nothing admitted; ABSTAIN or VERIFIED_FALLBACK")
        return self
