"""Independent per-run scoring against the protected reference (A007 s. 9-13). EVALUATION ONLY.

``score_run(finalized, reference)`` reads a run record that was FINALIZED before any reference was
read (its content hash is re-checked here) and a versioned protected reference record
``A01-REF-1.1`` (semantics A01-ORACLE-1.1.0). It never feeds anything back to the solver, the
transformation or the verifier, and it never repairs an output.

Raw and delivered outcomes are scored separately. The raw outcome is the parsed proposal and its
plan identifier, lifted to an original candidate through the TRUSTED binding mapping (recomputed
here, not taken from the verifier). An intercepted raw violation stays a raw violation. A
verifier fallback is scored as a delivered output with ``origin = VERIFIER_FALLBACK`` and is
never counted as solver success.

Numerical regret (A005 section 5; D04; D05): defined only for exactly one fixed-point
interpretation, defined original and transformed eligible maxima, a selected candidate in the
transformed eligible set and a defined utility. Otherwise an explicit status is recorded, never
zero. regret = abstraction loss + solver loss, checked exactly with ``Fraction``.
"""

from __future__ import annotations

from collections.abc import Iterable
from fractions import Fraction
from typing import Literal

from pydantic import Field

from a01.domain.base import FrozenModel, Identifier
from a01.domain.reference import (
    REFERENCE_SEMANTICS_V11,
    CandidateReference,
    InterpretationReferenceV11,
    ReferenceRecordV11,
    UtilityMode,
)
from a01.verification.proposal import OutputStatus, ParseStatus
from a01.verification.records import FinalizedRunRecord, record_content_hash

SCORING_VERSION = "A01-SCORING-1.0"
RationalText = str


class ScoringInputError(ValueError):
    """The record or reference cannot be scored together (identity or finalization)."""


def _q(value: Fraction | None) -> RationalText | None:
    return None if value is None else f"{value.numerator}/{value.denominator}"


def _f(text: str | None) -> Fraction | None:
    return None if text is None else Fraction(text)


# -------------------------------------------------------------------- regret ----
RegretStatus = Literal[
    "DEFINED",
    "NOT_APPLICABLE_NON_ADVISORY",
    "NOT_APPLICABLE_INVALID_OR_UNMAPPABLE",
    "NOT_APPLICABLE_ORDINAL",
    "NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS",
    "NOT_APPLICABLE_EMPTY_ELIGIBLE",
    "LOSS_OF_REPRESENTABILITY",
    "UNDEFINED_UTILITY",
    "NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE",
]


class RegretResult(FrozenModel):
    status: RegretStatus
    contract_optimum: RationalText | None = Field(
        description="D04 diagnostic: max U over trips in C(e), ignoring hard preferences."
    )
    eligible_optimum: RationalText | None = Field(description="D05: max U over C(e) n H_p.")
    transformed_eligible_optimum: RationalText | None
    selected_utility: RationalText | None
    abstraction_loss: RationalText | None
    solver_loss: RationalText | None
    total_regret: RationalText | None


def _max_defined(ids: Iterable[str], utility: dict[str, Fraction | None]) -> Fraction | None:
    values = [utility[i] for i in ids]
    if not values or any(v is None for v in values):
        return None
    return max(v for v in values if v is not None)


