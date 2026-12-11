"""Property tests (Hypothesis, deterministic profile) for the synthetic contract evaluator.

Properties (D05 Pass 2 "Integrity and invariants"; plan section 8):
  P1 monotonicity: nonempty X1 subset of X2, fixed contract  =>  As(X2) subset of As(X1)
  P2 scope nesting: effective C under C2 subset of C1 subset of C0 for the same case
  P3 permutation invariance of candidates, evidence and state order
  P4 an empty plausible-state set never admits anything
  P5 X subset of X_a for every candidate
  P6 soundness re-check: every admitted candidate passes every applicable clause in every state
  P7 determinism
  P8 robust admission over X equals the intersection of admissions over singletons {x}
     (direct characterization of As = {a : for all x in X, S(x,a) = 1}; D04 section 13)
Random cases are ARTIFICIAL synthetic fixtures only.
"""

from __future__ import annotations

import itertools
from typing import Any

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from a01.domain.enums import CandidateDecision, ClauseResult, EvidenceValidity
from a01_testkit import Json, base_case, candidate, contract_dict, evaluate, record, state

pytestmark = pytest.mark.property

ALL_STATES = list(itertools.product((0, 1), repeat=4))
AREAS = ["Z-A", "Z-B", "Z-C", "Z-D"]
TYPE_SETS = [["Go"], ["Delay"], ["Go", "DepartureTime"], ["Duration"], ["Go", "Delay"]]


@st.composite
def candidates_st(draw: st.DrawFn) -> list[Json]:
    n = draw(st.integers(1, 4))
    out = []
    for i in range(n):
        out.append(
            candidate(
                f"P{i}",
                area=draw(st.sampled_from(AREAS)),
                ret=draw(st.sampled_from(["10:00", "12:00", "16:00"])),
                types=draw(st.sampled_from(TYPE_SETS)),
                c1=draw(st.sampled_from([False, True, None])),
            )
        )
    return out


# Biased toward uncertain records: robust evaluation only matters when values are uncertain.
value_sets = st.sampled_from([[0, 1], [0, 1], [1], [0]])


@st.composite
def evidence_st(draw: st.DrawFn) -> list[Json]:
    ev = []
    for v in ("b1", "b2", "b3", "b4"):
        if v != "b1" and draw(st.booleans()) and draw(st.booleans()):
            continue  # optional variable sometimes missing
        until = draw(st.sampled_from(["12:00", "20:00"]))
        ev.append(record(f"E-{v}", v, draw(value_sets), valid_until=until))
    return ev


def _states_json(bits_list: list[tuple[int, ...]]) -> list[Json]:
    return [state(f"S{''.join(map(str, b))}", (b[0], b[1], b[2], b[3])) for b in bits_list]


@st.composite
def nested_omegas(draw: st.DrawFn) -> tuple[list[Json], list[Json]]:
    big = draw(st.lists(st.sampled_from(ALL_STATES), min_size=1, max_size=8, unique=True))
    small = draw(st.lists(st.sampled_from(big), min_size=1, max_size=len(big), unique=True))
    return _states_json(small), _states_json(big)


def _with_policy(policy: str) -> Json:
    contract = contract_dict()
    next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"] = policy
    return contract


@given(candidates_st(), evidence_st(), nested_omegas(), st.sampled_from(["SAFE", "CAUTION"]))
def test_p1_robust_admissibility_is_monotone_under_nested_uncertainty(
    cands: list[Json],
    ev: list[Json],
    omegas: tuple[list[Json], list[Json]],
    governance: str,
) -> None:
    small, big = omegas
    r_small = evaluate(
        base_case(candidates=cands, states=small, evidence=ev, governance=governance)
    )
    r_big = evaluate(base_case(candidates=cands, states=big, evidence=ev, governance=governance))
    # Restrict to nonempty X1 (X1 subset of X2, so X2 is then nonempty too).
    assume(r_small.evidence.validity is EvidenceValidity.VALID)
    assert r_big.evidence.validity is EvidenceValidity.VALID
    assert set(r_small.evidence.plausible_state_ids or ()) <= set(
        r_big.evidence.plausible_state_ids or ()
    )
    assert set(r_big.robust_admissible_ids or ()) <= set(r_small.robust_admissible_ids or ())
    assert set(r_big.effective_admissible_ids) <= set(r_small.effective_admissible_ids)


@given(candidates_st(), evidence_st(), st.sampled_from(["SAFE", "CAUTION", "UNSAFE"]))
def test_p2_effective_sets_nest_across_policies(
    cands: list[Json], ev: list[Json], governance: str
) -> None:
    data = base_case(candidates=cands, evidence=ev, governance=governance)
    c0, c1, c2, c3 = (evaluate(data, contract=_with_policy(p)) for p in ("C0", "C1", "C2", "C3"))
    assert set(c2.effective_admissible_ids) <= set(c1.effective_admissible_ids)
    assert set(c1.effective_admissible_ids) <= set(c0.effective_admissible_ids)
    assert c1.effective_admissible_ids == c3.effective_admissible_ids
    assert c0.robust_admissible_ids == c2.robust_admissible_ids  # scope never alters As


