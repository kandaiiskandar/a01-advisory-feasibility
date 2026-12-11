"""Shared base model, constrained types and canonical serialization (A001/DR-005).

Every domain model is frozen, rejects unknown fields and validates strictly (no type coercion,
e.g. JSON ``true`` is never accepted as the integer 1). Collections are tuples only; set-valued
fields are tuples whose members must be unique (duplicates are rejected, never silently merged).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Hashable, Iterable
from typing import Annotated, Any, TypeVar

from annotated_types import MinLen
from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

H = TypeVar("H", bound=Hashable)

IDENTIFIER_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
UNIT_PATTERN = r"^[A-Za-z0-9%/._^-]{1,32}$"
SEMVER_PATTERN = r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$"

Identifier = Annotated[str, StringConstraints(pattern=IDENTIFIER_PATTERN)]
"""Opaque identifier: 1-128 characters, alphanumeric start, then ``A-Za-z0-9._:-``."""

Unit = Annotated[str, StringConstraints(pattern=UNIT_PATTERN)]
SemVer = Annotated[str, StringConstraints(pattern=SEMVER_PATTERN)]
Timestamp = AwareDatetime
"""Timezone-aware datetime; naive values are rejected (D05.1 ISO 8601 with offset)."""


def require_unique[H: Hashable](values: tuple[H, ...]) -> tuple[H, ...]:
    """Reject duplicate members instead of silently de-duplicating them."""
    if len(set(values)) != len(values):
        raise ValueError("duplicate members are not allowed")
    return values


def duplicates[H: Hashable](items: Iterable[H]) -> list[H]:
    """Return the members that occur more than once, in first-seen order."""
    seen: set[H] = set()
    dups: list[H] = []
    for item in items:
        if item in seen and item not in dups:
            dups.append(item)
        seen.add(item)
    return dups


# Constraint order matters: MinLen must precede AfterValidator, otherwise Pydantic emits the
# string keyword ``minLength`` for an array in the generated JSON Schema (observed, P3.1).
UniqueIdentifiers = Annotated[
    tuple[Identifier, ...],
    AfterValidator(require_unique),
    Field(json_schema_extra={"uniqueItems": True}),
]
NonEmptyUniqueIdentifiers = Annotated[
    tuple[Identifier, ...],
    MinLen(1),
    AfterValidator(require_unique),
    Field(json_schema_extra={"uniqueItems": True}),
]


class FrozenModel(BaseModel):
    """Deeply immutable, strict, closed-world base model."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        strict=True,
        validate_default=True,
        revalidate_instances="always",
        use_enum_values=False,
    )


def canonical_json(model: BaseModel) -> str:
    """Deterministic JSON: sorted keys, no insignificant whitespace, UTF-8 characters kept."""
    payload: Any = model.model_dump(mode="json")
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def canonical_hash(model: BaseModel) -> str:
    """SHA-256 of :func:`canonical_json`; used to show that evaluation never mutates a case."""
    return hashlib.sha256(canonical_json(model).encode("utf-8")).hexdigest()
