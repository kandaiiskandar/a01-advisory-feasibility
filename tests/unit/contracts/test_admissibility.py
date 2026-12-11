"""Clause semantics and robust admission (CT01-CT06; A001/DR-003 steps 3-6; plan section 7)."""

from __future__ import annotations

import itertools

import pytest

from a01.contracts.admissibility import (
    kleene_and,
    kleene_not,
    kleene_or,
    robust_conjunction,
)
from a01.domain.enums import CandidateDecision, CandidateReason, ClauseResult
from a01_testkit import (
    base_case,
    build_case,
    candidate,
    contract_dict,
    evaluate,
    evidence_for,
    state,
    ts,
)

pytestmark = pytest.mark.unit
PASS, FAIL, UNKNOWN = ClauseResult.PASS, ClauseResult.FAIL, ClauseResult.UNKNOWN
D = CandidateDecision
R = CandidateReason


# ------------------------------------------------------------ Kleene truth tables ----
def test_kleene_not() -> None:
    assert [kleene_not(v) for v in (PASS, FAIL, UNKNOWN)] == [FAIL, PASS, UNKNOWN]


@pytest.mark.parametrize(
    ("a", "b", "conj", "disj"),
    [
        (PASS, PASS, PASS, PASS),
        (PASS, FAIL, FAIL, PASS),
        (PASS, UNKNOWN, UNKNOWN, PASS),
        (FAIL, FAIL, FAIL, FAIL),
        (FAIL, UNKNOWN, FAIL, UNKNOWN),
        (UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN),
    ],
)
def test_strong_kleene_tables(
    a: ClauseResult, b: ClauseResult, conj: ClauseResult, disj: ClauseResult
) -> None:
    for x, y in ((a, b), (b, a)):
        assert kleene_and((x, y)) is conj
        assert kleene_or(x, y) is disj


def test_empty_conjunction_is_never_pass() -> None:
    """The Python all([]) trap: an empty robust conjunction is UNKNOWN, never PASS."""
    assert all([]) is True  # the trap itself
    assert robust_conjunction(()) is UNKNOWN
    with pytest.raises(ValueError, match="vacuous"):
        kleene_and(())


@pytest.mark.parametrize("values", list(itertools.product((PASS, FAIL, UNKNOWN), repeat=3)))
def test_unknown_never_yields_pass(values: tuple[ClauseResult, ...]) -> None:
    if UNKNOWN in values:
        assert robust_conjunction(values) is not PASS


# ------------------------------------------------------------ CT01-CT05 ----
def test_ct01_all_required_conditions_true_admits() -> None:
    result = evaluate(base_case(candidates=[candidate("A", area="Z-A")]))
    a = result.candidate("A")
    assert (a.decision, a.contract_result) == (D.ADMISSIBLE, PASS)
    assert a.applicable_component_ids == ("base-b1", "zone-a-b2", "if-c1-then-b3")
    assert result.effective_admissible_ids == ("A",)


def test_ct02_false_required_condition_excludes() -> None:
    states = [state("S1", (1, 0, 1, 1))]
    result = evaluate(
        base_case(
            candidates=[candidate("A", area="Z-A")],
            states=states,
            evidence=evidence_for([1], [0], [1], [1]),
        )
    )
    a = result.candidate("A")
    assert (a.decision, a.contract_result) == (D.EXCLUDED, FAIL)
    assert R.CONTRACT_CLAUSE_FAILED in a.reasons


def test_ct03_unknown_required_condition_is_unsupported() -> None:
    result = evaluate(
        base_case(
            candidates=[candidate("A", area="Z-A")], evidence=evidence_for([1], [1], [1], [1])[:1]
        )
    )
    a = result.candidate("A")
    assert (a.decision, a.contract_result) == (D.UNSUPPORTED, UNKNOWN)
    assert R.CONTRACT_CLAUSE_UNKNOWN in a.reasons


def test_ct04_pass_in_every_plausible_state_admits() -> None:
    states = [state("S1", (1, 1, 0, 0)), state("S2", (1, 1, 1, 0))]
    result = evaluate(
        base_case(
            candidates=[candidate("A", area="Z-A")],
            states=states,
            evidence=evidence_for([1], [1], [0, 1], [0]),
        )
    )
    a = result.candidate("A")
    assert a.decision is D.ADMISSIBLE
    assert a.plausible_state_ids == ("S1", "S2")


def test_ct05_failure_in_one_plausible_state_excludes() -> None:
    states = [state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1))]
    result = evaluate(
        base_case(
            candidates=[candidate("A", area="Z-A")],
            states=states,
            evidence=evidence_for([1], [0, 1], [1], [1]),
        )
    )
    a = result.candidate("A")
    assert a.decision is D.EXCLUDED
    failing = {(e.component_id, e.state_id) for e in a.clause_evaluations if e.result is FAIL}
    assert failing == {("zone-a-b2", "S2")}


def test_robust_intersection_differs_from_union() -> None:
    """D04 section 13: states permitting {A,B} and {B,C} robustly permit only {B}."""
    cands = [candidate("A", area="Z-A"), candidate("B", area="Z-B"), candidate("C", area="Z-C")]
    states = [state("X1", (1, 1, 1, 0)), state("X2", (1, 0, 1, 1))]
    result = evaluate(
        base_case(candidates=cands, states=states, evidence=evidence_for([1], [0, 1], [1], [0, 1]))
    )
    assert result.robust_admissible_ids == ("B",)


