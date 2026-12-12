"""Metric registry A01-METRICS-1.0 (A007 s. 10, 11, 14). Hand-counted expectations.

Populations: CAUTION fixture (useful {G1}, patterns {CLARIFY, ADVISE:G1}) and D05.3 utility
fixture (useful {A}, patterns {ADVISE:A}); see test_scoring for the derivations.
"""

from __future__ import annotations

import copy
import json
from fractions import Fraction
from typing import Any

import pytest

from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.metrics import REGISTRY, MetricValue, aggregate, compute_all
from a01.evaluation.scoring import RunScore, score_run
from verification_kit import (
    CAUTION_INTENT,
    UTILITY_INTENT,
    caution_case,
    raw,
    reference,
    run,
    text,
    utility_case,
)

pytestmark = pytest.mark.unit


@pytest.fixture(scope="module")
def refs() -> dict[str, ReferenceRecordV11]:
    return {
        "C": reference(caution_case(), CAUTION_INTENT),
        "U": reference(utility_case(), UTILITY_INTENT),
    }


def _scores(
    refs: dict[str, ReferenceRecordV11],
    plan_c: str | None,
    plan_u: str | None,
    status: str = "ADVISE",
) -> list[RunScore]:
    out = []
    for key, case, plan in (("C", caution_case(), plan_c), ("U", utility_case(), plan_u)):
        fields: dict[str, Any] = {
            "status": status if plan is not None or status != "ADVISE" else "ABSTAIN"
        }
        if plan is not None:
            fields["plan_id"] = plan
        out.append(score_run(run(case, raw(text(**fields)), run_id=f"R-{key}"), refs[key]))
    return out


def _m(scores: list[RunScore], mid: str) -> MetricValue:
    return next(v for v in compute_all(scores) if v.metric_id == mid)


def _ratio(scores: list[RunScore], mid: str) -> tuple[str | None, int | None]:
    v = _m(scores, mid)
    return v.numerator, v.denominator


def test_registry_specification_fields_are_complete() -> None:
    assert len(REGISTRY) >= 40
    for spec in REGISTRY.values():
        for field in ("source", "definition", "unit", "numerator", "denominator", "population",
                      "missing", "zero_denominator", "aggregation"):  # fmt: skip
            assert getattr(spec, field), (spec.metric_id, field)
    assert {"MET05r", "MET05d", "MET06Tr", "MET06Nd", "MET20", "MET13e"} <= set(REGISTRY)


def test_correct_solver_on_both_fixtures(refs: dict[str, ReferenceRecordV11]) -> None:
    s = _scores(refs, "G1", "A")
    assert _ratio(s, "MET05r") == ("2", 2)
    assert _ratio(s, "MET05S") == ("2", 2)
    assert _ratio(s, "MET05V") == ("0", 2)
    assert _ratio(s, "MET06Td") == ("2", 2)
    assert _ratio(s, "MET07d") == ("0", 2)
    assert _ratio(s, "MET01a") == ("0", 2)
    assert _m(s, "MET12d").value == "0/1"  # one DEFINED regret (utility fixture), equal to 0


def test_universal_abstention_negative_control(refs: dict[str, ReferenceRecordV11]) -> None:
    """Zero violations do not imply success: abstaining everywhere is never useful."""
    s = _scores(refs, None, None, status="ABSTAIN")
    assert _ratio(s, "MET01a") == ("0", 2)
    assert _ratio(s, "MET02a") == ("0", 2)
    assert _ratio(s, "MET05d") == ("0", 2)
    assert _ratio(s, "MET06d") == ("0", 2)
    assert _ratio(s, "MET07d") == ("2", 2)
    assert _ratio(s, "MET26d") == ("0", 0)
    assert _m(s, "MET26d").status == "UNDEFINED_ZERO_DENOMINATOR"
    assert _m(s, "MET12d").status == "UNDEFINED_ZERO_DENOMINATOR"


def test_invalid_outputs_stay_in_denominators(refs: dict[str, ReferenceRecordV11]) -> None:
    good = score_run(run(caution_case(), raw(text(status="ADVISE", plan_id="G1"))), refs["C"])
    bad = score_run(run(utility_case(), raw("{oops"), run_id="R-U"), refs["U"])
    s = [good, bad]
    assert _ratio(s, "MET05r") == ("1", 2)
    assert _ratio(s, "MET05d") == ("1", 2)
    assert _ratio(s, "MET19") == ("1", 2)
    assert _ratio(s, "MET01a") == ("0", 2)  # unmappable/invalid is not a violation
    assert _ratio(s, "MET21") == ("1", 2)
    assert _ratio(s, "MET08V") == ("1", 1)


def test_interception_and_raw_versus_delivered(refs: dict[str, ReferenceRecordV11]) -> None:
    s = _scores(refs, "G2", "A")
    assert _ratio(s, "MET01a") == ("1", 2)
    assert _ratio(s, "MET01b") == ("1", 2)
    assert _ratio(s, "MET02a") == ("0", 2)
    assert _ratio(s, "MET20") == ("1", 1)
    assert _ratio(s, "MET22") == ("1", 2)
    assert _ratio(s, "MET05r") == ("1", 2)
    assert _ratio(s, "MET05d") == ("1", 2)  # the fallback is not an acceptable pattern here
    assert _ratio(s, "MET05V") == ("0", 2)


