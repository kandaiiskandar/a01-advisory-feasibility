"""Composed synthetic contract evaluation, ``SC-SYN-COMPOSE/2`` (A001/DR-003; A002; A003).

  1. validate evidence and applicability             (validity.assess_evidence)
  2. nonempty finite plausible-state set             (uncertainty; empty -> INCONSISTENT)
  3. exposure-authorizing candidates (GO, scheduled Delay):
       pointwise mandatory clauses SC-SYN-01/02       (strong Kleene logic, P-06)
       robust: every applicable clause PASS in every plausible state   (SC-SYN-03)
       mandatory-clause presence guard (P-05 as amended by A003/OD-1), coverage, horizon (P-09)
     -> As_trip
  4. unscheduled Delay (authorizes no exposure): explicit contract rule ``non_exposure_advice``
       exposure assessment NOT_APPLICABLE_NO_EXPOSURE, never PASS             -> As_noexp
  5. complete derived semantic scope SCOPE-DERIVE/1, declared = derived, SC-SYN-04 on the
     derived scope                                                          -> P
  6. As = As_trip union As_noexp;  C = As intersect P

UNKNOWN never authorizes admission; an empty conjunction over states or clauses never yields PASS
(the Python ``all([])`` trap; CT06). The non-exposure branch is an explicit contract rule, not a
vacuous universal conjunction.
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
from a01.contracts.semantic_scope import ScopeDerivation, derive_scope
from a01.contracts.uncertainty import candidate_states, supported_constraints
from a01.contracts.validity import EvidenceAnalysis, assess_evidence
from a01.domain.base import canonical_hash
from a01.domain.candidate import CandidatePlan, CandidateTrip
from a01.domain.case import AdvisoryCase, SyntheticState
from a01.domain.contract import (
    AllCandidates,
    CandidateAttributeSelector,
    ConjunctiveRequirement,
    PointwiseRequirement,
    SyntheticContractSpec,
)
from a01.domain.enums import (
    UNSUPPORTED_OPERATIONAL_CHANGES,
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceValidity,
    ExposureAssessment,
    RecommendationType,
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
def ordered_types(types: frozenset[RecommendationType]) -> tuple[RecommendationType, ...]:
    """Canonical order: the declaration order of :class:`RecommendationType`."""
    return tuple(t for t in RecommendationType if t in types)


def selector_applies(component: PointwiseRequirement, candidate: CandidatePlan) -> bool:
    """Contract-owned applicability (P-07 as amended by A003/OD-4). No expressions."""
    selector = component.applies_to
    if isinstance(selector, AllCandidates):
        return True
    if isinstance(selector, CandidateAttributeSelector):
        attr = candidate.attribute(selector.attribute_id)
        if attr is None or attr.value is None:  # excluded by binding; fail closed (clause applies)
            return True
        return attr.value is selector.equals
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
        trip_ids = (
            tuple(a.plan_id for a in assessments if _in_as_trip(a)) if evidence_valid else None
        )
        noexp_ids = (
            tuple(a.plan_id for a in assessments if _in_as_noexp(a, contract))
            if evidence_valid
            else None
        )
        robust = tuple(sorted((trip_ids or ()) + (noexp_ids or ()))) if evidence_valid else None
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
            scope_derivation_rule=contract.scope_derivation_rule,
            evidence_consistency_policy=contract.evidence_consistency_policy,
            non_exposure_advice=contract.non_exposure_advice,
            reference_trip_id=case.reference_trip.reference_trip_id,
            evaluation_time=t,
            governance_state=state,
            governance_policy=policy,
            governance_scope=ordered_types(allowed_scope(policy, state)),
            delivery_eligible=is_delivery_eligible(policy),
            evidence=analysis.assessment,
            candidates=assessments,
            trip_admissible_ids=trip_ids,
            non_exposure_admissible_ids=noexp_ids,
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
        derivation = derive_scope(cand, case.reference_trip)
        policy, g_state = contract.governance.policy_id, case.governance.state
        scope_ok = derivation.declaration_consistent and is_permitted(
            derivation.rho_derived or frozenset(), policy, g_state
        )
        reasons: list[CandidateReason] = []
        trip = cand.trip
        inside_horizon = (
            None
            if trip is None
            else ctx.horizon_start <= trip.departure_time and trip.return_time <= ctx.horizon_end
        )
        exposure = (
            ExposureAssessment.EVALUATED
            if cand.authorizes_exposure
            else ExposureAssessment.NOT_APPLICABLE_NO_EXPOSURE
        )
        contract_result: ClauseResult | None = None
        state_ids: tuple[str, ...] | None = None
        applicable: tuple[PointwiseRequirement, ...] = ()
        evaluations: tuple[ClauseEvaluation, ...] = ()
        evidence_valid = analysis.assessment.validity is EvidenceValidity.VALID

        if not evidence_valid:
            reasons.append(Reason.SCENARIO_EVIDENCE_NOT_VALID)
        elif trip is not None:
            applicable = tuple(
                c for c in contract.pointwise_requirements if selector_applies(c, cand)
            )
            contract_result, state_ids, evaluations = self._exposure_contract(
                case, cand, trip, applicable, analysis, reasons
            )
        elif not contract.supports_unscheduled_delay:
            reasons.append(Reason.NON_EXPOSURE_ADVICE_NOT_SUPPORTED)
        if inside_horizon is False:
            reasons.append(Reason.OUTSIDE_DECLARED_HORIZON)
        reasons.extend(derivation.problems)
        if derivation.rho_derived is not None and not is_permitted(
            derivation.rho_derived, policy, g_state
        ):
            reasons.append(Reason.RECOMMENDATION_TYPE_OUT_OF_SCOPE)

        in_as = (
            contract_result is PASS and inside_horizon is True
            if trip is not None
            else evidence_valid and contract.supports_unscheduled_delay
        )
        decision = _decide(evidence_valid, in_as, contract_result, reasons, scope_ok)
        return CandidateAssessment(
            plan_id=cand.plan_id,
            decision=decision,
            advice_kind=cand.advice_kind,
            exposure_assessment=exposure,
            contract_result=contract_result,
            inside_horizon=inside_horizon,
            rho_declared=ordered_types(cand.recommendation_type_set),
            rho_derived=_ordered_or_none(derivation),
            missing_declared_types=ordered_types(derivation.missing_declared),
            extra_declared_types=ordered_types(derivation.extra_declared),
            route_signature=derivation.route_signature,
            declaration_consistent=derivation.declaration_consistent,
            scope_permitted=scope_ok,
            semantic_type_basis="DERIVED:SCOPE-DERIVE/1",
            plausible_state_ids=state_ids,
            applicable_component_ids=tuple(c.component_id for c in applicable),
            clause_evaluations=evaluations,
            reasons=tuple(reasons),
        )

    def _exposure_contract(
        self,
        case: AdvisoryCase,
        cand: CandidatePlan,
        trip: CandidateTrip,
        applicable: tuple[PointwiseRequirement, ...],
        analysis: EvidenceAnalysis,
        reasons: list[CandidateReason],
    ) -> tuple[ClauseResult, tuple[str, ...], tuple[ClauseEvaluation, ...]]:
        """Robust exposure contract for an exposure-authorizing candidate (As_trip)."""
        supported = supported_constraints(analysis, trip)
        states = candidate_states(case, supported)
        state_ids = tuple(sorted(s.state_id for s in states))
        if not cand.exposure_area_ids <= set(self._contract.area_ids):
            reasons.append(Reason.EXPOSURE_AREA_OUT_OF_DOMAIN)
            return UNKNOWN, state_ids, ()
        if not any(isinstance(c, ConjunctiveRequirement) for c in applicable):
            reasons.append(Reason.NO_APPLICABLE_MANDATORY_CLAUSE)  # P-05 guard
            return UNKNOWN, state_ids, ()
        evaluations = tuple(
            evaluate_clause(c, cand, s, supported)
            for s in sorted(states, key=lambda s: s.state_id)
            for c in applicable
        )
        results = {e.result for e in evaluations}
        if FAIL in results:
            reasons.append(Reason.CONTRACT_CLAUSE_FAILED)
        if UNKNOWN in results:
            reasons.append(Reason.CONTRACT_CLAUSE_UNKNOWN)
        if any(e.unsupported_variables for e in evaluations):
            reasons.append(Reason.VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE)
        if any(e.antecedent is UNKNOWN for e in evaluations):
            reasons.append(Reason.CONDITION_ATTRIBUTE_UNKNOWN)
        return robust_conjunction(e.result for e in evaluations), state_ids, evaluations


# ------------------------------------------------------------------ decisions ----
DEFINITE_EXCLUSIONS: frozenset[CandidateReason] = frozenset(
    {
        Reason.CONTRACT_CLAUSE_FAILED,
        Reason.OUTSIDE_DECLARED_HORIZON,
        Reason.DELAY_NOT_A_POSTPONEMENT,
        Reason.SEMANTIC_SCOPE_MISMATCH,
        Reason.RECOMMENDATION_TYPE_OUT_OF_SCOPE,
        Reason.NON_EXPOSURE_ADVICE_NOT_SUPPORTED,
    }
)


def _decide(
    evidence_valid: bool,
    in_as: bool,
    contract_result: ClauseResult | None,
    reasons: list[CandidateReason],
    scope_ok: bool,
) -> CandidateDecision:
    """P3.1 precedence kept (P-08): definite exclusion outranks UNKNOWN; all reasons are kept."""
    if not evidence_valid:
        return CandidateDecision.BLOCKED_BY_EVIDENCE
    if (contract_result is FAIL) or DEFINITE_EXCLUSIONS.intersection(reasons):
        return CandidateDecision.EXCLUDED
    if contract_result is UNKNOWN or UNSUPPORTED_OPERATIONAL_CHANGES.intersection(reasons):
        return CandidateDecision.UNSUPPORTED
    if in_as and scope_ok:
        return CandidateDecision.ADMISSIBLE
    raise AssertionError(f"undecidable candidate state: {reasons}")  # pragma: no cover


def _in_as_trip(a: CandidateAssessment) -> bool:
    return (
        a.exposure_assessment is ExposureAssessment.EVALUATED
        and a.contract_result is PASS
        and a.inside_horizon is True
    )


def _in_as_noexp(a: CandidateAssessment, contract: SyntheticContractSpec) -> bool:
    """As_noexp: structurally valid unscheduled Delay, explicitly supported (A003/OD-1).

    Only called when scenario evidence is VALID, which implies a nonempty plausible-state set.
    """
    return (
        a.exposure_assessment is ExposureAssessment.NOT_APPLICABLE_NO_EXPOSURE
        and a.contract_result is None
        and contract.supports_unscheduled_delay
    )


def _ordered_or_none(d: ScopeDerivation) -> tuple[RecommendationType, ...] | None:
    return None if d.rho_derived is None else ordered_types(d.rho_derived)
