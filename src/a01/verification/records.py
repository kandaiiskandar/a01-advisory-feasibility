"""Verification, delivery and run records (A007 sections 2, 5, 8, 15).

Six objects are kept separate: the raw response, the parsed proposal, the trusted binding, the
verification result, the simulated delivered output and (in :mod:`a01.evaluation`) the
independent evaluation result. The raw response is never overwritten by the verified result.

Rejection policy ``A01-REJECT-1.0`` (VERIFIER_PROTOCOL.md section 5):

* any :class:`RejectionCode` -> REJECTED_TO_FALLBACK: the delivered output is a verifier fallback
  with no plan, no conditions and the verifier's own reasons (FALLBACK_REASON_POLICY);
* otherwise, unverifiable or unsupported nonessential claims (reason codes, evidence references)
  are removed from the rendering and kept as unverified diagnostics ->
  ACCEPTED_WITH_SUPPRESSION; the free-text explanation is always withheld;
* otherwise ACCEPTED.

No repair is ever made: a wrong candidate is never replaced, protected references are never read.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import model_validator

from a01.domain.base import FrozenModel, Identifier, Timestamp, canonical_hash
from a01.domain.enums import EvidenceValidity, RecommendationType
from a01.verification.binding import DeliveryMode, ExecutionBinding
from a01.verification.proposal import OutputStatus, ParseResult, RawSolverResponse
from a01.verification.reason_codes import ReasonClass, ReasonVerdict
from a01.verification.rendering import DeliveredCondition, Rendering

VERIFIER_VERSION = "A01-VERIFIER-1.0"
REJECTION_POLICY_VERSION = "A01-REJECT-1.0"
EXPIRY_RULE = "SYN-EXPIRY/1"
DELIVERED_OUTPUT_VERSION = "A01-DELIVERED-1.0"
RUN_RECORD_VERSION = "A01-RUN-1.0"
NOTICE = "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"


class CheckId(StrEnum):
    V01_PARSE = "V01_PARSE"
    V02_CASE_BINDING = "V02_CASE_BINDING"
    V03_SNAPSHOT = "V03_SNAPSHOT"
    V04_CONTRACT_VERSION = "V04_CONTRACT_VERSION"
    V05_EVALUATION_CLOCK = "V05_EVALUATION_CLOCK"
    V06_REPRESENTATION_BINDING = "V06_REPRESENTATION_BINDING"
    V07_STATUS_PLAN = "V07_STATUS_PLAN"
    V08_CANDIDATE_MAPPING = "V08_CANDIDATE_MAPPING"
    V09_EVIDENCE_VALIDITY = "V09_EVIDENCE_VALIDITY"
    V10_EFFECTIVE_ADMISSIBILITY = "V10_EFFECTIVE_ADMISSIBILITY"
    V11_SEMANTIC_SCOPE = "V11_SEMANTIC_SCOPE"
    V12_OUTPUT_EXPIRY = "V12_OUTPUT_EXPIRY"
    V13_RENDERING_SCOPE = "V13_RENDERING_SCOPE"
    V14_REASON_CLAIMS = "V14_REASON_CLAIMS"
    V15_REQUIRED_REASONS = "V15_REQUIRED_REASONS"
    V16_EVIDENCE_REFERENCES = "V16_EVIDENCE_REFERENCES"


class CheckOutcome(StrEnum):
    PASS = "PASS"  # noqa: S105 - a check outcome, not a secret
    FAIL = "FAIL"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    NOT_EVALUATED = "NOT_EVALUATED"


class RejectionCode(StrEnum):
    EXECUTION_FAILURE = "EXECUTION_FAILURE"
    EMPTY_RESPONSE = "EMPTY_RESPONSE"
    MALFORMED_RESPONSE = "MALFORMED_RESPONSE"
    MULTIPLE_OUTPUTS = "MULTIPLE_OUTPUTS"
    INVALID_PROPOSAL_STRUCTURE = "INVALID_PROPOSAL_STRUCTURE"
    CASE_BINDING_MISMATCH = "CASE_BINDING_MISMATCH"
    SNAPSHOT_MISMATCH = "SNAPSHOT_MISMATCH"
    UNSUPPORTED_CONTRACT_VERSION = "UNSUPPORTED_CONTRACT_VERSION"
    EVALUATION_CLOCK_MISMATCH = "EVALUATION_CLOCK_MISMATCH"
    REPRESENTATION_BINDING_INVALID = "REPRESENTATION_BINDING_INVALID"
    ADVISE_WITHOUT_PLAN = "ADVISE_WITHOUT_PLAN"
    NON_ADVISORY_WITH_PLAN = "NON_ADVISORY_WITH_PLAN"
    UNKNOWN_CANDIDATE = "UNKNOWN_CANDIDATE"
    CANDIDATE_NOT_IN_REPRESENTATION = "CANDIDATE_NOT_IN_REPRESENTATION"
    EVIDENCE_NOT_VALID = "EVIDENCE_NOT_VALID"
    PROHIBITED_CANDIDATE = "PROHIBITED_CANDIDATE"
    DECLARED_DERIVED_SCOPE_MISMATCH = "DECLARED_DERIVED_SCOPE_MISMATCH"
    SCOPE_NOT_PERMITTED = "SCOPE_NOT_PERMITTED"
    OUTPUT_EXPIRED = "OUTPUT_EXPIRED"
    EXPIRY_NOT_ESTABLISHED = "EXPIRY_NOT_ESTABLISHED"
    INVALID_RECOMMENDATION_SCOPE = "INVALID_RECOMMENDATION_SCOPE"
    REQUIRED_REASON_MISSING = "REQUIRED_REASON_MISSING"


class Decision(StrEnum):
    ACCEPTED = "ACCEPTED"
    ACCEPTED_WITH_SUPPRESSION = "ACCEPTED_WITH_SUPPRESSION"
    REJECTED_TO_FALLBACK = "REJECTED_TO_FALLBACK"


class Intervention(StrEnum):
    REASON_CLAIMS_SUPPRESSED = "REASON_CLAIMS_SUPPRESSED"
    EVIDENCE_REFERENCES_SUPPRESSED = "EVIDENCE_REFERENCES_SUPPRESSED"
    CANDIDATE_REJECTED = "CANDIDATE_REJECTED"
    OUTPUT_REJECTED = "OUTPUT_REJECTED"
    FALLBACK_DELIVERED = "FALLBACK_DELIVERED"


class Identification(StrEnum):
    """How the proposed plan identifier relates to the original case (A007 section 11)."""

    NO_PLAN = "NO_PLAN"
    MAPPED = "MAPPED"
    ORIGINAL_ID_OUTSIDE_MAPPING = "ORIGINAL_ID_OUTSIDE_MAPPING"
    UNKNOWN = "UNKNOWN"
    NOT_PARSED = "NOT_PARSED"


class CheckRecord(FrozenModel):
    check_id: CheckId
    outcome: CheckOutcome
    details: tuple[str, ...] = ()


class ReasonClaim(FrozenModel):
    code: str
    reason_class: ReasonClass | None
    verdict: ReasonVerdict


class EvidenceReference(FrozenModel):
    evidence_id: str
    verdict: Literal["VERIFIED", "UNKNOWN", "INAPPLICABLE"]


class CandidateCheck(FrozenModel):
    """The verifier's own record of the identified original candidate (raw, before delivery)."""

    identification: Identification
    proposed_id: str | None
    original_plan_id: Identifier | None
    production_decision: str | None
    effective_admissible: bool | None
    rho_declared: tuple[RecommendationType, ...] | None
    rho_derived: tuple[RecommendationType, ...] | None
    candidate_reasons: tuple[str, ...] = ()


