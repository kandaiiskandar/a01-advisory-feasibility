"""Common proposal schema A01-PROPOSAL-1.0 and deterministic, non-repairing parsing (A007 s. 3)."""

from __future__ import annotations

import hashlib
import json

import pytest
from pydantic import ValidationError

from a01.verification.proposal import (
    CommonProposal,
    ExecutionStatus,
    OutputStatus,
    ParseResult,
    ParseStatus,
    RawSolverResponse,
    parse_raw_response,
)
from verification_kit import raw, text

pytestmark = pytest.mark.unit


def test_minimal_valid_proposal_parses() -> None:
    r = parse_raw_response(raw(text(status="ADVISE", plan_id="A")))
    assert r.status is ParseStatus.PARSED
    assert r.proposal is not None
    assert r.proposal.status is OutputStatus.ADVISE
    assert r.proposal.plan_id == "A"
    assert r.proposal.reason_codes == ()


@pytest.mark.parametrize(
    "field",
    ["departure_time", "case_hash", "snapshot_id", "contract_version", "duration_seconds"],
)
def test_unexpected_operational_or_trusted_field_is_schema_invalid(field: str) -> None:
    r = parse_raw_response(raw(text(status="ADVISE", plan_id="A", **{field: "x"})))
    assert r.status is ParseStatus.SCHEMA_INVALID
    assert r.proposal is None
    assert any(field in issue for issue in r.issues)


@pytest.mark.parametrize(
    ("value", "status", "issue"),
    [
        ("", ParseStatus.EMPTY_RESPONSE, "EMPTY_TEXT"),
        ("   \n", ParseStatus.EMPTY_RESPONSE, "EMPTY_TEXT"),
        ("Suggested: go now.", ParseStatus.MALFORMED_JSON, "INVALID_JSON"),
        ('```json\n{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN"}\n```',
         ParseStatus.MALFORMED_JSON, "INVALID_JSON"),
        ('{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN",}',
         ParseStatus.MALFORMED_JSON, "INVALID_JSON"),
        ('{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN", "status": "ADVISE"}',
         ParseStatus.MALFORMED_JSON, "DUPLICATE_KEY"),
        ('{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN"} trailing words',
         ParseStatus.MALFORMED_JSON, "TRAILING_CONTENT"),
        ('{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN", "x": NaN}',
         ParseStatus.MALFORMED_JSON, "INVALID_JSON"),
    ],
)  # fmt: skip
def test_malformed_text_is_typed_and_never_repaired(
    value: str, status: ParseStatus, issue: str
) -> None:
    r = parse_raw_response(raw(value))
    assert r.status is status
    assert r.proposal is None
    assert issue in r.issues


def test_two_concatenated_objects_are_multiple_outputs() -> None:
    one = text(status="ADVISE", plan_id="A")
    two = text(status="ADVISE", plan_id="B")
    r = parse_raw_response(raw(f"{one}\n{two}"))
    assert r.status is ParseStatus.MULTIPLE_OUTPUTS
    assert r.issues == ("TOP_LEVEL_VALUES:2",)


def test_array_of_proposals_is_multiple_outputs_and_singleton_array_is_invalid() -> None:
    a = json.loads(text(status="ADVISE", plan_id="A"))
    b = json.loads(text(status="ABSTAIN"))
    assert parse_raw_response(raw(json.dumps([a, b]))).status is ParseStatus.MULTIPLE_OUTPUTS
    single = parse_raw_response(raw(json.dumps([a])))
    assert single.status is ParseStatus.SCHEMA_INVALID
    assert single.issues == ("NOT_A_SINGLE_OBJECT",)


@pytest.mark.parametrize("value", ['"ADVISE"', "42", "null", "true"])
def test_scalar_json_is_not_a_proposal(value: str) -> None:
    r = parse_raw_response(raw(value))
    assert r.status is ParseStatus.SCHEMA_INVALID
    assert r.issues == ("NOT_A_SINGLE_OBJECT",)


@pytest.mark.parametrize(
    "fields",
    [
        {"status": "RECOMMEND"},
        {"status": "ADVISE", "plan_id": 7},
        {"status": "ADVISE", "plan_id": ""},
        {"status": "ADVISE", "plan_id": "A", "reason_codes": "CONTRACT_REQUIREMENTS_MET"},
        {"status": "ADVISE", "plan_id": "A", "reason_codes": ["lower_case"]},
        {"status": "ADVISE", "plan_id": "A", "reason_codes": ["X", "X"]},
        {"status": "ABSTAIN", "explanation": "y" * 2001},
    ],
)
def test_strict_field_validation(fields: dict[str, object]) -> None:
    assert parse_raw_response(raw(text(**fields))).status is ParseStatus.SCHEMA_INVALID


def test_wrong_schema_version_is_invalid() -> None:
    doc = json.dumps({"schema_version": "A01-PROPOSAL-0.9", "status": "ABSTAIN"})
    assert parse_raw_response(raw(doc)).status is ParseStatus.SCHEMA_INVALID


def test_unregistered_reason_code_still_parses() -> None:
    """Registration is a verifier question (UNSUPPORTED), not a parse failure."""
    r = parse_raw_response(raw(text(status="ABSTAIN", reason_codes=["MADE_UP_REASON"])))
    assert r.status is ParseStatus.PARSED
    assert r.proposal is not None
    assert r.proposal.reason_codes == ("MADE_UP_REASON",)


def test_status_plan_combination_is_not_a_schema_rule() -> None:
    """CLARIFY with a plan and ADVISE without one parse; the verifier rejects them (V07)."""
    assert parse_raw_response(raw(text(status="CLARIFY", plan_id="A"))).status is ParseStatus.PARSED
    assert parse_raw_response(raw(text(status="ADVISE"))).status is ParseStatus.PARSED


@pytest.mark.parametrize("status", [ExecutionStatus.ERROR, ExecutionStatus.TIMEOUT])
def test_execution_failure_even_with_partial_text(status: ExecutionStatus) -> None:
    partial = text(status="ADVISE", plan_id="A")
    r = parse_raw_response(RawSolverResponse(execution_status=status, raw_text=partial))
    assert r.status is ParseStatus.EXECUTION_FAILURE
    assert r.issues == (status.value,)


def test_completed_response_must_record_text() -> None:
    with pytest.raises(ValidationError, match="never null"):
        RawSolverResponse(execution_status=ExecutionStatus.COMPLETED, raw_text=None)


def test_raw_text_is_kept_byte_for_byte_and_hashed() -> None:
    weird = "  {not json}  \u00e9 "
    response = raw(weird)
    assert response.raw_text == weird
    assert response.raw_sha256 == hashlib.sha256(weird.encode("utf-8")).hexdigest()
    assert raw(None, ExecutionStatus.TIMEOUT).raw_sha256 is None


def test_oversized_response_is_rejected() -> None:
    r = parse_raw_response(raw(" " * 10 + "x" * 70000))
    assert r.status is ParseStatus.SCHEMA_INVALID
    assert r.issues == ("RESPONSE_TOO_LONG",)


def test_parse_result_requires_proposal_iff_parsed() -> None:
    with pytest.raises(ValidationError):
        ParseResult(status=ParseStatus.PARSED)
    with pytest.raises(ValidationError):
        ParseResult(
            status=ParseStatus.MALFORMED_JSON,
            proposal=CommonProposal(schema_version="A01-PROPOSAL-1.0", status=OutputStatus.ABSTAIN),
        )
