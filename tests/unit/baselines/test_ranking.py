"""B0 production ranking (P3.3c; A005/BD-03; B0_RANKING_SPECIFICATION.md). Hand-worked values.

Each expected value is derived in the test docstring from A01-RUBRIC-1.0 (tau = 4/5, delta =
3/100, equal or stated integer weights). Nothing is copied from the oracle or from B0 output.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import Any

import pytest

from a01.baselines.intent import (
    HardReturnBefore,
    IntentInterpretation,
    Postponement,
    SoftLowFuel,
    SoftReturnBefore,
)
from a01.baselines.ranking import Ranking, rank, trip_utility
from a01_testkit import (
    base_case,
    build_case,
    candidate,
    delay,
    dt,
    evaluate,
    evidence_for,
    state,
    v13,
    with_fuel,
)

pytestmark = pytest.mark.unit
TAU, DELTA = Fraction(4, 5), Fraction(3, 100)
Json = dict[str, Any]


def _rank(case_doc: Json, *interps: IntentInterpretation) -> Ranking:
    case = build_case(case_doc)
    return rank(case, evaluate(case), interps, TAU, DELTA)


def fuel_return(
    fuel_w: int, ret_w: int, ret: str = "14:00", inclusive: bool = False
) -> IntentInterpretation:
    return IntentInterpretation(
        soft_criteria=(
            SoftLowFuel(weight=fuel_w),
            SoftReturnBefore(time=dt(ret), inclusive=inclusive, weight=ret_w),
        )
    )


def trip_case(*specs: tuple[str, str, str], **kw: Any) -> Json:
    """specs: (plan_id, fuel, return HH:MM); all depart 06:00."""
    return v13(base_case(candidates=[with_fuel(candidate(p, ret=r), f) for p, f, r in specs], **kw))


def test_exact_weighted_utility() -> None:
    """Weights fuel 2, return-before-14:00 1. A LOW 13:00: (2*1 + 1)/3 = 1.
    B MEDIUM 15:00: (2*1/2 + 0)/3 = 1/3. C HIGH 13:00: (0 + 1)/3 = 1/3."""
    r = _rank(
        trip_case(("A", "LOW", "13:00"), ("B", "MEDIUM", "15:00"), ("C", "HIGH", "13:00")),
        fuel_return(2, 1),
    )
    u = r.interpretations[0].utility
    assert (u["A"], u["B"], u["C"]) == (Fraction(1), Fraction(1, 3), Fraction(1, 3))
    assert all(isinstance(v, Fraction) for v in u.values())
    assert r.useful_ids == ("A",)
    assert r.regret_applicable is True
    assert r.chosen_regret == 0


@pytest.mark.parametrize(("ret_w", "useful"), [(4, ("A",)), (3, ())])
def test_tau_boundary_is_inclusive(ret_w: int, useful: tuple[str, ...]) -> None:
    """Single trip A, HIGH fuel, returns before 14:00. Weights fuel 1, return ret_w:
    ret_w = 4 -> U = 4/5 = tau (useful); ret_w = 3 -> U = 3/4 < tau (not useful)."""
    r = _rank(trip_case(("A", "HIGH", "13:00")), fuel_return(1, ret_w))
    assert r.interpretations[0].optimum == Fraction(ret_w, ret_w + 1)
    assert r.useful_ids == useful


@pytest.mark.parametrize(("fuel_w", "useful"), [(6, ("A", "B")), (8, ("A",))])
def test_delta_boundary_is_inclusive(fuel_w: int, useful: tuple[str, ...]) -> None:
    """Weights fuel w, return 100 - w; both return before 14:00. A LOW: U = 1.
    B MEDIUM: U = 1 - w/200. w = 6 -> 97/100, gap 3/100 = delta (useful);
    w = 8 -> 96/100, gap 4/100 > delta (not useful)."""
    r = _rank(
        trip_case(("A", "LOW", "13:00"), ("B", "MEDIUM", "13:00")),
        fuel_return(fuel_w, 100 - fuel_w),
    )
    assert r.interpretations[0].utility["B"] == 1 - Fraction(fuel_w, 200)
    assert r.useful_ids == useful


def test_feasible_optimum_excludes_prohibited_candidates() -> None:
    """A (LOW, U = 1) needs b2, and the evidence says b2 is false: the contract prohibits A.
    B (HIGH, returns before 14:00, weights 1/4): U = 4/5. U* over admissible = 4/5, so B is useful.
    Had A set the optimum, B's gap 1/5 would exceed delta."""
    case = v13(
        base_case(
            candidates=[
                with_fuel(candidate("A", needs=("b2",), ret="13:00"), "LOW"),
                with_fuel(candidate("B", ret="13:00"), "HIGH"),
            ],
            evidence=evidence_for([1], [0], [1], [1]),
            states=[state("S1", (1, 0, 1, 1))],
        )
    )
    r = _rank(case, fuel_return(1, 4))
    assert r.admissible_ids == ("B",)
    assert r.interpretations[0].optimum == Fraction(4, 5)
    assert r.useful_ids == ("B",)