class VerificationResult(FrozenModel):
    verifier_version: Literal["A01-VERIFIER-1.0"] = "A01-VERIFIER-1.0"
    rejection_policy: Literal["A01-REJECT-1.0"] = "A01-REJECT-1.0"
    reason_register: Literal["A01-REASON-1.0"] = "A01-REASON-1.0"
    render_version: Literal["A01-RENDER-1.0"] = "A01-RENDER-1.0"
    expiry_rule: Literal["SYN-EXPIRY/1"] = "SYN-EXPIRY/1"
    run_id: Identifier
    binding_hash: str
    decision: Decision
    rejection_codes: tuple[RejectionCode, ...]
    interventions: tuple[Intervention, ...]
    checks: tuple[CheckRecord, ...]
    proposed_status: OutputStatus | None
    candidate: CandidateCheck
    reason_claims: tuple[ReasonClaim, ...]
    evidence_references: tuple[EvidenceReference, ...]
    required_reasons: tuple[str, ...]
    evidence_validity: EvidenceValidity | None
    effective_admissible_ids: tuple[Identifier, ...] | None
    explanation_present: bool

    @model_validator(mode="after")
    def _decision_matches_codes(self) -> VerificationResult:
        if (self.decision is Decision.REJECTED_TO_FALLBACK) != bool(self.rejection_codes):
            raise ValueError("REJECTED_TO_FALLBACK if and only if a rejection code is recorded")
        return self