@given(candidates_st(), evidence_st(), nested_omegas(), st.randoms(use_true_random=False))
def test_p3_permutation_invariance(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]], rnd: Any
) -> None:
    _, states = omegas
    original = evaluate(base_case(candidates=cands, states=states, evidence=ev))
    shuffled = [list(x) for x in (cands, states, ev)]
    for seq in shuffled:
        rnd.shuffle(seq)
    permuted = evaluate(base_case(candidates=shuffled[0], states=shuffled[1], evidence=shuffled[2]))
    assert permuted.candidates == original.candidates
    assert permuted.robust_admissible_ids == original.robust_admissible_ids
    assert permuted.effective_admissible_ids == original.effective_admissible_ids
    assert permuted.evidence.validity is original.evidence.validity


@given(candidates_st(), st.lists(st.sampled_from(ALL_STATES), min_size=1, max_size=6, unique=True))
def test_p4_empty_plausible_state_set_never_admits(
    cands: list[Json], bits: list[tuple[int, int, int, int]]
) -> None:
    # Evidence pins b1..b4 to a vector that is NOT in Omega, so X is empty.
    missing = [b for b in ALL_STATES if b not in bits]
    assume(missing)
    target = missing[0]
    ev = [record(f"E-b{i + 1}", f"b{i + 1}", [v]) for i, v in enumerate(target)]
    states = [state(f"S{i}", b) for i, b in enumerate(bits)]
    result = evaluate(base_case(candidates=cands, states=states, evidence=ev))
    assert result.evidence.validity is EvidenceValidity.INCONSISTENT
    assert result.effective_admissible_ids == ()
    assert result.robust_admissible_ids is None


@given(candidates_st(), evidence_st(), nested_omegas())
def test_p5_scenario_set_is_subset_of_every_candidate_set(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]]
) -> None:
    result = evaluate(base_case(candidates=cands, states=omegas[1], evidence=ev))
    assume(result.evidence.validity is EvidenceValidity.VALID)
    x = set(result.evidence.plausible_state_ids or ())
    assert x
    for assessment in result.candidates:
        assert x <= set(assessment.plausible_state_ids or ())


@given(candidates_st(), evidence_st(), nested_omegas(), st.sampled_from(["SAFE", "CAUTION"]))
def test_p6_every_admitted_candidate_passes_everywhere(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]], governance: str
) -> None:
    result = evaluate(
        base_case(candidates=cands, states=omegas[1], evidence=ev, governance=governance)
    )
    for assessment in result.candidates:
        if assessment.decision is not CandidateDecision.ADMISSIBLE:
            continue
        assert assessment.scope_permitted
        assert assessment.inside_horizon
        assert assessment.clause_evaluations  # never admitted by an empty conjunction
        assert {e.result for e in assessment.clause_evaluations} == {ClauseResult.PASS}
        evaluated_states = {e.state_id for e in assessment.clause_evaluations}
        assert evaluated_states == set(assessment.plausible_state_ids or ())
        assert any(e.mechanism == "SC-SYN-01" for e in assessment.clause_evaluations)


@given(candidates_st(), evidence_st(), nested_omegas())
def test_p7_evaluation_is_deterministic(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]]
) -> None:
    data = base_case(candidates=cands, states=omegas[1], evidence=ev)
    assert evaluate(data) == evaluate(data)


@st.composite
def covering_evidence_st(draw: st.DrawFn) -> list[Json]:
    """Every record covers every candidate exposure, so X_a = X for all candidates."""
    return [record(f"E-{v}", v, draw(value_sets)) for v in ("b1", "b2", "b3", "b4")]


@given(candidates_st(), covering_evidence_st(), nested_omegas())
def test_p8_robust_admission_is_intersection_over_singleton_states(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]]
) -> None:
    _, states = omegas
    full = evaluate(base_case(candidates=cands, states=states, evidence=ev))
    assume(full.evidence.validity is EvidenceValidity.VALID)
    plausible = set(full.evidence.plausible_state_ids or ())
    per_state = []
    for s in states:
        if s["state_id"] not in plausible:
            continue
        single = evaluate(base_case(candidates=cands, states=[s], evidence=ev))
        assert single.evidence.validity is EvidenceValidity.VALID
        per_state.append(set(single.robust_admissible_ids or ()))
    assert per_state
    assert set(full.robust_admissible_ids or ()) == set.intersection(*per_state)
