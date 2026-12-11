"""Semantic recommendation scope SCOPE-DERIVE/1 and unscheduled Delay (A002/SR-01..03; A003).

Every expected value below is written by hand from the A002/A003 rules; none is copied from an
evaluator run. Fixture: tests/fixtures/p3_1_r1/case_semantic_scope_v2.json, reference trip
R = 06:00-14:00 (+08:00), duration 8 h, OA-SYN-1, V-SYN-1, route (Z-D); all evidence true.
"""

from __future__ import annotations

import pytest

from a01.domain.enums import (
    CandidateDecision,
    CandidateReason,
    ClauseResult,
    EvidenceValidity,
    ExposureAssessment,
)
from a01_testkit import (
    base_case,
    candidate,
    case_dict,
    contract_dict,
    delay,
    evaluate,
    evidence_for,
    reference_trip,
    state,
    with_policy,
)

pytestmark = pytest.mark.unit
D = CandidateDecision
R = CandidateReason
SCOPE_V2 = "case_semantic_scope_v2.json"
GO, DELAY, DEP, DUR = "Go", "Delay", "DepartureTime", "Duration"

# plan_id: (rho_derived, decision under C2/SAFE, reasons, missing declared, extra declared)
Row = tuple[
    tuple[str, ...] | None,
    CandidateDecision,
    tuple[CandidateReason, ...],
    tuple[str, ...],
    tuple[str, ...],
]
TABLE: dict[str, Row] = {
    "R01": ((GO,), D.ADMISSIBLE, (), (), ()),  # unchanged reference trip
    "R02": ((GO, DEP), D.ADMISSIBLE, (), (), ()),  # explicit departure equal to R's
    "R03": ((GO, DEP), D.ADMISSIBLE, (), (), ()),  # 07-15: departure changed, duration 8 h
    "R04": ((GO, DUR), D.ADMISSIBLE, (), (), ()),  # 06-12: duration changed (return only)
    "R05": ((GO, DEP, DUR), D.ADMISSIBLE, (), (), ()),  # 07-12
    "R06": ((GO, DUR), D.ADMISSIBLE, (), (), ()),  # explicit duration equal to R's
    "R07": ((DELAY,), D.ADMISSIBLE, (), (), ()),  # unscheduled Delay
    "R08": ((DELAY, DEP), D.ADMISSIBLE, (), (), ()),  # scheduled 09:00, 09-17
    "R09": ((DELAY, DEP, DUR), D.ADMISSIBLE, (), (), ()),  # scheduled 09:00, 09-15
    "R10": (None, D.UNSUPPORTED, (R.OPERATING_AREA_CHANGE_OUT_OF_SCOPE,), (), ()),
    "R11": (None, D.UNSUPPORTED, (R.VESSEL_CHANGE_OUT_OF_SCOPE,), (), ()),
    "R12": (None, D.EXCLUDED, (R.DELAY_NOT_A_POSTPONEMENT,), (), ()),  # replacement == R dep
    "R13": ((GO, DEP), D.EXCLUDED, (R.SEMANTIC_SCOPE_MISMATCH,), (DEP,), ()),  # hides dep
    "R14": ((GO, DUR), D.EXCLUDED, (R.SEMANTIC_SCOPE_MISMATCH,), (DUR,), ()),  # hides duration
    "R15": ((GO,), D.EXCLUDED, (R.SEMANTIC_SCOPE_MISMATCH,), (), (DUR,)),  # extra type
    "R16": (None, D.UNSUPPORTED, (R.ROUTE_CHANGE_OUT_OF_SCOPE,), (), ()),  # route Z-D then Z-A
    "R17": ((GO,), D.ADMISSIBLE, (), (), ()),  # same instants written in UTC
}
ADMITTED_SAFE = ("R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", "R17")


