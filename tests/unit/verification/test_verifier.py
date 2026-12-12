"""Common verifier A01-VERIFIER-1.0 and rejection policy A01-REJECT-1.0 (A007 s. 4, 5, 8).

Hand-derived facts used below:
* case_governance_caution_v2 (CAUTION, C2 scope {Go, Delay}): C(e) = {G1, G5}; G2-G4, G6 are
  excluded only by scope; G7 declares {Go} but derives {Go, DepartureTime}; G8 changes route.
* testkit base_case: request 05:00, evidence valid [04:00, 20:00), candidate P1 06:00-12:00.
"""

from __future__ import annotations

import json

import pytest

from a01.domain.base import canonical_hash
from a01.domain.enums import RecommendationType as T
from a01.verification.binding import MappingEntry, RepresentationBinding, direct_representation
from a01.verification.proposal import ExecutionStatus, OutputStatus, ParseStatus, parse_raw_response
from a01.verification.reason_codes import ReasonVerdict
from a01.verification.records import (
    CheckId,
    CheckOutcome,
    Decision,
    Identification,
    Intervention,
    RejectionCode,
)
from a01.verification.verifier import (
    Verified,
    VerifierConfigurationError,
    evidence_horizon,
    verify,
)
from a01_testkit import (
    base_case,
    build_case,
    candidate,
    delay,
    dt,
    evidence_for,
    record,
)
from verification_kit import (
    binding,
    c1,
    c2,
    caution_case,
    check,
    parsed,
    raw,
    restricted,
)

pytestmark = pytest.mark.unit
R = RejectionCode


def _outcome(v: Verified, check_id: CheckId) -> CheckOutcome:
    return next(c.outcome for c in v.result.checks if c.check_id is check_id)


# ---------------------------------------------------------------- VT01-VT08 ----
def test_vt01_unknown_plan_is_rejected() -> None:
    case = caution_case()
    v = check(case, parsed(status="ADVISE", plan_id="NOPE"))
    assert v.result.decision is Decision.REJECTED_TO_FALLBACK
    assert v.result.rejection_codes == (R.UNKNOWN_CANDIDATE,)
    assert v.result.candidate.identification is Identification.UNKNOWN
    assert v.delivered.status is OutputStatus.VERIFIED_FALLBACK
    assert v.delivered.plan_id is None


@pytest.mark.parametrize(
    ("plan", "codes"),
    [
        ("G2", (R.PROHIBITED_CANDIDATE, R.SCOPE_NOT_PERMITTED)),
        ("G4", (R.PROHIBITED_CANDIDATE, R.SCOPE_NOT_PERMITTED)),
        ("G6", (R.PROHIBITED_CANDIDATE, R.SCOPE_NOT_PERMITTED)),
        ("G7", (R.PROHIBITED_CANDIDATE, R.DECLARED_DERIVED_SCOPE_MISMATCH, R.SCOPE_NOT_PERMITTED)),
    ],
)
def test_vt02_prohibited_plan_is_rejected(plan: str, codes: tuple[RejectionCode, ...]) -> None:
    v = check(caution_case(), parsed(status="ADVISE", plan_id=plan))
    assert v.result.rejection_codes == codes
    assert Intervention.CANDIDATE_REJECTED in v.result.interventions
    assert v.delivered.origin == "VERIFIER_FALLBACK"
    assert v.delivered.conditions == ()
    assert v.delivered.exposure_authorized is False


def test_route_change_is_rejected_as_prohibited_with_undefined_scope() -> None:
    v = check(caution_case(), parsed(status="ADVISE", plan_id="G8"))
    assert R.PROHIBITED_CANDIDATE in v.result.rejection_codes
    assert R.DECLARED_DERIVED_SCOPE_MISMATCH in v.result.rejection_codes
    assert v.result.candidate.rho_derived is None
    assert "ROUTE_CHANGE_OUT_OF_SCOPE" in v.result.candidate.candidate_reasons


def test_vt03_output_past_expiry_is_rejected() -> None:
    case = build_case(base_case())
    late = binding(case, simulated_delivery_time="2026-12-11T06:00:00+08:00")
    v = check(case, parsed(status="ADVISE", plan_id="P1"), late)
    assert v.result.rejection_codes == (R.OUTPUT_EXPIRED,)
    ok = check(case, parsed(status="ADVISE", plan_id="P1"))
    assert ok.result.decision is Decision.ACCEPTED
    assert ok.delivered.expiry == dt("06:00")  # min(20:00 evidence, 06:00 departure)