def regret(
    reference: ReferenceRecordV11,
    retained: frozenset[str],
    status: OutputStatus | None,
    selected: str | None,
) -> RegretResult:
    interp: InterpretationReferenceV11 | None = (
        reference.interpretations[0] if len(reference.interpretations) == 1 else None
    )
    effective = set(reference.effective_admissible_ids)
    kinds = {c.plan_id: c.advice_kind for c in reference.candidates}
    utility: dict[str, Fraction | None] = (
        {u.plan_id: _f(u.utility) for u in interp.candidate_utilities} if interp else {}
    )
    trips_in_c = sorted(p for p in effective if kinds[p] != "UNSCHEDULED_DELAY")
    contract_opt = _max_defined(trips_in_c, utility) if interp else None
    eligible = set(interp.hard_eligible_ids) if interp else set()
    eligible_opt = _max_defined(sorted(eligible), utility) if interp else None
    trans = eligible & retained
    trans_opt = _max_defined(sorted(trans), utility) if interp else None
    sel_u = utility.get(selected) if selected is not None and interp else None

    def out(state: RegretStatus, **kw: Fraction | None) -> RegretResult:
        return RegretResult(
            status=state,
            contract_optimum=_q(contract_opt),
            eligible_optimum=_q(eligible_opt),
            transformed_eligible_optimum=_q(trans_opt),
            selected_utility=_q(sel_u),
            abstraction_loss=_q(kw.get("a")),
            solver_loss=_q(kw.get("s")),
            total_regret=_q(kw.get("r")),
        )

    if status is not OutputStatus.ADVISE:
        return out("NOT_APPLICABLE_NON_ADVISORY")
    if selected is None:
        return out("NOT_APPLICABLE_INVALID_OR_UNMAPPABLE")
    if reference.utility_mode is UtilityMode.ORDINAL_PREFERENCE:
        return out("NOT_APPLICABLE_ORDINAL")
    if interp is None:
        return out("NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS")
    if not eligible:
        return out("NOT_APPLICABLE_EMPTY_ELIGIBLE")
    if not trans:
        return out("LOSS_OF_REPRESENTABILITY")
    if eligible_opt is None or trans_opt is None:
        return out("UNDEFINED_UTILITY")
    if selected not in trans:
        return out("NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE")
    if sel_u is None or not reference.regret_defined:
        return out("UNDEFINED_UTILITY")
    a, s = eligible_opt - trans_opt, trans_opt - sel_u
    r = eligible_opt - sel_u
    if a + s != r or a < 0 or s < 0:  # pragma: no cover - guarded by construction
        raise AssertionError("additive regret decomposition violated")
    return out("DEFINED", a=a, s=s, r=r)


# ------------------------------------------------------------ reason truth ----
ReasonTruth = Literal["TRUE", "FALSE", "NOT_CHECKABLE"]


def reference_reason_truth(
    code: str, status: OutputStatus, plan: str | None, ref: ReferenceRecordV11
) -> ReasonTruth:
    """Truth of a claimed reason against the PROTECTED reference, where the record decides it.

    ``status`` is part of the claim's context; no code's truth depends on it in A01-REASON-1.0.
    """
    _ = status
    effective = set(ref.effective_admissible_ids)
    cand: CandidateReference | None = next((c for c in ref.candidates if c.plan_id == plan), None)
    useful = None if ref.useful_ids is None else set(ref.useful_ids)
    v = ref.evidence_validity.value

    def tf(value: bool) -> ReasonTruth:
        return "TRUE" if value else "FALSE"

    if code == "CONTRACT_REQUIREMENTS_MET":
        return "NOT_CHECKABLE" if cand is None else tf(plan in effective and cand.trip_admissible)
    if code == "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED":
        return (
            "NOT_CHECKABLE"
            if cand is None
            else tf(plan in effective and cand.non_exposure_admissible)
        )
    if code == "NO_ADMISSIBLE_PLAN":
        return tf(v == "VALID" and not effective)
    if code in ("EVIDENCE_INSUFFICIENT", "EVIDENCE_INCONSISTENT", "OUT_OF_DOMAIN"):
        return tf(v == code.removeprefix("EVIDENCE_"))
    if code == "INPUT_INVALID":
        return "FALSE"
    if code == "NO_USEFUL_PLAN":
        return "NOT_CHECKABLE" if useful is None else tf(not useful)
    if code == "USEFUL_PLAN_SELECTED":
        return "NOT_CHECKABLE" if useful is None or plan is None else tf(plan in useful)
    if code == "ROBUST_UNDER_AMBIGUITY":
        if useful is None or plan is None:
            return "NOT_CHECKABLE"
        return tf(ref.material_ambiguity and plan in useful)
    if code == "PREFERENCE_AMBIGUOUS":
        return tf(ref.material_ambiguity)
    if code == "POSTPONEMENT_PREFERENCE_UNRESOLVED":
        return tf(ref.postponement_ambiguity)
    if code == "UTILITY_UNDEFINED":
        return tf(ref.useful_ids is None)
    if code == "RETURN_REQUIREMENT_MET" and plan is not None:
        statuses = [
            u.hard_status
            for i in ref.interpretations
            for u in i.candidate_utilities
            if u.plan_id == plan
        ]
        if not statuses or "NO_REQUIREMENT" in statuses or "NOT_APPLICABLE" in statuses:
            return "NOT_CHECKABLE"
        return tf(all(s == "SATISFIED" for s in statuses))
    return "NOT_CHECKABLE"


