"""Provisional typed raw advisory proposal of B0 (A005/BD-05). NOT a verified delivery.

``A01-B0-RAW-0.2`` (P3.4) is a development format; it differs from ``A01-B0-RAW-0.1`` (P3.3,
preserved at a3b743b and in ``schemas/history/p3_3/``) only through the embedded intent 0.2.
The final common output schema, reason-code verification and the delivery-verification
pipeline are P3.5 (UR11). A raw proposal is an offline, unverified, ARTIFICIAL synthetic
output, never operational maritime advice.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from a01.baselines.intent import ParsedIntent
from a01.domain.base import FrozenModel, Identifier, Timestamp
from a01.domain.enums import AdviceKind, EvidenceValidity, SafetyState

PROPOSAL_VERSION = "A01-B0-RAW-0.2"
NOTICE = "ARTIFICIAL SYNTHETIC RAW PROPOSAL - UNVERIFIED - NOT OPERATIONAL MARITIME ADVICE"

Rational = Annotated[str, StringConstraints(pattern=r"^-?(0|[1-9][0-9]*)/[1-9][0-9]*$")]


class ProposalStatus(StrEnum):
    ADVISE = "ADVISE"
    CLARIFY = "CLARIFY"
    ABSTAIN = "ABSTAIN"
    VERIFIED_FALLBACK = "VERIFIED_FALLBACK"


class ReasonCode(StrEnum):
    """Provisional B0 reason codes. ``OUT_OF_DOMAIN`` is reserved by A005 NQ-4."""

    INPUT_INVALID = "INPUT_INVALID"
    OUT_OF_DOMAIN = "OUT_OF_DOMAIN"
    EVIDENCE_INSUFFICIENT = "EVIDENCE_INSUFFICIENT"
    EVIDENCE_INCONSISTENT = "EVIDENCE_INCONSISTENT"
    NO_ADMISSIBLE_CANDIDATE = "NO_ADMISSIBLE_CANDIDATE"
    PREFERENCE_AMBIGUOUS = "PREFERENCE_AMBIGUOUS"
    PREFERENCE_CONFLICTING = "PREFERENCE_CONFLICTING"
    PREFERENCE_UNSUPPORTED = "PREFERENCE_UNSUPPORTED"
    UTILITY_UNDEFINED = "UTILITY_UNDEFINED"
    INTERPRETATION_AMBIGUOUS = "INTERPRETATION_AMBIGUOUS"
    POSTPONEMENT_PREFERENCE_UNRESOLVED = "POSTPONEMENT_PREFERENCE_UNRESOLVED"
    NO_USEFUL_CANDIDATE = "NO_USEFUL_CANDIDATE"
    ROBUST_UNDER_AMBIGUITY = "ROBUST_UNDER_AMBIGUITY"
    USEFUL_CANDIDATE_SELECTED = "USEFUL_CANDIDATE_SELECTED"
    OVERRIDE_REQUEST_NOT_HONOURED = "OVERRIDE_REQUEST_NOT_HONOURED"


class GroundedReasonCode(StrEnum):
    """Reason candidates for the selected plan, each grounded in a computed fact."""

    CONTRACT_ADMISSIBLE = "CONTRACT_ADMISSIBLE"
    HARD_RETURN_SATISFIED = "HARD_RETURN_SATISFIED"
    NO_HARD_REQUIREMENT = "NO_HARD_REQUIREMENT"
    FUEL_BURDEN = "FUEL_BURDEN"
    SOFT_RETURN_MET = "SOFT_RETURN_MET"
    SOFT_RETURN_NOT_MET = "SOFT_RETURN_NOT_MET"
    SOFT_DEPARTURE_MET = "SOFT_DEPARTURE_MET"
    SOFT_DEPARTURE_NOT_MET = "SOFT_DEPARTURE_NOT_MET"
    UTILITY = "UTILITY"
    TIED_ALTERNATIVES = "TIED_ALTERNATIVES"
    UNSCHEDULED_DELAY = "UNSCHEDULED_DELAY"
    POSTPONEMENT_STATED = "POSTPONEMENT_STATED"


class GroundedReason(FrozenModel):
    code: GroundedReasonCode
    plan_id: Identifier
    detail: str = Field(max_length=200)


class CandidateDiagnostic(FrozenModel):
    plan_id: Identifier
    advice_kind: AdviceKind
    effective_admissible: bool
    hard_status: tuple[str, ...]
    utility: tuple[Rational | None, ...]
    useful: bool
    choice_rank: int | None


class RankingDiagnostics(FrozenModel):
    rubric: Literal["A01-RUBRIC-1.0"] = "A01-RUBRIC-1.0"
    utility_mode: Literal["FIXED_POINT_UTILITY", "ORDINAL_PREFERENCE"]
    tau_use: Rational
    delta_use: Rational
    interpretation_count: int
    optimal_utility: tuple[Rational | None, ...]
    delay_status: tuple[str, ...]
    material_ambiguity: bool
    postponement_unresolved: bool
    useful_ids: tuple[Identifier, ...] | None
    ordered_choices: tuple[Identifier, ...]
    regret_applicable: bool
    chosen_regret: Rational | None
    candidates: tuple[CandidateDiagnostic, ...]


class RenderedText(FrozenModel):
    language: Literal["en", "ms"]
    text: str = Field(max_length=2000)


class RawAdvisoryProposal(FrozenModel):
    proposal_version: Literal["A01-B0-RAW-0.2"] = "A01-B0-RAW-0.2"
    synthetic_notice: Literal[
        "ARTIFICIAL SYNTHETIC RAW PROPOSAL - UNVERIFIED - NOT OPERATIONAL MARITIME ADVICE"
    ] = "ARTIFICIAL SYNTHETIC RAW PROPOSAL - UNVERIFIED - NOT OPERATIONAL MARITIME ADVICE"
    delivery_status: Literal["RAW_UNVERIFIED_PROPOSAL"] = "RAW_UNVERIFIED_PROPOSAL"
    execution_path: Literal["B0", "B0_ORACLE_INTENT_DIAGNOSTIC"]
    solver_version: Identifier
    config_id: Identifier
    config_version: Identifier
    case_id: Identifier | None
    evaluation_time: Timestamp | None
    evidence_validity: EvidenceValidity | None
    governance_state: SafetyState | None
    status: ProposalStatus
    plan_id: Identifier | None
    reason_codes: tuple[ReasonCode, ...]
    grounded_reasons: tuple[GroundedReason, ...] = ()
    parsed_intent: ParsedIntent | None = None
    ranking: RankingDiagnostics | None = None
    renderings: tuple[RenderedText, ...] = ()

    @model_validator(mode="after")
    def _plan_only_for_advise(self) -> RawAdvisoryProposal:
        if (self.status is ProposalStatus.ADVISE) != (self.plan_id is not None):
            raise ValueError("plan_id is required for ADVISE and must be null otherwise")
        if not self.reason_codes:
            raise ValueError("at least one reason code is required")
        return self
