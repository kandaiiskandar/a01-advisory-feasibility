"""Frozen result records of synthetic contract evaluation.

Every problem and reason is preserved (A001/DR-002). ``robust_admissible_ids`` is ``None`` when it
is undefined (scenario evidence not VALID), which is distinct from an empty tuple (defined and
empty). IDs are reported in sorted order, so results do not depend on input order.
"""

from __future__ import annotations

from typing import Literal

from a01.domain.base import FrozenModel, Identifier, Timestamp
from a01.domain.contract import ContractReference
from a01.domain.enums import (
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceProblem,
    EvidenceRecordStatus,
    EvidenceValidity,
    GovernancePolicyId,
    RecommendationType,
    RequirementLevel,
    SafetyState,
)

SemanticTypeBasis = Literal["DECLARED_ONLY_PENDING_RD01"]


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
    plan_id: Identifier
    decision: CandidateDecision
    contract_result: ClauseResult | None
    inside_horizon: bool
    scope_permitted: bool
    semantic_types: tuple[RecommendationType, ...]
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
    semantics_version: Literal["SC-SYN-COMPOSE/1"]
    evaluation_time: Timestamp
    governance_state: SafetyState
    governance_policy: GovernancePolicyId
    governance_scope: tuple[RecommendationType, ...]
    delivery_eligible: bool
    evidence: EvidenceAssessment
    candidates: tuple[CandidateAssessment, ...]
    robust_admissible_ids: tuple[Identifier, ...] | None
    scope_permitted_ids: tuple[Identifier, ...]
    effective_admissible_ids: tuple[Identifier, ...]

    def candidate(self, plan_id: str) -> CandidateAssessment:
        for assessment in self.candidates:
            if assessment.plan_id == plan_id:
                return assessment
        raise KeyError(plan_id)