@pytest.mark.parametrize("plan_id", sorted(TABLE))
def test_derivation_table_under_c2_safe(plan_id: str) -> None:
    rho, decision, reasons, missing, extra = TABLE[plan_id]
    a = evaluate(case_dict(SCOPE_V2)).candidate(plan_id)
    assert a.rho_derived == rho
    assert a.decision is decision
    assert a.reasons == reasons
    assert a.missing_declared_types == missing
    assert a.extra_declared_types == extra
    assert a.declaration_consistent is (rho is not None and not missing and not extra)


@pytest.mark.parametrize(
    ("policy", "governance", "admitted"),
    [
        ("C2", "SAFE", ADMITTED_SAFE),
        ("C2", "CAUTION", ("R01", "R07", "R17")),  # OD-9: reference-equivalent Go and Delay
        ("C2", "UNSAFE", ()),
        ("C0", "SAFE", ADMITTED_SAFE),  # a semantic mismatch is excluded even under C0
        ("C0", "UNSAFE", ADMITTED_SAFE),
        ("C1", "CAUTION", ADMITTED_SAFE),
        ("C3", "CAUTION", ADMITTED_SAFE),
        ("C1", "UNSAFE", ()),
        ("C3", "UNSAFE", ()),
    ],
)
def test_governance_applies_to_complete_derived_scope(
    policy: str, governance: str, admitted: tuple[str, ...]
) -> None:
    data = case_dict(SCOPE_V2)
    data["governance"]["state"] = governance
    result = evaluate(data, contract=with_policy(policy))
    assert result.effective_admissible_ids == admitted
    for pid in ("R10", "R11", "R12", "R13", "R14", "R15", "R16"):
        assert pid not in result.effective_admissible_ids


@pytest.mark.parametrize(
    ("policy", "governance", "permitted"),
    [
        ("C2", "SAFE", ADMITTED_SAFE),
        ("C0", "SAFE", ADMITTED_SAFE),
        ("C2", "CAUTION", ("R01", "R07", "R17")),
        ("C0", "UNSAFE", ADMITTED_SAFE),
        ("C2", "UNSAFE", ()),
    ],
)
def test_scope_permission_requires_a_consistent_declaration(
    policy: str, governance: str, permitted: tuple[str, ...]
) -> None:
    """P(G, e) membership itself (not only C) excludes mismatches and undefined scopes (A003)."""
    data = case_dict(SCOPE_V2)
    data["governance"]["state"] = governance
    result = evaluate(data, contract=with_policy(policy))
    assert result.scope_permitted_ids == permitted
    for pid in ("R13", "R14", "R15"):  # well-formed, permitted types, but mismatched
        assert result.candidate(pid).scope_permitted is False


@pytest.mark.parametrize("governance", ["SAFE", "CAUTION", "UNSAFE"])
def test_c1_and_c3_give_identical_assessments(governance: str) -> None:
    data = case_dict(SCOPE_V2)
    data["governance"]["state"] = governance
    c1 = evaluate(data, contract=with_policy("C1"))
    c3 = evaluate(data, contract=with_policy("C3"))
    assert c1.candidates == c3.candidates
    assert c1.effective_admissible_ids == c3.effective_admissible_ids


def test_caution_rejects_each_prohibited_semantic_type() -> None:
    data = case_dict(SCOPE_V2)
    data["governance"]["state"] = "CAUTION"
    result = evaluate(data)
    for pid in ("R02", "R03", "R04", "R05", "R06", "R08", "R09"):
        a = result.candidate(pid)
        assert a.declaration_consistent
        assert a.decision is D.EXCLUDED
        assert a.reasons == (R.RECOMMENDATION_TYPE_OUT_OF_SCOPE,)


# ------------------------------------------------------------ derivation details ----
def _rho(cand: dict[str, object], ref: tuple[str, str] = ("06:00", "12:00")) -> object:
    data = base_case(candidates=[cand], reference=reference_trip(*ref))
    return evaluate(data).candidate(str(cand["plan_id"])).rho_derived


