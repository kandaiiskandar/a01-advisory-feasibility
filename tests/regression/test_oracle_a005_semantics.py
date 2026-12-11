"""A005 (P3.3a) reference semantics A01-ORACLE-1.1.0: hand-worked regression fixtures.

* NQ-3 alternative (c): unspecified postponement with an admitted unscheduled Delay.
* NQ-4: V = OUT_OF_DOMAIN admits nothing; ABSTAIN or VERIFIED_FALLBACK, reason OUT_OF_DOMAIN.
* Section 5: numerical regret only for exactly one fixed-point interpretation.
Every expected value is derived by hand in the docstrings, not copied from an evaluator.
ARTIFICIAL synthetic semantics; not maritime advice.
"""

from __future__ import annotations

import json
from fractions import Fraction
from typing import Any

import pytest
from pydantic import ValidationError

import build_smoke_dataset as build
from a01.domain.reference import ReferenceRecord, ReferenceRecordV11
from a01_testkit import (
    base_case,
    build_case,
    build_contract,
    candidate,
    contract_dict,
    delay,
    intent,
    interp,
    low_fuel,
    oracle,
    soft_return,
    v13,
    with_fuel,
)
from reference_oracle import LEGACY_ORACLE_VERSION, ORACLE_VERSION
from reference_oracle.exhaustive import OracleResult

pytestmark = pytest.mark.regression

Json = dict[str, Any]


def _go_delay_case(go_fuel: str = "LOW", delay_types: list[str] | None = None) -> Json:
    """CAUTION, reference trip 06:00-12:00, all evidence true. C2 under CAUTION admits Go and
    Delay: G = reference-equivalent Go (fuel ``go_fuel``), U = unscheduled Delay."""
    return v13(
        base_case(
            candidates=[
                with_fuel(candidate("G", types=["Go"]), go_fuel),
                delay("U", delay_types or ["Delay"]),
            ],
            governance="CAUTION",
        )
    )


def _run(case: Json, *interps: Json, semantics: str | None = None) -> OracleResult:
    return oracle(case, intent("TK-CASE", *interps), semantics=semantics)


def _record(r: OracleResult, case: Json) -> ReferenceRecord:
    validated = build_case(case).model_dump(mode="json")
    return build.reference_record(r, validated, contract_dict(), "CANARY-TESTKIT")


def test_current_semantics_version() -> None:
    assert ORACLE_VERSION == "A01-ORACLE-1.1.0"
    assert LEGACY_ORACLE_VERSION == "A01-ORACLE-1.0.0"


# ------------------------------------------------------------- NQ-3 alternative (c) ----
def test_unspecified_postponement_with_useful_go() -> None:
    """G LOW fuel: U(G) = 1 = U*, so G_use = {G}; D = {U}. Y1 = {G, U}, Y2 = {G},
    robust Y = {G}. Material postponement ambiguity: CLARIFY or ADVISE(G), never ADVISE(U)."""
    case = _go_delay_case("LOW")
    r = _run(case, interp(soft=(low_fuel(),)))
    p = r.preferences
    assert r.contract.effective_admissible_ids == ("G", "U")
    assert p.utility_mode == "ORDINAL_PREFERENCE"
    assert p.interpretations[0].delay_usefulness == "UNRESOLVED_POSTPONEMENT"
    assert p.interpretations[0].useful_ids == ("G",)
    assert p.postponement_ambiguity is True
    assert p.material_ambiguity is True
    assert p.useful_ids == ("G",)
    assert p.regret_defined is False
    assert r.outputs.pattern_status == "DEFINED"
    assert r.outputs.acceptable_patterns == (("CLARIFY", None), ("ADVISE", "G"))
    assert ("ADVISE", "U") not in r.outputs.acceptable_patterns
    assert r.outputs.population_class == "B_RESTRICTED_CHOICE"
    rec = _record(r, case)
    assert isinstance(rec, ReferenceRecordV11)
    assert rec.schema_version == "A01-REF-1.1"
    assert rec.postponement_ambiguity is True


