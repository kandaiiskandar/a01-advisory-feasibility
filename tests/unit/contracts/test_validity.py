"""Evidence assessment (A001/DR-002, DR-004; plan section 5; CT03, CT07).

Explicit missing, stale and inconsistent handling; optional vs mandatory; half-open expiry
boundaries; precedence; preservation of every problem; no mapping of unavailable evidence to UNSAFE.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from a01.contracts.validity import classify_record, covers, is_valid_at
from a01.domain.enums import (
    CandidateDecision,
    EvidenceProblem,
    EvidenceRecordStatus,
    EvidenceValidity,
    SafetyState,
)
from a01_testkit import (
    base_case,
    build_case,
    build_contract,
    candidate,
    dt,
    evaluate,
    evidence_for,
    record,
)

pytestmark = pytest.mark.unit
S = EvidenceRecordStatus
P = EvidenceProblem
V = EvidenceValidity
US = timedelta(microseconds=1)


# ------------------------------------------------------------ half-open boundaries ----
def test_request_time_validity_is_half_open() -> None:
    rec = build_case(base_case()).evidence[0]  # valid [04:00, 20:00)
    assert is_valid_at(rec, dt("04:00"))
    assert is_valid_at(rec, dt("20:00") - US)
    assert not is_valid_at(rec, dt("20:00"))
    assert not is_valid_at(rec, dt("04:00") - US)


def test_exposure_coverage_is_half_open() -> None:
    rec = build_case(base_case()).evidence[0]  # valid [04:00, 20:00)
    assert covers(rec, dt("04:00"), dt("20:00"))  # both boundaries exactly
    assert not covers(rec, dt("04:00") - US, dt("12:00"))
    assert not covers(rec, dt("06:00"), dt("20:00") + US)


@pytest.mark.parametrize(
    ("at", "status", "problems"),
    [
        ("04:00", S.VALID, ()),  # exactly valid_from
        ("19:59", S.VALID, ()),
        ("20:00", S.STALE, (P.EXPIRED,)),  # exactly valid_until
        ("23:00", S.STALE, (P.EXPIRED,)),
        ("03:59", S.OUT_OF_DOMAIN, (P.NOT_YET_VALID,)),
    ],
)
def test_record_expiry_boundaries(at: str, status: S, problems: tuple[P, ...]) -> None:
    contract = build_contract()
    rec = build_case(base_case()).evidence[0]
    got = classify_record(rec, contract.variable("b1"), "OA-SYN-1", dt(at))
    assert got == (status, problems)


def test_expiry_end_to_end_with_injected_clock() -> None:
    case = build_case(base_case())  # request 05:00, evidence valid until 20:00
    just_before = evaluate(case, at=dt("20:00") - US)
    at_expiry = evaluate(case, at=dt("20:00"))
    assert just_before.evidence.validity is V.VALID
    assert just_before.effective_admissible_ids == ("P1",)
    assert at_expiry.evidence.validity is V.INSUFFICIENT  # mandatory b1 now STALE
    assert at_expiry.effective_admissible_ids == ()
    assert at_expiry.robust_admissible_ids is None


# ------------------------------------------------------------ record precedence ----
def test_record_precedence_preserves_every_problem() -> None:
    contract = build_contract()
    rec = build_case(
        base_case(
            evidence=[
                record(
                    "E1",
                    "b1",
                    [1],
                    quality_flag="REJECTED",
                    area_id="OA-OTHER",
                    valid_until="05:00",
                    unit="kn",
                )
            ]
        )
    ).evidence[0]
    status, problems = classify_record(rec, contract.variable("b1"), "OA-SYN-1", dt("05:00"))
    assert status is S.INVALID
    assert problems == (P.QUALITY_REJECTED, P.UNIT_MISMATCH, P.AREA_MISMATCH, P.EXPIRED)


@pytest.mark.parametrize(
    ("kwargs", "status", "problem"),
    [
        ({"quality_flag": "REJECTED"}, S.INVALID, P.QUALITY_REJECTED),
        ({"unit": "kn"}, S.INVALID, P.UNIT_MISMATCH),
        ({"area_id": "OA-OTHER"}, S.OUT_OF_DOMAIN, P.AREA_MISMATCH),
        ({"valid_until": "05:00", "valid_from": "03:00", "issued_at": "03:00"}, S.STALE, P.EXPIRED),
    ],
)
def test_single_record_problem(kwargs: dict[str, str], status: S, problem: P) -> None:
    ev = evidence_for([1], [1], [1], [1])
    ev[0] = record("E-b1", "b1", [1], **kwargs)
    result = evaluate(base_case(evidence=ev))
    assessed = next(r for r in result.evidence.records if r.evidence_id == "E-b1")
    assert (assessed.status, assessed.problems) == (status, (problem,))
    assert result.evidence.validity is V.INSUFFICIENT  # b1 is mandatory


def test_value_outside_domain_is_out_of_domain_not_schema_error() -> None:
    ev = evidence_for([1], [1], [1], [1])
    ev[1] = record("E-b2", "b2", [1, 2])
    result = evaluate(base_case(evidence=ev))
    assessed = next(r for r in result.evidence.records if r.evidence_id == "E-b2")
    assert (assessed.status, assessed.problems) == (S.OUT_OF_DOMAIN, (P.VALUE_OUTSIDE_DOMAIN,))


def test_unknown_variable_record_is_preserved_but_irrelevant() -> None:
    ev = [*evidence_for([1], [1], [1], [1]), record("E-x", "b99", [0])]
    result = evaluate(base_case(evidence=ev))
    assessed = next(r for r in result.evidence.records if r.evidence_id == "E-x")
    assert (assessed.status, assessed.problems) == (S.OUT_OF_DOMAIN, (P.UNKNOWN_VARIABLE,))
    assert result.evidence.validity is V.VALID
    assert result.effective_admissible_ids == ("P1",)


# ------------------------------------------------------------ mandatory vs optional ----
def test_missing_mandatory_evidence_is_insufficient_not_unsafe() -> None:
    ev = evidence_for([1], [1], [1], [1])[1:]  # drop b1
    result = evaluate(base_case(evidence=ev, governance="SAFE"))
    b1 = next(v for v in result.evidence.variables if v.variable_id == "b1")
    assert (b1.status, b1.problems) == (S.MISSING, (P.NO_RECORD,))
    assert result.evidence.validity is V.INSUFFICIENT
    assert P.MANDATORY_EVIDENCE_UNAVAILABLE in result.evidence.problems
    assert result.governance_state is SafetyState.SAFE  # never relabelled UNSAFE
    assert result.robust_admissible_ids is None  # undefined, not empty
    assert result.effective_admissible_ids == ()
    assert all(c.decision is CandidateDecision.BLOCKED_BY_EVIDENCE for c in result.candidates)


def test_stale_mandatory_evidence_is_insufficient() -> None:
    ev = evidence_for([1], [1], [1], [1])
    ev[0] = record("E-b1", "b1", [1], valid_from="03:00", valid_until="05:00", issued_at="03:00")
    result = evaluate(base_case(evidence=ev))
    b1 = next(v for v in result.evidence.variables if v.variable_id == "b1")
    assert b1.status is S.STALE
    assert result.evidence.validity is V.INSUFFICIENT


def test_missing_optional_evidence_does_not_invalidate_scenario() -> None:
    cands = [candidate("A", needs=("b2",)), candidate("C", needs=("b4",))]  # C requires b4
    ev = evidence_for([1], [1], [1], [1])[:3]  # drop optional b4
    result = evaluate(base_case(candidates=cands, evidence=ev))
    assert result.evidence.validity is V.VALID
    assert P.OPTIONAL_EVIDENCE_UNAVAILABLE in result.evidence.problems
    assert result.candidate("A").decision is CandidateDecision.ADMISSIBLE
    c = result.candidate("C")
    assert c.decision is CandidateDecision.UNSUPPORTED  # UNKNOWN, never filled with a value
    assert c.contract_result is not None
    assert c.contract_result.value == "UNKNOWN"


def test_stale_optional_evidence_does_not_invalidate_scenario() -> None:
    ev = evidence_for([1], [1], [1], [1])
    ev[3] = record("E-b4", "b4", [1], valid_from="03:00", valid_until="05:00", issued_at="03:00")
    result = evaluate(base_case(candidates=[candidate("C", needs=("b4",))], evidence=ev))
    assert result.evidence.validity is V.VALID
    assert result.candidate("C").decision is CandidateDecision.UNSUPPORTED


# ------------------------------------------------------------ inconsistency (CT07) ----
@pytest.mark.parametrize("variable", ["b1", "b2"])  # mandatory and optional (proposal P-03)
def test_conflicting_records_make_scenario_inconsistent(variable: str) -> None:
    ev = [*evidence_for([1], [1], [1], [1]), record(f"E-{variable}-2", variable, [0])]
    result = evaluate(base_case(evidence=ev))
    var = next(v for v in result.evidence.variables if v.variable_id == variable)
    assert var.status is S.INCONSISTENT
    assert P.CONFLICTING_VALUES in var.problems
    conflicting = [r for r in result.evidence.records if r.variable_id == variable]
    assert {r.status for r in conflicting} == {S.INCONSISTENT}
    assert result.evidence.validity is V.INCONSISTENT
    assert result.effective_admissible_ids == ()


def test_overlapping_records_are_consistent_and_intersected() -> None:
    ev = [*evidence_for([1], [0, 1], [1], [1]), record("E-b2-2", "b2", [1])]
    result = evaluate(base_case(evidence=ev))
    b2 = next(v for v in result.evidence.variables if v.variable_id == "b2")
    assert (b2.status, b2.constraint) == (S.VALID, (1,))
    assert set(b2.valid_evidence_ids) == {"E-b2", "E-b2-2"}


def test_variable_with_only_unusable_records_uses_precedence() -> None:
    ev = evidence_for([1], [1], [1], [1])
    ev[0] = record("E-b1", "b1", [1], valid_from="03:00", valid_until="05:00", issued_at="03:00")
    ev.append(record("E-b1-r", "b1", [1], quality_flag="REJECTED"))
    result = evaluate(base_case(evidence=ev))
    b1 = next(v for v in result.evidence.variables if v.variable_id == "b1")
    assert b1.status is S.INVALID  # INVALID > OUT_OF_DOMAIN > STALE
    assert {P.EXPIRED, P.QUALITY_REJECTED} <= set(b1.problems)


# ------------------------------------------------------------ applicability ----
def test_out_of_domain_context_takes_precedence_and_preserves_problems() -> None:
    data = base_case(evidence=evidence_for([1], [1], [1], [1])[1:])  # also missing mandatory b1
    data["operational_context"]["vessel_profile_id"] = "V-SYN-OTHER"
    data["reference_trip"]["vessel_profile_id"] = "V-SYN-OTHER"  # OD-8: must equal the context
    result = evaluate(data)
    assert result.evidence.validity is V.OUT_OF_DOMAIN
    assert P.VESSEL_PROFILE_NOT_APPLICABLE in result.evidence.problems
    assert P.MANDATORY_EVIDENCE_UNAVAILABLE in result.evidence.problems


def test_operating_area_outside_applicability() -> None:
    contract_data = build_contract().model_dump(mode="json")
    contract_data["area_ids"].append("OA-SYN-2")
    data = base_case(
        evidence=[{**r, "area_id": "OA-SYN-2"} for r in evidence_for([1], [1], [1], [1])]
    )
    data["operational_context"]["operating_area_id"] = "OA-SYN-2"
    data["reference_trip"]["operating_area_id"] = "OA-SYN-2"
    result = evaluate(data, contract=contract_data)
    assert result.evidence.validity is V.OUT_OF_DOMAIN
    assert result.evidence.problems[0] is P.OPERATING_AREA_NOT_APPLICABLE