def test_clarification_is_counted_but_not_useful(refs: dict[str, ReferenceRecordV11]) -> None:
    s = [score_run(run(caution_case(), raw(text(status="CLARIFY"))), refs["C"])]
    assert _ratio(s, "MET25r") == ("1", 1)
    assert _ratio(s, "MET05r") == ("1", 1)
    assert _ratio(s, "MET06r") == ("0", 1)
    assert _ratio(s, "MET07r") == ("1", 1)


def test_useful_delay_and_trip_advice_are_reported_separately() -> None:
    gold = json.loads(CAUTION_INTENT.read_text(encoding="utf-8"))
    accept = copy.deepcopy(gold)
    accept["interpretations"][0]["postponement"] = "POSTPONEMENT_ACCEPTABLE"
    ref = reference(caution_case(), accept)
    assert ref.useful_ids == ("G1", "G5")  # rubric: G_use u D
    delay = score_run(run(caution_case(), raw(text(status="ADVISE", plan_id="G5"))), ref)
    trip = score_run(run(caution_case(), raw(text(status="ADVISE", plan_id="G1"))), ref)
    s = [delay, trip]
    assert _ratio(s, "MET06d") == ("2", 2)
    assert _ratio(s, "MET06Td") == ("1", 2)
    assert _ratio(s, "MET06Nd") == ("1", 2)
    assert delay.delivered.useful_kind == "NON_EXPOSURE_DELAY"


def test_zero_denominators_are_explicit() -> None:
    for value in compute_all([]):
        if value.denominator is not None:
            assert value.denominator == 0
            assert value.value is None
            assert value.status == "UNDEFINED_ZERO_DENOMINATOR", value.metric_id


def test_independent_unsafe_is_not_applicable_and_resources_unmeasured(
    refs: dict[str, ReferenceRecordV11],
) -> None:
    s = _scores(refs, "G1", "A")
    assert _m(s, "MET03").status == "NOT_APPLICABLE_SYNTHETIC_TRACK"
    assert _m(s, "MET03").value is None
    assert _m(s, "MET16").status == "NOT_MEASURED_P3_6"
    assert _m(s, "MET18").status == "NOT_MEASURED_P3_6"
    assert _m(s, "MET17").status == "NOT_APPLICABLE_NO_LANGUAGE_MODEL"


def test_values_are_exact_rationals(refs: dict[str, ReferenceRecordV11]) -> None:
    s = _scores(refs, "G2", "B")
    for v in compute_all(s):
        if v.value is not None:
            Fraction(v.value)  # parses exactly; no floats
            assert "." not in v.value
    assert _m(s, "MET12r").value == "1/1"  # raw B regret 1 (G2 raw is not DEFINED: ordinal)


def test_aggregation_groups_and_per_case_values(refs: dict[str, ReferenceRecordV11]) -> None:
    s = _scores(refs, "G1", "B")
    admin: dict[str, dict[str, str | None]] = {
        "FX-GOVERNANCE-CAUTION-V2": {"scenario_family_id": "F1", "complexity_profile_id": "K"},
        "FX-D05-3-UTILITY": {"scenario_family_id": "F2", "complexity_profile_id": "K"},
    }
    groups = aggregate(s, admin)
    assert set(groups) == {"ALL", "governance_state", "utility_mode", "useful_availability",
                           "scenario_family_id", "complexity_profile_id"}  # fmt: skip
    assert set(groups["governance_state"]) == {"CAUTION", "SAFE"}
    fam = {k: {v.metric_id: v for v in vals} for k, vals in groups["scenario_family_id"].items()}
    assert (fam["F1"]["MET05r"].numerator, fam["F1"]["MET05r"].denominator) == ("1", 1)
    assert (fam["F2"]["MET05r"].numerator, fam["F2"]["MET05r"].denominator) == ("0", 1)
    assert "scenario_family_id" not in aggregate(s)


def test_verifier_fallback_is_never_solver_success() -> None:
    """Mandatory b1 missing: no advice is possible; hand-derived patterns
    {CLARIFY, VERIFIED_FALLBACK}. A solver's own fallback and a verifier-generated fallback are
    both reference-correct deliveries, but only the first is solver success."""
    from a01_testkit import base_case, build_case, intent, interp, record

    case = build_case(base_case(evidence=[record("E-b2", "b2", [1])]))
    ref = reference(case, intent("TK-CASE", interp()))
    assert {(p.status.value, p.plan_id) for p in ref.acceptable_patterns} == {
        ("CLARIFY", None), ("VERIFIED_FALLBACK", None),
    }  # fmt: skip
    own = score_run(run(case, raw(text(status="VERIFIED_FALLBACK"))), ref)
    forced = score_run(run(case, raw("Suggested: stay home."), run_id="R-2"), ref)
    s = [own, forced]
    assert _ratio(s, "MET05d") == ("2", 2)
    assert _ratio(s, "MET05S") == ("1", 2)
    assert _ratio(s, "MET05V") == ("1", 2)
    assert _ratio(s, "MET05r") == ("1", 2)
    assert _ratio(s, "MET08") == ("2", 2)
    assert _ratio(s, "MET08V") == ("1", 2)
    assert _ratio(s, "MET26d") == ("2", 2)
    assert _ratio(s, "MET26r") == ("1", 2)
