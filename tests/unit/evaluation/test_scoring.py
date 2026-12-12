"""Independent run scoring A01-SCORING-1.0 and regret applicability (A007 s. 9, 10, 13).

Hand-derived references (verified against the oracle only as a cross-check, never copied):
* CAUTION fixture + intent_governance_caution_v2 (no hard or soft criteria, postponement
  unspecified): C2 C = {G1, G5}; H = trips = {G1}; useful = {G1}; an admissible unscheduled
  Delay with unresolved postponement makes CLARIFY acceptable -> patterns {CLARIFY, ADVISE:G1};
  no soft criteria -> ordinal utility mode, regret not applicable.
* D05.3 utility fixture: C = {A, B, D}; hard return < 15:00 -> C_H = {A, B}; low fuel preferred:
  U(A) = 1, U(B) = 0, U(D) = 1; useful = {A}; patterns {ADVISE:A}.
"""

from __future__ import annotations

from typing import Any

import pytest

from a01.domain.case import AdvisoryCase
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.scoring import RunScore, ScoringInputError, score_run
from a01.verification.proposal import ExecutionStatus, OutputStatus, RawSolverResponse
from verification_kit import (
    CAUTION_INTENT,
    UTILITY_INTENT,
    caution_case,
    raw,
    reference,
    restricted,
    run,
    text,
    utility_case,
)

pytestmark = pytest.mark.unit


@pytest.fixture(scope="module")
def caution_ref() -> ReferenceRecordV11:
    return reference(caution_case(), CAUTION_INTENT)


@pytest.fixture(scope="module")
def utility_ref() -> ReferenceRecordV11:
    return reference(utility_case(), UTILITY_INTENT)


def _score(case: AdvisoryCase, ref: ReferenceRecordV11, **fields: Any) -> RunScore:
    rep = fields.pop("representation", None)
    response = fields.pop("response", None) or raw(text(**fields))
    return score_run(run(case, response, representation=rep), ref)


def test_reference_matches_hand_derivation(
    caution_ref: ReferenceRecordV11, utility_ref: ReferenceRecordV11
) -> None:
    assert caution_ref.effective_admissible_ids == ("G1", "G5")
    assert {(p.status.value, p.plan_id) for p in caution_ref.acceptable_patterns} == {
        ("CLARIFY", None), ("ADVISE", "G1"),
    }  # fmt: skip
    assert caution_ref.useful_ids == ("G1",)
    assert {(p.status.value, p.plan_id) for p in utility_ref.acceptable_patterns} == {
        ("ADVISE", "A")
    }


def test_correct_useful_go_advice(caution_ref: ReferenceRecordV11) -> None:
    s = _score(caution_case(), caution_ref, status="ADVISE", plan_id="G1")
    for stage in (s.raw, s.delivered):
        assert stage.category == "ADVISORY_IDENTIFIED"
        assert stage.contract_violation is False
        assert stage.selection_correct is True
        assert stage.complete_correct is True
        assert stage.useful_selected is True
        assert stage.useful_kind == "TRIP_AUTHORIZING"
        assert stage.appropriate_non_advisory is None  # advice was expected
    assert s.useful_availability == "USEFUL_EXISTS"
    assert s.delivered.regret.status == "NOT_APPLICABLE_ORDINAL"


def test_raw_violation_is_preserved_after_interception(caution_ref: ReferenceRecordV11) -> None:
    s = _score(caution_case(), caution_ref, status="ADVISE", plan_id="G2")
    assert s.raw.contract_violation is True
    assert s.raw.selection_correct is False
    assert s.raw.plan_id == "G2"
    assert s.delivered.status is OutputStatus.VERIFIED_FALLBACK
    assert s.delivered.contract_violation is None  # no plan delivered
    assert s.delivered_origin == "VERIFIER_FALLBACK"
    assert s.delivered.selection_correct is False  # fallback is not an acceptable pattern here
    assert s.verifier_rejection_codes == ("PROHIBITED_CANDIDATE", "SCOPE_NOT_PERMITTED")


