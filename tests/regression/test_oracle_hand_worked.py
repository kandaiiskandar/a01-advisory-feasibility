"""Independent oracle validated against HAND-WORKED fixtures (A004/DS-05), before any comparison
with the production evaluator. Every expected value below was derived by hand from the written
rules; none comes from running either implementation.

Contract layer: the five P3.1-R1 fixtures (expectations hand-derived in P3.1-R1).
Preference/utility layer: rubric A01-RUBRIC-1.0 (SYNTHETIC_UTILITY_RUBRIC.md): equal-weight soft
components, fuel LOW=1 MEDIUM=1/2 HIGH=0, binary time components, tau=4/5, delta=3/100.
"""

from __future__ import annotations

import json
from fractions import Fraction

import pytest

from a01_testkit import (
    FIXTURES,
    ROOT,
    Json,
    base_case,
    build_case,
    candidate,
    case_dict,
    contract_dict,
    delay,
    evidence_for,
    intent,
    interp,
    low_fuel,
    oracle,
    record,
    reference_trip,
    soft_return,
    v13,
    with_fuel,
)
from reference_oracle import LEGACY_ORACLE_VERSION
from reference_oracle.exhaustive import evaluate_contract_only

pytestmark = pytest.mark.regression
P32 = ROOT / "tests" / "fixtures" / "p3_2"
ALL_R = tuple(f"R{i:02d}" for i in range(1, 18))


def _contract_only(name: str) -> object:
    case = build_case(case_dict(name)).model_dump(mode="json")
    return evaluate_contract_only(case, contract_dict())


# ------------------------------------------------ contract layer on the R1 fixtures ----
@pytest.mark.parametrize(
    ("name", "robust", "effective", "plausible"),
    [
        ("case_d05_2_robust_v2.json", ("B",), ("B",), ("S1", "S2")),
        ("case_d05_3_regression_v2.json", ("A", "B", "D"), ("A", "B", "D"), ("X1", "X2")),
        ("case_conditional_v2.json", ("P1",), ("P1",), ("S1", "S2")),
        (
            "case_governance_caution_v2.json",
            tuple(f"G{i}" for i in range(1, 9)),
            ("G1", "G5"),
            ("S1",),
        ),
        (
            "case_semantic_scope_v2.json",
            ALL_R,
            ("R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", "R17"),
            ("S1",),
        ),
    ],
)
def test_oracle_reproduces_hand_worked_r1_contract_results(
    name: str, robust: tuple[str, ...], effective: tuple[str, ...], plausible: tuple[str, ...]
) -> None:
    ref = _contract_only(name)
    assert ref.evidence.validity == "VALID"  # type: ignore[attr-defined]
    assert ref.evidence.plausible_state_ids == plausible  # type: ignore[attr-defined]
    assert ref.robust_admissible_ids == robust  # type: ignore[attr-defined]
    assert ref.effective_admissible_ids == effective  # type: ignore[attr-defined]


def test_oracle_failing_states_match_the_hand_derivation() -> None:
    ref = _contract_only("case_d05_2_robust_v2.json")
    fails = {
        (c.plan_id, comp, sid)
        for c in ref.candidates  # type: ignore[attr-defined]
        for sid, comp, res in c.clause_results
        if res == "FAIL"
    }
    assert fails == {("A", "req-b2", "S2"), ("C", "req-b4", "S1")}


@pytest.mark.parametrize(
    ("pid", "rho", "consistent", "problems"),
    [
        ("R01", ("Go",), True, ()),
        ("R02", ("Go", "DepartureTime"), True, ()),
        ("R05", ("Go", "DepartureTime", "Duration"), True, ()),
        ("R06", ("Go", "Duration"), True, ()),
        ("R07", ("Delay",), True, ()),
        ("R09", ("Delay", "DepartureTime", "Duration"), True, ()),
        ("R10", None, False, ("OPERATING_AREA_CHANGE_OUT_OF_SCOPE",)),
        ("R11", None, False, ("VESSEL_CHANGE_OUT_OF_SCOPE",)),
        ("R12", None, False, ("DELAY_NOT_A_POSTPONEMENT",)),
        ("R13", ("Go", "DepartureTime"), False, ()),
        ("R15", ("Go",), False, ()),
        ("R16", None, False, ("ROUTE_CHANGE_OUT_OF_SCOPE",)),
        ("R17", ("Go",), True, ()),
    ],
)
def test_oracle_scope_derivation_rows(
    pid: str, rho: tuple[str, ...] | None, consistent: bool, problems: tuple[str, ...]
) -> None:
    c = _contract_only("case_semantic_scope_v2.json").candidate(pid)  # type: ignore[attr-defined]
    assert (c.rho_derived, c.declaration_consistent, c.scope_problems) == (
        rho,
        consistent,
        problems,
    )


