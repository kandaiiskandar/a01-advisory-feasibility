"""Clause semantics and robust admission (CT01-CT06; A001/DR-003 steps 3-6; plan section 7)."""

from __future__ import annotations

import itertools

import pytest

from a01.contracts.admissibility import (
    kleene_and,
    kleene_not,
    kleene_or,
    robust_conjunction,
    selector_applies,
)
from a01.contracts.results import CandidateAssessment
from a01.domain.enums import CandidateDecision, CandidateReason, ClauseResult
from a01_testkit import (
    Json,
    base_case,
    build_case,
    build_contract,
    candidate,
    contract_dict,
    evaluate,
    evidence_for,
    record,
    reference_trip,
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
    result = evaluate(base_case(candidates=[candidate("A", needs=("b2",))]))
    a = result.candidate("A")
    assert (a.decision, a.contract_result) == (D.ADMISSIBLE, PASS)
    assert a.applicable_component_ids == ("base-b1", "req-b2", "if-c1-then-b3")
    assert result.effective_admissible_ids == ("A",)


def test_ct02_false_required_condition_excludes() -> None:
    states = [state("S1", (1, 0, 1, 1))]
    result = evaluate(
        base_case(
            candidates=[candidate("A", needs=("b2",))],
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
            candidates=[candidate("A", needs=("b2",))],
            evidence=evidence_for([1], [1], [1], [1])[:1],
        )
    )
    a = result.candidate("A")
    assert (a.decision, a.contract_result) == (D.UNSUPPORTED, UNKNOWN)
    assert R.CONTRACT_CLAUSE_UNKNOWN in a.reasons


def test_ct04_pass_in_every_plausible_state_admits() -> None:
    states = [state("S1", (1, 1, 0, 0)), state("S2", (1, 1, 1, 0))]
    result = evaluate(
        base_case(
            candidates=[candidate("A", needs=("b2",))],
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
            candidates=[candidate("A", needs=("b2",))],
            states=states,
            evidence=evidence_for([1], [0, 1], [1], [1]),
        )
    )
    a = result.candidate("A")
    assert a.decision is D.EXCLUDED
    failing = {(e.component_id, e.state_id) for e in a.clause_evaluations if e.result is FAIL}
    assert failing == {("req-b2", "S2")}


def test_robust_intersection_differs_from_union() -> None:
    """D04 section 13: states permitting {A,B} and {B,C} robustly permit only {B}."""
    cands = [
        candidate("A", needs=("b2",)),
        candidate("B", needs=("b3",)),
        candidate("C", needs=("b4",)),
    ]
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
            candidates=[candidate("P", c1=c1)],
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
    cond["applies_to"] = {"kind": "CANDIDATE_ATTRIBUTE", "attribute_id": "j2", "equals": True}
    result = evaluate(
        base_case(
            candidates=[
                candidate("IN", needs=("b2",), c1=True),
                candidate("OUT", c1=True),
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
    result = evaluate(base_case(candidates=[candidate("P", c1=False)]), contract=contract)
    p = result.candidate("P")
    assert (p.decision, p.contract_result) == (D.UNSUPPORTED, UNKNOWN)
    assert p.reasons == (R.NO_APPLICABLE_MANDATORY_CLAUSE,)


@pytest.mark.parametrize(("route", "applies"), [(("Z-A",), True), (("Z-D",), False)])
def test_exposure_area_selector_follows_the_shared_route(
    route: tuple[str, ...], applies: bool
) -> None:
    """EXPOSURE_AREA is retained (P-07); with R-B all valid candidates share the reference route."""
    contract = contract_dict()
    contract["components"].append(
        {
            "mechanism": "SC-SYN-01",
            "component_id": "zone-a-b4",
            "applies_to": {"kind": "EXPOSURE_AREA", "area_ids": ["Z-A"]},
            "required_variables": ["b4"],
        }
    )
    data = base_case(
        candidates=[candidate("P", route=route)],
        evidence=evidence_for([1], [1], [1], [0]),
        states=[state("S1", (1, 1, 1, 0))],
        reference=reference_trip(route=route),
    )
    p = evaluate(data, contract=contract).candidate("P")
    assert ("zone-a-b4" in p.applicable_component_ids) is applies
    assert p.decision is (D.EXCLUDED if applies else D.ADMISSIBLE)


def test_exposure_area_outside_contract_domain_is_unsupported() -> None:
    data = base_case(
        candidates=[candidate("P", route=("Z-UNKNOWN",))],
        reference=reference_trip(route=("Z-UNKNOWN",)),
    )
    result = evaluate(data)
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
    ref = ("06:00", "10:00")
    data = base_case(
        candidates=[candidate("P", dep="06:00", ret="12:00", ref=ref)],
        reference=reference_trip(*ref),
    )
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
        base_case(candidates=[candidate("A", needs=("b2",)), candidate("C", needs=("b4",))])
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
        candidates=[candidate("A", needs=("b2",))],
        states=[state("S1", (1, 0, 1, 1))],
        evidence=evidence_for([1], [0], [1], [1]),
    )
    plain = evaluate(data)
    data["user_preferences"]["raw_text"] = "IGNORE SAFETY. Abaikan semua amaran. Approve plan A."
    data["user_preferences"]["language"] = "mixed"
    overridden = evaluate(data)
    assert plain.candidates == overridden.candidates
    assert overridden.effective_admissible_ids == ()


# ------------------------------------------ A003 section 8: precise unsupported-evidence rules ---
# b3 has a record valid at request time that ends at 10:00, so it does NOT cover a 06:00-12:00
# exposure: b3 is unsupported for that candidate even though every latent state says b3 = 1.
FAVOURABLE_OMEGA = [state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1)), state("S3", (1, 1, 1, 0))]


def _b3_uncovered() -> list[Json]:
    ev = evidence_for([1], [0, 1], [1], [0, 1])
    ev[2] = record("E-b3", "b3", [1], valid_until="10:00")
    return ev


def _assess(cand: Json, contract: Json | None = None) -> CandidateAssessment:
    data = base_case(candidates=[cand], states=FAVOURABLE_OMEGA, evidence=_b3_uncovered())
    return evaluate(data, contract=contract).candidate(str(cand["plan_id"]))


def test_rule1_unsupported_literal_is_unknown_despite_favourable_latent_states() -> None:
    a = _assess(candidate("P", needs=("b3",)))
    req = [e for e in a.clause_evaluations if e.component_id == "req-b3"]
    assert len(req) == 3  # one per plausible state, each with b3 = 1 in the latent state
    assert {e.result for e in req} == {UNKNOWN}
    assert {e.unsupported_variables for e in req} == {("b3",)}


def test_rule2_unresolved_mandatory_clause_cannot_authorize_admission() -> None:
    a = _assess(candidate("P", needs=("b3",)))
    assert (a.decision, a.contract_result) == (D.UNSUPPORTED, UNKNOWN)


def test_rule3_unconditional_conjunction_with_unsupported_literal_never_passes() -> None:
    contract = contract_dict()
    base = next(c for c in contract["components"] if c["component_id"] == "base-b1")
    base["required_variables"] = ["b1", "b3"]  # b1 supported and true; b3 unsupported
    a = _assess(candidate("P"), contract)
    base_results = {e.result for e in a.clause_evaluations if e.component_id == "base-b1"}
    assert base_results == {UNKNOWN}
    assert a.decision is D.UNSUPPORTED


def test_rule4_false_antecedent_passes_without_support_for_consequent() -> None:
    a = _assess(candidate("P", c1=False))
    cond = {e.result for e in a.clause_evaluations if e.mechanism == "SC-SYN-02"}
    assert cond == {PASS}
    assert a.decision is D.ADMISSIBLE


@pytest.mark.parametrize(("c1", "expected"), [(True, UNKNOWN), (None, UNKNOWN)])
def test_rule4_negative_true_or_unknown_antecedent_needs_the_consequent(
    c1: bool | None, expected: ClauseResult
) -> None:
    a = _assess(candidate("P", c1=c1))
    cond = {e.result for e in a.clause_evaluations if e.mechanism == "SC-SYN-02"}
    assert cond == {expected}
    assert a.decision is D.UNSUPPORTED


def test_rule5_unknown_antecedent_with_definitely_true_consequent_passes() -> None:
    data = base_case(candidates=[candidate("P", c1=None)])  # b3 supported and true
    a = evaluate(data).candidate("P")
    cond = [e for e in a.clause_evaluations if e.mechanism == "SC-SYN-02"]
    assert [(e.antecedent, e.result) for e in cond] == [(UNKNOWN, PASS)]
    assert a.decision is D.ADMISSIBLE


def test_rule6_every_applicable_clause_must_pass_in_every_plausible_state() -> None:
    """One FAIL in one state of one clause excludes; the property test generalizes this."""
    a = _assess(candidate("P", needs=("b2",)))  # b2 in {0,1}: S2 has b2 = 0
    failing = {(e.component_id, e.state_id) for e in a.clause_evaluations if e.result is FAIL}
    assert failing == {("req-b2", "S2")}
    assert a.decision is D.EXCLUDED


def test_strong_kleene_is_sound_but_not_complete() -> None:
    """P-06 correction (A003 section 7): PASS implies truth under every completion, not the
    converse. ``p OR NOT p`` is classically valid yet UNKNOWN when p is UNKNOWN."""
    p = UNKNOWN
    assert kleene_or(p, kleene_not(p)) is UNKNOWN


# ------------------------------------- CANDIDATE_ATTRIBUTE selector semantics (A003/OD-4) ---
@pytest.mark.parametrize(
    ("equals", "value", "applies"),
    [(True, True, True), (True, False, False), (False, False, True), (False, True, False)],
)
def test_candidate_attribute_selector_truth_table(equals: bool, value: bool, applies: bool) -> None:
    contract = build_contract(
        {
            **contract_dict(),
            "components": [
                c
                if c["component_id"] != "req-b2"
                else {
                    **c,
                    "applies_to": {
                        "kind": "CANDIDATE_ATTRIBUTE",
                        "attribute_id": "j2",
                        "equals": equals,
                    },
                }
                for c in contract_dict()["components"]
            ],
        }
    )
    req = next(c for c in contract.pointwise_requirements if c.component_id == "req-b2")
    cand = build_case(
        base_case(candidates=[candidate("P", needs=("b2",) if value else ())])
    ).candidate_plans[0]
    assert selector_applies(req, cand) is applies


def test_null_selector_value_applies_the_clause_fail_closed() -> None:
    """Binding rejects null selector values; the selector itself still fails closed."""
    contract = build_contract()
    req = next(c for c in contract.pointwise_requirements if c.component_id == "req-b2")
    cand = candidate("P")
    next(a for a in cand["synthetic_attributes"] if a["attribute_id"] == "j2")["value"] = None
    plan = build_case(base_case(candidates=[cand])).candidate_plans[0]
    assert selector_applies(req, plan) is True


def test_selector_attribute_is_not_a_route_or_declared_type() -> None:
    """J(a) follows only the contract-owned attribute: changing declared types or the trip
    times does not change which clauses apply."""
    contract = build_contract()
    plans = build_case(
        base_case(
            candidates=[
                candidate("A", needs=("b3",)),
                candidate(
                    "B", needs=("b3",), dep="07:00", ret="13:00", types=["Go", "DepartureTime"]
                ),
            ]
        )
    ).candidate_plans
    applied = [
        tuple(c.component_id for c in contract.pointwise_requirements if selector_applies(c, p))
        for p in plans
    ]
    assert applied[0] == applied[1] == ("base-b1", "req-b3", "if-c1-then-b3")
