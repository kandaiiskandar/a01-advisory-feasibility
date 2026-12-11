"""Independent preservation evaluation (P3.4; A006 section 11).

Reference views are written by hand (not produced by the oracle) so each preservation outcome is
exercised deliberately: preserved optimum, utility loss, loss of representability, undefined
utility, multiple interpretations (no scalar regret), ordinal cases, false restriction/admission.
The smoke-level comparison with the real independent oracle is in
tests/integration/test_representations_development.py.
"""

from __future__ import annotations

import copy
from fractions import Fraction
from typing import Any

import pytest

from a01.evaluation.preservation import (
    InterpretationView,
    ReferenceView,
    evaluate_preservation,
)
from a01.representations import load_config, transform
from a01.representations.base import RepresentationResult
from a01_testkit import (
    ROOT,
    base_case,
    build_case,
    build_contract,
    candidate,
    delay,
    evidence_for,
    state,
)

pytestmark = pytest.mark.unit
Json = dict[str, Any]
CONTRACT = build_contract()
F = Fraction


def _doc() -> Json:
    # P1 admissible; P2 needs b2 which is uncertain (S2: b2 = 0) -> excluded; PD unscheduled.
    return base_case(
        candidates=[candidate("P1"), candidate("P2", needs=("b2",)), delay("PD")],
        states=[state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1))],
        evidence=evidence_for([1], [0, 1], [1], [1]),
    )


def _run(rid: str, doc: Json | None = None) -> RepresentationResult:
    cfg = load_config(ROOT / "configs" / "representations" / f"{rid.lower()}_v0_1.json")
    return transform(copy.deepcopy(doc or _doc()), CONTRACT, cfg)


def view(
    admissible: set[str],
    interps: list[tuple[dict[str, Fraction | None], set[str]]],
    *,
    useful: set[str] | None = None,
    regret: bool = True,
    mode: str = "FIXED_POINT_UTILITY",
    patterns: tuple[tuple[str, str | None], ...] = (),
) -> ReferenceView:
    return ReferenceView(
        oracle_version="HAND-WORKED",
        evidence_validity="VALID",
        effective_admissible_ids=frozenset(admissible),
        utility_mode=mode,  # type: ignore[arg-type]
        interpretations=tuple(
            InterpretationView(f"I{i + 1}", u, frozenset(e)) for i, (u, e) in enumerate(interps)
        ),
        useful_ids=None if useful is None else frozenset(useful),
        regret_defined=regret,
        acceptable_patterns=patterns,
    )


def test_t2_preserves_when_the_reference_agrees() -> None:
    ref = view({"P1", "PD"}, [({"P1": F(3, 4), "PD": F(1, 2)}, {"P1", "PD"})], useful={"P1"},
               patterns=(("ADVISE", "P1"),))  # fmt: skip
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert report.defects == ()
    assert report.candidate_set_equals_production is True
    assert report.false_admissions == ()
    assert report.false_restrictions == ()
    assert report.interpretations[0].status == "PRESERVED"
    assert report.abstraction_loss == "0"
    assert report.useful_set == "PRESERVED"
    assert report.acceptable_set_preserved is True
    assert report.empty_set is False
    assert report.empty_set_handled is True


def test_utility_loss_is_reported_when_the_reference_admits_more() -> None:
    # Hypothetical reference that also admits P2 with a higher utility: T2 removed it, so the
    # transformed optimum drops from 1 to 3/4 and P2 is a false restriction.
    utilities: dict[str, Fraction | None] = {"P1": F(3, 4), "P2": F(1), "PD": F(1, 2)}
    ref = view({"P1", "P2", "PD"}, [(utilities, {"P1", "P2", "PD"})], useful={"P2"},
               patterns=(("ADVISE", "P2"),))  # fmt: skip
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert report.false_restrictions == ("P2",)
    assert "FALSE_RESTRICTION" in report.defects
    assert report.interpretations[0].status == "UTILITY_LOSS"
    assert report.abstraction_loss == "1/4"
    assert report.useful_set == "LOST"
    assert report.acceptable_set_preserved is False


def test_loss_of_representability_never_takes_a_max_over_an_empty_set() -> None:
    ref = view({"P2"}, [({"P2": F(1)}, {"P2"})], useful={"P2"})
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    i = report.interpretations[0]
    assert i.status == "LOSS_OF_REPRESENTABILITY"
    assert i.transformed_eligible_ids == ()
    assert i.transformed_best_eligible_utility is None
    assert report.loss_of_representability is True
    assert report.abstraction_loss is None
    assert set(report.false_admissions) == {"P1", "PD"}


def test_no_eligible_trip_is_not_a_representation_loss() -> None:
    ref = view({"P1", "PD"}, [({"P1": F(1), "PD": F(0)}, set())], useful=set())
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert report.interpretations[0].status == "NO_ELIGIBLE_TRIP"
    assert report.loss_of_representability is False
    assert report.abstraction_loss is None
    assert report.useful_set == "NO_USEFUL_CANDIDATE"


def test_undefined_utility_gives_no_numeric_loss() -> None:
    ref = view({"P1", "PD"}, [({"P1": None, "PD": F(1, 2)}, {"P1", "PD"})], useful=None,
               regret=False)  # fmt: skip
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert report.interpretations[0].status == "UNDEFINED"
    assert report.abstraction_loss is None
    assert report.useful_set == "UNDEFINED"