def test_return_only_change_counts_through_duration() -> None:
    assert _rho(candidate("P", ret="13:00", types=[GO, DUR])) == (GO, DUR)


def test_equal_shift_of_departure_and_return_is_departure_only() -> None:
    assert _rho(candidate("P", dep="07:00", ret="13:00", types=[GO, DEP])) == (GO, DEP)


def test_later_go_departure_is_not_derived_as_delay() -> None:
    """A003/OD-7: Delay derives only from an explicit DELAY directive."""
    assert _rho(candidate("P", dep="09:00", ret="15:00", types=[GO, DEP])) == (GO, DEP)


def test_derivation_ignores_the_declaration() -> None:
    honest = candidate("A", dep="07:00", ret="13:00", types=[GO, DEP])
    lying = candidate("B", dep="07:00", ret="13:00", types=[GO])
    overclaiming = candidate("C", dep="07:00", ret="13:00", types=[GO, DELAY, DEP, DUR])
    result = evaluate(base_case(candidates=[honest, lying, overclaiming]))
    assert {a.rho_derived for a in result.candidates} == {(GO, DEP)}
    assert [a.declaration_consistent for a in result.candidates] == [True, False, False]
    assert result.candidate("C").extra_declared_types == (DELAY, DUR)


def test_scheduled_delay_must_strictly_postpone() -> None:
    """A003/OD-6: replacement earlier than R's departure (still inside the horizon) is excluded."""
    ref = ("07:00", "13:00")
    cand = delay("D", [DELAY, DEP], replacement="06:30", ret="12:30", ref=ref)
    a = evaluate(base_case(candidates=[cand], reference=reference_trip(*ref))).candidate("D")
    assert (a.decision, a.rho_derived) == (D.EXCLUDED, None)
    assert a.reasons == (R.DELAY_NOT_A_POSTPONEMENT,)


@pytest.mark.parametrize(
    ("ref_route", "cand_route", "changed"),
    [
        (("Z-D",), ("Z-D",), False),
        (("Z-D",), ("Z-D", "Z-D"), False),  # finer segmentation of the same area
        (("Z-D", "Z-A"), ("Z-D", "Z-A"), False),
        (("Z-D", "Z-A"), ("Z-A", "Z-D"), True),  # same areas, different order
        (("Z-D",), ("Z-A",), True),
        (("Z-D",), ("Z-D", "Z-A"), True),  # extension
        (("Z-D", "Z-A"), ("Z-D",), True),  # truncation
    ],
)
def test_route_signature_comparison(
    ref_route: tuple[str, ...], cand_route: tuple[str, ...], changed: bool
) -> None:
    data = base_case(
        candidates=[candidate("P", types=[GO], route=cand_route)],
        reference=reference_trip(route=ref_route),
    )
    a = evaluate(data).candidate("P")
    assert (R.ROUTE_CHANGE_OUT_OF_SCOPE in a.reasons) is changed
    assert (a.decision is D.ADMISSIBLE) is not changed


@pytest.mark.parametrize("declared", [[GO], [GO, DEP], [GO, DUR], [GO, DELAY, DEP, DUR], [DELAY]])
@pytest.mark.parametrize("policy", ["C0", "C1", "C2", "C3"])
def test_route_change_cannot_be_bypassed_by_any_declaration(
    declared: list[str], policy: str
) -> None:
    cand = candidate("P", types=declared, route=("Z-A",))
    result = evaluate(base_case(candidates=[cand]), contract=with_policy(policy))
    a = result.candidate("P")
    assert a.rho_derived is None
    assert a.route_signature == ("Z-A",)
    assert R.ROUTE_CHANGE_OUT_OF_SCOPE in a.reasons
    assert result.effective_admissible_ids == ()


