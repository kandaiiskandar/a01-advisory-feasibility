"""Concrete adapters available in P3.6: B0 and scripted mocks (A008 sections 4, 5, 15).

* :class:`B0SolverAdapter` wraps the UNCHANGED conventional baseline B0 0.2.0. It reads the
  validated original case directly and returns B0's native JSON (``A01-B0-RAW-0.2``) as the raw
  text, byte-identical to the P3.5 runs; the common parser and verifier then treat it exactly
  like any other solver. B0-ORACLE-INTENT is evaluation-only and is not an adapter.
* :class:`ScriptedMockAdapter` returns scripted text and can inject every typed failure
  (unavailable model, unsupported backend, loading failure, out-of-memory, backend error,
  interruption, backend-reported context overflow, slow generation for timeouts). Its token
  counts come from :class:`~a01.adapters.tokenization.ArtificialMockTokenizer` and are labelled
  ``ARTIFICIAL_MOCK_NOT_MODEL_TOKENS``. Mocks are NOT language models and NOT evidence of AI
  performance.
"""

from __future__ import annotations

import re
import threading
from collections.abc import Callable
from enum import StrEnum

from a01.adapters.base import (
    AdapterIdentity,
    BackendExecutionError,
    ContextCapacityExceededError,
    GenerationRequest,
    GenerationResult,
    InputKind,
    InterruptedExecutionError,
    LoadingFailureError,
    ModelUnavailableError,
    SolverAdapter,
    SolverKind,
    SolverOutOfMemoryError,
    UnsupportedBackendError,
)
from a01.adapters.tokenization import ArtificialMockTokenizer
from a01.baselines.b0 import run_b0
from a01.domain.base import canonical_json
from a01.domain.contract import SyntheticContractSpec

B0_ADAPTED_VERSION = "A01-B0-0.2.0"
"""The B0 version this adapter wraps (equal to ``a01.baselines.decision.B0_VERSION``, checked by
tests; the decision core itself is imported only by B0 and the evaluation diagnostic)."""


class B0SolverAdapter(SolverAdapter):
    """B0 0.2.0 behind the generic interface (no model; nothing to load)."""

    def __init__(self, contract: SyntheticContractSpec, adapter_id: str = "B0") -> None:
        super().__init__()
        self._contract = contract
        self._identity = AdapterIdentity(
            adapter_id=adapter_id,
            adapter_version=B0_ADAPTED_VERSION,
            solver_kind=SolverKind.DETERMINISTIC_BASELINE,
            input_kind=InputKind.ORIGINAL_CASE_DIRECT,
            model_band="B0",
        )

    @property
    def identity(self) -> AdapterIdentity:
        return self._identity

    def _load(self) -> None:
        return None

    def _generate(self, request: GenerationRequest) -> GenerationResult:
        assert request.case is not None  # noqa: S101 - enforced by GenerationRequest
        return GenerationResult(
            raw_text=canonical_json(run_b0(request.case, self._contract)),
            generated_tokens_status="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
        )


class MockFailure(StrEnum):
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    UNSUPPORTED_BACKEND = "UNSUPPORTED_BACKEND"
    LOADING_FAILURE = "LOADING_FAILURE"
    OUT_OF_MEMORY = "OUT_OF_MEMORY"
    BACKEND_EXECUTION_ERROR = "BACKEND_EXECUTION_ERROR"
    INTERRUPTED = "INTERRUPTED"
    BACKEND_CONTEXT_OVERFLOW = "BACKEND_CONTEXT_OVERFLOW"
    SLOW = "SLOW"


Script = Callable[[GenerationRequest], str]


class ScriptedMockAdapter(SolverAdapter):
    """Scripted text or a typed injected failure. SCRIPTED_MOCK_NOT_AI."""

    def __init__(
        self,
        adapter_id: str,
        script: Script,
        input_kind: InputKind = InputKind.FORMATTED_PROMPT,
        failure: MockFailure | None = None,
        slow_seconds: float = 0.0,
    ) -> None:
        super().__init__()
        self._script = script
        self._failure = failure
        self._slow_seconds = slow_seconds
        self.release = threading.Event()
        self._tokenizer = ArtificialMockTokenizer()
        self._identity = AdapterIdentity(
            adapter_id=adapter_id,
            adapter_version="1.0.0",
            solver_kind=SolverKind.SCRIPTED_MOCK_NOT_AI,
            input_kind=input_kind,
            model_band="M-MOCK",
            backend="A01-SCRIPTED-MOCK",
            backend_version="1.0.0",
        )

    @property
    def identity(self) -> AdapterIdentity:
        return self._identity

    def _load(self) -> None:
        self.release.clear()  # a reload starts a fresh (slow) generation
        if self._failure is MockFailure.MODEL_UNAVAILABLE:
            raise ModelUnavailableError("scripted: model files not present")
        if self._failure is MockFailure.UNSUPPORTED_BACKEND:
            raise UnsupportedBackendError("scripted: backend not supported on this host")
        if self._failure is MockFailure.LOADING_FAILURE:
            raise LoadingFailureError("scripted: corrupt weights")

    def _generate(self, request: GenerationRequest) -> GenerationResult:
        failures = {
            MockFailure.OUT_OF_MEMORY: SolverOutOfMemoryError("scripted: allocation failed"),
            MockFailure.BACKEND_EXECUTION_ERROR: BackendExecutionError("scripted: kernel error"),
            MockFailure.INTERRUPTED: InterruptedExecutionError(
                "scripted: interrupted", partial_text='{"schema_version": "A01-PRO'
            ),
            MockFailure.BACKEND_CONTEXT_OVERFLOW: ContextCapacityExceededError(
                "scripted: backend reported input longer than its context"
            ),
        }
        if self._failure in failures:
            raise failures[self._failure]
        if self._failure is MockFailure.SLOW:
            self.release.wait(self._slow_seconds)
        text = self._script(request)
        return GenerationResult(
            raw_text=text,
            generated_tokens=self._tokenizer.count(text),
            generated_tokens_status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS",
        )

    def cancel(self) -> None:
        self.release.set()

    def _close(self) -> None:
        self.release.set()


# ----------------------------------------------------------------- mock scripts ----
_STRUCTURED_PLAN = re.compile(r'"plan_id": "([^"]+)"')
_NARRATIVE_PLAN = re.compile(r"^Candidate plan (\S+):", re.MULTILINE)


def first_listed_plan(request: GenerationRequest) -> str | None:
    """The first candidate identifier visible in the solver input (no reference access)."""
    if request.case is not None:
        return request.case.candidate_plans[0].plan_id if request.case.candidate_plans else None
    text = request.prompt_text or ""
    m = _STRUCTURED_PLAN.search(text) or _NARRATIVE_PLAN.search(text)
    return m.group(1) if m else None


def advise_first(request: GenerationRequest) -> str:
    plan = first_listed_plan(request)
    if plan is None:
        return '{"schema_version": "A01-PROPOSAL-1.0", "status": "ABSTAIN"}'
    return (
        '{"schema_version": "A01-PROPOSAL-1.0", "status": "ADVISE", "plan_id": "' + plan + '", '
        '"reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}'
    )


def constant(text: str) -> Script:
    return lambda _request: text