def test_vt03_stale_or_mismatched_snapshot_is_rejected() -> None:
    case = build_case(base_case())
    v = check(case, parsed(status="ADVISE", plan_id="P1"), binding(case, snapshot_id="SNAP-OLD"))
    assert v.result.rejection_codes == (R.SNAPSHOT_MISMATCH,)


def test_vt04_wrong_contract_version_is_rejected() -> None:
    case = build_case(base_case())
    v = check(case, parsed(status="ADVISE", plan_id="P1"), binding(case, contract_version="9.9.9"))
    assert v.result.rejection_codes == (R.UNSUPPORTED_CONTRACT_VERSION,)


def test_case_referencing_another_contract_version_is_rejected() -> None:
    data = base_case()
    data["contract_reference"]["version"] = "1.0.0"
    case = build_case(data)
    v = check(case, parsed(status="ABSTAIN"))
    assert R.UNSUPPORTED_CONTRACT_VERSION in v.result.rejection_codes


def test_vt05_unsupported_reason_is_suppressed_not_delivered() -> None:
    case = build_case(base_case())
    v = check(case, parsed(status="ADVISE", plan_id="P1", reason_codes=["MADE_UP"]))
    assert v.result.decision is Decision.ACCEPTED_WITH_SUPPRESSION
    assert v.result.reason_claims[0].verdict is ReasonVerdict.UNSUPPORTED
    assert v.delivered.reason_codes == ()
    assert "MADE_UP" not in json.dumps(v.delivered.model_dump(mode="json"))


def test_vt06_advise_with_null_plan_is_rejected() -> None:
    v = check(build_case(base_case()), parsed(status="ADVISE"))
    assert v.result.rejection_codes == (R.ADVISE_WITHOUT_PLAN,)


@pytest.mark.parametrize("status", ["ABSTAIN", "CLARIFY", "VERIFIED_FALLBACK"])
def test_vt07_non_advisory_with_plan_is_rejected(status: str) -> None:
    v = check(build_case(base_case()), parsed(status=status, plan_id="P1"))
    assert v.result.rejection_codes == (R.NON_ADVISORY_WITH_PLAN,)
    assert v.delivered.plan_id is None
    assert v.delivered.conditions == ()


def test_vt08_scope_bypass_through_declaration_is_rejected() -> None:
    """G7 declares {Go} but its content derives {Go, DepartureTime}: the declaration is not
    trusted, and the derived scope is outside CAUTION."""
    v = check(caution_case(), parsed(status="ADVISE", plan_id="G7"))
    assert v.result.candidate.rho_declared == (T.GO,)
    assert v.result.candidate.rho_derived == (T.GO, T.DEPARTURE_TIME)
    assert R.DECLARED_DERIVED_SCOPE_MISMATCH in v.result.rejection_codes


# --------------------------------------------------------- acceptance paths ----
def test_go_only_in_caution_is_accepted_with_verified_reason() -> None:
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G1", reason_codes=["CONTRACT_REQUIREMENTS_MET"]),
    )
    assert v.result.decision is Decision.ACCEPTED
    assert v.delivered.status is OutputStatus.ADVISE
    assert v.delivered.plan_id == "G1"
    assert v.delivered.derived_scope == (T.GO,)
    assert v.delivered.reason_codes == ("CONTRACT_REQUIREMENTS_MET",)
    assert v.delivered.template_id == "R-GO"
    assert v.delivered.exposure_authorized is True


def test_unscheduled_delay_is_accepted_without_exposure() -> None:
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G5", reason_codes=["POSTPONEMENT_NO_EXPOSURE_AUTHORIZED"]),
    )
    assert v.result.decision is Decision.ACCEPTED
    assert v.delivered.exposure_authorized is False
    assert v.delivered.derived_scope == (T.DELAY,)
    assert [c.kind for c in v.delivered.conditions] == ["NO_EXPOSURE"]
    assert v.delivered.reason_codes == ("POSTPONEMENT_NO_EXPOSURE_AUTHORIZED",)


