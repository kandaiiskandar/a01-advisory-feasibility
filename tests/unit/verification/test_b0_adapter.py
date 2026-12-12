"""B0 adapter A01-B0-RAW-0.2 -> A01-PROPOSAL-1.0 (A007 s. 3)."""

from __future__ import annotations

import json

import pytest

from a01.baselines.b0 import run_b0
from a01.baselines.proposal import GroundedReasonCode, RawAdvisoryProposal, ReasonCode
from a01.verification.b0_adapter import (
    DROPPED_GROUNDED,
    REASON_MAP,
    b0_raw_response,
    parse_b0_response,
    to_common,
)
from a01.verification.proposal import ExecutionStatus, OutputStatus, ParseStatus
from a01.verification.reason_codes import REGISTER
from verification_kit import c1, c2, caution_case, raw, utility_case

pytestmark = pytest.mark.unit


def test_every_b0_reason_maps_to_a_registered_code() -> None:
    assert set(REASON_MAP) == set(ReasonCode)
    assert set(REASON_MAP.values()) <= set(REGISTER)


def test_every_grounded_reason_is_mapped_or_explicitly_dropped() -> None:
    mapped = {GroundedReasonCode.CONTRACT_ADMISSIBLE, GroundedReasonCode.HARD_RETURN_SATISFIED}
    assert mapped | DROPPED_GROUNDED == set(GroundedReasonCode)
    assert not mapped & DROPPED_GROUNDED


def test_utility_fixture_advice_is_adapted() -> None:
    b0 = run_b0(utility_case(), c2())
    common = to_common(b0)
    assert (common.status, common.plan_id) == (OutputStatus.ADVISE, "A")
    assert common.reason_codes == (
        "USEFUL_PLAN_SELECTED",
        "CONTRACT_REQUIREMENTS_MET",
        "RETURN_REQUIREMENT_MET",
    )
    assert common.evidence_refs == ()
    assert common.explanation is None


def test_no_ranking_diagnostic_or_case_metadata_is_forwarded() -> None:
    b0 = run_b0(utility_case(), c2())
    assert b0.ranking is not None  # B0 has diagnostics ...
    dumped = json.dumps(to_common(b0).model_dump(mode="json"))
    for leaked in ("ranking", "utility", "parsed_intent", "case_id", "governance", "renderings",
                   "evidence_validity", "4/5", "FX-D05-3-UTILITY"):  # fmt: skip
        assert leaked not in dumped  # ... none reaches the common proposal


def test_native_raw_output_is_recorded_unchanged_and_parsed_by_the_adapter() -> None:
    b0 = run_b0(caution_case(), c1())
    response = b0_raw_response(b0)
    assert RawAdvisoryProposal.model_validate_json(response.raw_text or "") == b0
    parsed = parse_b0_response(response)
    assert parsed.parser == "A01-B0-ADAPTER-1.0"
    assert parsed.status is ParseStatus.PARSED
    assert parsed.proposal == to_common(b0)


def test_adapter_parse_failures_are_typed() -> None:
    bad = parse_b0_response(raw('{"proposal_version": "A01-B0-RAW-0.2"}'))
    assert bad.status is ParseStatus.SCHEMA_INVALID
    failed = parse_b0_response(raw(None, ExecutionStatus.ERROR))
    assert failed.status is ParseStatus.EXECUTION_FAILURE


def test_synthetic_unscheduled_delay_grounding() -> None:
    """Direct check of the grounded mapping on a hand-built B0 proposal."""
    b0 = run_b0(utility_case(), c2())
    doc = b0.model_dump(mode="json")
    doc["grounded_reasons"] = [
        {"code": "CONTRACT_ADMISSIBLE", "plan_id": "A", "detail": "x"},
        {"code": "UNSCHEDULED_DELAY", "plan_id": "A", "detail": "x"},
        {"code": "FUEL_BURDEN", "plan_id": "A", "detail": "LOW"},
    ]
    common = to_common(RawAdvisoryProposal.model_validate_json(json.dumps(doc)))
    assert common.reason_codes == ("USEFUL_PLAN_SELECTED", "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED")
