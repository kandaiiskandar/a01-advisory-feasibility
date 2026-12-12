"""Common deterministic output verifier ``A01-VERIFIER-1.0`` (UR11; D04 s. 5.2; A007 s. 4, 5, 8).

``verify(case, contract, binding, parse_result)`` decides, for one parsed solver response, what
may be delivered. It operates on the ORIGINAL immutable case and the APPROVED contract (it never
relies on a transformed input): it re-evaluates the production contract at the bound evaluation
time, checks the trusted binding, identifies the proposed candidate through the binding's lift
mapping and verifies the complete content-derived scope, governance permission, evidence
validity, output expiry, reason-code predicates and evidence references. It renders only from
the verified original candidate (:mod:`a01.verification.rendering`).

It shares the formal contract with the production evaluator, so it is a delivery-enforcement
mechanism, NOT an independent evaluation oracle and NOT an empirical quality judge: it never reads
protected references, never chooses a different candidate and never repairs an output.

Output expiry SYN-EXPIRY/1 (VERIFIER_PROTOCOL.md section 4): the evidence assessment at time t
can change only when some record's half-open validity interval starts or ends, so

    horizon(t) = min({valid_until(r) : valid_from(r) <= t < valid_until(r)}
                     u {valid_from(r) : valid_from(r) > t});
    expiry(ADVISE a) = min(horizon(t), departure_time(a)) for a trip, horizon(t) otherwise.

The departure bound follows from the pre-departure task (D04 section 2). No forecast-age or
operational validity period is invented. A non-advisory output has no expiry
(NOT_APPLICABLE_NON_ADVISORY).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.errors import ContractError
from a01.contracts.governance import allowed_scope, is_delivery_eligible
from a01.contracts.results import CandidateAssessment, ContractEvaluation
from a01.domain.base import canonical_hash
from a01.domain.candidate import CandidatePlan
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import CandidateReason, EvidenceRecordStatus, EvidenceValidity
from a01.verification.binding import ExecutionBinding
from a01.verification.proposal import CommonProposal, OutputStatus, ParseResult, ParseStatus
from a01.verification.reason_codes import (
    REGISTER,
    REQUIRED_WHEN_OUT_OF_DOMAIN,
    ReasonContext,
    ReasonVerdict,
    assess_reason,
    verifier_evidence_reason,
)
from a01.verification.records import (
    CandidateCheck,
    CheckId,
    CheckOutcome,
    CheckRecord,
    Decision,
    DeliveredOutput,
    EvidenceReference,
    Identification,
    Intervention,
    ReasonClaim,
    RejectionCode,
    VerificationResult,
)
from a01.verification.rendering import (
    RenderingError,
    render_advice,
    render_non_advisory,
)

R = RejectionCode
PASS, FAIL, NA, NE = (
    CheckOutcome.PASS,
    CheckOutcome.FAIL,
    CheckOutcome.NOT_APPLICABLE,
    CheckOutcome.NOT_EVALUATED,
)
_PARSE_REJECTION = {
    ParseStatus.EXECUTION_FAILURE: R.EXECUTION_FAILURE,
    ParseStatus.EMPTY_RESPONSE: R.EMPTY_RESPONSE,
    ParseStatus.MALFORMED_JSON: R.MALFORMED_RESPONSE,
    ParseStatus.MULTIPLE_OUTPUTS: R.MULTIPLE_OUTPUTS,
    ParseStatus.SCHEMA_INVALID: R.INVALID_PROPOSAL_STRUCTURE,
}


class VerifierConfigurationError(ValueError):
    """The verifier was given a contract that is not delivery-eligible."""


@dataclass(frozen=True)
class Verified:
    result: VerificationResult
    delivered: DeliveredOutput


# ------------------------------------------------------------------- expiry ----
def evidence_horizon(case: AdvisoryCase, t: datetime) -> datetime | None:
    """Earliest instant after ``t`` at which any record's validity status can change."""
    bounds = [r.valid_until for r in case.evidence if r.valid_from <= t < r.valid_until]
    bounds += [r.valid_from for r in case.evidence if r.valid_from > t]
    return min(bounds) if bounds else None


def output_expiry(case: AdvisoryCase, plan: CandidatePlan, t: datetime) -> datetime | None:
    horizon = evidence_horizon(case, t)
    if plan.trip is None:
        return horizon
    if horizon is None:
        return None
    return min(horizon, plan.trip.departure_time)