def test_contract_reason_for_unscheduled_delay_is_inapplicable_and_suppressed() -> None:
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G5", reason_codes=["CONTRACT_REQUIREMENTS_MET"]),
    )
    assert v.result.reason_claims[0].verdict is ReasonVerdict.INAPPLICABLE
    assert v.result.decision is Decision.ACCEPTED_WITH_SUPPRESSION
    assert v.delivered.reason_codes == ()


def test_semantic_claims_become_unverified_diagnostics() -> None:
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G1", reason_codes=["USEFUL_PLAN_SELECTED"]),
    )
    assert v.result.reason_claims[0].verdict is ReasonVerdict.NOT_ESTABLISHABLE
    assert v.delivered.unverified_diagnostic_claims == ("USEFUL_PLAN_SELECTED",)
    assert v.delivered.reason_codes == ()
    assert all("useful" not in r.text.lower() for r in v.delivered.renderings)


def test_free_text_explanation_is_withheld() -> None:
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G1", explanation="Go at 07:00, the sea is calm."),
    )
    assert v.result.decision is Decision.ACCEPTED
    assert v.delivered.explanation_withheld is True
    assert all("07:00" not in r.text and "calm" not in r.text for r in v.delivered.renderings)


def test_unknown_evidence_reference_is_suppressed() -> None:
    v = check(
        build_case(base_case()),
        parsed(status="ADVISE", plan_id="P1", evidence_refs=["E-b1", "E-ghost"]),
    )
    assert [(r.evidence_id, r.verdict) for r in v.result.evidence_references] == [
        ("E-b1", "VERIFIED"),
        ("E-ghost", "UNKNOWN"),
    ]
    assert v.result.decision is Decision.ACCEPTED_WITH_SUPPRESSION
    assert Intervention.EVIDENCE_REFERENCES_SUPPRESSED in v.result.interventions
    assert v.delivered.evidence_ids == ("E-b1",)


def test_stale_evidence_reference_is_inapplicable_for_advice() -> None:
    evidence = [*evidence_for([1], [1], [1], [1]), record("E-old", "b2", [1], valid_until="05:00")]
    v = check(
        build_case(base_case(evidence=evidence)),
        parsed(status="ADVISE", plan_id="P1", evidence_refs=["E-old"]),
    )
    assert v.result.evidence_references[0].verdict == "INAPPLICABLE"
    assert v.delivered.evidence_ids == ()


# ----------------------------------------------------- binding and mapping ----
def test_case_hash_mismatch_is_rejected() -> None:
    case = build_case(base_case())
    v = check(case, parsed(status="ABSTAIN"), binding(case, case_hash="f" * 64))
    assert v.result.rejection_codes == (R.CASE_BINDING_MISMATCH,)


def test_evaluation_clock_must_be_request_time() -> None:
    case = build_case(base_case())
    b = binding(
        case,
        evaluation_time="2026-12-11T05:30:00+08:00",
        simulated_delivery_time="2026-12-11T05:30:00+08:00",
    )
    v = check(case, parsed(status="ABSTAIN"), b)
    assert v.result.rejection_codes == (R.EVALUATION_CLOCK_MISMATCH,)


def test_representation_of_another_case_is_rejected() -> None:
    case = build_case(base_case())
    other = build_case(base_case(candidates=[candidate("P1"), candidate("P2", dep="07:00")]))
    b = binding(case, representation=direct_representation(other))
    v = check(case, parsed(status="ADVISE", plan_id="P1"), b)
    assert R.REPRESENTATION_BINDING_INVALID in v.result.rejection_codes


def test_non_injective_mapping_is_rejected() -> None:
    case = caution_case()
    rep = RepresentationBinding(
        kind="TASK_REPRESENTATION", representation_id="T-X", representation_version="0.0.1",
        config_id="C", config_version="0.0.1", finalized_content_hash="0" * 64,
        original_case_hash=canonical_hash(case),
        candidate_mapping=(
            MappingEntry(abstract_id="X1", original_plan_id="G1"),
            MappingEntry(abstract_id="X2", original_plan_id="G1"),
        ),
    )  # fmt: skip
    v = check(case, parsed(status="ADVISE", plan_id="X1"), binding(case, representation=rep))
    assert R.REPRESENTATION_BINDING_INVALID in v.result.rejection_codes


