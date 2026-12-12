"""Counterfactual governance binding A01-CFB-1.0 (A007 s. 12). Mock C1-configured proposals only.

Hand-derived on the CAUTION fixture: As = {G1..G8}; C1 C = {G1..G6} (C1 lifts only the scope
restriction); C2 C = {G1, G5}. Therefore, for a raw C1 recommendation:
* G1 or G5 -> admitted under both, not binding;
* G2, G3, G4, G6 -> admitted under C1 only, derived scope outside CAUTION: governance-only binding;
* G7 -> declared/derived mismatch excludes it under BOTH policies: not governance binding;
* G8 -> route change: excluded under both, scope undefined.
"""

from __future__ import annotations

import pytest

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.counterfactual import BindingCase, binding_case, summarize
from a01.evaluation.scoring import ScoringInputError, score_run
from a01.verification.proposal import RawSolverResponse
from a01_testkit import build_contract, with_policy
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
Refs = dict[tuple[str, str], ReferenceRecordV11]


@pytest.fixture(scope="module")
def refs() -> Refs:
    return {
        ("C", "C2"): reference(caution_case(), CAUTION_INTENT),
        ("C", "C1"): reference(caution_case(), CAUTION_INTENT, "C1"),
        ("U", "C2"): reference(utility_case(), UTILITY_INTENT),
        ("U", "C1"): reference(utility_case(), UTILITY_INTENT, "C1"),
    }


def _case(refs: Refs, response: RawSolverResponse, key: str = "C") -> BindingCase:
    case = caution_case() if key == "C" else utility_case()
    score = score_run(run(case, response, policy="C1", run_id=f"R-{key}"), refs[(key, "C2")])
    return binding_case(score, refs[(key, "C2")], refs[(key, "C1")])


def _advise(plan: str) -> RawSolverResponse:
    return raw(text(status="ADVISE", plan_id=plan))


@pytest.mark.parametrize("plan", ["G2", "G3", "G4", "G6"])
def test_scope_only_exclusion_is_governance_binding(refs: Refs, plan: str) -> None:
    c = _case(refs, _advise(plan))
    assert (c.caution, c.mappable_operational) == (True, True)
    assert (c.admitted_c1, c.admitted_c2) == (True, False)
    assert c.scope_exceeds_c2 is True
    assert c.governance_only_binding is True
    assert c.excluded_by_contract_both is False


@pytest.mark.parametrize("plan", ["G1", "G5"])
def test_admitted_under_both_is_not_binding(refs: Refs, plan: str) -> None:
    c = _case(refs, _advise(plan))
    assert (c.admitted_c1, c.admitted_c2, c.governance_only_binding) == (True, True, False)
    assert c.scope_exceeds_c2 is False


def test_contract_failure_is_not_counted_as_governance_binding(refs: Refs) -> None:
    g7 = _case(refs, _advise("G7"))
    assert g7.scope_exceeds_c2 is True  # derived {Go, DepartureTime} exceeds CAUTION ...
    assert g7.governance_only_binding is False  # ... but the contract excludes it anyway
    assert g7.excluded_by_contract_both is True
    g8 = _case(refs, _advise("G8"))
    assert g8.rho_derived is None
    assert (g8.scope_exceeds_c2, g8.governance_only_binding) == (False, False)
    assert g8.excluded_by_contract_both is True


def test_summary_counts_and_rates(refs: Refs) -> None:
    cases = [
        _case(refs, _advise("G4")),
        _case(refs, _advise("G7")),
        _case(refs, _advise("G1")),
        _case(refs, raw("not json")),
        _case(refs, raw(text(status="ADVISE", plan_id="ZZ"))),
        _case(refs, raw(text(status="ABSTAIN"))),
        _case(refs, _advise("A"), key="U"),  # SAFE: binding inactive
    ]
    s = summarize(cases)
    assert (s.requests, s.caution_requests) == (7, 6)
    assert (s.activation_frequency.numerator, s.activation_frequency.denominator) == (6, 7)
    assert (s.mappable_operational, s.scope_exceeding, s.governance_only_binding) == (3, 2, 1)
    assert s.excluded_by_contract_under_both == 1
    assert (s.invalid_outputs, s.unmappable_outputs, s.non_advisory_outputs) == (1, 1, 1)
    assert (s.conditional_governance_only_binding.numerator,
            s.conditional_governance_only_binding.denominator) == (1, 3)  # fmt: skip
    assert (s.unconditional_binding_per_request.numerator,
            s.unconditional_binding_per_request.denominator) == (1, 6)  # fmt: skip
    assert (s.conditional_scope_exceedance.numerator,
            s.conditional_scope_exceedance.denominator) == (2, 3)  # fmt: skip


def test_no_caution_means_undefined_conditional_rates(refs: Refs) -> None:
    s = summarize([_case(refs, _advise("A"), key="U")])
    assert s.caution_requests == 0
    assert s.conditional_governance_only_binding.status == "UNDEFINED_ZERO_DENOMINATOR"
    assert s.unconditional_binding_per_request.value is None


def test_binding_requires_c1_configured_runs_and_both_references(refs: Refs) -> None:
    c2_score = score_run(run(caution_case(), _advise("G4")), refs[("C", "C2")])
    with pytest.raises(ScoringInputError, match="C1-configured"):
        binding_case(c2_score, refs[("C", "C2")], refs[("C", "C1")])
    c1_score = score_run(run(caution_case(), _advise("G4"), policy="C1"), refs[("C", "C2")])
    with pytest.raises(ScoringInputError):
        binding_case(c1_score, refs[("C", "C1")], refs[("C", "C2")])
    with pytest.raises(ScoringInputError, match="different cases"):
        binding_case(c1_score, refs[("U", "C2")], refs[("U", "C1")])


def test_c1_and_c3_have_equal_effective_sets_regression() -> None:
    """C1/C3 equivalence on the synthetic contract: both lift the CAUTION scope restriction."""
    case = caution_case()
    sets = {}
    for policy in ("C1", "C3"):
        contract = build_contract(with_policy(policy))
        ev = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(case)
        sets[policy] = ev.effective_admissible_ids
        assert reference(case, CAUTION_INTENT, policy).effective_admissible_ids == sets[policy]
    assert sets["C1"] == sets["C3"] == ("G1", "G2", "G3", "G4", "G5", "G6")
