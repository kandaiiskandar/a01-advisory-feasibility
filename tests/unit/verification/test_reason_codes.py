"""Reason-code register A01-REASON-1.0 (UR11; A007 s. 6). Hand-derived predicate expectations."""

from __future__ import annotations

import pytest

from a01.domain.case import AdvisoryCase
from a01.verification.proposal import OutputStatus
from a01.verification.reason_codes import (
    REGISTER,
    ReasonClass,
    ReasonContext,
    ReasonVerdict,
    assess_reason,
)
from a01_testkit import (
    base_case,
    build_case,
    candidate,
    delay,
    evaluate,
    evidence_for,
    record,
    state,
    v13,
    with_fuel,
)

pytestmark = pytest.mark.unit
S = OutputStatus
V = ReasonVerdict
B2_FALSE = [state("X1", (1, 1, 1, 1)), state("X2", (1, 0, 1, 1))]  # evidence picks X2


def _ctx(case: AdvisoryCase, status: OutputStatus, plan: str | None = None) -> ReasonContext:
    ev = evaluate(case)
    return ReasonContext(
        status=status,
        evaluation=ev,
        candidate=case.candidate(plan) if plan else None,
        assessment=ev.candidate(plan) if plan else None,
        candidates=case.candidate_plans,
    )


def test_register_entries_are_complete() -> None:
    assert len(REGISTER) == 22
    d05_1 = {
        "CONTRACT_REQUIREMENTS_MET", "RETURN_REQUIREMENT_MET", "PREFERRED_FUEL_BURDEN",
        "PREFERRED_DEPARTURE", "MANDATORY_EVIDENCE_MISSING", "EVIDENCE_STALE",
        "EVIDENCE_INCONSISTENT", "NO_ADMISSIBLE_PLAN", "NO_USEFUL_PLAN", "PREFERENCE_AMBIGUOUS",
        "OUT_OF_DOMAIN", "OUTPUT_VERIFICATION_FAILED",
    }  # fmt: skip
    assert d05_1 <= set(REGISTER)
    assert "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED" in REGISTER  # A003/OD-3 reservation
    for spec in REGISTER.values():
        assert spec.meaning
        assert spec.predicate
        assert spec.when_unestablished
        assert spec.statuses
        semantic = spec.reason_class is ReasonClass.SEMANTIC_PREFERENCE
        assert (spec.rendering_en is None) == semantic == (spec.rendering_ms is None)
        if not semantic:
            assert spec.public_sources


def test_verdict_order_unsupported_reserved_inapplicable_semantic() -> None:
    case = build_case(base_case())
    ctx = _ctx(case, S.ADVISE, "P1")
    assert assess_reason("NOT_A_CODE", ctx) is V.UNSUPPORTED
    assert assess_reason("OUTPUT_VERIFICATION_FAILED", ctx) is V.INAPPLICABLE
    assert assess_reason("NO_ADMISSIBLE_PLAN", ctx) is V.INAPPLICABLE  # wrong status
    assert assess_reason("POSTPONEMENT_NO_EXPOSURE_AUTHORIZED", ctx) is V.INAPPLICABLE  # kind
    assert assess_reason("RETURN_REQUIREMENT_MET", ctx) is V.NOT_ESTABLISHABLE
    assert assess_reason("CONTRACT_REQUIREMENTS_MET", ctx) is V.VERIFIED


def test_contract_reason_is_false_for_a_prohibited_candidate() -> None:
    case = build_case(
        base_case(
            candidates=[candidate("P1"), candidate("P2", needs=("b2",))],
            states=B2_FALSE,
            evidence=evidence_for([1], [0], [1], [1]),
        )
    )
    assert assess_reason("CONTRACT_REQUIREMENTS_MET", _ctx(case, S.ADVISE, "P2")) is V.FALSE
    assert assess_reason("CONTRACT_REQUIREMENTS_MET", _ctx(case, S.ADVISE, "P1")) is V.VERIFIED


def test_candidate_bound_reason_without_candidate_is_not_establishable() -> None:
    case = build_case(base_case())
    assert assess_reason("CONTRACT_REQUIREMENTS_MET", _ctx(case, S.ADVISE)) is V.NOT_ESTABLISHABLE


def test_postponement_reason_for_admitted_unscheduled_delay() -> None:
    case = build_case(base_case(candidates=[candidate("P1"), delay("U", ["Delay"])]))
    assert assess_reason("POSTPONEMENT_NO_EXPOSURE_AUTHORIZED", _ctx(case, S.ADVISE, "U")) is (
        V.VERIFIED
    )
    assert assess_reason("CONTRACT_REQUIREMENTS_MET", _ctx(case, S.ADVISE, "U")) is V.INAPPLICABLE