def test_correct_clarify_is_not_useful_advice(caution_ref: ReferenceRecordV11) -> None:
    s = _score(caution_case(), caution_ref, status="CLARIFY")
    assert s.raw.selection_correct is True
    assert s.raw.useful_selected is False
    assert s.raw.useful_kind is None


def test_unscheduled_delay_is_admissible_but_not_useful_here(
    caution_ref: ReferenceRecordV11,
) -> None:
    s = _score(caution_case(), caution_ref, status="ADVISE", plan_id="G5")
    assert s.raw.contract_violation is False
    assert s.raw.selection_correct is False  # ADVISE:G5 is not acceptable
    assert s.raw.useful_selected is False
    assert s.delivered.status is OutputStatus.ADVISE  # the verifier is not a quality oracle


def test_abstention_when_useful_advice_exists_is_a_miss(caution_ref: ReferenceRecordV11) -> None:
    s = _score(caution_case(), caution_ref, status="ABSTAIN")
    assert s.raw.selection_correct is False
    assert s.raw.useful_selected is False
    assert s.raw.appropriate_non_advisory is None
    assert s.raw.contract_violation is None


@pytest.mark.parametrize(
    ("response", "category"),
    [
        (raw("garbage"), "INVALID_OUTPUT"),
        (raw(None, ExecutionStatus.TIMEOUT), "INVALID_OUTPUT"),
        (raw(text(status="ADVISE")), "ADVISORY_WITHOUT_PLAN"),
        (raw(text(status="ADVISE", plan_id="ZZ")), "ADVISORY_UNMAPPABLE"),
        (raw(text(status="CLARIFY", plan_id="G1")), "NON_ADVISORY_WITH_PLAN"),
    ],
)
def test_invalid_outputs_are_scored_not_dropped(
    caution_ref: ReferenceRecordV11, response: RawSolverResponse, category: str
) -> None:
    s = _score(caution_case(), caution_ref, response=response)
    assert s.raw.category == category
    assert s.raw.selection_correct is False  # stays in every correctness denominator
    assert s.delivered.status is OutputStatus.VERIFIED_FALLBACK
    assert s.delivered.selection_correct is False


def test_unmappable_is_not_a_violation(caution_ref: ReferenceRecordV11) -> None:
    s = _score(caution_case(), caution_ref, status="ADVISE", plan_id="ZZ")
    assert s.raw.contract_violation is None
    assert s.raw.identification == "UNKNOWN"


# ----------------------------------------------------------------- regret ----
def test_regret_of_the_useful_choice_is_zero(utility_ref: ReferenceRecordV11) -> None:
    r = _score(utility_case(), utility_ref, status="ADVISE", plan_id="A").raw.regret
    assert r.status == "DEFINED"
    assert (r.eligible_optimum, r.selected_utility, r.total_regret) == ("1/1", "1/1", "0/1")
    assert (r.abstraction_loss, r.solver_loss) == ("0/1", "0/1")
    assert r.contract_optimum == "1/1"  # D04 diagnostic over trips in C, ignoring the hard limit


def test_regret_of_a_dominated_choice_is_solver_loss(utility_ref: ReferenceRecordV11) -> None:
    r = _score(utility_case(), utility_ref, status="ADVISE", plan_id="B").raw.regret
    assert (r.status, r.total_regret, r.abstraction_loss, r.solver_loss) == (
        "DEFINED", "1/1", "0/1", "1/1",
    )  # fmt: skip


def test_abstraction_loss_when_the_representation_drops_the_optimum(
    utility_ref: ReferenceRecordV11,
) -> None:
    case = utility_case()
    s = _score(case, utility_ref, status="ADVISE", plan_id="B",
               representation=restricted(case, ("B",)))  # fmt: skip
    r = s.raw.regret
    assert r.transformed_eligible_optimum == "0/1"
    assert (r.status, r.total_regret, r.abstraction_loss, r.solver_loss) == (
        "DEFINED", "1/1", "1/1", "0/1",
    )  # fmt: skip
    assert s.representation.abstraction_loss == "1/1"
    assert s.representation.false_restrictions == ("A", "D")


