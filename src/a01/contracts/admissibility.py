"""Composed synthetic contract evaluation (A001/DR-003 steps 1-6; plan section 7).

  1. validate evidence and applicability            (validity.assess_evidence)
  2. nonempty finite plausible-state set            (uncertainty; empty -> INCONSISTENT)
  3. pointwise mandatory clauses SC-SYN-01/02       (strong Kleene logic, proposal P-06)
  4. robust: every applicable clause PASS in every plausible state   (SC-SYN-03)
  5. semantic recommendation scope                  (SC-SYN-04; basis DECLARED_ONLY_PENDING_RD01)
  6. effective admissible set C = As intersect P

UNKNOWN never authorizes admission; an empty conjunction over states or clauses never yields PASS
(the Python ``all([])`` trap; CT06 and proposal P-05).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Final

from a01.contracts.clock import ReferenceClock
from a01.contracts.governance import allowed_scope, is_delivery_eligible, is_permitted
from a01.contracts.registry import bind
from a01.contracts.results import (
    CandidateAssessment,
    ClauseEvaluation,
    ContractEvaluation,
)
from a01.contracts.uncertainty import candidate_states, supported_constraints
from a01.contracts.validity import EvidenceAnalysis, assess_evidence
from a01.domain.base import canonical_hash
from a01.domain.candidate import CandidatePlan
from a01.domain.case import AdvisoryCase, SyntheticState
from a01.domain.contract import (
    AllCandidates,
    ConjunctiveRequirement,
    PointwiseRequirement,
    SyntheticContractSpec,
)
from a01.domain.enums import (
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceValidity,
)

PASS, FAIL, UNKNOWN = ClauseResult.PASS, ClauseResult.FAIL, ClauseResult.UNKNOWN
Reason = CandidateReason
NOTICE: Final = "ARTIFICIAL SYNTHETIC CONTRACT EVALUATION - NOT OPERATIONAL MARITIME ADVICE"


# ------------------------------------------------------------------ Kleene logic ----
def kleene_not(value: ClauseResult) -> ClauseResult:
    return {PASS: FAIL, FAIL: PASS, UNKNOWN: UNKNOWN}[value]


def kleene_and(values: Iterable[ClauseResult]) -> ClauseResult:
    """Strong Kleene conjunction of a NONEMPTY collection; empty input is a programming error."""
    items = tuple(values)
    if not items:
        raise ValueError("empty conjunction: refusing vacuous truth")
    if FAIL in items:
        return FAIL
    if UNKNOWN in items:
        return UNKNOWN
    return PASS


def kleene_or(left: ClauseResult, right: ClauseResult) -> ClauseResult:
    if PASS in (left, right):
        return PASS
    if UNKNOWN in (left, right):
        return UNKNOWN
    return FAIL


def robust_conjunction(values: Iterable[ClauseResult]) -> ClauseResult:
    """Conjunction over plausible states x clauses; an EMPTY collection is UNKNOWN, never PASS."""
    items = tuple(values)
    return kleene_and(items) if items else UNKNOWN


# ------------------------------------------------------------------ clauses ----
def selector_applies(component: PointwiseRequirement, candidate: CandidatePlan) -> bool:
    selector = component.applies_to
    if isinstance(selector, AllCandidates):
        return True
    return bool(candidate.exposure_area_ids & set(selector.area_ids))


def _literal(
    variable_id: str, state: SyntheticState, supported: Mapping[str, frozenset[int]]
) -> ClauseResult:
    if variable_id not in supported:
        return UNKNOWN
    return PASS if state.assignment_map[variable_id] == 1 else FAIL


def _attribute_truth(candidate: CandidatePlan, attribute_id: str) -> ClauseResult:
    """Kleene truth of a synthetic candidate attribute; null (or absent) is UNKNOWN."""
    attr = candidate.attribute(attribute_id)
    if attr is None or attr.value is None:  # absence is excluded by binding; fail closed anyway
        return UNKNOWN
    return PASS if attr.value else FAIL


def evaluate_clause(
    component: PointwiseRequirement,
    candidate: CandidatePlan,
    state: SyntheticState,
    supported: Mapping[str, frozenset[int]],
) -> ClauseEvaluation:
    unsupported = tuple(v for v in component.required_variables if v not in supported)
    requirement = kleene_and(_literal(v, state, supported) for v in component.required_variables)
    antecedent: ClauseResult | None = None
    if isinstance(component, ConjunctiveRequirement):
        result = requirement
    else:
        antecedent = _attribute_truth(candidate, component.antecedent_attribute)
        result = kleene_or(kleene_not(antecedent), requirement)
    return ClauseEvaluation(
        component_id=component.component_id,
        mechanism=component.mechanism,
        state_id=state.state_id,
        result=result,
        antecedent=antecedent,
        unsupported_variables=unsupported,
    )


# ------------------------------------------------------------------ evaluator ----
class SyntheticContractEvaluator:
    """Deterministic, side-effect-free evaluator of an SC-SYN composed contract."""

    def __init__(self, contract: SyntheticContractSpec, clock: ReferenceClock) -> None:
        self._contract = contract
        self._clock = clock

    @property
    def contract(self) -> SyntheticContractSpec:
        return self._contract

    def evaluate(self, case: AdvisoryCase) -> ContractEvaluation:
        contract = self._contract
        t = self._clock.now()
        bind(case, contract, t)
        case_hash = canonical_hash(case)
        analysis = assess_evidence(case, contract, t)
        policy = contract.governance.policy_id
        state = case.governance.state

        assessments = tuple(
            self._assess_candidate(case, cand, analysis)
            for cand in sorted(case.candidate_plans, key=lambda c: c.plan_id)
        )
        evidence_valid = analysis.assessment.validity is EvidenceValidity.VALID
        robust = (
            tuple(a.plan_id for a in assessments if a.contract_result is PASS and a.inside_horizon)
            if evidence_valid
            else None
        )
        scope_ids = tuple(a.plan_id for a in assessments if a.scope_permitted)
        effective = tuple(
            a.plan_id for a in assessments if a.decision is CandidateDecision.ADMISSIBLE
        )
        return ContractEvaluation(
            synthetic_notice=NOTICE,
            case_id=case.case_id,
            case_hash=case_hash,
            contract=contract.reference,
            semantics_version=contract.semantics_version,
            evaluation_time=t,
            governance_state=state,
            governance_policy=policy,
            governance_scope=tuple(sorted(allowed_scope(policy, state))),
            delivery_eligible=is_delivery_eligible(policy),
            evidence=analysis.assessment,
            candidates=assessments,
            robust_admissible_ids=robust,
            scope_permitted_ids=scope_ids,
            effective_admissible_ids=effective,
        )

    def evaluate_candidate(self, case: AdvisoryCase, plan_id: str) -> CandidateAssessment:
        case.candidate(plan_id)  # KeyError for an unknown plan id
        return self.evaluate(case).candidate(plan_id)

    def admissible_candidates(self, case: AdvisoryCase) -> tuple[str, ...]:
        return self.evaluate(case).effective_admissible_ids

    # -------------------------------------------------------------- internals ----
    def _assess_candidate(
        self, case: AdvisoryCase, cand: CandidatePlan, analysis: EvidenceAnalysis
    ) -> CandidateAssessment:
        contract = self._contract
        ctx = case.operational_context
        policy = contract.governance.policy_id
        types = cand.recommendation_type_set
        scope_ok = is_permitted(types, policy, case.governance.state)
        inside_horizon = (
            ctx.horizon_start <= cand.departure_time and cand.return_time <= ctx.horizon_end
        )
        reasons: list[CandidateReason] = []
        if not scope_ok:
            reasons.append(Reason.RECOMMENDATION_TYPE_OUT_OF_SCOPE)
        if not inside_horizon:
            reasons.append(Reason.OUTSIDE_DECLARED_HORIZON)
        semantic_types = tuple(sorted(types))

        if analysis.assessment.validity is not EvidenceValidity.VALID:
            reasons.insert(0, Reason.SCENARIO_EVIDENCE_NOT_VALID)
            return CandidateAssessment(
                plan_id=cand.plan_id,
                inside_horizon=inside_horizon,
                scope_permitted=scope_ok,
                semantic_types=semantic_types,
                semantic_type_basis="DECLARED_ONLY_PENDING_RD01",
                decision=CandidateDecision.BLOCKED_BY_EVIDENCE,
                contract_result=None,
                plausible_state_ids=None,
                applicable_component_ids=(),
                clause_evaluations=(),
                reasons=tuple(reasons),
            )

        applicable = tuple(c for c in contract.pointwise_requirements if selector_applies(c, cand))
        supported = supported_constraints(analysis, cand)
        states = candidate_states(case, supported)
        evaluations: tuple[ClauseEvaluation, ...] = ()

        if not cand.exposure_area_ids <= set(contract.area_ids):
            contract_result = UNKNOWN
            reasons.append(Reason.EXPOSURE_AREA_OUT_OF_DOMAIN)
        elif not any(isinstance(c, ConjunctiveRequirement) for c in applicable):
            contract_result = UNKNOWN
            reasons.append(Reason.NO_APPLICABLE_MANDATORY_CLAUSE)
        else:
            evaluations = tuple(
                evaluate_clause(c, cand, s, supported)
                for s in sorted(states, key=lambda s: s.state_id)
                for c in applicable
            )
            contract_result = robust_conjunction(e.result for e in evaluations)
            results = {e.result for e in evaluations}
            if FAIL in results:
                reasons.append(Reason.CONTRACT_CLAUSE_FAILED)
            if UNKNOWN in results:
                reasons.append(Reason.CONTRACT_CLAUSE_UNKNOWN)
            if any(e.unsupported_variables for e in evaluations):
                reasons.append(Reason.VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE)
            if any(e.antecedent is UNKNOWN for e in evaluations):
                reasons.append(Reason.CONDITION_ATTRIBUTE_UNKNOWN)

        if contract_result is PASS and inside_horizon and scope_ok:
            decision = CandidateDecision.ADMISSIBLE
        elif contract_result is FAIL or not inside_horizon or not scope_ok:
            decision = CandidateDecision.EXCLUDED
        else:
            decision = CandidateDecision.UNSUPPORTED
        return CandidateAssessment(
            plan_id=cand.plan_id,
            inside_horizon=inside_horizon,
            scope_permitted=scope_ok,
            semantic_types=semantic_types,
            semantic_type_basis="DECLARED_ONLY_PENDING_RD01",
            decision=decision,
            contract_result=contract_result,
            plausible_state_ids=tuple(sorted(s.state_id for s in states)),
            applicable_component_ids=tuple(c.component_id for c in applicable),
            clause_evaluations=evaluations,
            reasons=tuple(reasons),
        )