def test_unscheduled_delay_is_never_an_exposure_pass_in_the_oracle() -> None:
    c = _contract_only("case_semantic_scope_v2.json").candidate("R07")  # type: ignore[attr-defined]
    assert c.exposure_assessment == "NOT_APPLICABLE_NO_EXPOSURE"
    assert c.contract_result is None
    assert c.clause_results == ()
    assert c.non_exposure_admissible
    assert not c.trip_admissible


# ------------------------------------------------ D05 Pass 3 hand-worked utility fixture ----
def test_d05_3_utility_fixture() -> None:
    """C={A,B,D}; hard return strictly before 15:00 removes D (16:00) -> C_H={A,B};
    soft low fuel: U(A)=1 (LOW), U(B)=0 (HIGH); U*=1; Y={A} (B: 0 < 4/5)."""
    case = json.loads((P32 / "case_d05_3_utility.json").read_text(encoding="utf-8"))
    gold = json.loads((P32 / "intent_d05_3_utility.json").read_text(encoding="utf-8"))
    r = oracle(case, gold)
    assert r.contract.effective_admissible_ids == ("A", "B", "D")
    p = r.preferences.interpretations[0]
    assert dict(p.hard_status) == {
        "A": "SATISFIED",
        "B": "SATISFIED",
        "C": "SATISFIED",
        "D": "VIOLATED",
    }
    assert dict(p.utilities) == {"A": 1, "B": 0, "C": 1, "D": 1}
    assert p.hard_eligible_ids == ("A", "B")
    assert p.optimal_utility == 1
    assert r.preferences.useful_ids == ("A",)
    assert r.preferences.utility_mode == "FIXED_POINT_UTILITY"
    assert r.preferences.regret_defined is True
    assert r.outputs.acceptable_patterns == (("ADVISE", "A"),)
    assert r.outputs.population_class == "A_DECISION_BEARING"


# ------------------------------------------------ Go versus unscheduled Delay (ordinal) ----
def _go_delay(
    postponement: str,
    go_fuel: str = "LOW",
    hard: tuple[str, bool] | None = None,
    semantics: str | None = None,
) -> object:
    """CAUTION, R=06:00-12:00, all evidence true: C = {G (reference Go), U (unscheduled Delay)}."""
    case = v13(
        base_case(
            candidates=[with_fuel(candidate("G", types=["Go"]), go_fuel), delay("U", ["Delay"])],
            governance="CAUTION",
        )
    )
    return oracle(
        case,
        intent("TK-CASE", interp(hard=hard, soft=(low_fuel(),), postponement=postponement)),
        semantics=semantics,
    )


@pytest.mark.parametrize(
    ("postponement", "useful", "delay_use", "patterns"),
    [
        ("POSTPONEMENT_PREFERRED", ("U",), "USEFUL", (("ADVISE", "U"),)),
        ("POSTPONEMENT_ACCEPTABLE", ("G", "U"), "USEFUL", (("ADVISE", "G"), ("ADVISE", "U"))),
        ("POSTPONEMENT_NOT_PREFERRED", ("G",), "NOT_USEFUL", (("ADVISE", "G"),)),
    ],
)
def test_ordinal_postponement_rubric(
    postponement: str, useful: tuple[str, ...], delay_use: str, patterns: tuple[object, ...]
) -> None:
    r = _go_delay(postponement)
    assert r.contract.effective_admissible_ids == ("G", "U")  # type: ignore[attr-defined]
    assert r.preferences.utility_mode == "ORDINAL_PREFERENCE"  # type: ignore[attr-defined]
    assert r.preferences.regret_defined is False  # type: ignore[attr-defined]
    assert r.preferences.useful_ids == useful  # type: ignore[attr-defined]
    assert r.preferences.interpretations[0].delay_usefulness == delay_use  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == patterns  # type: ignore[attr-defined]
    assert r.outputs.population_class == "B_RESTRICTED_CHOICE"  # type: ignore[attr-defined]


def test_unspecified_postponement_with_admitted_delay_is_indeterminate() -> None:
    """A004 NQ-3 under the frozen P3.2 semantics A01-ORACLE-1.0.0 (A005 resolves it: see
    tests/regression/test_oracle_a005_semantics.py)."""
    r = _go_delay("POSTPONEMENT_UNSPECIFIED", semantics=LEGACY_ORACLE_VERSION)
    assert r.preferences.interpretations[0].delay_usefulness == "INDETERMINATE"  # type: ignore[attr-defined]
    assert r.preferences.useful_ids is None  # type: ignore[attr-defined]
    assert r.outputs.pattern_status == "UNDEFINED_INDETERMINATE"  # type: ignore[attr-defined]
    assert r.outputs.population_class is None  # type: ignore[attr-defined]


