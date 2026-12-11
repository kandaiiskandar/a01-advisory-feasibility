"""Plausible-state sets X and X_a (plan section 6; CT06; A001/DR-003 step 2, DR-004)."""

from __future__ import annotations

import pytest

from a01.domain.enums import (
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceProblem,
    EvidenceValidity,
)
from a01_testkit import base_case, candidate, evaluate, evidence_for, record, state

pytestmark = pytest.mark.unit

OMEGA = [
    state("S1", (1, 1, 1, 1)),
    state("S2", (1, 0, 1, 1)),
    state("S3", (1, 1, 0, 1)),
    state("S4", (1, 0, 0, 0)),
]


def test_scenario_set_is_omega_filtered_by_valid_evidence() -> None:
    result = evaluate(base_case(states=OMEGA, evidence=evidence_for([1], [0, 1], [1], [0, 1])))
    assert result.evidence.plausible_state_ids == ("S1", "S2")


def test_unconstrained_evidence_keeps_all_of_omega() -> None:
    result = evaluate(base_case(states=OMEGA, evidence=evidence_for([1], [0, 1], [0, 1], [0, 1])))
    assert result.evidence.plausible_state_ids == ("S1", "S2", "S3", "S4")


def test_empty_plausible_state_set_never_admits() -> None:
    """CT06 negative control against all([]): X empty -> INCONSISTENT, nothing admitted."""
    states = [state("S1", (1, 1, 1, 1))]
    result = evaluate(base_case(states=states, evidence=evidence_for([1], [0], [1], [1])))
    assert result.evidence.validity is EvidenceValidity.INCONSISTENT
    assert EvidenceProblem.EMPTY_PLAUSIBLE_STATE_SET in result.evidence.problems
    assert result.evidence.plausible_state_ids is None
    assert result.robust_admissible_ids is None
    assert result.effective_admissible_ids == ()
    assert all(c.decision is CandidateDecision.BLOCKED_BY_EVIDENCE for c in result.candidates)


def test_request_time_validity_and_exposure_coverage_are_separate() -> None:
    """A001/DR-004: a record valid at request time but not covering the exposure."""
    ev = evidence_for([1], [1], [1], [1])
    ev[2] = record("E-b3", "b3", [1], valid_until="12:00")  # valid at 05:00, ends 12:00
    cands = [
        candidate("SHORT", area="Z-B", dep="06:00", ret="12:00"),  # covered: ret == valid_until
        candidate("LONG", area="Z-B", dep="06:00", ret="12:01"),  # not covered
    ]
    result = evaluate(base_case(candidates=cands, evidence=ev))
    assert result.evidence.validity is EvidenceValidity.VALID  # scenario-level check passes
    assert result.candidate("SHORT").decision is CandidateDecision.ADMISSIBLE
    long = result.candidate("LONG")
    assert long.decision is CandidateDecision.UNSUPPORTED
    assert long.contract_result is ClauseResult.UNKNOWN
    assert CandidateReason.VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE in long.reasons
    assert {e.unsupported_variables for e in long.clause_evaluations} >= {("b3",)}


def test_exposure_starting_exactly_at_valid_from_is_covered() -> None:
    data = base_case(
        candidates=[candidate("EDGE", area="Z-B", dep="05:00", ret="10:00")],
        evidence=[
            record("E-b1", "b1", [1], valid_from="05:00", issued_at="05:00"),
            record("E-b3", "b3", [1], valid_from="05:00", issued_at="05:00"),
        ],
    )
    data["operational_context"]["horizon_start"] = data["request_time"]
    result = evaluate(data)
    assert result.candidate("EDGE").decision is CandidateDecision.ADMISSIBLE


def test_candidate_set_contains_scenario_set() -> None:
    """X is a subset of X_a when a constraining record does not cover the candidate."""
    ev = evidence_for([1], [1], [1], [1])
    ev.append(record("E-b2-short", "b2", [1], valid_until="09:00"))
    ev[1] = record("E-b2", "b2", [0, 1])
    states = [state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1))]
    cand = candidate("P1", area="Z-D", dep="06:00", ret="12:00")
    result = evaluate(base_case(candidates=[cand], states=states, evidence=ev))
    x = set(result.evidence.plausible_state_ids or ())
    x_a = set(result.candidate("P1").plausible_state_ids or ())
    assert x == {"S1"}
    assert x_a == {"S1", "S2"}
    assert x <= x_a