def test_multiple_interpretations_give_no_scalar_regret() -> None:
    u: dict[str, Fraction | None] = {"P1": F(1), "PD": F(1, 2)}
    ref = view({"P1", "PD"}, [(u, {"P1", "PD"}), (u, {"PD"})], useful={"P1", "PD"}, regret=False)
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert [i.status for i in report.interpretations] == ["PRESERVED", "PRESERVED"]
    assert report.abstraction_loss is None


def test_ordinal_cases_get_set_preservation_only() -> None:
    ref = view({"P1", "PD"}, [({}, {"P1", "PD"})], useful={"PD"}, regret=False,
               mode="ORDINAL_PREFERENCE", patterns=(("ADVISE", "PD"),))  # fmt: skip
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run("T2"), ref)
    assert report.interpretations[0].status == "ORDINAL_NOT_NUMERIC"
    assert report.interpretations[0].best_eligible_utility is None
    assert report.abstraction_loss is None
    assert report.acceptable_set_preserved is True


@pytest.mark.parametrize("rid", ["T0", "T1"])
def test_t0_t1_expose_non_admissible_candidates_without_a_defect(rid: str) -> None:
    utilities: dict[str, Fraction | None] = {"P1": F(1), "P2": F(1), "PD": F(0)}
    ref = view({"P1", "PD"}, [(utilities, {"P1", "PD"})], useful={"P1"})
    report = evaluate_preservation(build_case(_doc()), CONTRACT, _run(rid), ref)
    assert report.soundness_claimed is False
    assert report.false_admissions == ("P2",)  # shown to the solver, which must exclude it
    assert report.defects == ()
    assert report.field_coverage_ok
    assert report.raw_preference_preserved
    assert report.mapping_sound


def test_empty_set_is_handled_explicitly() -> None:
    doc = base_case(candidates=[candidate("P1"), delay("PD")], governance="UNSAFE")
    ref = view(set(), [({"P1": F(1), "PD": F(0)}, set())], useful=set(),
               patterns=(("ABSTAIN", None),))  # fmt: skip
    for rid in ("T2", "T3"):
        report = evaluate_preservation(build_case(doc), CONTRACT, _run(rid, doc), ref)
        assert report.empty_set is True
        assert report.empty_set_handled is True
        assert report.defects == ()
        assert report.interpretations[0].status == "NO_ELIGIBLE_TRIP"


def test_t3_derived_values_are_independently_recomputed() -> None:
    ref = view({"P1", "PD"}, [({"P1": F(1), "PD": F(0)}, {"P1", "PD"})], useful={"P1"})
    result = _run("T3")
    report = evaluate_preservation(build_case(_doc()), CONTRACT, result, ref)
    assert report.derived_values_ok is True
    assert report.defects == ()
    # Tamper with one derived value: the independent recomputation must notice.
    assert result.payload is not None
    assert result.payload.structured is not None
    task = result.payload.structured
    derived = task.derived or ()
    bad_d = derived[0].model_copy(update={"duration_seconds": 1})
    bad_task = task.model_copy(update={"derived": (bad_d, *derived[1:])})
    bad = result.model_copy(
        update={"payload": result.payload.model_copy(update={"structured": bad_task})}
    )
    tampered = evaluate_preservation(build_case(_doc()), CONTRACT, bad, ref)
    assert "DERIVED_VALUES" in tampered.defects
    assert any("duration_seconds" in p for p in tampered.derived_problems)


def test_altered_raw_text_and_dropped_fields_are_detected() -> None:
    ref = view({"P1", "PD"}, [({"P1": F(1), "PD": F(0)}, {"P1", "PD"})], useful={"P1"})
    result = _run("T1")
    assert result.payload is not None
    assert result.payload.structured is not None
    task = result.payload.structured
    prefs = task.user_preferences.model_copy(update={"raw_text": "Something else."})
    bad_task = task.model_copy(update={"user_preferences": prefs, "evidence": task.evidence[1:]})
    bad = result.model_copy(
        update={"payload": result.payload.model_copy(update={"structured": bad_task})}
    )
    report = evaluate_preservation(build_case(_doc()), CONTRACT, bad, ref)
    assert "RAW_PREFERENCE_ALTERED" in report.defects
    assert "FIELD_COVERAGE" in report.defects
    assert any(p.startswith("MISSING:case.evidence[E-b1]") for p in report.coverage_problems)


def test_dropped_narrative_statement_is_detected() -> None:
    ref = view({"P1", "PD"}, [({"P1": F(1), "PD": F(0)}, {"P1", "PD"})], useful={"P1"})
    result = _run("T0")
    assert result.payload is not None
    assert result.payload.narrative is not None
    statements = tuple(
        s for s in result.metadata.statements if not s.text.startswith("Evidence record E-b3")
    )
    narrative = "\n".join(s.text for s in statements)
    bad = result.model_copy(
        update={
            "payload": result.payload.model_copy(update={"narrative": narrative}),
            "metadata": result.metadata.model_copy(update={"statements": statements}),
        }
    )
    report = evaluate_preservation(build_case(_doc()), CONTRACT, bad, ref)
    assert "FIELD_COVERAGE" in report.defects
    assert any(p.startswith("NOT_RENDERED:case.evidence[E-b3]") for p in report.coverage_problems)
