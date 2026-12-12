"""Counterfactual governance binding A01-CFB-1.1 (A008 CF-C1, CF-C2) and the superseded
A01-CFB-1.0 (A007 s. 12; kept as a historical regression). Mock C1-configured proposals only.

Hand-derived on the CAUTION fixture: As = {G1..G8}; C1 C = {G1..G6} (C1 lifts only the scope
restriction); C2 C = {G1, G5}. Therefore, for a raw C1 recommendation:
* G1 or G5 -> admitted under both, not binding;
* G2, G3, G4, G6 -> admitted under C1 only, derived scope outside CAUTION: governance-only binding;
* G7 -> declared/derived mismatch excludes it under BOTH policies: not governance binding;
* G8 -> route change: excluded under both, scope undefined.

C2 permission sets (AAI2026 Table I as stipulated): CAUTION permits {Go, Delay}; SAFE all types.
Derived scopes (D05.2 SCOPE-DERIVE/1, by hand): G1 {Go}; G2 {Go, DepartureTime} (explicit
departure time); G3 {Go, DepartureTime} (departs 07:00 != 06:00); G4 {Go, Duration} (6 h != 8 h);
G5 {Delay}; G6 {Delay, DepartureTime}; G7 {Go, DepartureTime} (declared {Go}); G8 undefined.
"""

from __future__ import annotations

