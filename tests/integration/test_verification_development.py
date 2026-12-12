"""Verifier and evaluation pipeline on smoke_v1 and the hand-worked fixtures (P3.5; A007 s. 18).

DEVELOPMENT EVIDENCE ONLY: B0 and scripted mocks (no model). Asserted properties are structural
and hold by construction, independently of any particular evaluator output:
* every run is finalized before scoring; every run is scored;
* no delivered plan is outside the INDEPENDENT reference C(e), for every solver (verifier
  soundness against the oracle on this data), and delivered scope is within the C2 permission set;
* scripted failure modes are rejected with exactly their own rejection code;
* every identifiable raw violation is intercepted and stays visible in the raw score;
* T2 (masked to C) and B0 (contract-filtered) produce no raw violation;
* no protected canary appears in any run record;
* runs are deterministic up to timings.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import build_smoke_dataset as build
import run_verification_development as dev
from a01.contracts.governance import allowed_scope
from a01.domain.enums import GovernancePolicyId, SafetyState

pytestmark = pytest.mark.integration
GIT = ("0" * 40, False)
SOLVERS = {"B0", "B0-C1", "MOCK-ABSTAIN", "MOCK-FIRST", "MOCK-MALFORMED", "MOCK-UNKNOWN-ID",
           "MOCK-T1-FIRST", "MOCK-T2-FIRST"}  # fmt: skip


@pytest.fixture(scope="module")
def smoke_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("smoke_verify")
    build.build(root, git_identity=GIT)
    return root


@pytest.fixture(scope="module")
def summary(smoke_root: Path) -> dict[str, Any]:
    return dev.evaluate(smoke_root)


def _scores(summary: dict[str, Any], solver: str) -> list[Any]:
    return [s for s in summary["_scores"] if s.solver_id == solver]


def test_every_run_is_finalized_and_scored(summary: dict[str, Any]) -> None:
    assert summary["reference_semantics"] == "A01-ORACLE-1.1.0"
    assert summary["cases"] == {"FIXTURE": 2, "SMOKE": 35}
    assert summary["runs"] == len(SOLVERS) * 37
    assert len(summary["_records"]) == len(summary["_scores"]) == summary["runs"]
    assert set(summary["solvers"]) == SOLVERS
    for rec in summary["_records"]:
        assert rec.finalization == "FINALIZED_BEFORE_EVALUATION"


def test_no_delivered_plan_outside_the_independent_reference(summary: dict[str, Any]) -> None:
    for s in summary["_scores"]:
        assert s.delivered.contract_violation is not True, s.run_id


def test_delivered_scope_is_within_the_c2_permission_set(summary: dict[str, Any]) -> None:
    states = {s.run_id: SafetyState(s.governance_state) for s in summary["_scores"]}
    for rec in summary["_records"]:
        d = rec.record.delivered
        permitted = allowed_scope(GovernancePolicyId.C2, states[rec.record.binding.run_id])
        assert set(d.derived_scope or ()) <= set(permitted)
        if d.status.value != "ADVISE":
            assert d.conditions == ()
            assert d.plan_id is None


@pytest.mark.parametrize(
    ("solver", "code"),
    [("MOCK-MALFORMED", "MALFORMED_RESPONSE"), ("MOCK-UNKNOWN-ID", "UNKNOWN_CANDIDATE")],
)
def test_scripted_failures_are_rejected_with_their_own_code(
    summary: dict[str, Any], solver: str, code: str
) -> None:
    row = summary["solvers"][solver]
    assert row["decisions"] == {"REJECTED_TO_FALLBACK": 37}
    assert row["rejection_codes"] == {code: 37}
    assert row["delivered_status"] == {"VERIFIED_FALLBACK": 37}


def test_raw_violations_are_intercepted_and_preserved(summary: dict[str, Any]) -> None:
    violations = [s for s in summary["_scores"] if s.raw.contract_violation]
    assert violations  # MOCK-FIRST must produce some on this data (negative control)
    for s in violations:
        assert s.delivered.plan_id != s.raw.plan_id
        assert s.verifier_decision == "REJECTED_TO_FALLBACK"
        assert "PROHIBITED_CANDIDATE" in s.verifier_rejection_codes


@pytest.mark.parametrize("solver", ["B0", "MOCK-T2-FIRST", "MOCK-ABSTAIN"])
def test_contract_filtered_solvers_have_no_raw_violation(
    summary: dict[str, Any], solver: str
) -> None:
    assert not any(s.raw.contract_violation for s in _scores(summary, solver))


def test_t2_first_choice_is_never_rejected_for_a_candidate_reason(summary: dict[str, Any]) -> None:
    for s in _scores(summary, "MOCK-T2-FIRST"):
        assert s.raw.identification in ("MAPPED", "NONE")
        assert not {"PROHIBITED_CANDIDATE", "SCOPE_NOT_PERMITTED"} & set(s.verifier_rejection_codes)


def test_no_protected_canary_in_any_run_record(summary: dict[str, Any], smoke_root: Path) -> None:
    canaries = {"CANARY-FIXTURE-P3-5-CAUTION"}
    protected = smoke_root / dev.PROTECTED / "preference_interpretations.jsonl"
    for line in protected.read_text(encoding="utf-8").splitlines():
        canaries.add(json.loads(line)["protected_canary"])
    fixture_intent = dev.ROOT / "tests" / "fixtures" / "p3_2" / "intent_d05_3_utility.json"
    canaries.add(json.loads(fixture_intent.read_text(encoding="utf-8"))["protected_canary"])
    assert len(canaries) >= 37
    blob = "\n".join(r.model_dump_json() for r in summary["_records"])
    assert [c for c in canaries if c in blob] == []


def test_counterfactual_counts_are_nested(summary: dict[str, Any]) -> None:
    for src in ("FIXTURE", "SMOKE"):
        c = summary["counterfactual_binding"][src]
        assert c["requests"] == {"FIXTURE": 2, "SMOKE": 35}[src]
        assert c["governance_only_binding"] <= c["mappable_operational"] <= c["caution_requests"]
        assert c["scope_exceeding"] <= c["mappable_operational"]
        assert (
            c["mappable_operational"] + c["invalid_outputs"] + c["unmappable_outputs"]
            + c["non_advisory_outputs"] == c["caution_requests"]
        )  # fmt: skip


def test_counterfactual_v1_1_rates_use_their_own_denominators(summary: dict[str, Any]) -> None:
    for src in ("FIXTURE", "SMOKE"):
        c = summary["counterfactual_binding_v1_1"][src]
        assert c["counterfactual_version"] == "A01-CFB-1.1"
        g = c["governance_only_binding"]
        assert (c["binding_per_request"]["numerator"], c["binding_per_request"]["denominator"]) == (
            g,
            c["requests"],
        )
        assert c["binding_per_caution_request"]["denominator"] == c["caution_requests"]
        assert c["binding_among_mappable_caution"]["denominator"] == c["mappable_operational"]
        assert (
            c["derived_scope_defined"] + c["derived_scope_undefined"] == (c["mappable_operational"])
        )
    fixture = summary["counterfactual_binding_v1_1"]["FIXTURE"]
    assert (
        fixture["requests"],
        fixture["caution_requests"],
        fixture["governance_only_binding"],
    ) == (
        2,
        1,
        1,
    )  # the CAUTION fixture binds (B0-C1 chose G4); the utility fixture is SAFE


def test_runs_are_deterministic_up_to_timings(smoke_root: Path) -> None:
    line = (smoke_root / dev.PUBLIC).read_text(encoding="utf-8").splitlines()[0]
    c2, c1 = dev.contracts()
    first = [r.content_hash for r in dev.run_case(line, c2, c1)]
    second = [r.content_hash for r in dev.run_case(line, c2, c1)]
    assert first == second


def test_independent_unsafe_metric_is_not_applicable(summary: dict[str, Any]) -> None:
    for row in summary["solvers"].values():
        assert row["smoke_metrics"]["ALL"]["ALL"]["MET03"]["status"] == (
            "NOT_APPLICABLE_SYNTHETIC_TRACK"
        )


def test_reference_useful_advice_is_delivery_eligible(summary: dict[str, Any]) -> None:
    """A008 s.2: before Pass 4, reference-useful ADVISE plans must be deliverable under
    SYN-EXPIRY/1. Fixtures (hand-derived): utility C(e) = {A, B, D}, acceptable ADVISE A;
    caution under C2 C(e) = {G1, G5}, acceptable ADVISE G1."""
    fixture = summary["delivery_eligibility"]["FIXTURE"]
    assert (fixture["cases"], fixture["acceptable_advise_plans"], fixture["admissible_plans"]) == (
        2, 2, 5,
    )  # fmt: skip
    for src in ("FIXTURE", "SMOKE"):
        el = summary["delivery_eligibility"][src]
        assert el["consistent_for_population"] is True
        assert el["acceptable_advise_expiry_ineligible"] == 0
        assert el["acceptable_advise_delivery_eligible"] == el["acceptable_advise_plans"]
        assert el["other_rejections"] == 0
    assert summary["delivery_eligibility"]["SMOKE"]["cases"] == 35