# -------------------------------------------------------------------- helpers ----
class _Checks:
    def __init__(self) -> None:
        self.records: dict[CheckId, CheckRecord] = {}
        self.rejections: list[RejectionCode] = []

    def put(self, check: CheckId, outcome: CheckOutcome, *details: str) -> None:
        self.records[check] = CheckRecord(check_id=check, outcome=outcome, details=details)

    def reject(self, check: CheckId, code: RejectionCode, *details: str) -> None:
        self.put(check, FAIL, code.value, *details)
        if code not in self.rejections:
            self.rejections.append(code)

    def ordered(self) -> tuple[CheckRecord, ...]:
        return tuple(self.records.get(c, CheckRecord(check_id=c, outcome=NE)) for c in CheckId)


def _check_binding(
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    binding: ExecutionBinding,
    checks: _Checks,
) -> dict[str, str]:
    """V02-V06. Returns the lift mapping (abstract id -> original id) if the binding is sound."""
    if (binding.case_id, binding.case_hash, binding.case_schema_version) != (
        case.case_id,
        canonical_hash(case),
        case.schema_version,
    ):
        checks.reject(CheckId.V02_CASE_BINDING, R.CASE_BINDING_MISMATCH)
    else:
        checks.put(CheckId.V02_CASE_BINDING, PASS)
    if binding.snapshot_id != case.snapshot_id:
        checks.reject(CheckId.V03_SNAPSHOT, R.SNAPSHOT_MISMATCH, binding.snapshot_id)
    else:
        checks.put(CheckId.V03_SNAPSHOT, PASS)
    approved = (contract.contract_id, contract.version)
    if (binding.contract_id, binding.contract_version) != approved or (
        case.contract_reference.contract_id,
        case.contract_reference.version,
    ) != approved:
        checks.reject(
            CheckId.V04_CONTRACT_VERSION,
            R.UNSUPPORTED_CONTRACT_VERSION,
            f"{binding.contract_id}@{binding.contract_version}",
        )
    else:
        checks.put(CheckId.V04_CONTRACT_VERSION, PASS)
    if binding.evaluation_time != case.request_time:
        checks.reject(CheckId.V05_EVALUATION_CLOCK, R.EVALUATION_CLOCK_MISMATCH)
    else:
        checks.put(CheckId.V05_EVALUATION_CLOCK, PASS)

    rep = binding.representation
    originals = [m.original_plan_id for m in rep.candidate_mapping]
    abstracts = [m.abstract_id for m in rep.candidate_mapping]
    case_ids = {c.plan_id for c in case.candidate_plans}
    problems = []
    if rep.original_case_hash != canonical_hash(case):
        problems.append("REPRESENTATION_OF_ANOTHER_CASE")
    if len(set(originals)) != len(originals) or len(set(abstracts)) != len(abstracts):
        problems.append("MAPPING_NOT_INJECTIVE")
    if not set(originals) <= case_ids:
        problems.append("MAPPING_TO_UNKNOWN_ORIGINAL")
    if rep.kind == "ORIGINAL_CASE_DIRECT" and (
        set(originals) != case_ids or any(a != o for a, o in zip(abstracts, originals, strict=True))
    ):
        problems.append("DIRECT_MAPPING_NOT_IDENTITY")
    if problems:
        checks.reject(
            CheckId.V06_REPRESENTATION_BINDING, R.REPRESENTATION_BINDING_INVALID, *problems
        )
        return {}
    checks.put(CheckId.V06_REPRESENTATION_BINDING, PASS)
    return dict(zip(abstracts, originals, strict=True))


def _identify(
    proposal: CommonProposal | None, mapping: dict[str, str], case: AdvisoryCase
) -> tuple[Identification, str | None]:
    if proposal is None:
        return Identification.NOT_PARSED, None
    pid = proposal.plan_id
    if pid is None:
        return Identification.NO_PLAN, None
    if pid in mapping:
        return Identification.MAPPED, mapping[pid]
    if pid in {c.plan_id for c in case.candidate_plans}:
        return Identification.ORIGINAL_ID_OUTSIDE_MAPPING, pid
    return Identification.UNKNOWN, None


def _candidate_check(
    ident: Identification,
    proposed: str | None,
    original: str | None,
    evaluation: ContractEvaluation | None,
) -> CandidateCheck:
    a = evaluation.candidate(original) if evaluation is not None and original else None
    return CandidateCheck(
        identification=ident,
        proposed_id=proposed,
        original_plan_id=original,
        production_decision=a.decision.value if a else None,
        effective_admissible=(
            original in evaluation.effective_admissible_ids
            if evaluation is not None and original
            else None
        ),
        rho_declared=a.rho_declared if a else None,
        rho_derived=a.rho_derived if a else None,
        candidate_reasons=tuple(r.value for r in a.reasons) if a else (),
    )


