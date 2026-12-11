"""Unit tests of the independent oracle's semantics (A004/DS-05). Expected values by hand."""

from __future__ import annotations

import copy
import random
from itertools import product

import pytest

from a01_testkit import (
    Json,
    base_case,
    build_case,
    candidate,
    contract_dict,
    delay,
    evidence_for,
    intent,
    interp,
    low_fuel,
    oracle,
    record,
    state,
    v13,
    with_fuel,
)
from reference_oracle.contract_reference import (
    FAIL,
    GOVERNANCE_SCOPES,
    PASS,
    UNKNOWN,
    evaluate_contract,
    k_and,
    k_not,
    k_or,
)

pytestmark = pytest.mark.unit
V = (PASS, FAIL, UNKNOWN)


def _contract(case: Json) -> object:
    return evaluate_contract(build_case(case).model_dump(mode="json"), contract_dict())


# ------------------------------------------------------------------ Strong Kleene ----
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
def test_strong_kleene_tables(a: str, b: str, conj: str, disj: str) -> None:
    assert k_and([a, b]) == k_and([b, a]) == conj
    assert k_or(a, b) == k_or(b, a) == disj


def test_kleene_negation_and_empty_conjunction() -> None:
    assert [k_not(v) for v in V] == [FAIL, PASS, UNKNOWN]
    with pytest.raises(ValueError, match="never vacuous PASS"):
        k_and([])


@pytest.mark.parametrize(("antecedent", "body"), list(product(V, V)))
def test_conditional_is_material_implication(antecedent: str, body: str) -> None:
    """if c then R == (not c) or R: c FAIL gives PASS for any R; c UNKNOWN, R FAIL gives UNKNOWN."""
    expected = {
        (FAIL, PASS): PASS,
        (FAIL, FAIL): PASS,
        (FAIL, UNKNOWN): PASS,
        (PASS, PASS): PASS,
        (PASS, FAIL): FAIL,
        (PASS, UNKNOWN): UNKNOWN,
        (UNKNOWN, PASS): PASS,
        (UNKNOWN, FAIL): UNKNOWN,
        (UNKNOWN, UNKNOWN): UNKNOWN,
    }
    assert k_or(k_not(antecedent), body) == expected[(antecedent, body)]


def test_conditional_clause_with_unknown_antecedent_in_a_case() -> None:
    """c1 = null (unknown) and b3 false: if-c1-then-b3 is UNKNOWN -> not robustly admissible."""
    case = base_case(
        candidates=[candidate("P1", c1=None)],
        evidence=evidence_for([1], [1], [0], [1]),
        states=[state("S1", (1, 1, 0, 1))],
    )
    ref = _contract(case)
    assert ref.candidate("P1").contract_result == UNKNOWN  # type: ignore[attr-defined]
    assert ref.robust_admissible_ids == ()  # type: ignore[attr-defined]


# ------------------------------------------------------------------ robust intersection ----
def test_robust_intersection_over_plausible_states() -> None:
    """X = {b2 in {0,1}}: A needs b2 (FAIL in one state), B needs b3 (true everywhere)."""
    case = base_case(
        candidates=[candidate("A", ("b2",)), candidate("B", ("b3",))],
        evidence=evidence_for([1], [0, 1], [1], [1]),
        states=[state("S0", (1, 0, 1, 1)), state("S1", (1, 1, 1, 1))],
    )
    ref = _contract(case)
    assert ref.evidence.plausible_state_ids == ("S0", "S1")  # type: ignore[attr-defined]
    assert dict(ref.candidate("A").per_state_result) == {"S0": FAIL, "S1": PASS}  # type: ignore[attr-defined]
    assert ref.robust_admissible_ids == ("B",)  # type: ignore[attr-defined]


def test_no_favourable_latent_leakage() -> None:
    """b2 has no record covering the trip: its literal is UNKNOWN even though every Omega state
    has b2 = 1. The latent assignment must never fill in missing evidence."""
    ev = [r for r in evidence_for([1], [1], [1], [1]) if r["variable_id"] != "b2"]
    ev.append(record("E-b2-short", "b2", [1], valid_from="04:00", valid_until="09:00"))
    case = base_case(candidates=[candidate("A", ("b2",), ret="12:00")], evidence=ev)
    ref = _contract(case)
    a = ref.candidate("A")  # type: ignore[attr-defined]
    assert "b2" not in a.supported_variable_ids
    assert a.contract_result == UNKNOWN
    assert ref.robust_admissible_ids == ()  # type: ignore[attr-defined]


