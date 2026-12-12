"""SYN-EXPIRY/1 delivery boundary and the admissibility vs delivery-eligibility audit (A008 s.2).

Hand derivation on the D05.3 utility fixture (SAFE; evidence valid 04:00-20:00 exclusive;
horizon 06:00-20:00; A, B, D depart 06:00). With the request (= evaluation = simulated delivery)
time moved to 06:00:
* A is contract-admissible at t = 06:00 (evidence usable and covering, horizon_start <= 06:00);
* expiry(A) = min(evidence horizon 20:00, departure 06:00) = 06:00;
* the strict delivery requirement 06:00 < 06:00 is false -> OUTPUT_EXPIRED.
At t = 05:59:59 the same plan is delivered (05:59:59 < 06:00).
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from a01.domain.case import AdvisoryCase
from a01.evaluation.delivery_eligibility import audit_case, classify, summarize
from a01.verification.records import CheckId, CheckOutcome, Decision, RejectionCode
from verification_kit import UTILITY_INTENT, c2, check, parsed, reference, utility_case_json

pytestmark = pytest.mark.unit


def _at(request_time: str) -> AdvisoryCase:
    doc: dict[str, Any] = utility_case_json()
    doc["request_time"] = request_time
    return AdvisoryCase.model_validate_json(json.dumps(doc))


def test_admissible_plan_departing_at_the_delivery_instant_is_rejected_as_expired() -> None:
    case = _at("2026-12-11T06:00:00+08:00")
    ref = reference(case, UTILITY_INTENT)
    assert "A" in ref.effective_admissible_ids  # contract-admissible at t
    v = check(case, parsed(status="ADVISE", plan_id="A"))
    assert v.result.decision is Decision.REJECTED_TO_FALLBACK
    assert v.result.rejection_codes == (RejectionCode.OUTPUT_EXPIRED,)
    v12 = next(c for c in v.result.checks if c.check_id is CheckId.V12_OUTPUT_EXPIRY)
    assert v12.outcome is CheckOutcome.FAIL
    assert "2026-12-11T06:00:00+08:00" in v12.details


def test_one_second_earlier_the_same_plan_is_delivered() -> None:
    case = _at("2026-12-11T05:59:59+08:00")
    v = check(case, parsed(status="ADVISE", plan_id="A"))
    assert v.result.decision is Decision.ACCEPTED
    assert v.delivered.plan_id == "A"
    assert v.delivered.expiry is not None
    assert v.delivered.expiry.isoformat() == "2026-12-11T06:00:00+08:00"


def test_audit_separates_admissibility_from_delivery_eligibility() -> None:
    case = _at("2026-12-11T06:00:00+08:00")
    ref = reference(case, UTILITY_INTENT)
    rows = audit_case(case, c2(), ref)
    by_plan = {r.plan_id: r for r in rows}
    assert {p: r.eligibility for p, r in by_plan.items()} == {
        "A": "EXPIRY_INELIGIBLE", "B": "EXPIRY_INELIGIBLE", "D": "EXPIRY_INELIGIBLE"
    }  # fmt: skip
    assert by_plan["A"].reference_acceptable_advise
    assert by_plan["A"].contract_admissible
    s = summarize(rows, cases=1)
    assert (s.acceptable_advise_plans, s.acceptable_advise_expiry_ineligible) == (1, 1)
    assert (s.admissible_plans, s.admissible_expiry_ineligible) == (3, 3)
    assert s.consistent_for_population is False


def test_audit_on_the_original_fixture_is_consistent() -> None:
    case = AdvisoryCase.model_validate_json(json.dumps(utility_case_json()))  # t = 05:00
    s = summarize(audit_case(case, c2(), reference(case, UTILITY_INTENT)), cases=1)
    assert (s.acceptable_advise_plans, s.acceptable_advise_delivery_eligible) == (1, 1)
    assert (s.admissible_plans, s.admissible_delivery_eligible) == (3, 3)
    assert (s.other_rejections, s.consistent_for_population) == (0, True)


def test_audit_requires_the_c2_reference_of_the_same_case() -> None:
    case = _at("2026-12-11T05:59:59+08:00")
    with pytest.raises(ValueError, match="C2 reference"):
        audit_case(case, c2(), reference(case, UTILITY_INTENT, "C1"))


@pytest.mark.parametrize(
    ("codes", "expected"),
    [
        ((), "DELIVERY_ELIGIBLE"),
        ((RejectionCode.OUTPUT_EXPIRED,), "EXPIRY_INELIGIBLE"),
        ((RejectionCode.EXPIRY_NOT_ESTABLISHED,), "EXPIRY_INELIGIBLE"),
        ((RejectionCode.OUTPUT_EXPIRED, RejectionCode.EXPIRY_NOT_ESTABLISHED), "EXPIRY_INELIGIBLE"),
        ((RejectionCode.PROHIBITED_CANDIDATE,), "OTHER_REJECTION"),
        ((RejectionCode.OUTPUT_EXPIRED, RejectionCode.SCOPE_NOT_PERMITTED), "OTHER_REJECTION"),
        ((RejectionCode.EVIDENCE_NOT_VALID,), "OTHER_REJECTION"),
    ],
)
def test_classification_separates_expiry_from_other_rejections(
    codes: tuple[RejectionCode, ...], expected: str
) -> None:
    """Hand-chosen code sets: only a pure expiry rejection is expiry-ineligible."""
    assert classify(codes) == expected
