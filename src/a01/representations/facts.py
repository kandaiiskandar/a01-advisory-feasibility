"""Source-field paths of the original public task (A006 sections 6-8; provenance).

A *fact* is one scalar of the original public case or of the public contract, addressed by a
stable path. List members that carry an identifier are addressed by that identifier instead of
their position (``case.candidate_plans[P-1a2b3c].trip.departure_time``), so paths do not depend
on presentation order. Lists of scalars are addressed by position, and an empty list is the
single fact ``(path, EMPTY)``.

``BINDING_FIELDS`` are request-binding identifiers that the runner and the verifier attach to a
solver run; they are not solver content and no representation renders them (the case schema
version, case id, snapshot id and the case's contract reference; the contract itself is
rendered with its own identity).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec

EMPTY = "<empty>"
ID_KEYS = (
    "plan_id",
    "evidence_id",
    "state_id",
    "segment_id",
    "component_id",
    "variable_id",
    "attribute_id",
)
BINDING_FIELDS = (
    "case.schema_version",
    "case.case_id",
    "case.snapshot_id",
    "case.contract_reference.contract_id",
    "case.contract_reference.version",
)
Scalar = str | int | bool | None


def _member_key(item: Mapping[str, Any]) -> str | None:
    for key in ID_KEYS:
        value = item.get(key)
        if isinstance(value, str):
            return value
    return None


def flatten(node: Any, path: str) -> Iterator[tuple[str, Scalar]]:
    if isinstance(node, Mapping):
        for key in sorted(node):
            yield from flatten(node[key], f"{path}.{key}")
    elif isinstance(node, list | tuple):
        if not node:
            yield path, EMPTY
        for i, item in enumerate(node):
            key = _member_key(item) if isinstance(item, Mapping) else None
            yield from flatten(item, f"{path}[{key if key is not None else i}]")
    else:
        yield path, node


def case_facts(case: AdvisoryCase) -> dict[str, Scalar]:
    facts = dict(flatten(case.model_dump(mode="json"), "case"))
    for path in BINDING_FIELDS:
        facts.pop(path, None)
    return facts


def contract_facts(contract: SyntheticContractSpec) -> dict[str, Scalar]:
    return dict(flatten(contract.model_dump(mode="json"), "contract"))


def source_facts(case: AdvisoryCase, contract: SyntheticContractSpec) -> dict[str, Scalar]:
    """All solver-relevant facts of the original public task."""
    return case_facts(case) | contract_facts(contract)


def value_text(value: Scalar) -> str:
    """How a fact value is written in narrative text (T0); used by the coverage check."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value == EMPTY:
        return "none"
    return str(value)