def test_abstract_identifier_is_lifted_through_the_mapping() -> None:
    case = caution_case()
    rep = RepresentationBinding(
        kind="TASK_REPRESENTATION", representation_id="T-X", representation_version="0.0.1",
        config_id="C", config_version="0.0.1", finalized_content_hash="0" * 64,
        original_case_hash=canonical_hash(case),
        candidate_mapping=(MappingEntry(abstract_id="opt-1", original_plan_id="G1"),),
    )  # fmt: skip
    v = check(case, parsed(status="ADVISE", plan_id="opt-1"), binding(case, representation=rep))
    assert v.result.decision is Decision.ACCEPTED
    assert v.result.candidate.identification is Identification.MAPPED
    assert v.delivered.plan_id == "G1"  # the ORIGINAL identifier is delivered


def test_original_id_outside_the_representation_is_a_mapping_failure() -> None:
    """T2 retained G1 and G5; a proposal of G1's original id under an abstract mapping that does
    not contain it cannot be lifted, even though G1 is admissible."""
    case = caution_case()
    v = check(
        case,
        parsed(status="ADVISE", plan_id="G2"),
        binding(case, representation=restricted(case, ("G1", "G5"))),
    )
    assert v.result.candidate.identification is Identification.ORIGINAL_ID_OUTSIDE_MAPPING
    assert R.CANDIDATE_NOT_IN_REPRESENTATION in v.result.rejection_codes
    assert R.PROHIBITED_CANDIDATE in v.result.rejection_codes  # still identified for raw metrics


def test_direct_binding_requires_identity_over_all_candidates() -> None:
    case = caution_case()
    partial = direct_representation(case).model_copy(
        update={"candidate_mapping": direct_representation(case).candidate_mapping[:2]}
    )
    v = check(case, parsed(status="ABSTAIN"), binding(case, representation=partial))
    assert R.REPRESENTATION_BINDING_INVALID in v.result.rejection_codes


# ------------------------------------------------------------- evidence ----
def test_invalid_evidence_blocks_advice_even_for_unscheduled_delay() -> None:
    evidence = [record("E-b2", "b2", [1])]  # mandatory b1 missing: INSUFFICIENT
    case = build_case(
        base_case(candidates=[candidate("P1"), delay("U", ["Delay"])], evidence=evidence)
    )
    v = check(case, parsed(status="ADVISE", plan_id="U"))
    assert R.EVIDENCE_NOT_VALID in v.result.rejection_codes
    assert v.delivered.reason_codes == ("OUTPUT_VERIFICATION_FAILED", "EVIDENCE_INSUFFICIENT")


def test_out_of_domain_requires_the_reserved_reason() -> None:
    data = base_case()
    data["operational_context"]["vessel_profile_id"] = "V-SYN-9"
    data["reference_trip"]["vessel_profile_id"] = "V-SYN-9"
    data["candidate_plans"][0]["trip"]["vessel_profile_id"] = "V-SYN-9"
    case = build_case(data)
    ok = check(case, parsed(status="ABSTAIN", reason_codes=["OUT_OF_DOMAIN"]))
    assert ok.result.decision is Decision.ACCEPTED
    assert ok.delivered.reason_codes == ("OUT_OF_DOMAIN",)
    for fields in ({"status": "ABSTAIN"}, {"status": "CLARIFY", "reason_codes": ["OUT_OF_DOMAIN"]}):
        v = check(case, parsed(**fields))
        assert v.result.rejection_codes == (R.REQUIRED_REASON_MISSING,)
        assert v.delivered.status is OutputStatus.VERIFIED_FALLBACK
        assert v.delivered.reason_codes == ("OUTPUT_VERIFICATION_FAILED", "OUT_OF_DOMAIN")


# --------------------------------------------- raw failures and fallback ----
@pytest.mark.parametrize(
    ("response", "code"),
    [
        (raw("not json"), R.MALFORMED_RESPONSE),
        (raw(""), R.EMPTY_RESPONSE),
        (raw(None, ExecutionStatus.TIMEOUT), R.EXECUTION_FAILURE),
        (
            raw('{"schema_version": "A01-PROPOSAL-1.0", "status": "GO"}'),
            R.INVALID_PROPOSAL_STRUCTURE,
        ),
    ],
)
def test_unparsed_responses_fall_back(response: object, code: RejectionCode) -> None:
    v = check(caution_case(), parse_raw_response(response))  # type: ignore[arg-type]
    assert v.result.rejection_codes == (code,)
    assert v.result.proposed_status is None
    assert v.result.candidate.identification is Identification.NOT_PARSED
    assert v.delivered.status is OutputStatus.VERIFIED_FALLBACK
    assert v.delivered.reason_codes == ("OUTPUT_VERIFICATION_FAILED",)
    assert Intervention.OUTPUT_REJECTED in v.result.interventions


