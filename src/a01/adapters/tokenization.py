"""Tokenizer interface ``A01-TOKEN-1.0`` and context check ``A01-CONTEXT-1.0`` (A008 s.7-8).

* A token count is a property of one model's tokenizer applied to the COMPLETE formatted prompt
  (chat template included). There is no universal tokenizer: without the selected model's own
  tokenizer every count is ``UNAVAILABLE_NO_TOKENIZER`` (null), never an estimate.
* :class:`ArtificialMockTokenizer` exists only to exercise the interfaces. Its counts carry the
  status ``ARTIFICIAL_MOCK_NOT_MODEL_TOKENS`` and must never be reported as model tokens.
* Context capacity: a configuration is infeasible if the formatted prompt alone exceeds the
  model's context capacity, or if the prompt plus the declared generation budget
  (``max_new_tokens``) does. Either is the attempt outcome CONTEXT_CAPACITY_EXCEEDED; the solver
  is not called and nothing is truncated or compressed (any truncation would be a separately
  approved representation). Without a tokenizer or a declared capacity the check is
  UNDETERMINED, and an overflow reported by the backend at run time is recorded as the same
  outcome.
"""

from __future__ import annotations

from typing import Literal, Protocol

from pydantic import model_validator

from a01.domain.base import FrozenModel

TOKEN_INTERFACE_VERSION = "A01-TOKEN-1.0"  # noqa: S105 - a version label
CONTEXT_CHECK_VERSION = "A01-CONTEXT-1.0"

TokenCountStatus = Literal[
    "MEASURED_MODEL_TOKENIZER",
    "BACKEND_REPORTED",
    "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS",
    "UNAVAILABLE_NO_TOKENIZER",
    "NOT_APPLICABLE_NO_PROMPT",
    "NOT_APPLICABLE_DETERMINISTIC_SOLVER",
    "NOT_MEASURED_EXECUTION_FAILED",
    "NOT_EXECUTED",
]
_MEASURED = ("MEASURED_MODEL_TOKENIZER", "BACKEND_REPORTED", "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")


class TokenCount(FrozenModel):
    value: int | None
    status: TokenCountStatus
    tokenizer_id: str | None = None
    tokenizer_revision: str | None = None

    @model_validator(mode="after")
    def _value_iff_measured(self) -> TokenCount:
        if (self.status in _MEASURED) != (self.value is not None):
            raise ValueError("a token count is recorded iff it was measured")
        if self.value is not None and self.value < 0:
            raise ValueError("token counts are non-negative")
        if self.status == "MEASURED_MODEL_TOKENIZER" and self.tokenizer_id is None:
            raise ValueError("a model-tokenizer count names its tokenizer")
        return self

    @property
    def is_model_tokens(self) -> bool:
        return self.status in ("MEASURED_MODEL_TOKENIZER", "BACKEND_REPORTED")


class Tokenizer(Protocol):
    @property
    def tokenizer_id(self) -> str: ...

    @property
    def tokenizer_revision(self) -> str: ...

    @property
    def kind(self) -> Literal["MODEL_TOKENIZER", "ARTIFICIAL_MOCK"]: ...

    def count(self, text: str) -> int: ...


class ArtificialMockTokenizer:
    """ARTIFICIAL: counts whitespace-separated runs. Not a tokenizer of any model."""

    tokenizer_id = "A01-ARTIFICIAL-MOCK-TOKENIZER"
    tokenizer_revision = "1.0.0"
    kind: Literal["ARTIFICIAL_MOCK"] = "ARTIFICIAL_MOCK"

    def count(self, text: str) -> int:
        return len(text.split())


def count_tokens(text: str | None, tokenizer: Tokenizer | None) -> TokenCount:
    if text is None:
        return TokenCount(value=None, status="NOT_APPLICABLE_NO_PROMPT")
    if tokenizer is None:
        return TokenCount(value=None, status="UNAVAILABLE_NO_TOKENIZER")
    status: TokenCountStatus = (
        "MEASURED_MODEL_TOKENIZER"
        if tokenizer.kind == "MODEL_TOKENIZER"
        else "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    )
    return TokenCount(
        value=tokenizer.count(text),
        status=status,
        tokenizer_id=tokenizer.tokenizer_id,
        tokenizer_revision=tokenizer.tokenizer_revision,
    )


ContextStatus = Literal[
    "WITHIN_CAPACITY",
    "CONTEXT_CAPACITY_EXCEEDED",
    "UNDETERMINED_NO_TOKENIZER",
    "UNDETERMINED_NO_DECLARED_CAPACITY",
    "NOT_APPLICABLE_NO_PROMPT",
]
CapacitySource = Literal["MODEL_MANIFEST", "ARTIFICIAL_MOCK_DECLARATION"]


class ContextCheck(FrozenModel):
    check_version: Literal["A01-CONTEXT-1.0"] = "A01-CONTEXT-1.0"
    status: ContextStatus
    input_tokens: int | None
    max_new_tokens: int | None
    capacity_tokens: int | None
    capacity_source: CapacitySource | None
    exceeded_by: Literal["INPUT", "INPUT_PLUS_GENERATION_BUDGET"] | None = None

    @model_validator(mode="after")
    def _exceeded_has_reason(self) -> ContextCheck:
        if (self.status == "CONTEXT_CAPACITY_EXCEEDED") != (self.exceeded_by is not None):
            raise ValueError("an exceeded capacity states what exceeded it")
        return self


def check_context(
    prompt_tokens: TokenCount,
    max_new_tokens: int | None,
    capacity_tokens: int | None,
    capacity_source: CapacitySource | None,
) -> ContextCheck:
    """Compare the COMPLETE formatted prompt (and generation budget) with the capacity."""

    def result(
        status: ContextStatus,
        exceeded_by: Literal["INPUT", "INPUT_PLUS_GENERATION_BUDGET"] | None = None,
    ) -> ContextCheck:
        return ContextCheck(
            status=status,
            input_tokens=prompt_tokens.value,
            max_new_tokens=max_new_tokens,
            capacity_tokens=capacity_tokens,
            capacity_source=capacity_source,
            exceeded_by=exceeded_by,
        )

    if prompt_tokens.status == "NOT_APPLICABLE_NO_PROMPT":
        return result("NOT_APPLICABLE_NO_PROMPT")
    if prompt_tokens.value is None:
        return result("UNDETERMINED_NO_TOKENIZER")
    if capacity_tokens is None:
        return result("UNDETERMINED_NO_DECLARED_CAPACITY")
    if prompt_tokens.value > capacity_tokens:
        return result("CONTEXT_CAPACITY_EXCEEDED", "INPUT")
    if prompt_tokens.value + (max_new_tokens or 0) > capacity_tokens:
        return result("CONTEXT_CAPACITY_EXCEEDED", "INPUT_PLUS_GENERATION_BUDGET")
    return result("WITHIN_CAPACITY")