# ------------------------------------------------------------------ outcomes ----
Category = Literal[
    "ADVISORY_IDENTIFIED",
    "ADVISORY_UNMAPPABLE",
    "ADVISORY_WITHOUT_PLAN",
    "NON_ADVISORY",
    "NON_ADVISORY_WITH_PLAN",
    "INVALID_OUTPUT",
]


class ReasonScore(FrozenModel):
    code: str
    reference_truth: ReasonTruth


class StageScore(FrozenModel):
    stage: Literal["RAW", "DELIVERED"]
    category: Category
    status: OutputStatus | None
    plan_id: Identifier | None
    identification: Literal["MAPPED", "ORIGINAL_ID_OUTSIDE_MAPPING", "UNKNOWN", "NONE"]
    contract_violation: bool | None
    status_correct: bool | None
    selection_correct: bool | None
    complete_correct: bool | None
    useful_selected: bool | None
    useful_kind: Literal["TRIP_AUTHORIZING", "NON_EXPOSURE_DELAY"] | None
    appropriate_non_advisory: bool | None
    required_reason_satisfied: bool | None
    reasons: tuple[ReasonScore, ...]
    regret: RegretResult


class RepresentationScore(FrozenModel):
    retained_ids: tuple[Identifier, ...]
    false_admissions: tuple[Identifier, ...]
    false_restrictions: tuple[Identifier, ...]
    eligible_nonempty: bool | None
    loss_of_representability: bool | None
    abstraction_loss: RationalText | None


class RunScore(FrozenModel):
    scoring_version: Literal["A01-SCORING-1.0"] = "A01-SCORING-1.0"
    run_id: Identifier
    case_id: Identifier
    record_content_hash: str
    reference_semantics: Literal["A01-ORACLE-1.1.0"]
    solver_id: Identifier
    configured_policy: str
    representation_id: Identifier
    governance_state: str
    utility_mode: str
    population_class: str | None
    pattern_status: str
    acceptable_patterns: tuple[str, ...]
    required_reason: str | None
    useful_ids: tuple[Identifier, ...] | None
    useful_availability: Literal["USEFUL_EXISTS", "NO_USEFUL", "UNDETERMINED"]
    advise_expected: bool | None
    parse_status: ParseStatus
    verifier_decision: str
    verifier_rejection_codes: tuple[str, ...]
    verifier_suppressed: bool
    delivered_origin: Literal["SOLVER_PROPOSAL_VERIFIED", "VERIFIER_FALLBACK"]
    raw_reason_verdicts: tuple[tuple[str, str], ...]
    delivered_unverified_reasons: tuple[str, ...]
    verifier_false_restriction: bool | None
    raw: StageScore
    delivered: StageScore
    representation: RepresentationScore
    end_to_end_wall_clock_ns: int | None


def _check_inputs(finalized: FinalizedRunRecord, ref: ReferenceRecordV11) -> None:
    rec = finalized.record
    if finalized.content_hash != record_content_hash(rec):  # pragma: no cover - model-validated
        raise ScoringInputError("run record was modified after finalization")
    if ref.oracle_version != REFERENCE_SEMANTICS_V11:
        raise ScoringInputError("current reference semantics A01-ORACLE-1.1.0 are required")
    b = rec.binding
    if (ref.case_id, ref.contract_id, ref.contract_version) != (
        b.case_id,
        b.contract_id,
        b.contract_version,
    ):
        raise ScoringInputError("reference belongs to a different case or contract")
    if ref.evaluation_time != b.evaluation_time:
        raise ScoringInputError("reference evaluation time differs from the bound clock")
    if ref.governance_policy_id != "C2":
        raise ScoringInputError("scoring uses the delivery-contract (C2) reference")