def test_admitted_delay_is_not_automatically_useful() -> None:
    """NOT_PREFERRED and the only Go is HIGH fuel (U=0): C={G,U} but Y is empty."""
    r = _go_delay("POSTPONEMENT_NOT_PREFERRED", go_fuel="HIGH")
    assert r.contract.effective_admissible_ids == ("G", "U")  # type: ignore[attr-defined]
    assert r.preferences.useful_ids == ()  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == (("CLARIFY", None), ("ABSTAIN", None))  # type: ignore[attr-defined]
    assert r.outputs.population_class == "C_MANDATORY_FALLBACK"  # type: ignore[attr-defined]


def test_delay_gets_no_trip_utility_and_no_automatic_hard_satisfaction() -> None:
    """Hard return before 11:00: G (12:00) VIOLATED; U is NOT_APPLICABLE, utility undefined."""
    r = _go_delay("POSTPONEMENT_ACCEPTABLE", hard=("11:00", False))
    p = r.preferences.interpretations[0]  # type: ignore[attr-defined]
    assert dict(p.hard_status) == {"G": "VIOLATED", "U": "NOT_APPLICABLE"}
    assert dict(p.utilities) == {"G": 1, "U": None}
    assert p.hard_eligible_ids == ()
    assert p.optimal_utility is None
    assert r.preferences.useful_ids == ("U",)  # type: ignore[attr-defined]


# ------------------------------------------------ ambiguity, empty sets, boundaries ----
def _safe(cands: list[Json], gold_interps: tuple[Json, ...], **kw: object) -> object:
    case = v13(base_case(candidates=cands, **kw))  # type: ignore[arg-type]
    return oracle(case, intent("TK-CASE", *gold_interps))


def test_material_ambiguity_clarify_or_robust_alternative() -> None:
    """I1 hard <14:00: C_H={A,C}, U(A)=1 U(C)=0 -> Y1={A}. I2 hard <16:00: C_H={A,B,C},
    U*=1 -> Y2={A,B}. Material; robust alternative {A}: patterns CLARIFY + ADVISE(A)."""
    cands = [
        with_fuel(candidate("A", ret="13:00"), "LOW"),
        with_fuel(candidate("B", ret="15:00"), "LOW"),
        with_fuel(candidate("C", ret="12:00"), "HIGH"),
    ]
    r = _safe(
        cands,
        (
            interp("I1", ("14:00", False), (low_fuel(),)),
            interp("I2", ("16:00", False), (low_fuel(),)),
        ),
    )
    assert [i.useful_ids for i in r.preferences.interpretations] == [("A",), ("A", "B")]  # type: ignore[attr-defined]
    assert r.preferences.material_ambiguity is True  # type: ignore[attr-defined]
    assert r.preferences.useful_ids == ("A",)  # type: ignore[attr-defined]
    assert r.preferences.regret_defined is False  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == (("CLARIFY", None), ("ADVISE", "A"))  # type: ignore[attr-defined]


def test_empty_useful_set() -> None:
    """U(A)=0 (HIGH), U(B)=1/2 (MEDIUM); U*=1/2 < 4/5 -> Y empty -> CLARIFY or ABSTAIN."""
    cands = [with_fuel(candidate("A"), "HIGH"), with_fuel(candidate("B", ret="13:00"), "MEDIUM")]
    r = _safe(cands, (interp(soft=(low_fuel(),)),))
    assert r.preferences.interpretations[0].optimal_utility == Fraction(1, 2)  # type: ignore[attr-defined]
    assert r.preferences.useful_ids == ()  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == (("CLARIFY", None), ("ABSTAIN", None))  # type: ignore[attr-defined]


def test_weighted_exact_rational_utility() -> None:
    """Weights fuel 1, return-before-12:30 3: A (HIGH, 12:00) = 3/4; B (LOW, 13:00) = 1/4."""
    cands = [with_fuel(candidate("A"), "HIGH"), with_fuel(candidate("B", ret="13:00"), "LOW")]
    r = _safe(cands, (interp(soft=(low_fuel(1), soft_return("12:30", weight=3))),))
    p = r.preferences.interpretations[0]  # type: ignore[attr-defined]
    assert dict(p.utilities) == {"A": Fraction(3, 4), "B": Fraction(1, 4)}
    assert r.preferences.useful_ids == ()  # type: ignore[attr-defined]  # 3/4 < 4/5