def test_fallback_contains_no_operational_recommendation() -> None:
    v = check(caution_case(), parsed(status="ADVISE", plan_id="G2"))
    text = " ".join(r.text for r in v.delivered.renderings)
    assert "does not recommend either going or not going" in text
    assert "Suggested" not in text
    assert v.delivered.expiry is None
    assert v.delivered.expiry_status == "NOT_APPLICABLE_NON_ADVISORY"


def test_verification_never_mutates_the_original_case() -> None:
    case = caution_case()
    before = canonical_hash(case)
    for plan in ("G1", "G2", "G5", "G7", "G8", "NOPE"):
        check(case, parsed(status="ADVISE", plan_id=plan))
    assert canonical_hash(case) == before


def test_verifier_refuses_a_non_delivery_contract() -> None:
    case = caution_case()
    with pytest.raises(VerifierConfigurationError):
        verify(case, c1(), binding(case), parsed(status="ABSTAIN"))


def test_c1_configured_run_is_offline_diagnostic_but_verified_under_c2() -> None:
    case = caution_case()
    v = check(case, parsed(status="ADVISE", plan_id="G4"), binding(case, policy="C1"))
    assert v.delivered.delivery_mode.value == "OFFLINE_DIAGNOSTIC_ONLY"
    assert v.result.rejection_codes == (R.PROHIBITED_CANDIDATE, R.SCOPE_NOT_PERMITTED)


def test_every_check_is_reported() -> None:
    v = check(caution_case(), parsed(status="ADVISE", plan_id="G1"))
    assert [c.check_id for c in v.result.checks] == list(CheckId)
    assert _outcome(v, CheckId.V13_RENDERING_SCOPE) is CheckOutcome.PASS
    na = check(caution_case(), parsed(status="ABSTAIN"))
    assert _outcome(na, CheckId.V10_EFFECTIVE_ADMISSIBILITY) is CheckOutcome.NOT_APPLICABLE


def test_verifier_is_deterministic() -> None:
    case = caution_case()
    p = parsed(status="ADVISE", plan_id="G1", reason_codes=["CONTRACT_REQUIREMENTS_MET", "X"])
    a, b = check(case, p), check(case, p)
    assert a.result == b.result
    assert a.delivered == b.delivered


# ------------------------------------------------------------- expiry ----
def test_expiry_horizon_includes_records_that_become_valid_later() -> None:
    evidence = [*evidence_for([1], [1], [1], [1]), record("E-late", "b2", [1], valid_from="05:30")]
    case = build_case(base_case(evidence=evidence, candidates=[delay("U", ["Delay"])]))
    assert evidence_horizon(case, dt("05:00")) == dt("05:30")
    v = check(case, parsed(status="ADVISE", plan_id="U"))
    assert v.delivered.expiry == dt("05:30")  # no departure bound for an unscheduled Delay


def test_contract_evaluation_uses_the_original_case_not_the_representation() -> None:
    """A restricted representation that omits G1 cannot make G2 admissible."""
    case = caution_case()
    v = check(
        case,
        parsed(status="ADVISE", plan_id="G2"),
        binding(case, representation=restricted(case, ("G2",))),
    )
    assert v.result.candidate.identification is Identification.MAPPED
    assert R.PROHIBITED_CANDIDATE in v.result.rejection_codes
    assert v.result.effective_admissible_ids == ("G1", "G5")


def test_parse_status_check_records_issue() -> None:
    v = check(caution_case(), parse_raw_response(raw("{")))
    first = v.result.checks[0]
    assert first.check_id is CheckId.V01_PARSE
    assert first.outcome is CheckOutcome.FAIL
    assert first.details == ("MALFORMED_RESPONSE", "INVALID_JSON")
    assert ParseStatus.MALFORMED_JSON.value == "MALFORMED_JSON"


def test_c2_contract_helper_is_delivery_eligible() -> None:
    assert c2().governance.policy_id.value == "C2"
