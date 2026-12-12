"""Solver adapter whose every generation runs in a fresh OS-isolated worker process (A009 s.5-7).

It implements :class:`a01.adapters.base.SolverAdapter`, so the existing orchestration
(:func:`a01.verification.execution.execute_attempt`) is reused unchanged. ``load`` stages the
approved code (cold); each ``generate`` launches ONE sandboxed worker, which is never reused.
``cancel`` (called by the orchestrator on timeout) TERMINATES the worker process group and
verifies that no descendant survives; its late output is discarded. Every worker's process
report (exit, signals, survivors, termination and cleanup cost, worker high-water mark) is kept
in :attr:`reports` for the experiment record.
"""

from __future__ import annotations

import json
import threading

from a01.adapters.base import (
    AdapterError,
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
from a01.domain.base import canonical_json
from a01.domain.contract import SyntheticContractSpec
from a01.experiments.isolation import (
    WORKER_PROTOCOL,
    IsolationUnavailableError,
    Stage,
    WorkerProcess,
    WorkerReport,
    build_stage,
    remove_stage,
)

_ERRORS: dict[str, type[AdapterError]] = {
    "OUT_OF_MEMORY": SolverOutOfMemoryError,
    "BACKEND_EXECUTION_ERROR": BackendExecutionError,
    "CONTEXT_CAPACITY_EXCEEDED": ContextCapacityExceededError,
    "MODEL_UNAVAILABLE": ModelUnavailableError,
    "UNSUPPORTED_BACKEND": UnsupportedBackendError,
    "LOADING_FAILURE": LoadingFailureError,
    "INTERRUPTED": InterruptedExecutionError,
}


class IsolatedWorkerAdapter(SolverAdapter):
    def __init__(
        self,
        solver: str,
        adapter_id: str,
        contract: SyntheticContractSpec | None,
        input_kind: InputKind | None,
    ) -> None:
        super().__init__()
        if solver == "b0" and contract is None:
            raise ValueError("the isolated B0 worker needs the public contract")
        self.solver = solver
        self.contract = contract
        kind = (
            SolverKind.DETERMINISTIC_BASELINE if solver == "b0" else SolverKind.SCRIPTED_MOCK_NOT_AI
        )
        direct = InputKind.ORIGINAL_CASE_DIRECT if solver == "b0" else InputKind.FORMATTED_PROMPT
        self._identity = AdapterIdentity(
            adapter_id=adapter_id,
            adapter_version="A01-ISOLATED-WORKER-1.0",
            solver_kind=kind,
            input_kind=input_kind or direct,
            model_band="B0" if solver == "b0" else "M-MOCK",
            backend="SEATBELT_SANDBOX_EXEC worker",
        )
        self.stage: Stage | None = None
        self.reports: list[WorkerReport] = []
        self._current: WorkerProcess | None = None
        self._guard = threading.Lock()

    @property
    def identity(self) -> AdapterIdentity:
        return self._identity

    def _load(self) -> None:
        if self.stage is not None:
            remove_stage(self.stage)
        try:
            self.stage = build_stage()
        except IsolationUnavailableError as exc:
            raise UnsupportedBackendError(str(exc)) from exc

    def _generate(self, request: GenerationRequest) -> GenerationResult:
        if self.stage is None:
            raise BackendExecutionError("worker stage missing (adapter not loaded)")
        body = {
            "protocol": WORKER_PROTOCOL,
            "solver": self.solver,
            "request": json.loads(canonical_json(request)),
            "contract": json.loads(canonical_json(self.contract)) if self.contract else None,
        }
        worker = WorkerProcess(self.stage, json.dumps(body, sort_keys=True))
        with self._guard:
            self._current = worker
        # The orchestrator enforces the attempt timeout and calls cancel(); this bound only
        # protects direct use of the adapter.
        if not worker.wait(request.inference.timeout_seconds * 2 + 1):
            worker.terminate()
        out, err, report = self._finish(worker)
        if report.exit_status in ("KILLED_BY_ORCHESTRATOR", "OUTPUT_LIMIT"):
            raise InterruptedExecutionError(f"worker {report.exit_status}", out or None)
        if report.exit_code == 0:
            status = ("NOT_APPLICABLE_DETERMINISTIC_SOLVER" if self.solver == "b0"
                      else "UNAVAILABLE_NO_TOKENIZER")  # fmt: skip
            return GenerationResult(raw_text=out, generated_tokens_status=status)  # type: ignore[arg-type]
        first = err.splitlines()[0] if err else ""
        outcome = first.removeprefix("A01-WORKER-OUTCOME: ").strip()
        detail = "\n".join(err.splitlines()[1:])[:500]
        raise _ERRORS.get(outcome, BackendExecutionError)(
            detail or f"worker exit {report.exit_code}", out or None
        )

    def _finish(self, worker: WorkerProcess) -> tuple[str, str, WorkerReport]:
        """Finalize ``worker`` and record its report exactly once."""
        out, err, report = worker.finalize()
        with self._guard:
            if self._current is worker:
                self._current = None
            if not any(r is report for r in self.reports):
                self.reports.append(report)
        return out, err, report

    def cancel(self) -> None:
        """Terminate the running worker and finalize it synchronously, so its process report is
        available before the orchestrator seals the attempt."""
        with self._guard:
            worker = self._current
        if worker is not None:
            worker.terminate()
            self._finish(worker)

    def _close(self) -> None:
        self.cancel()
        if self.stage is not None:
            remove_stage(self.stage)
            self.stage = None


def isolated_adapter(
    solver: str,
    adapter_id: str,
    contract: SyntheticContractSpec | None = None,
    input_kind: InputKind | None = None,
) -> IsolatedWorkerAdapter:
    """``solver``: ``b0``, ``script:advise_first`` or a ``fixture:*`` test solver."""
    return IsolatedWorkerAdapter(solver, adapter_id, contract, input_kind)