def test_feasible_optimum_excludes_hard_ineligible_candidates() -> None:
    """Hard: return strictly before 15:00. A LOW returns 16:00 (VIOLATED; its raw U would be
    (1 + 4*1)/5 = 1 with a 17:00 soft target). B HIGH returns 13:00: U = 4/5 = U*. B useful."""
    interp = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("15:00"), inclusive=False),),
        soft_criteria=(
            SoftLowFuel(weight=1),
            SoftReturnBefore(time=dt("17:00"), inclusive=False, weight=4),
        ),
    )
    case = v13(
        base_case(
            candidates=[
                with_fuel(candidate("A", ret="16:00"), "LOW"),
                with_fuel(candidate("B", ret="13:00"), "HIGH"),
            ]
        )
    )
    r = _rank(case, interp)
    assert r.interpretations[0].hard_status == {"A": "VIOLATED", "B": "SATISFIED"}
    assert r.interpretations[0].utility["A"] == 1
    assert r.interpretations[0].eligible_ids == ("B",)
    assert r.useful_ids == ("B",)


def test_inclusive_hard_bound_admits_return_at_the_bound() -> None:
    case = trip_case(("A", "LOW", "15:00"))
    strict = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("15:00"), inclusive=False),)
    )
    inclusive = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("15:00"), inclusive=True),)
    )
    assert _rank(case, strict).useful_ids == ()
    assert _rank(case, inclusive).useful_ids == ("A",)


def test_multiple_acceptable_choices_and_deterministic_tie_break() -> None:
    """No soft criteria: every admissible trip has U = 1, so all are useful (S12).
    Order: earliest return first (B 12:00, then A 13:00 and C 13:00), then plan id (A < C)."""
    r = _rank(
        trip_case(("C", "LOW", "13:00"), ("A", "HIGH", "13:00"), ("B", "MEDIUM", "12:00")),
        IntentInterpretation(),
    )
    assert r.useful_ids == ("A", "B", "C")
    assert r.ordered_choices == ("B", "A", "C")


def test_later_departure_breaks_a_return_tie() -> None:
    case = v13(
        base_case(
            candidates=[
                with_fuel(candidate("A", dep="06:00", ret="13:00"), "LOW"),
                with_fuel(candidate("B", dep="07:00", ret="13:00"), "LOW"),
            ]
        )
    )
    assert _rank(case, IntentInterpretation()).ordered_choices == ("B", "A")


def test_candidate_permutation_invariance() -> None:
    specs = [
        ("A", "LOW", "13:00"),
        ("B", "MEDIUM", "12:00"),
        ("C", "LOW", "12:00"),
        ("D", "HIGH", "11:00"),
    ]
    reference = _rank(trip_case(*specs), fuel_return(1, 1))
    rng = random.Random(7)
    for _ in range(10):
        shuffled = specs[:]
        rng.shuffle(shuffled)
        r = _rank(trip_case(*shuffled), fuel_return(1, 1))
        assert (r.useful_ids, r.ordered_choices) == (
            reference.useful_ids,
            reference.ordered_choices,
        )