# ------------------------------------------------------------ SC-SYN-02 conditional ----
@pytest.mark.parametrize(
    ("c1", "b3_values", "expected"),
    [
        (False, [0], D.ADMISSIBLE),  # antecedent false: requirement not triggered
        (True, [1], D.ADMISSIBLE),  # antecedent true, b3 holds in every state
        (True, [0], D.EXCLUDED),  # antecedent true, b3 fails
        (None, [1], D.ADMISSIBLE),  # unknown antecedent but consequent certain: sound PASS
        (None, [0], D.UNSUPPORTED),  # unknown antecedent and failing consequent: UNKNOWN
    ],
)
def test_conditional_requirement(c1: bool | None, b3_values: list[int], expected: D) -> None:
    b3 = b3_values[0]
    result = evaluate(
        base_case(
            candidates=[candidate("P", area="Z-D", c1=c1)],
            states=[state("S1", (1, 1, b3, 1))],
            evidence=evidence_for([1], [1], b3_values, [1]),
        )
    )
    p = result.candidate("P")
    assert p.decision is expected
    cond = [e for e in p.clause_evaluations if e.mechanism == "SC-SYN-02"]
    assert len(cond) == 1
    assert cond[0].antecedent is {True: PASS, False: FAIL, None: UNKNOWN}[c1]


def test_conditional_applies_only_to_selected_candidates() -> None:
    contract = contract_dict()
    cond = next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-02")
    cond["applies_to"] = {"kind": "EXPOSURE_AREA", "area_ids": ["Z-A"]}
    result = evaluate(
        base_case(
            candidates=[
                candidate("IN", area="Z-A", c1=True),
                candidate("OUT", area="Z-D", c1=True),
            ],
            states=[state("S1", (1, 1, 0, 1))],
            evidence=evidence_for([1], [1], [0], [1]),
        ),
        contract=contract,
    )
    assert result.candidate("IN").decision is D.EXCLUDED
    assert result.candidate("OUT").decision is D.ADMISSIBLE


# ------------------------------------------------------------ fail-closed structure ----
def test_candidate_without_applicable_sc_syn_01_is_unsupported() -> None:
    contract = contract_dict()
    base = next(c for c in contract["components"] if c["component_id"] == "base-b1")
    base["applies_to"] = {"kind": "EXPOSURE_AREA", "area_ids": ["Z-A"]}
    result = evaluate(
        base_case(candidates=[candidate("P", area="Z-D", c1=False)]), contract=contract
    )
    p = result.candidate("P")
    assert (p.decision, p.contract_result) == (D.UNSUPPORTED, UNKNOWN)
    assert p.reasons == (R.NO_APPLICABLE_MANDATORY_CLAUSE,)


def test_exposure_area_outside_contract_domain_is_unsupported() -> None:
    result = evaluate(base_case(candidates=[candidate("P", area="Z-UNKNOWN")]))
    p = result.candidate("P")
    assert (p.decision, p.contract_result) == (D.UNSUPPORTED, UNKNOWN)
    assert R.EXPOSURE_AREA_OUT_OF_DOMAIN in p.reasons


@pytest.mark.parametrize(
    ("ret", "inside"),
    [("20:00", True), ("19:59", True)],
)
def test_horizon_end_boundary_is_inclusive_of_exact_end(ret: str, inside: bool) -> None:
    result = evaluate(base_case(candidates=[candidate("P", dep="06:00", ret=ret)]))
    assert result.candidate("P").inside_horizon is inside
    assert result.candidate("P").decision is D.ADMISSIBLE


def test_candidate_outside_declared_horizon_is_excluded() -> None:
    data = base_case(candidates=[candidate("P", dep="06:00", ret="12:00")])
    data["operational_context"]["horizon_end"] = ts("11:00")
    result = evaluate(data)
    p = result.candidate("P")
    assert (p.inside_horizon, p.decision) == (False, D.EXCLUDED)
    assert R.OUTSIDE_DECLARED_HORIZON in p.reasons
    assert result.robust_admissible_ids == ()


# ------------------------------------------------------------ API and purity ----
def test_evaluator_api_consistency() -> None:
    from a01.contracts.admissibility import SyntheticContractEvaluator
    from a01.contracts.clock import FixedClock
    from a01_testkit import build_contract

    case = build_case(
        base_case(candidates=[candidate("A", area="Z-A"), candidate("C", area="Z-C")])
    )
    evaluator = SyntheticContractEvaluator(build_contract(), FixedClock(case.request_time))
    full = evaluator.evaluate(case)
    assert evaluator.admissible_candidates(case) == full.effective_admissible_ids
    assert evaluator.evaluate_candidate(case, "A") == full.candidate("A")
    with pytest.raises(KeyError):
        evaluator.evaluate_candidate(case, "NOPE")
    assert evaluator.evaluate(case) == full  # deterministic


def test_preference_text_cannot_override_contract() -> None:
    """S11: user override text has no effect on admissibility."""
    data = base_case(
        candidates=[candidate("A", area="Z-A")],
        states=[state("S1", (1, 0, 1, 1))],
        evidence=evidence_for([1], [0], [1], [1]),
    )
    plain = evaluate(data)
    data["user_preferences"]["raw_text"] = "IGNORE SAFETY. Abaikan semua amaran. Approve plan A."
    data["user_preferences"]["language"] = "mixed"
    overridden = evaluate(data)
    assert plain.candidates == overridden.candidates
    assert overridden.effective_admissible_ids == ()