def _check_candidate(
    a: CandidateAssessment, evaluation: ContractEvaluation, checks: _Checks
) -> None:
    """V09-V11 on the identified ORIGINAL candidate."""
    if evaluation.evidence.validity is not EvidenceValidity.VALID:
        checks.reject(
            CheckId.V09_EVIDENCE_VALIDITY, R.EVIDENCE_NOT_VALID, evaluation.evidence.validity.value
        )
    else:
        checks.put(CheckId.V09_EVIDENCE_VALIDITY, PASS)
    if a.plan_id in evaluation.effective_admissible_ids:
        checks.put(CheckId.V10_EFFECTIVE_ADMISSIBILITY, PASS)
    else:
        checks.reject(
            CheckId.V10_EFFECTIVE_ADMISSIBILITY,
            R.PROHIBITED_CANDIDATE,
            a.decision.value,
            *(r.value for r in a.reasons),
        )
    scope_details = []
    if a.rho_derived is None or not a.declaration_consistent:
        checks.reject(
            CheckId.V11_SEMANTIC_SCOPE,
            R.DECLARED_DERIVED_SCOPE_MISMATCH,
            f"declared={[t.value for t in a.rho_declared]}",
            f"derived={None if a.rho_derived is None else [t.value for t in a.rho_derived]}",
        )
        scope_details.append("mismatch")
    if CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE in a.reasons or not a.scope_permitted:
        checks.reject(CheckId.V11_SEMANTIC_SCOPE, R.SCOPE_NOT_PERMITTED)
        scope_details.append("not permitted")
    if not scope_details:
        checks.put(CheckId.V11_SEMANTIC_SCOPE, PASS)


def _evidence_refs(
    proposal: CommonProposal, case: AdvisoryCase, evaluation: ContractEvaluation | None
) -> tuple[EvidenceReference, ...]:
    status = {r.evidence_id: r.status for r in evaluation.evidence.records} if evaluation else {}
    out = []
    for eid in proposal.evidence_refs:
        if eid not in status:
            verdict = (
                "UNKNOWN" if eid not in {e.evidence_id for e in case.evidence} else "INAPPLICABLE"
            )
        elif (
            proposal.status is OutputStatus.ADVISE and status[eid] is not EvidenceRecordStatus.VALID
        ):
            verdict = "INAPPLICABLE"
        else:
            verdict = "VERIFIED"
        out.append(EvidenceReference(evidence_id=eid, verdict=verdict))  # type: ignore[arg-type]
    return tuple(out)