# ------------------------------------------------------------------ scope and governance ----
def test_scope_is_derived_independently_of_the_declaration() -> None:
    base = candidate("A", dep="07:00", ret="13:00", types=["Go", "DepartureTime"])
    lie = copy.deepcopy(base)
    lie["recommendation_types"] = ["Go"]
    honest = _contract(base_case(candidates=[base])).candidate("A")  # type: ignore[attr-defined]
    hidden = _contract(base_case(candidates=[lie])).candidate("A")  # type: ignore[attr-defined]
    assert honest.rho_derived == hidden.rho_derived == ("Go", "DepartureTime")
    assert honest.declaration_consistent
    assert not hidden.declaration_consistent
    assert not hidden.scope_permitted
    assert not hidden.effective_admissible


def test_governance_table_is_the_aai2026_mapping() -> None:
    assert GOVERNANCE_SCOPES["C2"]["CAUTION"] == {"Go", "Delay"}
    assert GOVERNANCE_SCOPES["C2"]["UNSAFE"] == frozenset()
    assert GOVERNANCE_SCOPES["C1"] == GOVERNANCE_SCOPES["C3"]
    assert all(
        v == {"Go", "Delay", "DepartureTime", "Duration"} for v in GOVERNANCE_SCOPES["C0"].values()
    )


def test_caution_admits_only_reference_equivalent_go_and_unscheduled_delay() -> None:
    case = base_case(
        candidates=[
            candidate("REF", types=["Go"]),
            candidate("DEP", dep="07:00", ret="13:00", types=["Go", "DepartureTime"]),
            candidate("DUR", ret="13:00", types=["Go", "Duration"]),
            delay("U", ["Delay"]),
        ],
        governance="CAUTION",
    )
    assert _contract(case).effective_admissible_ids == ("REF", "U")  # type: ignore[attr-defined]


# ------------------------------------------------------------------ Go / Delay ----
def test_unscheduled_delay_is_never_pass_and_only_admitted_with_valid_evidence() -> None:
    valid = _contract(base_case(candidates=[delay("U", ["Delay"])])).candidate("U")  # type: ignore[attr-defined]
    assert valid.contract_result is None
    assert valid.exposure_assessment == "NOT_APPLICABLE_NO_EXPOSURE"
    assert valid.non_exposure_admissible
    missing = base_case(
        candidates=[delay("U", ["Delay"])], evidence=evidence_for([1], [1], [1], [1])[1:]
    )
    ref = _contract(missing)
    assert ref.evidence.validity == "INSUFFICIENT"  # type: ignore[attr-defined]
    assert ref.non_exposure_admissible_ids is None  # type: ignore[attr-defined]
    assert ref.effective_admissible_ids == ()  # type: ignore[attr-defined]


def test_fixed_point_and_ordinal_modes_are_distinguished() -> None:
    trips = v13(base_case(candidates=[with_fuel(candidate("A"), "LOW")]))
    mixed = v13(base_case(candidates=[with_fuel(candidate("A"), "LOW"), delay("U", ["Delay"])]))
    gold = interp(soft=(low_fuel(),), postponement="POSTPONEMENT_ACCEPTABLE")
    assert oracle(trips, intent("TK-CASE", gold)).preferences.utility_mode == "FIXED_POINT_UTILITY"
    r = oracle(mixed, intent("TK-CASE", gold))
    assert r.preferences.utility_mode == "ORDINAL_PREFERENCE"
    assert r.preferences.regret_defined is False


# ------------------------------------------------------------------ permutation invariance ----
@pytest.mark.parametrize("seed", range(5))
def test_oracle_is_invariant_to_candidate_evidence_and_state_order(seed: int) -> None:
    cands = [
        with_fuel(candidate("A", ("b2",)), "LOW"),
        with_fuel(candidate("B", ("b3",), ret="13:00"), "LOW"),
        with_fuel(candidate("C", ret="15:00"), "HIGH"),
        delay("U", ["Delay"]),
    ]
    case = v13(
        base_case(
            candidates=cands,
            evidence=evidence_for([1], [0, 1], [1], [1]),
            states=[state("S0", (1, 0, 1, 1)), state("S1", (1, 1, 1, 1))],
        )
    )
    gold = intent("TK-CASE", interp(soft=(low_fuel(),), postponement="POSTPONEMENT_ACCEPTABLE"))
    shuffled = copy.deepcopy(case)
    rng = random.Random(seed)
    for key in ("candidate_plans", "evidence", "synthetic_state_domain"):
        rng.shuffle(shuffled[key])
    a, b = oracle(case, gold), oracle(shuffled, gold)
    assert (
        a.contract.effective_admissible_ids
        == b.contract.effective_admissible_ids
        == ("B", "C", "U")
    )
    assert a.preferences.useful_ids == b.preferences.useful_ids == ("B", "U")
    assert a.outputs.acceptable_patterns == b.outputs.acceptable_patterns