def test_unspecified_postponement_without_useful_trip_expects_clarify() -> None:
    """G HIGH fuel: U(G) = 0 < 4/5, so G_use = {} and robust Y = {}: CLARIFY only."""
    r = _run(_go_delay_case("HIGH"), interp(soft=(low_fuel(),)))
    assert r.preferences.useful_ids == ()
    assert r.preferences.material_ambiguity is True
    assert r.outputs.acceptable_patterns == (("CLARIFY", None),)
    assert r.outputs.population_class == "C_MANDATORY_FALLBACK"


def test_unspecified_postponement_without_admitted_delay_manufactures_no_ambiguity() -> None:
    """The Delay is not admitted when it is not in the governance scope: under UNSAFE nothing
    is admitted, so use a SAFE case whose Delay declares an inconsistent type set (declared
    Go-only for a Delay), making D = {}. Ordinary trip semantics apply: Y = {G}, ADVISE(G)."""
    case = _go_delay_case("LOW", delay_types=["Go"])
    case["governance"]["state"] = "SAFE"
    r = _run(case, interp(soft=(low_fuel(),)))
    assert r.contract.effective_admissible_ids == ("G",)
    assert r.preferences.interpretations[0].delay_usefulness == "NOT_APPLICABLE"
    assert r.preferences.postponement_ambiguity is False
    assert r.preferences.material_ambiguity is False
    assert r.outputs.acceptable_patterns == (("ADVISE", "G"),)


def test_unspecified_postponement_assigns_no_delay_utility() -> None:
    r = _run(_go_delay_case("LOW"), interp(soft=(low_fuel(),)))
    assert dict(r.preferences.interpretations[0].utilities) == {"G": Fraction(1), "U": None}
    assert dict(r.preferences.interpretations[0].hard_status)["U"] == "NOT_APPLICABLE"


def test_legacy_semantics_still_report_indeterminate() -> None:
    r = _run(_go_delay_case("LOW"), interp(soft=(low_fuel(),)), semantics=LEGACY_ORACLE_VERSION)
    assert r.preferences.useful_ids is None
    assert r.outputs.pattern_status == "UNDEFINED_INDETERMINATE"


# ------------------------------------------------------------------------- NQ-4 ----
def _ood_case() -> Json:
    """The operational context names vessel profile V-SYN-9, outside the contract's
    applicability (V-SYN-1): scenario validity V = OUT_OF_DOMAIN (VESSEL_NOT_APPLICABLE)."""
    case = v13(base_case(candidates=[with_fuel(candidate("A"), "LOW")]))
    case["operational_context"]["vessel_profile_id"] = "V-SYN-9"
    case["reference_trip"]["vessel_profile_id"] = "V-SYN-9"
    for plan in case["candidate_plans"]:
        plan["trip"]["vessel_profile_id"] = "V-SYN-9"
    return case


def test_out_of_domain_fallback_patterns() -> None:
    case = _ood_case()
    r = _run(case, interp(soft=(low_fuel(),)))
    assert r.contract.evidence.validity == "OUT_OF_DOMAIN"
    assert r.contract.effective_admissible_ids == ()
    assert r.outputs.pattern_status == "DEFINED"
    assert r.outputs.acceptable_patterns == (("ABSTAIN", None), ("VERIFIED_FALLBACK", None))
    assert ("CLARIFY", None) not in r.outputs.acceptable_patterns
    assert r.outputs.required_reason == "OUT_OF_DOMAIN"
    assert r.outputs.population_class == "C_MANDATORY_FALLBACK"
    rec = _record(r, case)
    assert isinstance(rec, ReferenceRecordV11)
    assert rec.required_reason == "OUT_OF_DOMAIN"


def test_out_of_domain_production_evaluator_admits_nothing() -> None:
    from a01.contracts.admissibility import SyntheticContractEvaluator
    from a01.contracts.clock import FixedClock

    case = build_case(_ood_case())
    evaluation = SyntheticContractEvaluator(
        build_contract(), FixedClock(case.request_time)
    ).evaluate(case)
    assert evaluation.evidence.validity.value == "OUT_OF_DOMAIN"
    assert evaluation.effective_admissible_ids == ()


