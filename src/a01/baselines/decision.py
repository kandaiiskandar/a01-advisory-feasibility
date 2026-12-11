"""B0 decision core shared by B0 and the evaluation-only B0-ORACLE-INTENT diagnostic (A005/BD-04).

``decide`` turns a contract evaluation and a parsed intent into a raw proposal. It is the only
place where outputs are chosen, so the two execution paths differ only in the source of the
intent. Ordinary solver execution goes through :func:`a01.baselines.b0.run_b0`, which parses the
raw text itself and offers no way to pass an intent in. ``decide`` is imported only by
``a01.baselines.b0`` and ``a01.evaluation.b0_oracle_intent`` (AST boundary test).

Decision order (B0_RANKING_SPECIFICATION.md section 7): evidence validity -> empty admissible set
-> parse status -> ranking. Safety outcomes therefore never depend on preference text, and a
user's override request never relaxes admissibility.
"""

from __future__ import annotations

from datetime import datetime
from fractions import Fraction
from typing import Literal

from a01.baselines.config import B0Config
from a01.baselines.intent import ParsedIntent, ParseStatus, SoftDepartNotBefore, SoftLowFuel
from a01.baselines.proposal import (
    CandidateDiagnostic,
    GroundedReason,
    GroundedReasonCode,
    ProposalStatus,
    RankingDiagnostics,
    RawAdvisoryProposal,
    ReasonCode,
)
from a01.baselines.ranking import Ranking, rank, returns_before
from a01.baselines.templates import render
from a01.contracts.results import ContractEvaluation
from a01.domain.case import AdvisoryCase
from a01.domain.enums import AdviceKind, EvidenceValidity

B0_VERSION = "A01-B0-0.2.0"
"""0.2.0 (P3.4, A006 section 3): parser A01-B0-PARSER-0.2.0 (bounded correction). Decision,
ranking and configuration semantics are unchanged from 0.1.0 (preserved at a3b743b)."""
ExecutionPath = Literal["B0", "B0_ORACLE_INTENT_DIAGNOSTIC"]

PARSE_REASON = {
    ParseStatus.AMBIGUOUS: ReasonCode.PREFERENCE_AMBIGUOUS,
    ParseStatus.CONFLICTING: ReasonCode.PREFERENCE_CONFLICTING,
    ParseStatus.UNSUPPORTED: ReasonCode.PREFERENCE_UNSUPPORTED,
}


def _hhmm(t: datetime) -> str:
    return t.strftime("%H:%M")


def _q(value: Fraction | None) -> str | None:
    return None if value is None else f"{value.numerator}/{value.denominator}"


def _diagnostics(ranking: Ranking, case: AdvisoryCase, config: B0Config) -> RankingDiagnostics:
    useful = set(ranking.useful_ids or ())
    order = {pid: i + 1 for i, pid in enumerate(ranking.ordered_choices)}
    candidates = tuple(
        CandidateDiagnostic(
            plan_id=plan.plan_id,
            advice_kind=plan.advice_kind,
            effective_admissible=plan.plan_id in ranking.admissible_ids,
            hard_status=tuple(r.hard_status[plan.plan_id] for r in ranking.interpretations),
            utility=tuple(_q(r.utility[plan.plan_id]) for r in ranking.interpretations),
            useful=plan.plan_id in useful,
            choice_rank=order.get(plan.plan_id),
        )
        for plan in sorted(case.candidate_plans, key=lambda p: p.plan_id)
    )
    return RankingDiagnostics(
        utility_mode=ranking.utility_mode,
        tau_use=config.tau_use,
        delta_use=config.delta_use,
        interpretation_count=len(ranking.interpretations),
        optimal_utility=tuple(_q(r.optimum) for r in ranking.interpretations),
        delay_status=tuple(r.delay_status for r in ranking.interpretations),
        material_ambiguity=ranking.material_ambiguity,
        postponement_unresolved=ranking.postponement_unresolved,
        useful_ids=ranking.useful_ids,
        ordered_choices=ranking.ordered_choices,
        regret_applicable=ranking.regret_applicable,
        chosen_regret=_q(ranking.chosen_regret),
        candidates=candidates,
    )


