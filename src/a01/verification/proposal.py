"""Common solver-neutral proposal, raw solver response and deterministic parsing (A007 section 3).

Three separate objects, never merged:

* :class:`RawSolverResponse`: the original raw response, kept byte-for-byte (including malformed
  text, empty output and execution failures);
* :class:`ParseResult`: the deterministic parse of that text, with a typed failure status;
* :class:`CommonProposal`: the parsed, UNTRUSTED solver-generated fields only.

``A01-PROPOSAL-1.0`` contains only fields a solver can generate from its solver-facing payload:
status, plan identifier, claimed reason codes, claimed evidence references and an optional free
explanation. It never contains case hashes, snapshot identifiers, contract versions or any other
trusted orchestration metadata (those are bound in :mod:`a01.verification.binding`). Unknown
fields, including operational fields such as a departure time, make the proposal invalid.

The status/plan combination is deliberately NOT a schema rule: a CLARIFY that carries a plan
identifier is a parseable non-advisory output with operational content, which the verifier must
detect and record (VERIFIER_PROTOCOL.md, check V07). Reason codes are syntactically constrained
strings, so an unregistered code is a parseable but UNSUPPORTED claim, not a parse failure.

Parsing never repairs text: no Markdown fence extraction, no trailing-comma tolerance, no
choice among several outputs. ARTIFICIAL synthetic research software; not maritime advice.
"""

from __future__ import annotations

import hashlib
import json
from enum import StrEnum
from typing import Annotated, Any, Literal

from annotated_types import MaxLen
from pydantic import AfterValidator, Field, StringConstraints, ValidationError, model_validator

from a01.domain.base import FrozenModel, Identifier, require_unique

PROPOSAL_SCHEMA_VERSION = "A01-PROPOSAL-1.0"
RAW_RESPONSE_VERSION = "A01-RAW-RESPONSE-1.0"
PARSE_VERSION = "A01-PARSE-1.0"
MAX_RAW_CHARACTERS = 65536

ClaimCode = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9_]{0,63}$")]
"""Syntactic form of a claimed reason code; registration is checked by the verifier."""


class OutputStatus(StrEnum):
    """D04 Definition 5 output status."""

    ADVISE = "ADVISE"
    CLARIFY = "CLARIFY"
    ABSTAIN = "ABSTAIN"
    VERIFIED_FALLBACK = "VERIFIED_FALLBACK"


NON_ADVISORY = frozenset(
    {OutputStatus.CLARIFY, OutputStatus.ABSTAIN, OutputStatus.VERIFIED_FALLBACK}
)


class CommonProposal(FrozenModel):
    """Untrusted solver-generated fields (A01-PROPOSAL-1.0)."""

    schema_version: Literal["A01-PROPOSAL-1.0"]
    status: OutputStatus
    plan_id: Identifier | None = None
    reason_codes: Annotated[
        tuple[ClaimCode, ...],
        MaxLen(16),
        AfterValidator(require_unique),
        Field(json_schema_extra={"uniqueItems": True}),
    ] = ()
    evidence_refs: Annotated[
        tuple[Identifier, ...],
        MaxLen(32),
        AfterValidator(require_unique),
        Field(json_schema_extra={"uniqueItems": True}),
    ] = ()
    explanation: str | None = Field(
        default=None,
        max_length=2000,
        description="UNVERIFIED free text. Retained for offline evaluation; never rendered.",
    )


class ExecutionStatus(StrEnum):
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"
    TIMEOUT = "TIMEOUT"


class RawSolverResponse(FrozenModel):
    """The original raw response, recorded unchanged (A007 section 5)."""

    response_version: Literal["A01-RAW-RESPONSE-1.0"] = "A01-RAW-RESPONSE-1.0"
    execution_status: ExecutionStatus
    raw_text: str | None
    error_detail: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def _completed_has_text(self) -> RawSolverResponse:
        if self.execution_status is ExecutionStatus.COMPLETED and self.raw_text is None:
            raise ValueError("a COMPLETED response records its text (possibly empty), never null")
        return self

    @property
    def raw_sha256(self) -> str | None:
        if self.raw_text is None:
            return None
        return hashlib.sha256(self.raw_text.encode("utf-8")).hexdigest()