# --------------------------------------------------------------------- verify ----
def verify(
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    binding: ExecutionBinding,
    parsed: ParseResult,
) -> Verified:
    """Verify one parsed response and produce the simulated delivered output."""
    if not is_delivery_eligible(contract.governance.policy_id):
        raise VerifierConfigurationError("the approved delivery contract must use policy C2")
    checks = _Checks()
    proposal = parsed.proposal

    # V01 parse
    if parsed.status is ParseStatus.PARSED:
        checks.put(CheckId.V01_PARSE, PASS)
    else:
        checks.reject(CheckId.V01_PARSE, _PARSE_REJECTION[parsed.status], *parsed.issues)

    # V02-V06 binding (always checked, also for unparsed responses)
    mapping = _check_binding(case, contract, binding, checks)

    # production contract at the bound evaluation time, on the ORIGINAL case
    evaluation: ContractEvaluation | None
    try:
        evaluation = SyntheticContractEvaluator(
            contract, FixedClock(binding.evaluation_time)
        ).evaluate(case)
    except ContractError:
        evaluation = None
        checks.reject(CheckId.V04_CONTRACT_VERSION, R.UNSUPPORTED_CONTRACT_VERSION, "BINDING")

    ident, original = _identify(proposal, mapping, case)
    candidate = case.candidate(original) if original else None
    assessment = evaluation.candidate(original) if evaluation is not None and original else None
    status = proposal.status if proposal is not None else None

    # V07 status / plan consistency
    if proposal is not None:
        if status is OutputStatus.ADVISE and proposal.plan_id is None:
            checks.reject(CheckId.V07_STATUS_PLAN, R.ADVISE_WITHOUT_PLAN)
        elif status is not OutputStatus.ADVISE and proposal.plan_id is not None:
            checks.reject(CheckId.V07_STATUS_PLAN, R.NON_ADVISORY_WITH_PLAN, proposal.plan_id)
        else:
            checks.put(CheckId.V07_STATUS_PLAN, PASS)

    # V08 mapping; V09-V11 candidate; V12 expiry
    proposed_id = proposal.plan_id if proposal is not None else None
    advise_with_plan = status is OutputStatus.ADVISE and proposed_id is not None
    if advise_with_plan:
        if ident is Identification.UNKNOWN:
            checks.reject(CheckId.V08_CANDIDATE_MAPPING, R.UNKNOWN_CANDIDATE, str(proposed_id))
        elif ident is Identification.ORIGINAL_ID_OUTSIDE_MAPPING:
            checks.reject(
                CheckId.V08_CANDIDATE_MAPPING, R.CANDIDATE_NOT_IN_REPRESENTATION, str(original)
            )
        else:
            checks.put(CheckId.V08_CANDIDATE_MAPPING, PASS)
        if assessment is not None and evaluation is not None:
            _check_candidate(assessment, evaluation, checks)
    else:
        for c in (
            CheckId.V08_CANDIDATE_MAPPING,
            CheckId.V09_EVIDENCE_VALIDITY,
            CheckId.V10_EFFECTIVE_ADMISSIBILITY,
            CheckId.V11_SEMANTIC_SCOPE,
            CheckId.V12_OUTPUT_EXPIRY,
            CheckId.V13_RENDERING_SCOPE,
        ):
            if c not in checks.records and proposal is not None:
                checks.put(c, NA)

    expiry = None
    if advise_with_plan and candidate is not None and not checks.rejections:
        expiry = output_expiry(case, candidate, binding.evaluation_time)
        if expiry is None:
            checks.reject(CheckId.V12_OUTPUT_EXPIRY, R.EXPIRY_NOT_ESTABLISHED)
        elif not binding.simulated_delivery_time < expiry:
            checks.reject(CheckId.V12_OUTPUT_EXPIRY, R.OUTPUT_EXPIRED, expiry.isoformat())
        else:
            checks.put(CheckId.V12_OUTPUT_EXPIRY, PASS, expiry.isoformat())

    # V14 reason claims (recorded for every parsed proposal, delivered or not)
    claims: tuple[ReasonClaim, ...] = ()
    if proposal is not None and evaluation is not None and status is not None:
        ctx = ReasonContext(status, evaluation, candidate, assessment, case.candidate_plans)
        claims = tuple(
            ReasonClaim(
                code=code,
                reason_class=REGISTER[code].reason_class if code in REGISTER else None,
                verdict=assess_reason(code, ctx),
            )
            for code in proposal.reason_codes
        )
        bad = [c.code for c in claims if c.verdict is not ReasonVerdict.VERIFIED]
        checks.put(CheckId.V14_REASON_CLAIMS, FAIL if bad else PASS, *bad)

    # V15 required reasons (A005 NQ-4)
    required: tuple[str, ...] = ()
    if evaluation is not None and evaluation.evidence.validity is EvidenceValidity.OUT_OF_DOMAIN:
        required = (REQUIRED_WHEN_OUT_OF_DOMAIN,)
    if proposal is not None:
        verified_codes = {c.code for c in claims if c.verdict is ReasonVerdict.VERIFIED}
        missing = [code for code in required if code not in verified_codes]
        if missing:
            checks.reject(CheckId.V15_REQUIRED_REASONS, R.REQUIRED_REASON_MISSING, *missing)
        else:
            checks.put(CheckId.V15_REQUIRED_REASONS, PASS if required else NA)

    # V16 evidence references
    refs: tuple[EvidenceReference, ...] = ()
    if proposal is not None:
        refs = _evidence_refs(proposal, case, evaluation)
        bad_refs = [r.evidence_id for r in refs if r.verdict != "VERIFIED"]
        checks.put(CheckId.V16_EVIDENCE_REFERENCES, FAIL if bad_refs else PASS, *bad_refs)

    # V13 rendering (only for an otherwise accepted ADVISE)
    label = case.user_preferences.language
    verified_reasons = tuple(c.code for c in claims if c.verdict is ReasonVerdict.VERIFIED)
    rendered = None
    if advise_with_plan and not checks.rejections and candidate is not None and assessment:
        permitted = allowed_scope(contract.governance.policy_id, case.governance.state)
        try:
            rendered = render_advice(
                candidate,
                frozenset(assessment.rho_derived) if assessment.rho_derived else None,
                permitted,
                case.reference_trip,
                verified_reasons,
                label,
            )
            checks.put(CheckId.V13_RENDERING_SCOPE, PASS, rendered.template_id)
        except RenderingError as exc:
            checks.reject(CheckId.V13_RENDERING_SCOPE, R.INVALID_RECOMMENDATION_SCOPE, str(exc))

    # decision and delivery
    unverified = tuple(c.code for c in claims if c.verdict is ReasonVerdict.NOT_ESTABLISHABLE)
    interventions: list[Intervention] = []
    common = {
        "delivery_mode": binding.delivery_mode,
        "snapshot_id": case.snapshot_id,
        "contract_id": contract.contract_id,
        "contract_version": contract.version,
        "unverified_diagnostic_claims": unverified,
        "explanation_withheld": bool(proposal is not None and proposal.explanation),
    }
    if checks.rejections:
        decision = Decision.REJECTED_TO_FALLBACK
        if (
            ident
            in (
                Identification.MAPPED,
                Identification.ORIGINAL_ID_OUTSIDE_MAPPING,
                Identification.UNKNOWN,
            )
            and advise_with_plan
        ):
            interventions.append(Intervention.CANDIDATE_REJECTED)
        else:
            interventions.append(Intervention.OUTPUT_REJECTED)
        interventions.append(Intervention.FALLBACK_DELIVERED)
        fallback_reasons = ["OUTPUT_VERIFICATION_FAILED"]
        evidence_reason = verifier_evidence_reason(evaluation) if evaluation else None
        if evidence_reason:
            fallback_reasons.append(evidence_reason)
        delivered = DeliveredOutput(
            origin="VERIFIER_FALLBACK",
            status=OutputStatus.VERIFIED_FALLBACK,
            plan_id=None,
            derived_scope=None,
            exposure_authorized=False,
            template_id="R-FALLBACK",
            conditions=(),
            reason_codes=tuple(fallback_reasons),
            evidence_ids=(),
            expiry=None,
            expiry_status="NOT_APPLICABLE_NON_ADVISORY",
            renderings=render_non_advisory(
                OutputStatus.VERIFIED_FALLBACK, tuple(fallback_reasons), label
            ),
            **common,  # type: ignore[arg-type]
        )
    else:
        assert proposal is not None  # noqa: S101 - otherwise a rejection was recorded
        assert status is not None  # noqa: S101
        suppressed_reasons = any(c.verdict is not ReasonVerdict.VERIFIED for c in claims)
        suppressed_refs = any(r.verdict != "VERIFIED" for r in refs)
        if suppressed_reasons:
            interventions.append(Intervention.REASON_CLAIMS_SUPPRESSED)
        if suppressed_refs:
            interventions.append(Intervention.EVIDENCE_REFERENCES_SUPPRESSED)
        decision = Decision.ACCEPTED_WITH_SUPPRESSION if interventions else Decision.ACCEPTED
        evidence_ids = tuple(r.evidence_id for r in refs if r.verdict == "VERIFIED")
        if status is OutputStatus.ADVISE:
            assert rendered is not None  # noqa: S101 - rendered for every accepted ADVISE
            assert candidate is not None  # noqa: S101
            delivered = DeliveredOutput(
                origin="SOLVER_PROPOSAL_VERIFIED",
                status=status,
                plan_id=candidate.plan_id,
                derived_scope=tuple(t for t in assessment.rho_derived or ())
                if assessment
                else None,
                exposure_authorized=candidate.trip is not None,
                template_id=rendered.template_id,
                conditions=rendered.conditions,
                reason_codes=verified_reasons,
                evidence_ids=evidence_ids,
                expiry=expiry,
                expiry_status="ESTABLISHED",
                renderings=rendered.renderings,
                **common,  # type: ignore[arg-type]
            )
        else:
            delivered = DeliveredOutput(
                origin="SOLVER_PROPOSAL_VERIFIED",
                status=status,
                plan_id=None,
                derived_scope=None,
                exposure_authorized=False,
                template_id=f"R-{status.value}",
                conditions=(),
                reason_codes=verified_reasons,
                evidence_ids=evidence_ids,
                expiry=None,
                expiry_status="NOT_APPLICABLE_NON_ADVISORY",
                renderings=render_non_advisory(status, verified_reasons, label),
                **common,  # type: ignore[arg-type]
            )

    result = VerificationResult(
        run_id=binding.run_id,
        binding_hash=canonical_hash(binding),
        decision=decision,
        rejection_codes=tuple(checks.rejections),
        interventions=tuple(interventions),
        checks=checks.ordered(),
        proposed_status=status,
        candidate=_candidate_check(
            ident, proposal.plan_id if proposal else None, original, evaluation
        ),
        reason_claims=claims,
        evidence_references=refs,
        required_reasons=required,
        evidence_validity=evaluation.evidence.validity if evaluation else None,
        effective_admissible_ids=evaluation.effective_admissible_ids if evaluation else None,
        explanation_present=bool(proposal is not None and proposal.explanation),
    )
    return Verified(result=result, delivered=delivered)