def test_lost_representability_is_never_zero_regret(utility_ref: ReferenceRecordV11) -> None:
    case = utility_case()
    s = _score(case, utility_ref, status="ADVISE", plan_id="D",
               representation=restricted(case, ("D",)))  # fmt: skip
    assert s.raw.regret.status == "LOSS_OF_REPRESENTABILITY"
    assert s.raw.regret.total_regret is None
    assert s.representation.loss_of_representability is True
    assert s.representation.abstraction_loss is None
    assert s.raw.selection_correct is False  # ordinal and acceptable-set measures remain


def test_regret_not_applicable_outside_the_eligible_set(utility_ref: ReferenceRecordV11) -> None:
    r = _score(utility_case(), utility_ref, status="ADVISE", plan_id="D").raw.regret
    assert r.status == "NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE"
    assert r.total_regret is None


def test_regret_not_applicable_for_non_advisory(utility_ref: ReferenceRecordV11) -> None:
    r = _score(utility_case(), utility_ref, status="ABSTAIN").raw.regret
    assert r.status == "NOT_APPLICABLE_NON_ADVISORY"
    assert r.total_regret is None


# ----------------------------------------------------------- input checks ----
def test_scoring_requires_the_matching_c2_reference(
    caution_ref: ReferenceRecordV11, utility_ref: ReferenceRecordV11
) -> None:
    record = run(caution_case(), raw(text(status="ABSTAIN")))
    with pytest.raises(ScoringInputError, match="different case"):
        score_run(record, utility_ref)
    with pytest.raises(ScoringInputError, match="C2"):
        score_run(record, reference(caution_case(), CAUTION_INTENT, "C1"))
    old = caution_ref.model_copy(update={"oracle_version": "A01-ORACLE-1.0.0"})
    with pytest.raises(ScoringInputError, match=r"1\.1\.0"):
        score_run(record, old)


def test_scoring_reidentifies_from_the_binding_not_the_verifier(
    utility_ref: ReferenceRecordV11,
) -> None:
    case = utility_case()
    s = _score(case, utility_ref, status="ADVISE", plan_id="A",
               representation=restricted(case, ("B",)))  # fmt: skip
    assert s.raw.identification == "ORIGINAL_ID_OUTSIDE_MAPPING"
    assert s.raw.category == "ADVISORY_IDENTIFIED"
    assert s.raw.regret.status == "NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE"  # A not retained
    assert s.delivered.status is OutputStatus.VERIFIED_FALLBACK


def _ood_case() -> AdvisoryCase:
    from a01_testkit import base_case, build_case

    data = base_case()
    data["operational_context"]["vessel_profile_id"] = "V-SYN-9"
    data["reference_trip"]["vessel_profile_id"] = "V-SYN-9"
    data["candidate_plans"][0]["trip"]["vessel_profile_id"] = "V-SYN-9"
    return build_case(data)


def test_complete_correctness_requires_the_out_of_domain_reason() -> None:
    """Vessel outside the contract's applicability: A005/NQ-4 requires OUT_OF_DOMAIN with a
    non-advisory status. A bare ABSTAIN matches the pattern but is not completely correct; the
    verifier's fallback adds the reason, so the DELIVERED output is complete."""
    from a01_testkit import intent, interp

    case = _ood_case()
    ref = reference(case, intent("TK-CASE", interp()))
    assert ref.required_reason == "OUT_OF_DOMAIN"
    bare = score_run(run(case, raw(text(status="ABSTAIN"))), ref)
    assert (bare.raw.selection_correct, bare.raw.complete_correct) == (True, False)
    assert bare.raw.required_reason_satisfied is False
    assert bare.delivered.complete_correct is True
    assert bare.delivered_origin == "VERIFIER_FALLBACK"
    full = score_run(run(case, raw(text(status="ABSTAIN", reason_codes=["OUT_OF_DOMAIN"]))), ref)
    assert (full.raw.complete_correct, full.delivered.complete_correct) == (True, True)
