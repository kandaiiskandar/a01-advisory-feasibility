"""Reference operation register and static delegation register (A006 sections 10 and 13).

Reference operations OP01-OP11 are the D05 Pass 1 identifiers, unchanged. The reference task
graph below is a DATA-DEPENDENCY graph between these external operations (D04 Definition 8); it
is not a model of any solver's internal reasoning. Each representation classifies every
operation as exactly one of:

* SHARED_MANDATORY - common preprocessing before every representation (input validation and
  contract binding with the fixed clock);
* TRANSFORMATION - performed by the transformation itself before inference (T2/T3 masking);
* DELEGATED - resolved by a registered static deterministic operation (T3 only);
* RESIDUAL - left to the solver;
* DEFERRED_VERIFICATION - final output verification, P3.5 (never solver work).

Delegated operations D01-D05 are the fixed, versioned T3 list. They are preference-independent:
none reads the user's preference text, a protected label or a reference result.
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType


class OperationId(StrEnum):
    OP01 = "OP01"  # schema validation and contract binding
    OP02 = "OP02"  # unit and timestamp normalization of presented attributes
    OP03 = "OP03"  # evidence validity
    OP04 = "OP04"  # uncertainty (plausible-state sets)
    OP05 = "OP05"  # admissibility (contract and derived scope)
    OP06 = "OP06"  # preference interpretation
    OP07 = "OP07"  # hard preference checks
    OP08 = "OP08"  # utility
    OP09 = "OP09"  # selection
    OP10 = "OP10"  # explanation
    OP11 = "OP11"  # verification


OPERATION_NAMES: Mapping[OperationId, str] = MappingProxyType(
    {
        OperationId.OP01: "schema validation and contract binding",
        OperationId.OP02: "unit and timestamp normalization of presented attributes",
        OperationId.OP03: "evidence validity",
        OperationId.OP04: "uncertainty: plausible-state sets",
        OperationId.OP05: "admissibility: robust contract and derived scope",
        OperationId.OP06: "preference interpretation",
        OperationId.OP07: "hard preference checks",
        OperationId.OP08: "utility",
        OperationId.OP09: "selection",
        OperationId.OP10: "explanation",
        OperationId.OP11: "output verification",
    }
)

#: Data dependencies: operation -> operations whose results it needs.
DEPENDENCIES: Mapping[OperationId, frozenset[OperationId]] = MappingProxyType(
    {
        OperationId.OP01: frozenset(),
        OperationId.OP02: frozenset({OperationId.OP01}),
        OperationId.OP03: frozenset({OperationId.OP02}),
        OperationId.OP04: frozenset({OperationId.OP03}),
        OperationId.OP05: frozenset({OperationId.OP04}),
        OperationId.OP06: frozenset({OperationId.OP01}),
        OperationId.OP07: frozenset({OperationId.OP02, OperationId.OP05, OperationId.OP06}),
        OperationId.OP08: frozenset({OperationId.OP06, OperationId.OP07}),
        OperationId.OP09: frozenset({OperationId.OP05, OperationId.OP08}),
        OperationId.OP10: frozenset({OperationId.OP09}),
        OperationId.OP11: frozenset({OperationId.OP10}),
    }
)


class OperationRole(StrEnum):
    SHARED_MANDATORY = "SHARED_MANDATORY"
    TRANSFORMATION = "TRANSFORMATION"
    DELEGATED = "DELEGATED"
    RESIDUAL = "RESIDUAL"
    DEFERRED_VERIFICATION = "DEFERRED_VERIFICATION"


_O = OperationId
_R = OperationRole
_RESIDUAL_UNMASKED = (_O.OP02, _O.OP03, _O.OP04, _O.OP05, _O.OP06, _O.OP07, _O.OP08, _O.OP09,
                      _O.OP10)  # fmt: skip
_UNMASKED = {_O.OP01: _R.SHARED_MANDATORY, _O.OP11: _R.DEFERRED_VERIFICATION} | dict.fromkeys(
    _RESIDUAL_UNMASKED, _R.RESIDUAL
)
_MASKED = _UNMASKED | dict.fromkeys((_O.OP03, _O.OP04, _O.OP05), _R.TRANSFORMATION)
_DELEGATED = _MASKED | {_O.OP02: _R.DELEGATED}

ROLES: Mapping[str, Mapping[OperationId, OperationRole]] = MappingProxyType(
    {
        "T0": MappingProxyType(_UNMASKED),
        "T1": MappingProxyType(_UNMASKED),
        "T2": MappingProxyType(_MASKED),
        "T3": MappingProxyType(_DELEGATED),
    }
)


class DelegatedOperationId(StrEnum):
    D01 = "D01-TIME-NORMALIZATION"
    D02 = "D02-DURATION"
    D03 = "D03-SCHEDULE-RELATION"
    D04 = "D04-EVIDENCE-SUPPORT"
    D05 = "D05-SCOPE-SUMMARY"


#: The fixed, versioned T3 delegation list (A006 section 10). Order is the execution order.
T3_DELEGATED_OPERATIONS: tuple[DelegatedOperationId, ...] = tuple(DelegatedOperationId)

#: Reference operation each delegated operation resolves or supports.
DELEGATION_SUPPORTS: Mapping[DelegatedOperationId, OperationId] = MappingProxyType(
    {
        DelegatedOperationId.D01: OperationId.OP02,
        DelegatedOperationId.D02: OperationId.OP02,
        DelegatedOperationId.D03: OperationId.OP02,
        DelegatedOperationId.D04: OperationId.OP03,
        DelegatedOperationId.D05: OperationId.OP05,
    }
)


def operations_with(role: OperationRole, representation: str) -> tuple[OperationId, ...]:
    return tuple(op for op, r in ROLES[representation].items() if r is role)


def residual_depth(residual: frozenset[OperationId]) -> int:
    """Number of operations on the longest dependency path inside the residual subgraph."""
    memo: dict[OperationId, int] = {}

    def longest(op: OperationId) -> int:
        if op not in memo:
            preds = [p for p in DEPENDENCIES[op] if p in residual]
            memo[op] = 1 + max((longest(p) for p in preds), default=0)
        return memo[op]

    return max((longest(op) for op in residual), default=0)


def residual_branching(residual: frozenset[OperationId]) -> int:
    """Maximum out-degree inside the residual subgraph (D04 section 8 branching measure b)."""
    return max(
        (sum(1 for o in residual if op in DEPENDENCIES[o]) for op in residual),
        default=0,
    )