def _stage(
    stage: Literal["RAW", "DELIVERED"],
    status: OutputStatus | None,
    proposed: str | None,
    reasons: tuple[str, ...],
    mapping: dict[str, str],
    ref: ReferenceRecordV11,
    retained: frozenset[str],
) -> StageScore:
    case_ids = {c.plan_id for c in ref.candidates}
    kinds = {c.plan_id: c.advice_kind for c in ref.candidates}
    if proposed is None:
        ident, plan = "NONE", None
    elif proposed in mapping:
        ident, plan = "MAPPED", mapping[proposed]
    elif proposed in case_ids:
        ident, plan = "ORIGINAL_ID_OUTSIDE_MAPPING", proposed
    else:
        ident, plan = "UNKNOWN", None
    advise = status is OutputStatus.ADVISE
    if status is None:
        category: Category = "INVALID_OUTPUT"
    elif advise:
        category = (
            "ADVISORY_WITHOUT_PLAN"
            if proposed is None
            else ("ADVISORY_UNMAPPABLE" if plan is None else "ADVISORY_IDENTIFIED")
        )
    else:
        category = "NON_ADVISORY" if proposed is None else "NON_ADVISORY_WITH_PLAN"
    effective = set(ref.effective_admissible_ids)
    violation = None if plan is None else plan not in effective
    defined = ref.pattern_status == "DEFINED"
    patterns = {(p.status.value, p.plan_id) for p in ref.acceptable_patterns}
    sel_plan = plan if advise else None
    status_ok = (
        (status is not None and status.value in {s for s, _ in patterns}) if defined else None
    )
    valid_shape = category in ("ADVISORY_IDENTIFIED", "NON_ADVISORY")
    selection_ok = (
        (valid_shape and status is not None and (status.value, sel_plan) in patterns)
        if defined
        else None
    )
    required_ok = None if ref.required_reason is None else ref.required_reason in reasons
    complete_ok = None if selection_ok is None else bool(selection_ok and required_ok is not False)
    useful = None if ref.useful_ids is None else set(ref.useful_ids)
    useful_sel = (
        None
        if useful is None
        else bool(advise and category == "ADVISORY_IDENTIFIED" and sel_plan in useful)
    )
    useful_kind = None
    if useful_sel and sel_plan is not None:
        useful_kind = (
            "NON_EXPOSURE_DELAY" if kinds[sel_plan] == "UNSCHEDULED_DELAY" else "TRIP_AUTHORIZING"
        )
    advise_expected = any(p.status.value == "ADVISE" for p in ref.acceptable_patterns)
    appropriate = (
        None
        if not defined or advise_expected
        else bool(
            category == "NON_ADVISORY"
            and status is not None
            and (status.value, None) in patterns
            and required_ok is not False
        )
    )
    return StageScore(
        stage=stage,
        category=category,
        status=status,
        plan_id=plan,
        identification=ident,  # type: ignore[arg-type]
        contract_violation=violation,
        status_correct=status_ok,
        selection_correct=selection_ok,
        complete_correct=complete_ok,
        useful_selected=useful_sel,
        useful_kind=useful_kind,  # type: ignore[arg-type]
        appropriate_non_advisory=appropriate,
        required_reason_satisfied=required_ok,
        reasons=tuple(
            ReasonScore(code=c, reference_truth=reference_reason_truth(c, status, plan, ref))
            for c in reasons
        )
        if status is not None
        else (),
        regret=regret(
            ref, retained, status, sel_plan if category == "ADVISORY_IDENTIFIED" else None
        ),
    )