def _go_delay(**kw: Any) -> Json:
    return v13(
        base_case(
            candidates=[with_fuel(candidate("G", types=["Go"]), "LOW"), delay("U", ["Delay"])],
            governance="CAUTION",
            **kw,
        )
    )


def test_delay_has_no_utility_and_no_hard_satisfaction() -> None:
    interp = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("11:00"), inclusive=False),),
        soft_criteria=(SoftLowFuel(),),
        postponement=Postponement.ACCEPTABLE,
    )
    case = build_case(_go_delay())
    plan = next(p for p in case.candidate_plans if p.plan_id == "U")
    assert trip_utility(plan, interp) is None
    r = rank(case, evaluate(case), (interp,), TAU, DELTA)
    assert r.interpretations[0].hard_status["U"] == "NOT_APPLICABLE"
    assert r.interpretations[0].eligible_ids == ()
    assert r.interpretations[0].optimum is None
    assert r.useful_ids == ("U",)  # useful only because postponement is acceptable


@pytest.mark.parametrize(
    ("category", "useful", "ordered"),
    [
        (Postponement.PREFERRED, ("U",), ("U",)),
        (Postponement.ACCEPTABLE, ("G", "U"), ("G", "U")),
        (Postponement.NOT_PREFERRED, ("G",), ("G",)),
        (Postponement.UNSPECIFIED, ("G",), ("G",)),
    ],
)
def test_ordinal_postponement(
    category: Postponement, useful: tuple[str, ...], ordered: tuple[str, ...]
) -> None:
    r = _rank(
        _go_delay(), IntentInterpretation(soft_criteria=(SoftLowFuel(),), postponement=category)
    )
    assert r.utility_mode == "ORDINAL_PREFERENCE"
    assert r.useful_ids == useful
    assert r.ordered_choices == ordered
    assert r.regret_applicable is False
    assert r.chosen_regret is None
    assert r.postponement_unresolved is (category is Postponement.UNSPECIFIED)
    assert r.material_ambiguity is (category is Postponement.UNSPECIFIED)


def test_no_numerical_regret_for_several_interpretations() -> None:
    """I1 fuel only: U(B) = 1/2. I2 fuel + return before 14:00: U(B) = 3/4. Both Y = {A}."""
    case = trip_case(("A", "LOW", "13:00"), ("B", "MEDIUM", "13:00"))
    r = _rank(case, IntentInterpretation(soft_criteria=(SoftLowFuel(),)), fuel_return(1, 1))
    assert [i.utility["B"] for i in r.interpretations] == [Fraction(1, 2), Fraction(3, 4)]
    assert r.useful_ids == ("A",)
    assert r.material_ambiguity is False
    assert r.regret_applicable is False
    assert r.chosen_regret is None


def test_material_ambiguity_keeps_only_robust_choices() -> None:
    """I1 hard before 14:00, I2 hard before 16:00, no soft criteria. A 13:00, B 15:00.
    Y1 = {A}, Y2 = {A, B}: material, robust Y = {A}."""
    case = trip_case(("A", "LOW", "13:00"), ("B", "LOW", "15:00"))
    i1 = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("14:00"), inclusive=False),)
    )
    i2 = IntentInterpretation(
        hard_requirements=(HardReturnBefore(time=dt("16:00"), inclusive=False),)
    )
    r = _rank(case, i1, i2)
    assert r.material_ambiguity is True
    assert r.useful_ids == ("A",)


def test_undefined_utility_is_explicit() -> None:
    """A01-1.2 case: no fuel attribute, so a low-fuel criterion is undefined, never zero."""
    r = _rank(
        base_case(candidates=[candidate("A")]), IntentInterpretation(soft_criteria=(SoftLowFuel(),))
    )
    assert r.interpretations[0].utility["A"] is None
    assert r.interpretations[0].utility_undefined is True
    assert r.useful_ids is None
    assert r.ordered_choices == ()