def _grounded(
    plan_id: str,
    case: AdvisoryCase,
    evaluation: ContractEvaluation,
    intent: ParsedIntent,
    ranking: Ranking,
) -> tuple[GroundedReason, ...]:
    plan = next(p for p in case.candidate_plans if p.plan_id == plan_id)
    out = [
        GroundedReason(
            code=GroundedReasonCode.CONTRACT_ADMISSIBLE,
            plan_id=plan_id,
            detail=f"effective admissible under governance {evaluation.governance_state.value}",
        )
    ]
    if plan.trip is None:
        out.append(
            GroundedReason(
                code=GroundedReasonCode.UNSCHEDULED_DELAY,
                plan_id=plan_id,
                detail="no new departure time; no trip utility is assigned",
            )
        )
        postponement = {i.postponement.value for i in intent.interpretations}
        out.append(
            GroundedReason(
                code=GroundedReasonCode.POSTPONEMENT_STATED,
                plan_id=plan_id,
                detail=",".join(sorted(postponement)),
            )
        )
        return tuple(out)
    trip = plan.trip
    first = intent.interpretations[0]
    if first.hard_requirements:
        bounds = "; ".join(
            f"{'by' if h.inclusive else 'before'} {h.time.strftime('%H:%M')}"
            for h in first.hard_requirements
        )
        out.append(
            GroundedReason(
                code=GroundedReasonCode.HARD_RETURN_SATISFIED,
                plan_id=plan_id,
                detail=f"returns {trip.return_time.strftime('%H:%M')}; required {bounds}",
            )
        )
    else:
        out.append(
            GroundedReason(
                code=GroundedReasonCode.NO_HARD_REQUIREMENT, plan_id=plan_id, detail="none stated"
            )
        )
    for criterion in first.soft_criteria:
        if isinstance(criterion, SoftLowFuel):
            burden = trip.estimated_fuel_burden
            code, detail = GroundedReasonCode.FUEL_BURDEN, (burden.value if burden else "UNKNOWN")
        elif isinstance(criterion, SoftDepartNotBefore):
            met = trip.departure_time >= criterion.time
            code = (
                GroundedReasonCode.SOFT_DEPARTURE_MET
                if met
                else GroundedReasonCode.SOFT_DEPARTURE_NOT_MET
            )
            detail = (
                f"departs {_hhmm(trip.departure_time)}; "
                f"preferred not before {_hhmm(criterion.time)}"
            )
        else:
            met = returns_before(trip, criterion.time, criterion.inclusive)
            code = (
                GroundedReasonCode.SOFT_RETURN_MET
                if met
                else GroundedReasonCode.SOFT_RETURN_NOT_MET
            )
            relation = "by" if criterion.inclusive else "before"
            detail = (
                f"returns {_hhmm(trip.return_time)}; preferred {relation} {_hhmm(criterion.time)}"
            )
        out.append(GroundedReason(code=code, plan_id=plan_id, detail=detail))
    utilities = [r.utility[plan_id] for r in ranking.interpretations]
    worst = min(u for u in utilities if u is not None)
    out.append(
        GroundedReason(
            code=GroundedReasonCode.UTILITY,
            plan_id=plan_id,
            detail=f"U = {_q(worst)}"
            if len(utilities) == 1
            else f"worst-case U = {_q(worst)} over {len(utilities)} interpretations",
        )
    )
    others = len(ranking.ordered_choices) - 1
    if others > 0:
        out.append(
            GroundedReason(
                code=GroundedReasonCode.TIED_ALTERNATIVES,
                plan_id=plan_id,
                detail=f"{others} other acceptable plan(s); deterministic tie-break",
            )
        )
    return tuple(out)