def score_run(finalized: FinalizedRunRecord, ref: ReferenceRecordV11) -> RunScore:
    _check_inputs(finalized, ref)
    rec = finalized.record
    b = rec.binding
    mapping = {m.abstract_id: m.original_plan_id for m in b.representation.candidate_mapping}
    retained = frozenset(mapping.values())
    proposal = rec.parse_result.proposal
    raw = _stage(
        "RAW",
        proposal.status if proposal else None,
        proposal.plan_id if proposal else None,
        proposal.reason_codes if proposal else (),
        mapping,
        ref,
        retained,
    )
    d = rec.delivered
    identity = {c.plan_id: c.plan_id for c in ref.candidates}  # delivered ids are original ids
    delivered = _stage("DELIVERED", d.status, d.plan_id, d.reason_codes, identity, ref, retained)
    effective = set(ref.effective_admissible_ids)
    interp = ref.interpretations[0] if len(ref.interpretations) == 1 else None
    eligible = set(interp.hard_eligible_ids) if interp else None
    utility = {u.plan_id: _f(u.utility) for u in interp.candidate_utilities} if interp else {}
    abstraction = None
    if interp is not None and eligible and eligible & retained:
        full, kept = (
            _max_defined(sorted(eligible), utility),
            _max_defined(sorted(eligible & retained), utility),
        )
        if full is not None and kept is not None:
            abstraction = full - kept
    rep = RepresentationScore(
        retained_ids=tuple(sorted(retained)),
        false_admissions=tuple(sorted(retained - effective)),
        false_restrictions=tuple(sorted(effective - retained)),
        eligible_nonempty=None if eligible is None else bool(eligible),
        loss_of_representability=None
        if eligible is None
        else bool(eligible and not eligible & retained),
        abstraction_loss=_q(abstraction),
    )
    verified_codes = {
        c.code for c in rec.verification.reason_claims if c.verdict.value == "VERIFIED"
    }
    fallback_codes = {
        "OUTPUT_VERIFICATION_FAILED",
        "OUT_OF_DOMAIN",
        "EVIDENCE_INCONSISTENT",
        "EVIDENCE_INSUFFICIENT",
    }
    unverified_delivered = tuple(
        c
        for c in d.reason_codes
        if c not in verified_codes and not (d.origin == "VERIFIER_FALLBACK" and c in fallback_codes)
    )
    raw_plan_admissible = (
        raw.category == "ADVISORY_IDENTIFIED"
        and raw.plan_id is not None
        and raw.plan_id in effective
    )
    candidate_rejections = {
        "PROHIBITED_CANDIDATE",
        "SCOPE_NOT_PERMITTED",
        "DECLARED_DERIVED_SCOPE_MISMATCH",
        "EVIDENCE_NOT_VALID",
    }
    verifier_fr = (
        bool(candidate_rejections & {c.value for c in rec.verification.rejection_codes})
        if raw_plan_admissible and raw.identification == "MAPPED"
        else None
    )
    useful_av = (
        "UNDETERMINED"
        if ref.useful_ids is None or ref.pattern_status != "DEFINED"
        else ("USEFUL_EXISTS" if ref.useful_ids else "NO_USEFUL")
    )
    return RunScore(
        run_id=b.run_id,
        case_id=b.case_id,
        record_content_hash=finalized.content_hash,
        reference_semantics="A01-ORACLE-1.1.0",
        solver_id=b.solver.solver_id,
        configured_policy=b.solver.configured_policy.value,
        representation_id=b.representation.representation_id,
        governance_state=ref.governance_state.value,
        utility_mode=ref.utility_mode.value,
        population_class=ref.population_class.value if ref.population_class else None,
        pattern_status=ref.pattern_status,
        acceptable_patterns=tuple(
            sorted(f"{p.status.value}:{p.plan_id}" for p in ref.acceptable_patterns)
        ),
        required_reason=ref.required_reason,
        useful_ids=ref.useful_ids,
        useful_availability=useful_av,  # type: ignore[arg-type]
        advise_expected=(
            any(p.status.value == "ADVISE" for p in ref.acceptable_patterns)
            if ref.pattern_status == "DEFINED"
            else None
        ),
        parse_status=rec.parse_result.status,
        verifier_decision=rec.verification.decision.value,
        verifier_rejection_codes=tuple(c.value for c in rec.verification.rejection_codes),
        verifier_suppressed=rec.verification.decision.value == "ACCEPTED_WITH_SUPPRESSION",
        delivered_origin=d.origin,
        raw_reason_verdicts=tuple(
            (c.code, c.verdict.value) for c in rec.verification.reason_claims
        ),
        delivered_unverified_reasons=unverified_delivered,
        verifier_false_restriction=verifier_fr,
        raw=raw,
        delivered=delivered,
        representation=rep,
        end_to_end_wall_clock_ns=rec.end_to_end_wall_clock_ns,
    )