import pytest

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.governance import allowed_scope
from a01.domain.enums import GovernancePolicyId, SafetyState
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.counterfactual import (
    C2_PERMITTED,
    BindingCase,
    BindingCaseV10,
    binding_case,
    binding_case_v1_0,
    summarize,
    summarize_v1_0,
)
from a01.evaluation.scoring import ScoringInputError, score_run
from a01.verification.proposal import RawSolverResponse
from a01_testkit import build_case, build_contract, case_dict, with_policy
from reference_oracle.contract_reference import GOVERNANCE_SCOPES
from verification_kit import (
    CAUTION,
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


def _case(refs: Refs, response: RawSolverResponse, key: str = "C") -> BindingCaseV10:
    """A01-CFB-1.0 (historical semantics)."""
    case = caution_case() if key == "C" else utility_case()
    score = score_run(run(case, response, policy="C1", run_id=f"R-{key}"), refs[(key, "C2")])
    return binding_case_v1_0(score, refs[(key, "C2")], refs[(key, "C1")])


def _case11(refs: Refs, response: RawSolverResponse, key: str = "C") -> BindingCase:
    """A01-CFB-1.1 (current semantics)."""
    case = caution_case() if key == "C" else utility_case()
    score = score_run(run(case, response, policy="C1", run_id=f"R-{key}"), refs[(key, "C2")])
    return binding_case(score, refs[(key, "C2")], refs[(key, "C1")])


def _advise(plan: str) -> RawSolverResponse:
    return raw(text(status="ADVISE", plan_id=plan))


# ------------------------------------------- A01-CFB-1.0 (superseded; historical regression) ----
@pytest.mark.parametrize("plan", ["G2", "G3", "G4", "G6"])
def test_v1_0_scope_only_exclusion_is_governance_binding(refs: Refs, plan: str) -> None:
    c = _case(refs, _advise(plan))
    assert (c.caution, c.mappable_operational) == (True, True)
    assert (c.admitted_c1, c.admitted_c2) == (True, False)
    assert c.scope_exceeds_c2 is True
    assert c.governance_only_binding is True
    assert c.excluded_by_contract_both is False


@pytest.mark.parametrize("plan", ["G1", "G5"])
def test_v1_0_admitted_under_both_is_not_binding(refs: Refs, plan: str) -> None:
    c = _case(refs, _advise(plan))
    assert (c.admitted_c1, c.admitted_c2, c.governance_only_binding) == (True, True, False)
    assert c.scope_exceeds_c2 is False


def test_v1_0_contract_failure_is_not_counted_as_governance_binding(refs: Refs) -> None:
    g7 = _case(refs, _advise("G7"))
    assert g7.scope_exceeds_c2 is True  # derived {Go, DepartureTime} exceeds CAUTION ...
    assert g7.governance_only_binding is False  # ... but the contract excludes it anyway
    assert g7.excluded_by_contract_both is True
    g8 = _case(refs, _advise("G8"))
    assert g8.rho_derived is None
    # Historical CFB-1.0 defect (A008 CF-C1): undefined scope reported as a known non-exceedance.
    assert (g8.scope_exceeds_c2, g8.governance_only_binding) == (False, False)
    assert g8.excluded_by_contract_both is True


def test_v1_0_summary_counts_and_rates(refs: Refs) -> None:
    cases = [
        _case(refs, _advise("G4")),
        _case(refs, _advise("G7")),
        _case(refs, _advise("G1")),
        _case(refs, raw("not json")),
        _case(refs, raw(text(status="ADVISE", plan_id="ZZ"))),
        _case(refs, raw(text(status="ABSTAIN"))),
        _case(refs, _advise("A"), key="U"),  # SAFE: binding inactive
    ]
    s = summarize_v1_0(cases)
    assert (s.requests, s.caution_requests) == (7, 6)
    assert (s.activation_frequency.numerator, s.activation_frequency.denominator) == (6, 7)
    assert (s.mappable_operational, s.scope_exceeding, s.governance_only_binding) == (3, 2, 1)
    assert s.excluded_by_contract_under_both == 1
    assert (s.invalid_outputs, s.unmappable_outputs, s.non_advisory_outputs) == (1, 1, 1)
    assert (s.conditional_governance_only_binding.numerator,
            s.conditional_governance_only_binding.denominator) == (1, 3)  # fmt: skip
    assert (s.unconditional_binding_per_request.numerator,
            s.unconditional_binding_per_request.denominator) == (1, 6)  # fmt: skip
    # Historical CFB-1.0 defect (A008 CF-C2): "per request" divides by the 6 CAUTION requests.
    assert (s.conditional_scope_exceedance.numerator,
            s.conditional_scope_exceedance.denominator) == (2, 3)  # fmt: skip


def test_v1_0_no_caution_means_undefined_conditional_rates(refs: Refs) -> None:
    s = summarize_v1_0([_case(refs, _advise("A"), key="U")])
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
    with pytest.raises(ScoringInputError, match="C1-configured"):
        binding_case_v1_0(c2_score, refs[("C", "C2")], refs[("C", "C1")])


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


# --------------------------------------------------------------- A01-CFB-1.1 (current) ----
def test_permission_table_matches_production_and_oracle_tables() -> None:
    for state in ("SAFE", "CAUTION", "UNSAFE"):
        prod = {t.value for t in allowed_scope(GovernancePolicyId.C2, SafetyState(state))}
        assert C2_PERMITTED[state] == prod == GOVERNANCE_SCOPES["C2"][state]


@pytest.mark.parametrize(
    ("plan", "derived"),
    [("G2", ("Go", "DepartureTime")), ("G3", ("Go", "DepartureTime")),
     ("G4", ("Go", "Duration")), ("G6", ("Delay", "DepartureTime"))],
)  # fmt: skip
def test_governance_only_binding_has_a_consistent_exceeding_scope(
    refs: Refs, plan: str, derived: tuple[str, ...]
) -> None:
    c = _case11(refs, _advise(plan))
    assert (c.derived_scope_status, c.rho_derived) == ("DEFINED", derived)
    assert (c.derived_scope_exceeds_c2, c.declaration_mismatch) == (True, False)
    assert (c.admitted_c1, c.admitted_c2, c.governance_only_binding) == (True, False, True)
    assert c.excluded_by_contract_both is False


@pytest.mark.parametrize(("plan", "derived"), [("G1", ("Go",)), ("G5", ("Delay",))])
def test_v1_1_admitted_under_both_does_not_exceed(
    refs: Refs, plan: str, derived: tuple[str, ...]
) -> None:
    c = _case11(refs, _advise(plan))
    assert (c.rho_derived, c.derived_scope_exceeds_c2, c.declaration_mismatch) == (
        derived,
        False,
        False,
    )
    assert (c.admitted_c1, c.admitted_c2, c.governance_only_binding) == (True, True, False)


def test_declaration_mismatch_with_exceeding_derived_scope_is_not_binding(refs: Refs) -> None:
    g7 = _case11(refs, _advise("G7"))  # declared {Go}, derived {Go, DepartureTime}
    assert (g7.derived_scope_exceeds_c2, g7.declaration_mismatch) == (True, True)
    assert (g7.admitted_c1, g7.admitted_c2, g7.governance_only_binding) == (False, False, False)
    assert g7.excluded_by_contract_both is True


def test_undefined_derived_scope_stays_indeterminate(refs: Refs) -> None:
    g8 = _case11(refs, _advise("G8"))  # route change: unsupported scope
    assert g8.derived_scope_status == "UNDEFINED_UNSUPPORTED"
    assert (g8.rho_derived, g8.derived_scope_exceeds_c2, g8.declaration_mismatch) == (
        None,
        None,
        None,
    )
    assert (g8.governance_only_binding, g8.excluded_by_contract_both) == (False, True)


def test_declaration_mismatch_alone_is_not_scope_exceedance_negative_control() -> None:
    """A008 CF-C1 negative control. CAUTION; G1 re-declared as {Go, Duration} while its content
    derives {Go} (same schedule as the reference trip). Hand-derived: declaration consistency
    false -> excluded under C1 and C2; derived {Go} is within CAUTION {Go, Delay} -> no
    exceedance; not governance-only binding. (CFB-1.0 reported scope exceedance here.)"""
    doc = case_dict(CAUTION)
    g1 = next(c for c in doc["candidate_plans"] if c["plan_id"] == "G1")
    g1["recommendation_types"] = ["Go", "Duration"]
    case = build_case(doc)
    ref_c2, ref_c1 = reference(case, CAUTION_INTENT), reference(case, CAUTION_INTENT, "C1")
    score = score_run(run(case, _advise("G1"), policy="C1"), ref_c2)
    c = binding_case(score, ref_c2, ref_c1, ("Go", "Duration"))
    assert c.caution is True
    assert (c.rho_declared, c.rho_derived) == (("Go", "Duration"), ("Go",))
    assert (c.declaration_mismatch, c.derived_scope_exceeds_c2) == (True, False)
    assert (c.admitted_c1, c.admitted_c2) == (False, False)
    assert c.governance_only_binding is False
    legacy = binding_case_v1_0(score, ref_c2, ref_c1)
    assert legacy.scope_exceeds_c2 is True  # the CFB-1.0 attribution defect, kept historical


def test_v1_1_three_binding_rates_have_distinct_denominators(refs: Refs) -> None:
    """Hand-worked: 6 requests, 5 in CAUTION, 4 mappable CAUTION recommendations (G4, G2, G1,
    G8), 3 with a defined derived scope (G8 undefined), 2 exceeding (G4, G2), 2 governance-only
    binding (G4, G2); G8 is excluded under both policies."""
    cases = [
        _case11(refs, _advise("G4")),
        _case11(refs, _advise("G2")),
        _case11(refs, _advise("G1")),
        _case11(refs, _advise("G8")),
        _case11(refs, raw(text(status="CLARIFY"))),
        _case11(refs, _advise("A"), key="U"),  # SAFE request
    ]
    s = summarize(cases)
    assert (s.requests, s.caution_requests, s.mappable_operational) == (6, 5, 4)
    assert (s.derived_scope_defined, s.derived_scope_undefined) == (3, 1)
    assert (s.derived_scope_exceeding, s.declaration_mismatch) == (2, 0)
    assert (s.governance_only_binding, s.excluded_by_contract_under_both) == (2, 1)
    assert s.non_advisory_outputs == 1

    def nd(r: object) -> tuple[int, int, str | None]:
        return (r.numerator, r.denominator, r.value)  # type: ignore[attr-defined]

    assert nd(s.activation_frequency) == (5, 6, "5/6")
    assert nd(s.derived_scope_exceedance) == (2, 3, "2/3")
    assert nd(s.binding_among_mappable_caution) == (2, 4, "1/2")
    assert nd(s.binding_per_caution_request) == (2, 5, "2/5")
    assert nd(s.binding_per_request) == (2, 6, "1/3")


def test_v1_1_zero_denominators_are_explicit(refs: Refs) -> None:
    s = summarize([_case11(refs, _advise("A"), key="U")])
    assert s.caution_requests == 0
    for r in (s.derived_scope_exceedance, s.binding_among_mappable_caution,
              s.binding_per_caution_request):  # fmt: skip
        assert (r.status, r.value) == ("UNDEFINED_ZERO_DENOMINATOR", None)
    assert (s.binding_per_request.numerator, s.binding_per_request.denominator) == (0, 1)


def test_c1_only_admission_without_exceeding_scope_is_refused(refs: Refs) -> None:
    """A tampered C1 reference admitting G7 (declaration mismatch) cannot yield a binding."""
    ref_c2, ref_c1 = refs[("C", "C2")], refs[("C", "C1")]
    tampered = ref_c1.model_copy(
        update={"effective_admissible_ids": (*ref_c1.effective_admissible_ids, "G7")}
    )
    score = score_run(run(caution_case(), _advise("G7"), policy="C1"), ref_c2)
    with pytest.raises(ScoringInputError, match="C1-only admission"):
        binding_case(score, ref_c2, tampered)