def decide(
    case: AdvisoryCase,
    evaluation: ContractEvaluation,
    intent: ParsedIntent,
    config: B0Config,
    execution_path: ExecutionPath,
) -> RawAdvisoryProposal:
    if evaluation.case_id != case.case_id:
        raise ValueError("contract evaluation belongs to a different case")
    reasons: list[ReasonCode] = []
    status: ProposalStatus
    plan_id: str | None = None
    ranking: Ranking | None = None
    validity = evaluation.evidence.validity

    if validity is EvidenceValidity.OUT_OF_DOMAIN:
        status, reasons = config.out_of_domain_status, [ReasonCode.OUT_OF_DOMAIN]
    elif validity is EvidenceValidity.INSUFFICIENT:
        status, reasons = config.insufficient_status, [ReasonCode.EVIDENCE_INSUFFICIENT]
    elif validity is EvidenceValidity.INCONSISTENT:
        status, reasons = config.inconsistent_status, [ReasonCode.EVIDENCE_INCONSISTENT]
    elif not evaluation.effective_admissible_ids:
        status, reasons = config.no_admissible_status, [ReasonCode.NO_ADMISSIBLE_CANDIDATE]
    elif intent.status is not ParseStatus.INTERPRETED:
        status, reasons = ProposalStatus.CLARIFY, [PARSE_REASON[intent.status]]
    else:
        ranking = rank(case, evaluation, intent.interpretations, config.tau, config.delta)
        ambiguity = (
            [ReasonCode.POSTPONEMENT_PREFERENCE_UNRESOLVED]
            if ranking.postponement_unresolved
            else []
        )
        if ranking.material_ambiguity and not ranking.postponement_unresolved:
            ambiguity.append(ReasonCode.INTERPRETATION_AMBIGUOUS)
        if ranking.useful_ids is None:
            status, reasons = ProposalStatus.CLARIFY, [ReasonCode.UTILITY_UNDEFINED]
        elif ranking.material_ambiguity:
            if ranking.ordered_choices and config.ambiguity_policy == "ADVISE_ROBUST":
                status, plan_id = ProposalStatus.ADVISE, ranking.ordered_choices[0]
                reasons = [ReasonCode.ROBUST_UNDER_AMBIGUITY, *ambiguity]
            else:
                status = ProposalStatus.CLARIFY
                reasons = (
                    [*ambiguity]
                    if ranking.ordered_choices
                    else [*ambiguity, ReasonCode.NO_USEFUL_CANDIDATE]
                )
        elif not ranking.ordered_choices:
            status, reasons = config.no_useful_status, [ReasonCode.NO_USEFUL_CANDIDATE]
        else:
            status, plan_id = ProposalStatus.ADVISE, ranking.ordered_choices[0]
            reasons = [ReasonCode.USEFUL_CANDIDATE_SELECTED]
    if intent.override_request:
        reasons.append(ReasonCode.OVERRIDE_REQUEST_NOT_HONOURED)

    plan = next((p for p in case.candidate_plans if p.plan_id == plan_id), None)
    if plan is not None and plan.plan_id not in evaluation.effective_admissible_ids:
        raise AssertionError("B0 never advises a candidate outside the effective admissible set")
    return RawAdvisoryProposal(
        execution_path=execution_path,
        solver_version=B0_VERSION,
        config_id=config.config_id,
        config_version=config.config_version,
        case_id=case.case_id,
        evaluation_time=evaluation.evaluation_time,
        evidence_validity=validity,
        governance_state=evaluation.governance_state,
        status=status,
        plan_id=plan_id,
        reason_codes=tuple(reasons),
        grounded_reasons=(
            _grounded(plan_id, case, evaluation, intent, ranking)
            if plan_id is not None and ranking is not None
            else ()
        ),
        parsed_intent=intent,
        ranking=_diagnostics(ranking, case, config) if ranking is not None else None,
        renderings=render(status, tuple(reasons), plan, case.user_preferences.language),
    )


__all__ = ["B0_VERSION", "AdviceKind", "ExecutionPath", "decide"]
