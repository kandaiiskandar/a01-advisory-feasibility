"""Deterministic offline run pipeline producing finalized run records (A007 sections 2, 15, 18).

    validate original case -> [representation] -> solver -> parse -> verify/render -> finalize

* The solver receives ONLY its solver-facing input: the validated public case (ORIGINAL_CASE_DIRECT,
  e.g. B0) or the representation's :class:`~a01.representations.base.SolverPayload`, never the
  transformation metadata, the contract evaluation, references or administrative data.
* A solver exception is recorded as an ERROR raw response (exception type only), never dropped.
* Stage times are observed with the monotonic ``time.perf_counter_ns``. End-to-end wall-clock
  time is measured separately from first to last instruction, never summed from stages.
  Rendering and fallback construction happen inside the verifier and are reported as
  INCLUDED_IN_VERIFICATION. No model executes in P3.5; tokens, memory and energy are null with
  explicit statuses.
* Invocation policy: FORCED_SOLVER only. CONTRACT_SHORT_CIRCUIT is a declared Pass 4 policy and
  is refused here (A007 section 16).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import RepresentationResult, SolverPayload
from a01.verification.binding import (
    InvocationPolicy,
    SolverIdentity,
    bind,
    direct_representation,
    representation_binding,
)
from a01.verification.proposal import (
    ExecutionStatus,
    ParseResult,
    RawSolverResponse,
    parse_raw_response,
)
from a01.verification.records import (
    FinalizedRunRecord,
    RunRecord,
    Stage,
    StageTiming,
    finalize,
)
from a01.verification.verifier import verify

SolverInput = AdvisoryCase | SolverPayload
Solver = Callable[[SolverInput], RawSolverResponse]
Parser = Callable[[RawSolverResponse], ParseResult]
Represent = Callable[[AdvisoryCase], RepresentationResult]


class PolicyNotExecutedError(NotImplementedError):
    """CONTRACT_SHORT_CIRCUIT is declared for Pass 4 and not executed in P3.5."""


def _measured(stage: Stage, start: int, end: int) -> StageTiming:
    return StageTiming(stage=stage, status="MEASURED", elapsed_ns=end - start)


def _skipped(stage: Stage, status: Any = "NOT_EXECUTED") -> StageTiming:
    return StageTiming(stage=stage, status=status, elapsed_ns=None)


def execute_run(
    *,
    run_id: str,
    document: str,
    delivery_contract: SyntheticContractSpec,
    solver_identity: SolverIdentity,
    solve: Solver,
    parse: Parser = parse_raw_response,
    represent: Represent | None = None,
    invocation_policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER,
) -> FinalizedRunRecord:
    """One offline run against the approved delivery contract (policy C2)."""
    if invocation_policy is not InvocationPolicy.FORCED_SOLVER:
        raise PolicyNotExecutedError(f"{invocation_policy.value} is a Pass 4 policy")
    t_start = time.perf_counter_ns()
    case = AdvisoryCase.model_validate_json(document)
    t_pre = time.perf_counter_ns()
    timings = [_measured(Stage.PREPROCESSING, t_start, t_pre)]

    solver_input: SolverInput
    if represent is None:
        rep_binding = direct_representation(case)
        solver_input = case
        timings.append(_skipped(Stage.REPRESENTATION))
        t_rep = t_pre
    else:
        result = represent(case)
        t_rep = time.perf_counter_ns()
        timings.append(_measured(Stage.REPRESENTATION, t_pre, t_rep))
        rep_binding = representation_binding(result)
        if result.payload is None:
            raise ValueError("a bound representation must have a payload")
        solver_input = result.payload

    binding = bind(
        run_id=run_id,
        case=case,
        contract=delivery_contract,
        solver=solver_identity,
        representation=rep_binding,
        invocation_policy=invocation_policy,
    )
    t_bind = time.perf_counter_ns()
    try:
        raw = solve(solver_input)
    except Exception as exc:  # every solver failure is recorded, never dropped
        raw = RawSolverResponse(
            execution_status=ExecutionStatus.ERROR, raw_text=None, error_detail=type(exc).__name__
        )
    t_solve = time.perf_counter_ns()
    parsed = parse(raw)
    t_parse = time.perf_counter_ns()
    verified = verify(case, delivery_contract, binding, parsed)
    t_end = time.perf_counter_ns()
    timings += [
        _measured(Stage.SOLVER, t_bind, t_solve),
        _measured(Stage.PARSING, t_solve, t_parse),
        _measured(Stage.VERIFICATION, t_parse, t_end),
        _skipped(Stage.RENDERING, "INCLUDED_IN_VERIFICATION"),
        _skipped(Stage.FALLBACK, "INCLUDED_IN_VERIFICATION"),
    ]
    record = RunRecord(
        binding=binding,
        raw_response=raw,
        raw_sha256=raw.raw_sha256,
        parse_result=parsed,
        verification=verified.result,
        delivered=verified.delivered,
        stage_timings=tuple(timings),
        end_to_end_wall_clock_ns=t_end - t_start,
    )
    return finalize(record)