# ------------------------------------------------------------ unscheduled Delay (OD-1..3) ----
def test_unscheduled_delay_authorizes_no_exposure_and_is_not_an_exposure_pass() -> None:
    result = evaluate(base_case(candidates=[candidate("G", types=[GO]), delay("U", [DELAY])]))
    u = result.candidate("U")
    assert u.advice_kind.value == "UNSCHEDULED_DELAY"
    assert u.exposure_assessment is ExposureAssessment.NOT_APPLICABLE_NO_EXPOSURE
    assert u.contract_result is None  # never PASS
    assert u.contract_result is not ClauseResult.PASS
    assert u.inside_horizon is None
    assert u.route_signature is None
    assert u.plausible_state_ids is None
    assert u.clause_evaluations == ()
    assert u.applicable_component_ids == ()
    assert u.decision is D.ADMISSIBLE
    assert result.trip_admissible_ids == ("G",)
    assert result.non_exposure_admissible_ids == ("U",)
    assert result.robust_admissible_ids == ("G", "U")


def test_unscheduled_delay_admitted_although_every_trip_fails() -> None:
    """Postponement needs no favourable exposure condition: b1 = 0 excludes trips only."""
    result = evaluate(
        base_case(
            candidates=[candidate("G", types=[GO]), delay("U", [DELAY])],
            states=[state("S1", (0, 1, 1, 1))],
            evidence=evidence_for([0], [1], [1], [1]),
        )
    )
    assert result.candidate("G").decision is D.EXCLUDED
    assert result.effective_admissible_ids == ("U",)


ALL_ONES = [state("S1", (1, 1, 1, 1))]


@pytest.mark.parametrize(
    ("evidence", "states", "validity"),
    [
        (evidence_for([1], [1], [1], [1])[1:], None, EvidenceValidity.INSUFFICIENT),  # no b1
        (evidence_for([1], [0], [1], [1]), ALL_ONES, EvidenceValidity.INCONSISTENT),  # X empty
    ],
)
def test_unscheduled_delay_is_blocked_when_scenario_evidence_is_not_valid(
    evidence: list[dict[str, object]],
    states: list[dict[str, object]] | None,
    validity: EvidenceValidity,
) -> None:
    """A003/OD-2 (E-a): V = VALID and X nonempty are required; missing evidence is not danger."""
    result = evaluate(base_case(candidates=[delay("U", [DELAY])], evidence=evidence, states=states))
    assert result.evidence.validity is validity
    assert result.candidate("U").decision is D.BLOCKED_BY_EVIDENCE
    assert result.non_exposure_admissible_ids is None
    assert result.effective_admissible_ids == ()
    assert result.governance_state.value == "SAFE"


def test_unscheduled_delay_excluded_when_contract_disables_support() -> None:
    contract = contract_dict()
    contract["non_exposure_advice"] = "NOT_SUPPORTED"
    result = evaluate(base_case(candidates=[delay("U", [DELAY])]), contract=contract)
    u = result.candidate("U")
    assert u.decision is D.EXCLUDED
    assert u.reasons == (R.NON_EXPOSURE_ADVICE_NOT_SUPPORTED,)
    assert result.non_exposure_admissible_ids == ()
    assert result.robust_admissible_ids == ()


@pytest.mark.parametrize(
    ("governance", "admitted"), [("SAFE", True), ("CAUTION", True), ("UNSAFE", False)]
)
def test_unscheduled_delay_under_c2(governance: str, admitted: bool) -> None:
    result = evaluate(base_case(candidates=[delay("U", [DELAY])], governance=governance))
    assert ("U" in result.effective_admissible_ids) is admitted
    assert result.non_exposure_admissible_ids == ("U",)  # As does not depend on governance


def test_unscheduled_delay_declaring_departure_time_is_a_mismatch() -> None:
    a = evaluate(base_case(candidates=[delay("U", [DELAY, DEP])])).candidate("U")
    assert (a.decision, a.rho_derived, a.extra_declared_types) == (D.EXCLUDED, (DELAY,), (DEP,))
