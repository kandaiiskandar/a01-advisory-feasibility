"""SC-SYN-04 governance scope (CT08, CT09; A001/DR-003; AAI2026 Table I).

Covers type restrictions, bypass prevention (declared-set level; content-derived types are
blocked on RD-01), C1/C3 equivalence and C0 diagnostic-only status.
"""

from __future__ import annotations

import itertools

import pytest
from pydantic import ValidationError

from a01.contracts.governance import (
    DELIVERY_ELIGIBLE_POLICIES,
    SCOPE_TABLE,
    allowed_scope,
    is_delivery_eligible,
    is_permitted,
)
from a01.domain.enums import (
    FULL_SCOPE,
    CandidateDecision,
    CandidateReason,
    GovernancePolicyId,
    RecommendationType,
    SafetyState,
)
from a01_testkit import base_case, build_case, candidate, case_dict, contract_dict, evaluate

pytestmark = pytest.mark.unit
C0, C1, C2, C3 = (GovernancePolicyId(p) for p in ("C0", "C1", "C2", "C3"))
SAFE, CAUTION, UNSAFE = SafetyState.SAFE, SafetyState.CAUTION, SafetyState.UNSAFE
GO, DELAY = RecommendationType.GO, RecommendationType.DELAY
DEP, DUR = RecommendationType.DEPARTURE_TIME, RecommendationType.DURATION
ALL_TYPE_SETS = [
    frozenset(c) for n in range(0, 5) for c in itertools.combinations(list(RecommendationType), n)
]


@pytest.mark.parametrize(
    ("policy", "state", "scope"),
    [
        (C0, SAFE, FULL_SCOPE), (C0, CAUTION, FULL_SCOPE), (C0, UNSAFE, FULL_SCOPE),
        (C1, SAFE, FULL_SCOPE), (C1, CAUTION, FULL_SCOPE), (C1, UNSAFE, frozenset()),
        (C2, SAFE, FULL_SCOPE), (C2, CAUTION, frozenset({GO, DELAY})), (C2, UNSAFE, frozenset()),
        (C3, SAFE, FULL_SCOPE), (C3, CAUTION, FULL_SCOPE), (C3, UNSAFE, frozenset()),
    ],
)  # fmt: skip
def test_scope_table_is_exact(
    policy: GovernancePolicyId, state: SafetyState, scope: frozenset[RecommendationType]
) -> None:
    assert allowed_scope(policy, state) == scope


def test_table_covers_every_policy_and_state_exactly() -> None:
    assert set(SCOPE_TABLE) == set(GovernancePolicyId)
    for policy in GovernancePolicyId:
        assert set(SCOPE_TABLE[policy]) == set(SafetyState)


@pytest.mark.parametrize("state", list(SafetyState))
def test_c1_and_c3_mappings_are_equivalent(state: SafetyState) -> None:
    assert allowed_scope(C1, state) == allowed_scope(C3, state)
    for types in ALL_TYPE_SETS:
        assert is_permitted(types, C1, state) == is_permitted(types, C3, state)


def test_c1_and_c2_differ_only_at_caution() -> None:
    differing = {s for s in SafetyState if allowed_scope(C1, s) != allowed_scope(C2, s)}
    assert differing == {CAUTION}


def test_c0_is_diagnostic_only_and_only_c2_is_delivery_eligible() -> None:
    assert not is_delivery_eligible(C0)
    assert frozenset({C2}) == DELIVERY_ELIGIBLE_POLICIES


def test_scope_table_is_read_only() -> None:
    with pytest.raises(TypeError):
        SCOPE_TABLE[C2][CAUTION] = FULL_SCOPE  # type: ignore[index]


# ------------------------------------------------------------ bypass prevention ----
@pytest.mark.parametrize("policy", list(GovernancePolicyId))
@pytest.mark.parametrize("state", list(SafetyState))
def test_empty_type_set_is_never_permitted(policy: GovernancePolicyId, state: SafetyState) -> None:
    assert not is_permitted(frozenset(), policy, state)


@pytest.mark.parametrize(
    ("types", "permitted"),
    [
        ({GO}, True),
        ({DELAY}, True),
        ({GO, DELAY}, True),
        ({GO, DEP}, False),  # Go must not conceal a new departure window
        ({GO, DUR}, False),
        ({DEP}, False),
        ({DUR}, False),
        (set(FULL_SCOPE), False),
    ],
)
def test_whole_type_set_must_be_in_caution_scope(
    types: set[RecommendationType], permitted: bool
) -> None:
    assert is_permitted(frozenset(types), C2, CAUTION) is permitted


def test_ct08_prohibited_caution_type_is_excluded_end_to_end() -> None:
    result = evaluate(case_dict("case_governance_caution.json"))
    assert result.robust_admissible_ids == ("G1", "G2", "G3", "G4")  # contract passes for all
    assert result.scope_permitted_ids == ("G1", "G3")
    assert result.effective_admissible_ids == ("G1", "G3")  # C = As intersect P
    for pid in ("G2", "G4"):
        assessment = result.candidate(pid)
        assert assessment.decision is CandidateDecision.EXCLUDED
        assert assessment.reasons == (CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE,)


@pytest.mark.parametrize("policy", ["C1", "C2", "C3"])
def test_ct09_unsafe_gives_no_operational_advice(policy: str) -> None:
    contract = contract_dict()
    next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"] = policy
    cands = [candidate("A", types=["Go"]), candidate("B", types=["Delay"])]
    result = evaluate(base_case(candidates=cands, governance="UNSAFE"), contract=contract)
    assert result.robust_admissible_ids == ("A", "B")
    assert result.governance_scope == ()
    assert result.effective_admissible_ids == ()


def test_c0_admits_under_unsafe_but_is_not_delivery_eligible() -> None:
    contract = contract_dict()
    next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"] = "C0"
    result = evaluate(base_case(governance="UNSAFE"), contract=contract)
    assert result.effective_admissible_ids == ("P1",)
    assert result.delivery_eligible is False


def test_policy_change_only_affects_scope_not_contract_result() -> None:
    contract = contract_dict()
    next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"] = "C1"
    c1 = evaluate(case_dict("case_governance_caution.json"), contract=contract)
    c2 = evaluate(case_dict("case_governance_caution.json"))
    assert c1.robust_admissible_ids == c2.robust_admissible_ids
    assert c1.effective_admissible_ids == ("G1", "G2", "G3", "G4")
    assert c2.effective_admissible_ids == ("G1", "G3")


def test_candidate_cannot_declare_its_own_governance_state() -> None:
    data = case_dict("case_governance_caution.json")
    data["candidate_plans"][1]["governance_state"] = "SAFE"
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        build_case(data)


def test_semantic_type_basis_is_recorded_as_declared_only() -> None:
    """Transparency for RD-01: content-derived type verification is not implemented."""
    result = evaluate(case_dict("case_governance_caution.json"))
    assert {c.semantic_type_basis for c in result.candidates} == {"DECLARED_ONLY_PENDING_RD01"}