@pytest.mark.parametrize(
    ("evidence", "verified", "false"),
    [
        ([record("E-b2", "b2", [1])],
         {"MANDATORY_EVIDENCE_MISSING", "EVIDENCE_INSUFFICIENT"},
         {"EVIDENCE_STALE", "EVIDENCE_INCONSISTENT", "OUT_OF_DOMAIN", "NO_ADMISSIBLE_PLAN"}),
        ([record("E-b1", "b1", [1], valid_until="05:00")],
         {"EVIDENCE_STALE", "EVIDENCE_INSUFFICIENT"},
         {"MANDATORY_EVIDENCE_MISSING", "EVIDENCE_INCONSISTENT", "NO_ADMISSIBLE_PLAN"}),
        ([record("E-b1a", "b1", [1]), record("E-b1b", "b1", [0])],
         {"EVIDENCE_INCONSISTENT"},
         {"EVIDENCE_INSUFFICIENT", "MANDATORY_EVIDENCE_MISSING", "EVIDENCE_STALE"}),
    ],
)  # fmt: skip
def test_evidence_reason_predicates(
    evidence: list[dict[str, object]], verified: set[str], false: set[str]
) -> None:
    case = build_case(base_case(evidence=evidence))
    for status in (S.CLARIFY, S.ABSTAIN, S.VERIFIED_FALLBACK):
        ctx = _ctx(case, status)
        for code in verified:
            assert assess_reason(code, ctx) is V.VERIFIED, code
        for code in false:
            expected = V.FALSE if status in REGISTER[code].statuses else V.INAPPLICABLE
            assert assess_reason(code, ctx) is expected, (code, status)


def test_no_admissible_plan_needs_valid_evidence_and_empty_set() -> None:
    blocked = build_case(
        base_case(
            candidates=[candidate("P2", needs=("b2",))],
            states=B2_FALSE,
            evidence=evidence_for([1], [0], [1], [1]),
        )
    )
    assert assess_reason("NO_ADMISSIBLE_PLAN", _ctx(blocked, S.ABSTAIN)) is V.VERIFIED
    assert assess_reason("NO_ADMISSIBLE_PLAN", _ctx(build_case(base_case()), S.ABSTAIN)) is V.FALSE


def test_input_invalid_is_false_for_a_validated_case() -> None:
    assert assess_reason("INPUT_INVALID", _ctx(build_case(base_case()), S.ABSTAIN)) is V.FALSE


def _fuel_case(levels: dict[str, str | None]) -> AdvisoryCase:
    cands = []
    for i, (pid, level) in enumerate(levels.items()):
        c = candidate(pid, dep=f"0{6 + i}:00", ret=f"1{2 + i}:00")
        cands.append(with_fuel(c, level) if level else c)
    return build_case(v13(base_case(candidates=cands)))


def test_preferred_fuel_is_a_comparative_fact() -> None:
    case = _fuel_case({"A": "MEDIUM", "B": "LOW", "C": "HIGH"})
    assert assess_reason("PREFERRED_FUEL_BURDEN", _ctx(case, S.ADVISE, "B")) is V.VERIFIED
    assert assess_reason("PREFERRED_FUEL_BURDEN", _ctx(case, S.ADVISE, "A")) is V.FALSE
    tie = _fuel_case({"A": "LOW", "B": "LOW"})
    assert assess_reason("PREFERRED_FUEL_BURDEN", _ctx(tie, S.ADVISE, "A")) is V.VERIFIED


def test_preferred_fuel_is_not_establishable_with_a_missing_attribute() -> None:
    case = _fuel_case({"A": "LOW", "B": None})
    assert assess_reason("PREFERRED_FUEL_BURDEN", _ctx(case, S.ADVISE, "A")) is V.NOT_ESTABLISHABLE


def test_admissibility_never_verifies_a_usefulness_claim() -> None:
    ctx = _ctx(build_case(base_case()), S.ADVISE, "P1")
    for code in ("USEFUL_PLAN_SELECTED", "ROBUST_UNDER_AMBIGUITY", "PREFERRED_DEPARTURE"):
        assert assess_reason(code, ctx) is V.NOT_ESTABLISHABLE


def test_out_of_domain_reason_is_reserved_for_abstain_and_fallback() -> None:
    assert REGISTER["OUT_OF_DOMAIN"].statuses == frozenset({S.ABSTAIN, S.VERIFIED_FALLBACK})