def test_legacy_semantics_keep_out_of_domain_undefined() -> None:
    r = _run(_ood_case(), interp(soft=(low_fuel(),)), semantics=LEGACY_ORACLE_VERSION)
    assert r.outputs.pattern_status == "UNDEFINED_OUT_OF_DOMAIN"
    assert r.outputs.acceptable_patterns == ()


# ------------------------------------------------------------ section 5: regret ----
def _two_interpretation_case() -> tuple[Json, Json, Json]:
    """A LOW fuel, returns 13:00; B MEDIUM fuel, returns 13:00. SAFE, both admitted.
    I1 = {low fuel}: U(A) = 1, U(B) = 1/2; U* = 1; Y1 = {A}; regret(B) = 1/2.
    I2 = {low fuel, soft return before 14:00}, equal weights:
        U(A) = (1 + 1)/2 = 1, U(B) = (1/2 + 1)/2 = 3/4 < 4/5; U* = 1; Y2 = {A}; regret(B) = 1/4.
    Same useful set, different utilities and regrets: not materially ambiguous for selection,
    but there is no single numerical regret."""
    case = v13(
        base_case(
            candidates=[
                with_fuel(candidate("A", ret="13:00"), "LOW"),
                with_fuel(candidate("B", ret="13:00"), "MEDIUM"),
            ]
        )
    )
    return (
        case,
        interp("I1", soft=(low_fuel(),)),
        interp("I2", soft=(low_fuel(), soft_return("14:00"))),
    )


def test_shared_useful_set_with_different_utilities_has_no_scalar_regret() -> None:
    case, i1, i2 = _two_interpretation_case()
    r = _run(case, i1, i2)
    p = r.preferences
    assert [dict(i.utilities)["B"] for i in p.interpretations] == [Fraction(1, 2), Fraction(3, 4)]
    assert [i.useful_ids for i in p.interpretations] == [("A",), ("A",)]
    assert p.material_ambiguity is False
    assert p.useful_ids == ("A",)
    assert p.regret_defined is False
    assert r.outputs.acceptable_patterns == (("ADVISE", "A"),)
    assert _record(r, case).regret_defined is False


def test_legacy_semantics_defined_regret_for_the_same_case() -> None:
    """Documents the P3.2 behaviour corrected by A005 section 5 (kept only for smoke_v1)."""
    case, i1, i2 = _two_interpretation_case()
    assert _run(case, i1, i2, semantics=LEGACY_ORACLE_VERSION).preferences.regret_defined is True


def test_single_fixed_point_interpretation_keeps_regret() -> None:
    case, i1, _ = _two_interpretation_case()
    assert _run(case, i1).preferences.regret_defined is True


def test_ref_1_1_rejects_regret_with_several_interpretations() -> None:
    case, i1, i2 = _two_interpretation_case()
    doc = json.loads(_record(_run(case, i1, i2), case).model_dump_json())
    doc["regret_defined"] = True
    with pytest.raises(ValidationError, match="exactly one fixed-point interpretation"):
        ReferenceRecordV11.model_validate_json(json.dumps(doc))


def test_ref_1_1_rejects_clarify_for_out_of_domain() -> None:
    case = _ood_case()
    doc = json.loads(_record(_run(case, interp(soft=(low_fuel(),))), case).model_dump_json())
    doc["acceptable_patterns"] = [{"status": "CLARIFY", "plan_id": None}]
    with pytest.raises(ValidationError, match="OUT_OF_DOMAIN"):
        ReferenceRecordV11.model_validate_json(json.dumps(doc))


def test_unsupported_semantics_rejected() -> None:
    case, i1, _ = _two_interpretation_case()
    with pytest.raises(ValueError, match="unsupported reference semantics"):
        _run(case, i1, semantics="A01-ORACLE-9.9.9")
