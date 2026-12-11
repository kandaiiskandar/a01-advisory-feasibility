"""Property tests (Hypothesis, deterministic profile) for the frozen SC-SYN-COMPOSE/2 evaluator.

Retained from P3.1, revised where A002/A003 changed their preconditions:
  P1 monotonicity: nonempty X1 subset of X2, fixed contract  =>  As(X2) subset of As(X1).
     Unchanged statement; As now includes As_noexp, which does not depend on X.
  P2 scope nesting: C(C2) subset C(C1) = C(C3) subset C(C0); As independent of policy.
     Revised: P uses the DERIVED scope, and admitted candidates are declaration-consistent under
     every policy (a mismatch or unsupported change is never admitted, even under C0).
  P3 permutation invariance of candidates, evidence and state order.
  P4 an empty plausible-state set never admits anything (including unscheduled Delay).
  P5 X subset of X_a. Revised precondition: only for exposure-authorizing candidates;
     unscheduled Delay has no X_a (plausible_state_ids is None).
  P6 soundness re-check. Revised: an admitted exposure candidate passes every applicable clause
     in every state of X_a and has an applicable SC-SYN-01; an admitted non-exposure candidate is
     an unscheduled Delay with exposure NOT_APPLICABLE_NO_EXPOSURE and no contract result.
  P6b P6 on admissible-leaning (non-adversarial) cases, so admitted trips are frequent; the
      adversarial P6 alone admits trips rarely (see the Hypothesis event statistics).
  P7 determinism.
  P8 robust admission over X equals the intersection of admissions over singletons {x}.
New in P3.1-R1:
  P9  rho_derived is independent of the declared types; admitted => declared = derived.
  P10 A003 section 8 rules 1 and 3: an SC-SYN-01 evaluation with an unsupported variable is never
      PASS; an SC-SYN-02 evaluation with an unsupported consequent variable is PASS only when the
      antecedent is definitely false (rule 4).
Random cases are ARTIFICIAL synthetic fixtures only; repeated examples are not research samples.
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from typing import Any

import pytest
from hypothesis import assume, event, given
from hypothesis import strategies as st

from a01.domain.enums import (
    CandidateDecision,
    ClauseResult,
    EvidenceValidity,
    ExposureAssessment,
)
from a01_testkit import (
    Json,
    base_case,
    candidate,
    delay,
    evaluate,
    record,
    state,
    with_policy,
)

pytestmark = pytest.mark.property

ALL_STATES = list(itertools.product((0, 1), repeat=4))
TYPES = ["Go", "Delay", "DepartureTime", "Duration"]
NEEDS: list[tuple[str, ...]] = [(), ("b2",), ("b3",), ("b4",), ("b2", "b3")]
adversarial_types = st.lists(st.sampled_from(TYPES), min_size=1, max_size=4, unique=True)
# None = consistent declaration filled in by the testkit; a list = possibly adversarial.
declared = st.one_of(st.none(), st.none(), st.none(), adversarial_types)


@st.composite
def one_candidate(draw: st.DrawFn, plan_id: str) -> Json:
    kind = draw(st.sampled_from(["go", "go", "go", "unscheduled", "scheduled"]))
    types = draw(declared)
    if kind == "unscheduled":
        return delay(plan_id, types, needs=draw(st.sampled_from(NEEDS)))
    if kind == "scheduled":
        replacement = draw(st.sampled_from(["06:00", "07:00", "09:00"]))
        ret = draw(st.sampled_from(["13:00", "17:00"]))
        return delay(plan_id, types, replacement=replacement, ret=ret)
    dep = draw(st.sampled_from(["06:00", "07:00"]))
    return candidate(
        plan_id,
        needs=draw(st.sampled_from(NEEDS)),
        dep=dep,
        ret=draw(st.sampled_from(["12:00", "13:00", "16:00", "21:00"])),  # 21:00 > horizon
        types=types,
        c1=draw(st.sampled_from([False, True, None])),
        route=draw(st.sampled_from([("Z-D",), ("Z-D",), ("Z-D",), ("Z-A",), ("Z-D", "Z-A")])),
        vessel=draw(st.sampled_from(["V-SYN-1", "V-SYN-1", "V-SYN-1", "V-SYN-2"])),
        rec_dep=dep if draw(st.integers(0, 3)) == 0 else None,
    )


@st.composite
def candidates_st(draw: st.DrawFn) -> list[Json]:
    n = draw(st.integers(1, 4))
    return [draw(one_candidate(f"P{i}")) for i in range(n)]


# Biased toward uncertain records: robust evaluation only matters when values are uncertain.
value_sets = st.sampled_from([[0, 1], [0, 1], [1], [0]])


@st.composite
def evidence_st(draw: st.DrawFn) -> list[Json]:
    ev = []
    for v in ("b1", "b2", "b3", "b4"):
        if v != "b1" and draw(st.booleans()) and draw(st.booleans()):
            continue  # optional variable sometimes missing
        until = draw(st.sampled_from(["12:00", "20:00"]))  # 12:00 leaves later trips uncovered
        ev.append(record(f"E-{v}", v, draw(value_sets), valid_until=until))
    return ev


def _states_json(bits_list: Sequence[tuple[int, ...]]) -> list[Json]:
    return [state(f"S{''.join(map(str, b))}", (b[0], b[1], b[2], b[3])) for b in bits_list]


@st.composite
def nested_omegas(draw: st.DrawFn) -> tuple[list[Json], list[Json]]:
    big = draw(st.lists(st.sampled_from(ALL_STATES), min_size=1, max_size=8, unique=True))
    small = draw(st.lists(st.sampled_from(big), min_size=1, max_size=len(big), unique=True))
    return _states_json(small), _states_json(big)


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
    assert r_big.non_exposure_admissible_ids == r_small.non_exposure_admissible_ids


@given(candidates_st(), evidence_st(), st.sampled_from(["SAFE", "CAUTION", "UNSAFE"]))
def test_p2_effective_sets_nest_across_policies(
    cands: list[Json], ev: list[Json], governance: str
) -> None:
    data = base_case(candidates=cands, evidence=ev, governance=governance)
    c0, c1, c2, c3 = (evaluate(data, contract=with_policy(p)) for p in ("C0", "C1", "C2", "C3"))
    assert set(c2.effective_admissible_ids) <= set(c1.effective_admissible_ids)
    assert set(c1.effective_admissible_ids) <= set(c0.effective_admissible_ids)
    assert c1.effective_admissible_ids == c3.effective_admissible_ids
    assert c0.robust_admissible_ids == c1.robust_admissible_ids == c2.robust_admissible_ids
    for result in (c0, c1, c2, c3):
        for a in result.candidates:
            if a.decision is CandidateDecision.ADMISSIBLE:
                assert a.declaration_consistent
                assert a.rho_derived is not None
                assert set(a.rho_derived) <= set(result.governance_scope)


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
    assert result.non_exposure_admissible_ids is None


@given(candidates_st(), evidence_st(), nested_omegas())
def test_p5_scenario_set_is_subset_of_every_candidate_set(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]]
) -> None:
    result = evaluate(base_case(candidates=cands, states=omegas[1], evidence=ev))
    assume(result.evidence.validity is EvidenceValidity.VALID)
    x = set(result.evidence.plausible_state_ids or ())
    assert x
    for a in result.candidates:
        if a.exposure_assessment is ExposureAssessment.EVALUATED:
            assert x <= set(a.plausible_state_ids or ())
        else:
            assert a.plausible_state_ids is None


@given(candidates_st(), evidence_st(), nested_omegas(), st.sampled_from(["SAFE", "CAUTION"]))
def test_p6_every_admitted_candidate_is_sound(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]], governance: str
) -> None:
    result = evaluate(
        base_case(candidates=cands, states=omegas[1], evidence=ev, governance=governance)
    )
    for a in result.candidates:
        if a.decision is not CandidateDecision.ADMISSIBLE:
            continue
        assert a.scope_permitted
        assert a.declaration_consistent
        event(f"admitted {a.advice_kind.value}")
        if a.exposure_assessment is ExposureAssessment.EVALUATED:
            assert a.inside_horizon is True
            assert a.clause_evaluations  # never admitted by an empty conjunction
            assert {e.result for e in a.clause_evaluations} == {ClauseResult.PASS}
            assert {e.state_id for e in a.clause_evaluations} == set(a.plausible_state_ids or ())
            assert any(e.mechanism == "SC-SYN-01" for e in a.clause_evaluations)
        else:
            assert a.advice_kind.value == "UNSCHEDULED_DELAY"
            assert a.contract_result is None
            assert a.clause_evaluations == ()


@st.composite
def admissible_leaning_candidates(draw: st.DrawFn) -> list[Json]:
    """Reference route and vessel, consistent declarations: exercises the admitted-trip branch."""
    out = []
    for i in range(draw(st.integers(1, 3))):
        if draw(st.integers(0, 3)) == 0:
            out.append(
                delay(f"P{i}", replacement="07:00", ret=draw(st.sampled_from(["13:00", "11:00"])))
            )
            continue
        out.append(
            candidate(
                f"P{i}",
                needs=draw(st.sampled_from(NEEDS)),
                dep=draw(st.sampled_from(["06:00", "07:00"])),
                ret=draw(st.sampled_from(["12:00", "13:00"])),
                c1=draw(st.sampled_from([False, False, True, None])),
            )
        )
    return out


@st.composite
def favourable_evidence_st(draw: st.DrawFn) -> list[Json]:
    vals = st.sampled_from([[1], [1], [1], [0, 1]])
    return [record(f"E-{v}", v, draw(vals)) for v in ("b1", "b2", "b3", "b4")]


@given(
    admissible_leaning_candidates(),
    favourable_evidence_st(),
    st.lists(st.sampled_from(ALL_STATES), min_size=1, max_size=8, unique=True),
)
def test_p6b_soundness_on_admissible_leaning_cases(
    cands: list[Json], ev: list[Json], bits: list[tuple[int, int, int, int]]
) -> None:
    """P6 restricted to non-adversarial candidates, so admitted trips are frequent (non-vacuity)."""
    result = evaluate(base_case(candidates=cands, states=_states_json(bits), evidence=ev))
    for a in result.candidates:
        if a.decision is not CandidateDecision.ADMISSIBLE:
            continue
        event(f"admitted {a.advice_kind.value}")
        assert a.exposure_assessment is ExposureAssessment.EVALUATED
        assert a.clause_evaluations
        assert {e.result for e in a.clause_evaluations} == {ClauseResult.PASS}
        assert {e.state_id for e in a.clause_evaluations} == set(a.plausible_state_ids or ())
        assert any(e.mechanism == "SC-SYN-01" for e in a.clause_evaluations)
        assert a.rho_declared == a.rho_derived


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


@given(candidates_st(), adversarial_types)
def test_p9_derived_scope_ignores_the_declaration(cands: list[Json], relabel: list[str]) -> None:
    original = evaluate(base_case(candidates=cands))
    other = evaluate(base_case(candidates=[dict(c, recommendation_types=relabel) for c in cands]))
    for a, b in zip(original.candidates, other.candidates, strict=True):
        event("relabelled: consistent" if b.declaration_consistent else "relabelled: mismatch")
        if b.rho_derived is None:
            event("scope undefined (operational change / non-postponing delay)")
        assert a.rho_derived == b.rho_derived
        assert a.route_signature == b.route_signature
        if b.decision is CandidateDecision.ADMISSIBLE:
            assert b.rho_declared == b.rho_derived


@given(candidates_st(), evidence_st(), nested_omegas())
def test_p10_unsupported_literals_never_pass_unconditionally(
    cands: list[Json], ev: list[Json], omegas: tuple[list[Json], list[Json]]
) -> None:
    result = evaluate(base_case(candidates=cands, states=omegas[1], evidence=ev))
    for a in result.candidates:
        for e in a.clause_evaluations:
            if not e.unsupported_variables:
                continue
            event(f"unsupported {e.mechanism} -> {e.result.value}")
            if e.mechanism == "SC-SYN-01":
                assert e.result is not ClauseResult.PASS
            elif e.result is ClauseResult.PASS:
                assert e.antecedent is ClauseResult.FAIL  # rule 4: definitely false antecedent


def test_p10_strategy_reaches_unsupported_variables() -> None:
    """Guard against a vacuous P10: the strategy space contains uncovered exposures."""
    cand = candidate("P", needs=("b3",), ret="16:00")
    ev = [record("E-b1", "b1", [1]), record("E-b3", "b3", [1], valid_until="12:00")]
    result = evaluate(base_case(candidates=[cand], evidence=ev))
    assert any(e.unsupported_variables for e in result.candidate("P").clause_evaluations)
