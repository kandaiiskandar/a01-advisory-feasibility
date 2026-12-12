"""Generic solver adapter interface ``A01-ADAPTER-1.0`` (A008 sections 5, 14).

An adapter wraps one solver configuration (B0, a scripted mock or, after separate authorization,
a language model) behind a lifecycle and a single generation call:

    UNLOADED --load()--> LOADING --> READY --generate()*--> ... --close()--> CLOSED
                                 \\-> FAILED (loading failure; generation refused)

Contract of every adapter (checked by tests and by the orchestrator):

* it receives ONLY public solver input: the validated original case (``ORIGINAL_CASE_DIRECT``,
  e.g. B0) or a formatted prompt built from a T0-T3 solver payload (``FORMATTED_PROMPT``); it
  never receives contract evaluations, references, administrative data or verifier output;
* it returns the generated text UNMODIFIED (no repair, no candidate replacement, no extraction);
* it performs exactly one inference per call: no hidden retries, no additional unrecorded
  inference, no reference-guided generation;
* decoding constraints are part of :class:`InferenceConfig` and recorded with every run. In
  ``A01-INFERENCE-1.0`` constrained decoding, structured-output grammars and retries are fixed to
  ``NONE`` / ``NO_RETRY``; any future value is a separate experimental factor requiring a new
  configuration version;
* failures are typed (:class:`ExecutionOutcome`) and never dropped by the orchestrator.

No model, tokenizer or inference library is imported here (DR12).
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Literal

from pydantic import Field, model_validator

from a01.domain.base import FrozenModel, Identifier, canonical_json
from a01.domain.case import AdvisoryCase

ADAPTER_INTERFACE_VERSION = "A01-ADAPTER-1.0"
INFERENCE_CONFIG_VERSION = "A01-INFERENCE-1.0"


class SolverKind(StrEnum):
    DETERMINISTIC_BASELINE = "DETERMINISTIC_BASELINE"
    SCRIPTED_MOCK_NOT_AI = "SCRIPTED_MOCK_NOT_AI"
    LANGUAGE_MODEL = "LANGUAGE_MODEL"


class InputKind(StrEnum):
    ORIGINAL_CASE_DIRECT = "ORIGINAL_CASE_DIRECT"
    FORMATTED_PROMPT = "FORMATTED_PROMPT"


class LifecycleState(StrEnum):
    UNLOADED = "UNLOADED"
    LOADING = "LOADING"
    READY = "READY"
    FAILED = "FAILED"
    CLOSED = "CLOSED"


class ExecutionOutcome(StrEnum):
    """Attempt-level execution outcome (A008 s.14). Parse-level failures (empty or malformed
    text) are COMPLETED executions classified by the common parser."""

    COMPLETED = "COMPLETED"
    CONTEXT_CAPACITY_EXCEEDED = "CONTEXT_CAPACITY_EXCEEDED"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    UNSUPPORTED_BACKEND = "UNSUPPORTED_BACKEND"
    LOADING_FAILURE = "LOADING_FAILURE"
    TIMEOUT = "TIMEOUT"
    OUT_OF_MEMORY = "OUT_OF_MEMORY"
    BACKEND_EXECUTION_ERROR = "BACKEND_EXECUTION_ERROR"
    INTERRUPTED = "INTERRUPTED"
    NOT_INVOKED_SHORT_CIRCUIT = "NOT_INVOKED_SHORT_CIRCUIT"


class AdapterError(Exception):
    """A typed solver failure. Subclasses fix the :class:`ExecutionOutcome`."""

    outcome: ExecutionOutcome = ExecutionOutcome.BACKEND_EXECUTION_ERROR

    def __init__(self, detail: str = "", partial_text: str | None = None) -> None:
        super().__init__(detail)
        self.detail = detail
        self.partial_text = partial_text


class ModelUnavailableError(AdapterError):
    outcome = ExecutionOutcome.MODEL_UNAVAILABLE


class UnsupportedBackendError(AdapterError):
    outcome = ExecutionOutcome.UNSUPPORTED_BACKEND


class LoadingFailureError(AdapterError):
    outcome = ExecutionOutcome.LOADING_FAILURE


class SolverOutOfMemoryError(AdapterError):
    outcome = ExecutionOutcome.OUT_OF_MEMORY


class BackendExecutionError(AdapterError):
    outcome = ExecutionOutcome.BACKEND_EXECUTION_ERROR


class ContextCapacityExceededError(AdapterError):
    outcome = ExecutionOutcome.CONTEXT_CAPACITY_EXCEEDED


class InterruptedExecutionError(AdapterError):
    outcome = ExecutionOutcome.INTERRUPTED


class LifecycleError(RuntimeError):
    """An adapter used outside its lifecycle (e.g. generate before load or after close)."""


class InferenceConfig(FrozenModel):
    """Declared inference configuration ``A01-INFERENCE-1.0``; identical across compared
    configurations unless a difference is a declared experimental factor."""

    config_version: Literal["A01-INFERENCE-1.0"] = "A01-INFERENCE-1.0"
    config_id: Identifier
    decoding: Literal["GREEDY", "SAMPLING", "NOT_APPLICABLE_DETERMINISTIC_SOLVER"]
    temperature: str | None = Field(default=None, pattern=r"^\d+(\.\d+)?$")
    top_p: str | None = Field(default=None, pattern=r"^\d+(\.\d+)?$")
    seed: int | None = None
    max_new_tokens: int | None = Field(default=None, gt=0)
    stop_sequences: tuple[str, ...] = ()
    timeout_seconds: float = Field(gt=0, le=86400)
    constrained_decoding: Literal["NONE"] = "NONE"
    structured_output_grammar: Literal["NONE"] = "NONE"
    retry_policy: Literal["NO_RETRY"] = "NO_RETRY"

    @model_validator(mode="after")
    def _sampling_is_declared(self) -> InferenceConfig:
        if self.decoding == "SAMPLING" and (self.temperature is None or self.seed is None):
            raise ValueError("SAMPLING requires a declared temperature and seed")
        if self.decoding == "GREEDY" and self.temperature not in (None, "0", "0.0"):
            raise ValueError("GREEDY decoding has no positive temperature")
        return self

    @property
    def sha256(self) -> str:
        return hashlib.sha256(canonical_json(self).encode("utf-8")).hexdigest()


class AdapterIdentity(FrozenModel):
    interface_version: Literal["A01-ADAPTER-1.0"] = "A01-ADAPTER-1.0"
    adapter_id: Identifier
    adapter_version: Identifier
    solver_kind: SolverKind
    input_kind: InputKind
    model_band: Identifier
    model_manifest_id: Identifier | None = None
    model_manifest_sha256: str | None = None
    backend: str | None = None
    backend_version: str | None = None


class GenerationRequest(FrozenModel):
    """Exactly the public solver input. One of ``case`` / ``prompt_text`` by input kind."""

    input_kind: InputKind
    case: AdvisoryCase | None = None
    prompt_text: str | None = None
    inference: InferenceConfig

    @model_validator(mode="after")
    def _one_input(self) -> GenerationRequest:
        direct = self.input_kind is InputKind.ORIGINAL_CASE_DIRECT
        if direct != (self.case is not None) or direct == (self.prompt_text is not None):
            raise ValueError("ORIGINAL_CASE_DIRECT carries the case; FORMATTED_PROMPT the prompt")
        return self


TokenStatus = Literal[
    "BACKEND_REPORTED",
    "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS",
    "UNAVAILABLE_NO_TOKENIZER",
    "NOT_APPLICABLE_DETERMINISTIC_SOLVER",
    "NOT_MEASURED_EXECUTION_FAILED",
]


class GenerationResult(FrozenModel):
    """What one completed inference returned: the unmodified text and adapter-reported counts."""

    raw_text: str
    generated_tokens: int | None = None
    generated_tokens_status: TokenStatus = "UNAVAILABLE_NO_TOKENIZER"

    @model_validator(mode="after")
    def _count_iff_measured(self) -> GenerationResult:
        measured = self.generated_tokens_status in (
            "BACKEND_REPORTED",
            "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS",
        )
        if measured != (self.generated_tokens is not None):
            raise ValueError("a generated-token count is recorded iff it was reported")
        return self


class SolverAdapter(ABC):
    """Lifecycle base class. Subclasses implement ``_load``, ``_generate`` and ``_close``."""

    def __init__(self) -> None:
        self._state = LifecycleState.UNLOADED
        self._generations_since_load = 0
        self.load_calls = 0
        self.generate_calls = 0

    @property
    @abstractmethod
    def identity(self) -> AdapterIdentity: ...

    @property
    def state(self) -> LifecycleState:
        return self._state

    @property
    def generations_since_load(self) -> int:
        return self._generations_since_load

    def load(self) -> None:
        if self._state is LifecycleState.CLOSED:
            raise LifecycleError("a closed adapter cannot be loaded again")
        if self._state is LifecycleState.READY:
            return
        self.load_calls += 1
        self._state = LifecycleState.LOADING
        try:
            self._load()
        except AdapterError:
            self._state = LifecycleState.FAILED
            raise
        except Exception as exc:
            self._state = LifecycleState.FAILED
            raise LoadingFailureError(type(exc).__name__) from exc
        self._state = LifecycleState.READY
        self._generations_since_load = 0

    def generate(self, request: GenerationRequest) -> GenerationResult:
        if self._state is not LifecycleState.READY:
            raise LifecycleError(f"generate() requires READY, not {self._state.value}")
        if request.input_kind is not self.identity.input_kind:
            raise LifecycleError("request input kind does not match the adapter")
        self.generate_calls += 1
        self._generations_since_load += 1
        return self._generate(request)

    def cancel(self) -> None:  # noqa: B027 - optional hook
        """Best-effort request to stop an in-flight generation (default: not supported)."""

    def mark_failed(self) -> None:
        """Orchestrator hook after a timeout/interruption: the adapter must be reloaded."""
        if self._state is LifecycleState.READY:
            self._state = LifecycleState.FAILED

    def close(self) -> None:
        if self._state is not LifecycleState.CLOSED:
            try:
                self._close()
            finally:
                self._state = LifecycleState.CLOSED

    def reset_after_failure(self) -> None:
        if self._state is LifecycleState.FAILED:
            self._state = LifecycleState.UNLOADED

    @abstractmethod
    def _load(self) -> None: ...

    @abstractmethod
    def _generate(self, request: GenerationRequest) -> GenerationResult: ...

    def _close(self) -> None:  # noqa: B027 - optional hook
        """Release resources (default: nothing to release)."""