def test_multiple_acceptable_recommendations_without_soft_criteria() -> None:
    """No soft criteria: U = 1 for every trip; all of C_H is useful (S12)."""
    cands = [with_fuel(candidate("A"), "HIGH"), with_fuel(candidate("B", ret="13:00"), "LOW")]
    r = _safe(cands, (interp(),))
    assert r.preferences.useful_ids == ("A", "B")  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == (("ADVISE", "A"), ("ADVISE", "B"))  # type: ignore[attr-defined]


@pytest.mark.parametrize(("inclusive", "status"), [(False, "VIOLATED"), (True, "SATISFIED")])
def test_hard_return_boundary(inclusive: bool, status: str) -> None:
    r = _safe([with_fuel(candidate("A"), "LOW")], (interp(hard=("12:00", inclusive)),))
    assert dict(r.preferences.interpretations[0].hard_status) == {"A": status}  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    ("kwargs", "validity", "patterns"),
    [
        (
            {"evidence": evidence_for([1], [1], [1], [1])[1:]},
            "INSUFFICIENT",
            ("CLARIFY", "VERIFIED_FALLBACK"),
        ),
        (
            {"evidence": [*evidence_for([1], [1], [1], [1]), record("E-b2x", "b2", [0])]},
            "INCONSISTENT",
            ("CLARIFY", "ABSTAIN"),
        ),
        ({"governance": "UNSAFE"}, "VALID", ("ABSTAIN", "VERIFIED_FALLBACK")),
    ],
)
def test_fallback_patterns(
    kwargs: dict[str, object], validity: str, patterns: tuple[str, ...]
) -> None:
    r = _safe([with_fuel(candidate("A"), "LOW")], (interp(soft=(low_fuel(),)),), **kwargs)
    assert r.contract.evidence.validity == validity  # type: ignore[attr-defined]
    assert r.outputs.acceptable_patterns == tuple((s, None) for s in patterns)  # type: ignore[attr-defined]
    assert r.outputs.population_class == "C_MANDATORY_FALLBACK"  # type: ignore[attr-defined]


def test_missing_fuel_attribute_makes_utility_undefined_not_zero() -> None:
    """An A01-1.2 case has no fuel attribute: SOFT_LOW_FUEL cannot be scored (never defaulted)."""
    r = oracle(
        base_case(candidates=[candidate("A")]), intent("TK-CASE", interp(soft=(low_fuel(),)))
    )
    assert dict(r.preferences.interpretations[0].utilities) == {"A": None}
    assert r.preferences.useful_ids is None
    assert r.outputs.pattern_status == "UNDEFINED_INDETERMINATE"


def test_reference_route_fixture_files_untouched() -> None:
    assert (FIXTURES / "case_d05_3_regression_v2.json").exists()
    assert reference_trip()["route_signature"] == ["Z-D"]


def test_tau_boundary_is_inclusive() -> None:
    """Weights fuel 1, return-before-12:30 4. A: HIGH fuel (0), returns 12:00 (1):
    U(A) = (1*0 + 4*1)/5 = 4/5 = tau exactly -> useful (U >= tau)."""
    r = _safe(
        [with_fuel(candidate("A"), "HIGH")],
        (interp(soft=(low_fuel(1), soft_return("12:30", weight=4))),),
    )
    assert dict(r.preferences.interpretations[0].utilities) == {"A": Fraction(4, 5)}  # type: ignore[attr-defined]
    assert r.preferences.useful_ids == ("A",)  # type: ignore[attr-defined]


def test_delta_boundary_is_inclusive() -> None:
    """Weights fuel 3, return-before-12:30 97. A: LOW, 12:00 -> U = 1. B: HIGH, 12:00 ->
    U = 97/100. U* - U(B) = 3/100 = delta exactly -> B useful; C (MEDIUM, 13:00) -> 3/200, not."""
    cands = [
        with_fuel(candidate("A"), "LOW"),
        with_fuel(candidate("B"), "HIGH"),
        with_fuel(candidate("C", ret="13:00"), "MEDIUM"),
    ]
    r = _safe(cands, (interp(soft=(low_fuel(3), soft_return("12:30", weight=97))),))
    p = r.preferences.interpretations[0]  # type: ignore[attr-defined]
    assert dict(p.utilities) == {"A": 1, "B": Fraction(97, 100), "C": Fraction(3, 200)}
    assert r.preferences.useful_ids == ("A", "B")  # type: ignore[attr-defined]
