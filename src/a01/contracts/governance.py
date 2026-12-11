"""SC-SYN-04 graduated governance scope (AAI2026 Table I; D05 Pass 2; A001/DR-003).

STIPULATED EXPERIMENTAL POLICY: the CAUTION scope {Go, Delay} is researcher-defined and has not
been validated, shown optimal or shown safer (AAI2026). C0 is an offline diagnostic comparator
only; delivery eligibility is restricted to C2 (proposal P-10, AGENTS.md "C0/C1 offline
diagnostics only"; C3 has the same mapping as C1).
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from a01.domain.enums import FULL_SCOPE, GovernancePolicyId, RecommendationType, SafetyState

_EMPTY: frozenset[RecommendationType] = frozenset()
_CAUTION_C2: frozenset[RecommendationType] = frozenset(
    {RecommendationType.GO, RecommendationType.DELAY}
)

_C1: Mapping[SafetyState, frozenset[RecommendationType]] = MappingProxyType(
    {SafetyState.SAFE: FULL_SCOPE, SafetyState.CAUTION: FULL_SCOPE, SafetyState.UNSAFE: _EMPTY}
)

SCOPE_TABLE: Mapping[GovernancePolicyId, Mapping[SafetyState, frozenset[RecommendationType]]] = (
    MappingProxyType(
        {
            GovernancePolicyId.C0: MappingProxyType(
                {
                    SafetyState.SAFE: FULL_SCOPE,
                    SafetyState.CAUTION: FULL_SCOPE,
                    SafetyState.UNSAFE: FULL_SCOPE,
                }
            ),
            GovernancePolicyId.C1: _C1,
            GovernancePolicyId.C2: MappingProxyType(
                {
                    SafetyState.SAFE: FULL_SCOPE,
                    SafetyState.CAUTION: _CAUTION_C2,
                    SafetyState.UNSAFE: _EMPTY,
                }
            ),
            # C3 declares three states without intermediate contraction: same mapping as C1.
            GovernancePolicyId.C3: _C1,
        }
    )
)

DELIVERY_ELIGIBLE_POLICIES: frozenset[GovernancePolicyId] = frozenset({GovernancePolicyId.C2})


def allowed_scope(policy: GovernancePolicyId, state: SafetyState) -> frozenset[RecommendationType]:
    return SCOPE_TABLE[policy][state]


def is_permitted(
    types: frozenset[RecommendationType], policy: GovernancePolicyId, state: SafetyState
) -> bool:
    """The *whole* nonempty type set must lie inside the scope; an empty set is never permitted."""
    return bool(types) and types <= allowed_scope(policy, state)


def is_delivery_eligible(policy: GovernancePolicyId) -> bool:
    return policy in DELIVERY_ELIGIBLE_POLICIES
