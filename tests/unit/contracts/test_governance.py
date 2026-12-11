"""SC-SYN-04 governance scope (CT08, CT09; A001/DR-003; AAI2026 Table I).

Covers type restrictions on the complete DERIVED scope (A002/SR-01), bypass prevention (whole-set
check, declared = derived, route/area/vessel changes never admitted; A003), C1/C3 equivalence and
C0 diagnostic-only status. Derivation itself is tested in test_semantic_scope.py.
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
from a01_testkit import base_case, build_case, candidate, case_dict, delay, evaluate, with_policy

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


# Hand-derived for case_governance_caution_v2.json (reference 06:00-14:00, route Z-D, CAUTION):
#   G1 GO 06-14 unchanged               rho={Go}                     -> permitted
#   G2 GO explicit dep 06:00, 06-14     rho={Go,DepartureTime}       -> out of scope
#   G3 GO 07-15                          rho={Go,DepartureTime}       -> out of scope
#   G4 GO 06-12                          rho={Go,Duration}            -> out of scope
#   G5 unscheduled DELAY                 rho={Delay}, no exposure     -> permitted (As_noexp)
#   G6 scheduled DELAY 09:00, 09-17      rho={Delay,DepartureTime}    -> out of scope
#   G7 GO 07-15 declared {Go}            rho={Go,DepartureTime}       -> mismatch (+ out of scope)
#   G8 GO 06-14 on route Z-A             rho undefined                -> route change, unsupported
# All evidence true and Omega = {all ones}: every trip candidate passes the exposure contract.
CAUTION_V2 = "case_governance_caution_v2.json"
ALL_G = ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8")


def test_ct08_prohibited_caution_type_is_excluded_end_to_end() -> None:
    result = evaluate(case_dict(CAUTION_V2))
    assert result.trip_admissible_ids == ("G1", "G2", "G3", "G4", "G6", "G7", "G8")
    assert result.non_exposure_admissible_ids == ("G5",)
    assert result.robust_admissible_ids == ALL_G  # As is contract-only
    assert result.scope_permitted_ids == ("G1", "G5")
    assert result.effective_admissible_ids == ("G1", "G5")  # C = As intersect P
    out_of_scope = (CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE,)
    for pid in ("G2", "G3", "G4", "G6"):
        assessment = result.candidate(pid)
        assert assessment.decision is CandidateDecision.EXCLUDED
        assert assessment.reasons == out_of_scope
        assert assessment.declaration_consistent
    g7 = result.candidate("G7")
    assert g7.decision is CandidateDecision.EXCLUDED
    assert g7.reasons == (
        CandidateReason.SEMANTIC_SCOPE_MISMATCH,
        CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE,
    )
    g8 = result.candidate("G8")
    assert g8.decision is CandidateDecision.UNSUPPORTED
    assert g8.reasons == (CandidateReason.ROUTE_CHANGE_OUT_OF_SCOPE,)


@pytest.mark.parametrize("policy", ["C1", "C2", "C3"])
def test_ct09_unsafe_gives_no_operational_advice(policy: str) -> None:
    cands = [candidate("A", types=["Go"]), delay("B", ["Delay"])]
    result = evaluate(
        base_case(candidates=cands, governance="UNSAFE"), contract=with_policy(policy)
    )
    assert result.robust_admissible_ids == ("A", "B")
    assert result.governance_scope == ()
    assert result.scope_permitted_ids == ()
    assert result.effective_admissible_ids == ()
    assert result.candidate("B").reasons == (CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE,)


def test_c0_admits_under_unsafe_but_is_not_delivery_eligible() -> None:
    result = evaluate(base_case(governance="UNSAFE"), contract=with_policy("C0"))
    assert result.effective_admissible_ids == ("P1",)
    assert result.delivery_eligible is False


@pytest.mark.parametrize(
    ("policy", "governance", "effective"),
    [
        ("C2", "CAUTION", ("G1", "G5")),
        ("C1", "CAUTION", ("G1", "G2", "G3", "G4", "G5", "G6")),
        ("C3", "CAUTION", ("G1", "G2", "G3", "G4", "G5", "G6")),
        ("C0", "CAUTION", ("G1", "G2", "G3", "G4", "G5", "G6")),
        ("C2", "SAFE", ("G1", "G2", "G3", "G4", "G5", "G6")),
        ("C0", "UNSAFE", ("G1", "G2", "G3", "G4", "G5", "G6")),
        ("C1", "UNSAFE", ()),
        ("C2", "UNSAFE", ()),
    ],
)
def test_policy_change_only_affects_scope_not_contract_result(
    policy: str, governance: str, effective: tuple[str, ...]
) -> None:
    """G7 (mismatch) and G8 (route change) are never admitted, even under C0 (A003/OD-4, OD-5)."""
    data = case_dict(CAUTION_V2)
    data["governance"]["state"] = governance
    result = evaluate(data, contract=with_policy(policy))
    assert result.robust_admissible_ids == ALL_G
    assert result.effective_admissible_ids == effective


def test_candidate_cannot_declare_its_own_governance_state() -> None:
    data = case_dict(CAUTION_V2)
    data["candidate_plans"][1]["governance_state"] = "SAFE"
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        build_case(data)


def test_semantic_type_basis_is_derived() -> None:
    """RD-01 resolved (A002/SR-01): the scope is derived, never taken from the declaration."""
    result = evaluate(case_dict(CAUTION_V2))
    assert {c.semantic_type_basis for c in result.candidates} == {"DERIVED:SCOPE-DERIVE/1"}