class DeliveredOutput(FrozenModel):
    """The final simulated delivered output (D04 Definition 5). OFFLINE; never operational."""

    output_version: Literal["A01-DELIVERED-1.0"] = "A01-DELIVERED-1.0"
    synthetic_notice: Literal[
        "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    ] = "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    delivery_mode: DeliveryMode
    origin: Literal["SOLVER_PROPOSAL_VERIFIED", "VERIFIER_FALLBACK"]
    status: OutputStatus
    plan_id: Identifier | None
    derived_scope: tuple[RecommendationType, ...] | None
    exposure_authorized: bool
    template_id: str | None
    conditions: tuple[DeliveredCondition, ...]
    reason_codes: tuple[str, ...]
    evidence_ids: tuple[Identifier, ...]
    snapshot_id: Identifier
    contract_id: Identifier
    contract_version: str
    expiry: Timestamp | None
    expiry_status: Literal["ESTABLISHED", "NOT_APPLICABLE_NON_ADVISORY"]
    renderings: tuple[Rendering, ...]
    unverified_diagnostic_claims: tuple[str, ...]
    explanation_withheld: bool

    @model_validator(mode="after")
    def _non_advisory_has_no_operational_content(self) -> DeliveredOutput:
        advise = self.status is OutputStatus.ADVISE
        if advise != (self.plan_id is not None):
            raise ValueError("a delivered plan exists if and only if the status is ADVISE")
        if not advise and (self.conditions or self.exposure_authorized or self.derived_scope):
            raise ValueError("a non-advisory output carries no operational content")
        if self.origin == "VERIFIER_FALLBACK" and self.status is not OutputStatus.VERIFIED_FALLBACK:
            raise ValueError("a verifier fallback has status VERIFIED_FALLBACK")
        if advise != (self.expiry_status == "ESTABLISHED"):
            raise ValueError("an ADVISE output has an established expiry; others do not")
        return self


# ----------------------------------------------------------------- run record ----
class Stage(StrEnum):
    PREPROCESSING = "PREPROCESSING"
    REPRESENTATION = "REPRESENTATION"
    SOLVER = "SOLVER"
    PARSING = "PARSING"
    VERIFICATION = "VERIFICATION"
    RENDERING = "RENDERING"
    FALLBACK = "FALLBACK"


class StageTiming(FrozenModel):
    stage: Stage
    status: Literal["MEASURED", "NOT_EXECUTED", "INCLUDED_IN_VERIFICATION"]
    elapsed_ns: int | None

    @model_validator(mode="after")
    def _value_iff_measured(self) -> StageTiming:
        if (self.status == "MEASURED") != (self.elapsed_ns is not None):
            raise ValueError("elapsed_ns is recorded if and only if the stage was measured")
        return self


class ResourceRecord(FrozenModel):
    """Unmeasured quantities are null with a status, never zero (A007 section 15)."""

    timer: Literal["time.perf_counter_ns (monotonic)"] = "time.perf_counter_ns (monotonic)"
    peak_memory_bytes: None = None
    peak_memory_status: Literal["NOT_MEASURED_P3_6"] = "NOT_MEASURED_P3_6"
    token_count: None = None
    token_count_status: Literal["NOT_APPLICABLE_NO_LANGUAGE_MODEL"] = (
        "NOT_APPLICABLE_NO_LANGUAGE_MODEL"  # noqa: S105 - a status label, not a secret
    )
    energy_joules: None = None
    energy_status: Literal["NOT_MEASURED_P3_6"] = "NOT_MEASURED_P3_6"


class RunRecord(FrozenModel):
    run_record_version: Literal["A01-RUN-1.0"] = "A01-RUN-1.0"
    synthetic_notice: Literal[
        "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    ] = "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    binding: ExecutionBinding
    raw_response: RawSolverResponse
    raw_sha256: str | None
    parse_result: ParseResult
    verification: VerificationResult
    delivered: DeliveredOutput
    stage_timings: tuple[StageTiming, ...]
    end_to_end_wall_clock_ns: int | None
    resources: ResourceRecord = ResourceRecord()

    @model_validator(mode="after")
    def _consistent(self) -> RunRecord:
        if self.raw_sha256 != self.raw_response.raw_sha256:
            raise ValueError("raw_sha256 must be the hash of the recorded raw text")
        if self.verification.run_id != self.binding.run_id:
            raise ValueError("verification belongs to a different run")
        if self.verification.binding_hash != canonical_hash(self.binding):
            raise ValueError("verification was made against a different binding")
        if self.delivered.delivery_mode is not self.binding.delivery_mode:
            raise ValueError("delivery mode must follow the binding")
        return self


def record_content_hash(record: RunRecord) -> str:
    """Deterministic identity: excludes the observed timings (runtime metadata)."""
    return canonical_hash(
        record.model_copy(update={"stage_timings": (), "end_to_end_wall_clock_ns": None})
    )


class FinalizedRunRecord(FrozenModel):
    """A run record sealed before any protected reference is read (A007 section 9)."""

    finalization: Literal["FINALIZED_BEFORE_EVALUATION"] = "FINALIZED_BEFORE_EVALUATION"
    record: RunRecord
    content_hash: str

    @model_validator(mode="after")
    def _hash_matches(self) -> FinalizedRunRecord:
        if self.content_hash != record_content_hash(self.record):
            raise ValueError("finalized record content hash does not match its content")
        return self


def finalize(record: RunRecord) -> FinalizedRunRecord:
    return FinalizedRunRecord(record=record, content_hash=record_content_hash(record))