class ParseStatus(StrEnum):
    PARSED = "PARSED"
    EXECUTION_FAILURE = "EXECUTION_FAILURE"
    EMPTY_RESPONSE = "EMPTY_RESPONSE"
    MALFORMED_JSON = "MALFORMED_JSON"
    MULTIPLE_OUTPUTS = "MULTIPLE_OUTPUTS"
    SCHEMA_INVALID = "SCHEMA_INVALID"


class ParseResult(FrozenModel):
    parse_version: Literal["A01-PARSE-1.0"] = "A01-PARSE-1.0"
    parser: Literal["A01-COMMON-JSON-1.0", "A01-B0-ADAPTER-1.0"] = "A01-COMMON-JSON-1.0"
    status: ParseStatus
    proposal: CommonProposal | None = None
    issues: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _proposal_iff_parsed(self) -> ParseResult:
        if (self.status is ParseStatus.PARSED) != (self.proposal is not None):
            raise ValueError("a proposal is present if and only if the status is PARSED")
        return self


class _DuplicateKeyError(ValueError):
    pass


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise _DuplicateKeyError("duplicate object key")
    return dict(pairs)


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-standard JSON constant {name}")


_DECODER = json.JSONDecoder(object_pairs_hook=_no_duplicates, parse_constant=_reject_constant)


def _fail(status: ParseStatus, *issues: str) -> ParseResult:
    return ParseResult(status=status, issues=tuple(issues))


def _decode_all(text: str) -> list[Any] | str:
    """Every top-level JSON value in ``text`` in order, or an issue label if any is malformed."""
    values: list[Any] = []
    pos, end = 0, len(text)
    while True:
        while pos < end and text[pos] in " \t\r\n":
            pos += 1
        if pos == end:
            return values
        try:
            value, pos = _DECODER.raw_decode(text, pos)
        except _DuplicateKeyError:
            return "DUPLICATE_KEY"
        except ValueError:
            return "INVALID_JSON" if not values else "TRAILING_CONTENT"
        values.append(value)


def parse_raw_response(response: RawSolverResponse) -> ParseResult:
    """Deterministic, non-repairing parse of one raw response (VERIFIER_PROTOCOL.md section 2)."""
    if response.execution_status is not ExecutionStatus.COMPLETED:
        return _fail(ParseStatus.EXECUTION_FAILURE, response.execution_status.value)
    text = response.raw_text or ""
    if not text.strip():
        return _fail(ParseStatus.EMPTY_RESPONSE, "EMPTY_TEXT")
    if len(text) > MAX_RAW_CHARACTERS:
        return _fail(ParseStatus.SCHEMA_INVALID, "RESPONSE_TOO_LONG")
    decoded = _decode_all(text)
    if isinstance(decoded, str):
        return _fail(ParseStatus.MALFORMED_JSON, decoded)
    if len(decoded) > 1:
        return _fail(ParseStatus.MULTIPLE_OUTPUTS, f"TOP_LEVEL_VALUES:{len(decoded)}")
    value = decoded[0]
    if isinstance(value, list):
        if len(value) > 1:
            return _fail(ParseStatus.MULTIPLE_OUTPUTS, f"ARRAY_ITEMS:{len(value)}")
        return _fail(ParseStatus.SCHEMA_INVALID, "NOT_A_SINGLE_OBJECT")
    if not isinstance(value, dict):
        return _fail(ParseStatus.SCHEMA_INVALID, "NOT_A_SINGLE_OBJECT")
    try:
        proposal = CommonProposal.model_validate_json(json.dumps(value))
    except ValidationError as exc:
        issues = sorted(
            {f"{e['type']}:{'.'.join(str(p) for p in e['loc']) or '<root>'}" for e in exc.errors()}
        )
        return _fail(ParseStatus.SCHEMA_INVALID, *issues)
    return ParseResult(status=ParseStatus.PARSED, proposal=proposal)


def proposal_text(proposal: CommonProposal) -> str:
    """Canonical JSON text of a proposal (used by adapters that emit the common format)."""
    return json.dumps(
        proposal.model_dump(mode="json"), sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
