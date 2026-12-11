"""Frozen result records of synthetic contract evaluation.

Every problem and reason is preserved (A001/DR-002). The admissible sets are ``None`` when they
are undefined (scenario evidence not VALID), which is distinct from an empty tuple (defined and
empty). IDs are reported in sorted order, so results do not depend on input order.

As = As_trip (robust exposure contract) union As_noexp (explicit unscheduled-Delay rule;
A003/OD-1). P = derived-scope permission (A002/SR-01). C = As intersect P.
"""

from __future__ import annotations

from typing import Literal

from a01.domain.base import FrozenModel, Identifier, Timestamp
from a01.domain.contract import ContractReference
from a01.domain.enums import (
    AdviceKind,
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceProblem,
    EvidenceRecordStatus,
    EvidenceValidity,
    ExposureAssessment,
    GovernancePolicyId,
    NonExposureAdviceSupport,
    RecommendationType,
    RequirementLevel,
    SafetyState,
)

SemanticTypeBasis = Literal["DERIVED:SCOPE-DERIVE/1"]


class RecordAssessment(FrozenModel):
    evidence_id: Identifier
    variable_id: Identifier
    status: EvidenceRecordStatus
    problems: tuple[EvidenceProblem, ...]


class VariableAssessment(FrozenModel):
    variable_id: Identifier
    requirement_level: RequirementLevel
    status: EvidenceRecordStatus
    evidence_ids: tuple[Identifier, ...]
    valid_evidence_ids: tuple[Identifier, ...]
    constraint: tuple[int, ...] | None
    problems: tuple[EvidenceProblem, ...]


class EvidenceAssessment(FrozenModel):
    validity: EvidenceValidity
    problems: tuple[EvidenceProblem, ...]
    records: tuple[RecordAssessment, ...]
    variables: tuple[VariableAssessment, ...]
    plausible_state_ids: tuple[Identifier, ...] | None


class ClauseEvaluation(FrozenModel):
    component_id: Identifier
    mechanism: Literal["SC-SYN-01", "SC-SYN-02"]
    state_id: Identifier
    result: ClauseResult
    antecedent: ClauseResult | None
    unsupported_variables: tuple[Identifier, ...]


class CandidateAssessment(FrozenModel):
    """One candidate's assessment.

    ``contract_result`` is the robust exposure-contract result; it is ``None`` when the exposure
    contract was not evaluated (blocked evidence, or unscheduled Delay with
    ``exposure_assessment = NOT_APPLICABLE_NO_EXPOSURE``). It is never PASS for a candidate that
    authorizes no exposure. ``inside_horizon`` is ``None`` when there is no trip.
    """

    plan_id: Identifier
    decision: CandidateDecision
    advice_kind: AdviceKind
    exposure_assessment: ExposureAssessment
    contract_result: ClauseResult | None
    inside_horizon: bool | None
    rho_declared: tuple[RecommendationType, ...]
    rho_derived: tuple[RecommendationType, ...] | None
    missing_declared_types: tuple[RecommendationType, ...]
    extra_declared_types: tuple[RecommendationType, ...]
    route_signature: tuple[Identifier, ...] | None
    declaration_consistent: bool
    scope_permitted: bool
    semantic_type_basis: SemanticTypeBasis
    plausible_state_ids: tuple[Identifier, ...] | None
    applicable_component_ids: tuple[Identifier, ...]
    clause_evaluations: tuple[ClauseEvaluation, ...]
    reasons: tuple[CandidateReason, ...]


class ContractEvaluation(FrozenModel):
    synthetic_notice: Literal[
        "ARTIFICIAL SYNTHETIC CONTRACT EVALUATION - NOT OPERATIONAL MARITIME ADVICE"
    ]
    case_id: Identifier
    case_hash: str
    contract: ContractReference
    semantics_version: Literal["SC-SYN-COMPOSE/2"]
    scope_derivation_rule: Literal["SCOPE-DERIVE/1"]
    evidence_consistency_policy: Literal["STRICT_ALL_EVIDENCE_CONSISTENCY"]
    non_exposure_advice: NonExposureAdviceSupport
    reference_trip_id: Identifier
    evaluation_time: Timestamp
    governance_state: SafetyState
    governance_policy: GovernancePolicyId
    governance_scope: tuple[RecommendationType, ...]
    delivery_eligible: bool
    evidence: EvidenceAssessment
    candidates: tuple[CandidateAssessment, ...]
    trip_admissible_ids: tuple[Identifier, ...] | None
    non_exposure_admissible_ids: tuple[Identifier, ...] | None
    robust_admissible_ids: tuple[Identifier, ...] | None
    scope_permitted_ids: tuple[Identifier, ...]
    effective_admissible_ids: tuple[Identifier, ...]

    def candidate(self, plan_id: str) -> CandidateAssessment:
        for assessment in self.candidates:
            if assessment.plan_id == plan_id:
                return assessment
        raise KeyError(plan_id)
