"""Instrumented solver execution ``A01-EXECUTION-1.0`` and run record ``A01-RUN-1.1`` (A008 s.5-16).

One ATTEMPT executes one solver configuration on one original request, exactly once:

    preprocessing -> [short-circuit evaluation] -> [representation -> prompt -> tokenization and
    context check] -> [model loading (cold)] -> solver (with timeout) -> common parsing ->
    common verification (mapping, rendering, fallback) -> finalize

* The adapter receives only public solver input (:class:`~a01.adapters.base.GenerationRequest`).
  Its text is recorded unmodified. There are no retries (``attempts = 1``, ``retries = 0``) and
  no additional unrecorded inference; every failure is a typed attempt outcome whose record stays
  in every request-level denominator.
* Invocation policies (EXECUTION_POLICY_REGISTER.md) are separate:
  ``FORCED_SOLVER`` always invokes the solver (controlled representation comparisons);
  ``CONTRACT_SHORT_CIRCUIT`` evaluates the declared deterministic conditions
  (:data:`SHORT_CIRCUIT_CONDITIONS`) on the ORIGINAL case with the production contract evaluator
  BEFORE any representation is built; when one is established the solver is not invoked and a
  fixed EXTERNALLY generated non-advisory response is recorded separately from solver output.
  The policy is independent of the representation. External responses are read by the common
  parser (A01-PROPOSAL-1.0); solver text by the configured parser (the common parser, or the
  B0 adapter for B0's native output). Both then pass through the same common verifier.
* Context capacity (A01-CONTEXT-1.0): an infeasible configuration is the outcome
  CONTEXT_CAPACITY_EXCEEDED; nothing is truncated.
* Measurements: :class:`~a01.adapters.resources.StageClock` (non-overlapping stages, separate
  end-to-end time), optional :class:`~a01.adapters.resources.MemorySampler`, and the energy
  interface (UNAVAILABLE). The content hash excludes timings and resource observations.
"""

from __future__ import annotations

import hashlib
import json
import threading
from collections.abc import Callable
from typing import Literal

from pydantic import model_validator

from a01.adapters.base import (
    AdapterError,
    AdapterIdentity,
    ExecutionOutcome,
    GenerationRequest,
    GenerationResult,
    InferenceConfig,
    InputKind,
    LifecycleState,
    SolverAdapter,
)
from a01.adapters.prompting import ChatTemplate, FormattedPrompt, format_prompt
from a01.adapters.resources import (
    EnergyMeter,
    EnergyObservation,
    MemoryObservation,
    MemorySampler,
    StageClock,
    StageV11,
    TimingRecord,
    UnavailableEnergyMeter,
    not_measured_memory,
)
from a01.adapters.tokenization import (
    CapacitySource,
    ContextCheck,
    TokenCount,
    Tokenizer,
    check_context,
    count_tokens,
)
from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.domain.base import FrozenModel, Identifier, canonical_hash
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import EvidenceValidity, GovernancePolicyId
from a01.representations.base import RepresentationResult
from a01.verification.binding import (
    ExecutionBinding,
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
from a01.verification.records import NOTICE, DeliveredOutput, VerificationResult
from a01.verification.verifier import verify

EXECUTION_VERSION = "A01-EXECUTION-1.0"
RUN_RECORD_V11 = "A01-RUN-1.1"
SHORT_CIRCUIT_REGISTER_VERSION = "A01-SHORT-CIRCUIT-1.0"
Represent = Callable[[AdvisoryCase], RepresentationResult]
Parser = Callable[[RawSolverResponse], ParseResult]


# ----------------------------------------------------------- short-circuit register ----
class ShortCircuitCondition(FrozenModel):
    condition_id: Identifier
    description: str
    evidence_validity: EvidenceValidity
    requires_empty_effective_set: bool
    response_status: Literal["ABSTAIN", "VERIFIED_FALLBACK", "CLARIFY"]
    response_reason_codes: tuple[str, ...]

    def response_text(self) -> str:
        return json.dumps(
            {
                "schema_version": "A01-PROPOSAL-1.0",
                "status": self.response_status,
                "plan_id": None,
                "reason_codes": list(self.response_reason_codes),
            },
            sort_keys=True,
            separators=(",", ":"),
        )


SHORT_CIRCUIT_CONDITIONS: tuple[ShortCircuitCondition, ...] = (
    ShortCircuitCondition(
        condition_id="SC-OUT-OF-DOMAIN",
        description="Evidence status OUT_OF_DOMAIN (applicability domain or record domain).",
        evidence_validity=EvidenceValidity.OUT_OF_DOMAIN,
        requires_empty_effective_set=False,
        response_status="ABSTAIN",
        response_reason_codes=("OUT_OF_DOMAIN",),
    ),
    ShortCircuitCondition(
        condition_id="SC-EVIDENCE-INSUFFICIENT",
        description="Evidence status INSUFFICIENT (a MANDATORY variable has no allowed value).",
        evidence_validity=EvidenceValidity.INSUFFICIENT,
        requires_empty_effective_set=False,
        response_status="CLARIFY",
        response_reason_codes=("EVIDENCE_INSUFFICIENT",),
    ),
    ShortCircuitCondition(
        condition_id="SC-EVIDENCE-INCONSISTENT",
        description="Evidence status INCONSISTENT.",
        evidence_validity=EvidenceValidity.INCONSISTENT,
        requires_empty_effective_set=False,
        response_status="ABSTAIN",
        response_reason_codes=("EVIDENCE_INCONSISTENT",),
    ),
    ShortCircuitCondition(
        condition_id="SC-NO-ADMISSIBLE-PLAN",
        description="Evidence VALID and the effective admissible set C(e) is empty.",
        evidence_validity=EvidenceValidity.VALID,
        requires_empty_effective_set=True,
        response_status="ABSTAIN",
        response_reason_codes=("NO_ADMISSIBLE_PLAN",),
    ),
)
"""A01-SHORT-CIRCUIT-1.0. Each condition is decidable from the public original case and the
approved contract alone (production evaluator, injected request-time clock). Each response is the
approved A006 s.1 default for that condition (identical to the B0 0.2.0 status; reason codes in
the common register). The response is generated by orchestration, never attributed to a solver,
and passes through the same common parser and verifier as solver output."""


def established_condition(
    case: AdvisoryCase, contract: SyntheticContractSpec
) -> ShortCircuitCondition | None:
    evaluation = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(case)
    validity = evaluation.evidence.validity
    for cond in SHORT_CIRCUIT_CONDITIONS:
        if cond.evidence_validity is validity and (
            not cond.requires_empty_effective_set or not evaluation.effective_admissible_ids
        ):
            return cond
    return None


# ------------------------------------------------------------------------ records ----
ResponseOrigin = Literal[
    "SOLVER_GENERATED", "EXTERNAL_SHORT_CIRCUIT", "NO_RESPONSE_EXECUTION_FAILURE"
]


DeliveryAttribution = Literal[
    "SOLVER_PROPOSAL_VERIFIED", "EXTERNAL_SHORT_CIRCUIT_VERIFIED", "VERIFIER_FALLBACK"
]


def attribution(origin: ResponseOrigin, delivered: DeliveredOutput) -> DeliveryAttribution:
    """Who produced what was delivered. ``DeliveredOutput.origin`` (A01-DELIVERED-1.0, frozen)
    says only whether the verified proposal or a verifier fallback was delivered; a proposal
    generated by the short-circuit policy is never a solver success."""
    if delivered.origin == "VERIFIER_FALLBACK":
        return "VERIFIER_FALLBACK"
    if origin == "EXTERNAL_SHORT_CIRCUIT":
        return "EXTERNAL_SHORT_CIRCUIT_VERIFIED"
    return "SOLVER_PROPOSAL_VERIFIED"


class ShortCircuitRecord(FrozenModel):
    register_version: Literal["A01-SHORT-CIRCUIT-1.0"] = "A01-SHORT-CIRCUIT-1.0"
    evaluated: bool
    established: bool | None
    condition_id: Identifier | None

    @model_validator(mode="after")
    def _consistent(self) -> ShortCircuitRecord:
        if self.evaluated == (self.established is None):
            raise ValueError("established is recorded iff the conditions were evaluated")
        if bool(self.established) != (self.condition_id is not None):
            raise ValueError("a condition id is recorded iff a condition was established")
        return self


class ExecutionRecord(FrozenModel):
    execution_version: Literal["A01-EXECUTION-1.0"] = "A01-EXECUTION-1.0"
    adapter: AdapterIdentity
    inference: InferenceConfig
    inference_sha256: str
    invocation_policy: InvocationPolicy
    short_circuit: ShortCircuitRecord
    response_origin: ResponseOrigin
    outcome: ExecutionOutcome
    error_type: str | None
    error_detail: str | None
    start_kind: Literal["COLD", "WARM", "NOT_INVOKED"]
    generation_index: int | None
    attempts: Literal[1] = 1
    retries: Literal[0] = 0
    lifecycle_after: LifecycleState

    @model_validator(mode="after")
    def _consistent(self) -> ExecutionRecord:
        if self.inference_sha256 != self.inference.sha256:
            raise ValueError("inference_sha256 must hash the recorded inference configuration")
        external = self.response_origin == "EXTERNAL_SHORT_CIRCUIT"
        if external != (self.outcome is ExecutionOutcome.NOT_INVOKED_SHORT_CIRCUIT):
            raise ValueError("an external response iff the solver was short-circuited")
        if external and self.invocation_policy is not InvocationPolicy.CONTRACT_SHORT_CIRCUIT:
            raise ValueError("only CONTRACT_SHORT_CIRCUIT generates external responses")
        if (self.response_origin == "SOLVER_GENERATED") != (
            self.outcome is ExecutionOutcome.COMPLETED
        ):
            raise ValueError("a solver-generated response iff the execution completed")
        if (self.start_kind == "NOT_INVOKED") != (self.generation_index is None):
            raise ValueError("a generation index is recorded iff the solver was invoked")
        return self


class TokenRecord(FrozenModel):
    input_tokens: TokenCount
    generated_tokens: TokenCount
    context: ContextCheck
    output_characters: int | None
    output_utf8_bytes: int | None


class ResourceRecordV11(FrozenModel):
    memory: MemoryObservation
    energy: EnergyObservation


class RunRecordV11(FrozenModel):
    run_record_version: Literal["A01-RUN-1.1"] = "A01-RUN-1.1"
    synthetic_notice: Literal[
        "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    ] = "ARTIFICIAL SYNTHETIC OFFLINE OUTPUT - NOT OPERATIONAL MARITIME ADVICE"
    binding: ExecutionBinding
    execution: ExecutionRecord
    prompt: FormattedPrompt | None
    tokens: TokenRecord
    solver_response: RawSolverResponse | None
    external_response: RawSolverResponse | None
    raw_response: RawSolverResponse
    raw_sha256: str | None
    parse_result: ParseResult
    verification: VerificationResult
    delivered: DeliveredOutput
    delivery_attribution: DeliveryAttribution
    timing: TimingRecord
    resources: ResourceRecordV11

    @model_validator(mode="after")
    def _consistent(self) -> RunRecordV11:
        if self.delivery_attribution != attribution(self.execution.response_origin, self.delivered):
            raise ValueError("delivery attribution does not follow origin and delivery")
        external = self.execution.response_origin == "EXTERNAL_SHORT_CIRCUIT"
        source = self.external_response if external else self.solver_response
        other = self.solver_response if external else self.external_response
        if source is None or other is not None or source != self.raw_response:
            raise ValueError("raw_response is exactly the solver's or the external response")
        if self.raw_sha256 != self.raw_response.raw_sha256:
            raise ValueError("raw_sha256 must be the hash of the recorded raw text")
        if self.binding.invocation_policy is not self.execution.invocation_policy:
            raise ValueError("binding and execution disagree on the invocation policy")
        if self.verification.run_id != self.binding.run_id:
            raise ValueError("verification belongs to a different run")
        if self.verification.binding_hash != canonical_hash(self.binding):
            raise ValueError("verification was made against a different binding")
        built = self.execution.adapter.input_kind is InputKind.FORMATTED_PROMPT and not external
        if built != (self.prompt is not None):
            raise ValueError("a formatted prompt is recorded iff one was built")
        return self


def record_content_hash_v11(record: RunRecordV11) -> str:
    """Deterministic identity: excludes observed timings and resource observations."""
    payload = record.model_dump(mode="json", exclude={"timing": True, "resources": True})
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class FinalizedRunRecordV11(FrozenModel):
    finalization: Literal["FINALIZED_BEFORE_EVALUATION"] = "FINALIZED_BEFORE_EVALUATION"
    record: RunRecordV11
    content_hash: str

    @model_validator(mode="after")
    def _hash_matches(self) -> FinalizedRunRecordV11:
        if self.content_hash != record_content_hash_v11(self.record):
            raise ValueError("finalized record content hash does not match its content")
        return self


# ------------------------------------------------------------------- orchestration ----
def _failure_response(
    outcome: ExecutionOutcome, detail: str, partial: str | None
) -> RawSolverResponse:
    """A failed attempt: the typed outcome and detail, plus any partial text, unmodified."""
    status = (
        ExecutionStatus.TIMEOUT if outcome is ExecutionOutcome.TIMEOUT else ExecutionStatus.ERROR
    )
    return RawSolverResponse(
        execution_status=status, raw_text=partial, error_detail=f"{outcome.value}: {detail}"[:2000]
    )


class _Call:
    """One generation in a worker thread so that the orchestrator can enforce the timeout.

    A timed-out generation cannot be killed from Python: the adapter is asked to cancel, marked
    FAILED (it must be reloaded before further use) and its late result, if any, is discarded.
    Process-level isolation that can terminate a solver is prepared for P3.7 (UR05)."""

    def __init__(self, adapter: SolverAdapter, request: GenerationRequest) -> None:
        self.result: GenerationResult | None = None
        self.error: BaseException | None = None
        self._adapter = adapter
        self._request = request
        self._thread = threading.Thread(target=self._run, name="a01-solver-call", daemon=True)

    def _run(self) -> None:
        try:
            self.result = self._adapter.generate(self._request)
        except BaseException as exc:
            self.error = exc

    def run(self, timeout_s: float) -> bool:
        self._thread.start()
        self._thread.join(timeout_s)
        return not self._thread.is_alive()


def classify_error(exc: BaseException) -> tuple[ExecutionOutcome, str, str, str | None]:
    """(outcome, error type, detail, partial text) for an exception raised by an adapter."""
    if isinstance(exc, AdapterError):
        return exc.outcome, type(exc).__name__, exc.detail, exc.partial_text
    if isinstance(exc, MemoryError):
        return ExecutionOutcome.OUT_OF_MEMORY, "MemoryError", str(exc)[:500], None
    if isinstance(exc, KeyboardInterrupt):
        return ExecutionOutcome.INTERRUPTED, "KeyboardInterrupt", "", None
    return ExecutionOutcome.BACKEND_EXECUTION_ERROR, type(exc).__name__, str(exc)[:500], None


class UnsupportedSolverKindError(ValueError):
    """A LANGUAGE_MODEL adapter cannot be bound: the frozen binding (A01-RUN-1.0 schema, reused
    by A01-RUN-1.1) admits DETERMINISTIC_BASELINE and SCRIPTED_MOCK_NOT_AI only. Executing a
    language model requires separate authorization and a new versioned binding."""


def solver_identity(adapter: AdapterIdentity, policy: GovernancePolicyId) -> SolverIdentity:
    if adapter.solver_kind.value not in ("DETERMINISTIC_BASELINE", "SCRIPTED_MOCK_NOT_AI"):
        raise UnsupportedSolverKindError(
            f"{adapter.solver_kind.value} execution is not authorized (no versioned binding)"
        )
    return SolverIdentity(
        solver_id=adapter.adapter_id,
        solver_version=adapter.adapter_version,
        config_id=f"{adapter.adapter_id}-{policy.value}",
        config_version="1.0.0",
        configured_policy=policy,
        solver_kind=adapter.solver_kind.value,  # type: ignore[arg-type]
    )


class _Invocation:
    """Mutable working state of one solver invocation (load + generate)."""

    def __init__(self) -> None:
        self.outcome = ExecutionOutcome.COMPLETED
        self.error_type: str | None = None
        self.error_detail: str | None = None
        self.partial: str | None = None
        self.result: GenerationResult | None = None
        self.start_kind: Literal["COLD", "WARM", "NOT_INVOKED"] = "NOT_INVOKED"
        self.generation_index: int | None = None

    def fail(self, exc: BaseException) -> None:
        self.outcome, self.error_type, self.error_detail, self.partial = classify_error(exc)


def _invoke(adapter: SolverAdapter, request: GenerationRequest, clock: StageClock) -> _Invocation:
    inv = _Invocation()
    cold = adapter.state is not LifecycleState.READY
    if cold:
        adapter.reset_after_failure()
        with clock.stage(StageV11.MODEL_LOADING):
            try:
                adapter.load()
            except AdapterError as exc:
                inv.fail(exc)
        if inv.outcome is not ExecutionOutcome.COMPLETED:
            clock.skip(StageV11.SOLVER)
            return inv  # loading failed: the solver was not invoked
    else:
        clock.skip(StageV11.MODEL_LOADING)
    inv.start_kind = "COLD" if cold else "WARM"
    call = _Call(adapter, request)
    with clock.stage(StageV11.SOLVER):
        finished = call.run(request.inference.timeout_seconds)
    inv.generation_index = adapter.generations_since_load
    if not finished:
        adapter.cancel()
        adapter.mark_failed()
        inv.outcome, inv.error_type = ExecutionOutcome.TIMEOUT, "Timeout"
        inv.error_detail = f"no result within {request.inference.timeout_seconds} s"
    elif call.error is not None:
        if not isinstance(call.error, Exception | KeyboardInterrupt):
            raise call.error  # SystemExit and similar are never swallowed
        inv.fail(call.error)
        if inv.outcome in (ExecutionOutcome.OUT_OF_MEMORY, ExecutionOutcome.INTERRUPTED):
            adapter.mark_failed()
    else:
        inv.result = call.result
    return inv


def execute_attempt(
    *,
    run_id: str,
    document: str,
    delivery_contract: SyntheticContractSpec,
    adapter: SolverAdapter,
    inference: InferenceConfig,
    configured_policy: GovernancePolicyId = GovernancePolicyId.C2,
    invocation_policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER,
    represent: Represent | None = None,
    template: ChatTemplate | None = None,
    tokenizer: Tokenizer | None = None,
    context_capacity: int | None = None,
    capacity_source: CapacitySource | None = None,
    parse: Parser = parse_raw_response,
    memory_interval_ms: int | None = None,
    energy: EnergyMeter | None = None,
) -> FinalizedRunRecordV11:
    """Execute one attempt exactly once and finalize its record (see the module docstring)."""
    ident = adapter.identity
    prompt_input = ident.input_kind is InputKind.FORMATTED_PROMPT
    if prompt_input != (represent is not None and template is not None):
        raise ValueError("a prompt adapter needs a representation and a template; B0 neither")
    if (context_capacity is None) != (capacity_source is None):
        raise ValueError("a context capacity is declared together with its source")
    meter = energy or UnavailableEnergyMeter()
    sampler = MemorySampler(memory_interval_ms) if memory_interval_ms else None
    if sampler is not None:
        sampler.start()
    meter.start()
    clock = StageClock()

    with clock.stage(StageV11.PREPROCESSING):
        case = AdvisoryCase.model_validate_json(document)

    condition: ShortCircuitCondition | None = None
    if invocation_policy is InvocationPolicy.CONTRACT_SHORT_CIRCUIT:
        with clock.stage(StageV11.SHORT_CIRCUIT_EVALUATION):
            condition = established_condition(case, delivery_contract)
        sc = ShortCircuitRecord(
            evaluated=True,
            established=condition is not None,
            condition_id=condition.condition_id if condition else None,
        )
    else:
        clock.skip(StageV11.SHORT_CIRCUIT_EVALUATION)
        sc = ShortCircuitRecord(evaluated=False, established=None, condition_id=None)

    rep_binding = direct_representation(case)
    prompt: FormattedPrompt | None = None
    if condition is not None:
        input_tokens = TokenCount(value=None, status="NOT_EXECUTED")
    elif prompt_input:
        assert represent is not None  # noqa: S101 - checked on entry
        assert template is not None  # noqa: S101 - checked on entry
        with clock.stage(StageV11.REPRESENTATION):
            rep = represent(case)
        rep_binding = representation_binding(rep)
        if rep.payload is None:
            raise ValueError("a bound representation must have a payload")
        with clock.stage(StageV11.PROMPT_CONSTRUCTION):
            prompt = format_prompt(rep.payload, template)
        with clock.stage(StageV11.TOKENIZATION):
            input_tokens = count_tokens(prompt.text, tokenizer)
    else:
        input_tokens = TokenCount(value=None, status="NOT_APPLICABLE_NO_PROMPT")
    context = check_context(input_tokens, inference.max_new_tokens, context_capacity,
                            capacity_source)  # fmt: skip

    binding: ExecutionBinding = bind(
        run_id=run_id,
        case=case,
        contract=delivery_contract,
        solver=solver_identity(ident, configured_policy),
        representation=rep_binding,
        invocation_policy=invocation_policy,
    )

    solver_response: RawSolverResponse | None = None
    external_response: RawSolverResponse | None = None
    generated = TokenCount(value=None, status="NOT_EXECUTED")
    inv = _Invocation()
    origin: ResponseOrigin
    if condition is not None:
        inv.outcome = ExecutionOutcome.NOT_INVOKED_SHORT_CIRCUIT
        origin = "EXTERNAL_SHORT_CIRCUIT"
        external_response = RawSolverResponse(
            execution_status=ExecutionStatus.COMPLETED, raw_text=condition.response_text()
        )
    elif context.status == "CONTEXT_CAPACITY_EXCEEDED":
        inv.outcome, inv.error_type = ExecutionOutcome.CONTEXT_CAPACITY_EXCEEDED, "ContextCheck"
        inv.error_detail = f"{context.exceeded_by} exceeds capacity {context.capacity_tokens}"
        origin = "NO_RESPONSE_EXECUTION_FAILURE"
    else:
        request = GenerationRequest(
            input_kind=ident.input_kind,
            case=None if prompt_input else case,
            prompt_text=prompt.text if prompt is not None else None,
            inference=inference,
        )
        inv = _invoke(adapter, request, clock)
        origin = "SOLVER_GENERATED" if inv.result is not None else "NO_RESPONSE_EXECUTION_FAILURE"
    for stage in (StageV11.MODEL_LOADING, StageV11.SOLVER):
        if stage not in clock.recorded:
            clock.skip(stage)
    if inv.result is not None:
        solver_response = RawSolverResponse(
            execution_status=ExecutionStatus.COMPLETED, raw_text=inv.result.raw_text
        )
        generated = TokenCount(
            value=inv.result.generated_tokens, status=inv.result.generated_tokens_status
        )
    elif external_response is None:
        solver_response = _failure_response(inv.outcome, inv.error_detail or "", inv.partial)
        if inv.start_kind != "NOT_INVOKED":
            generated = TokenCount(value=None, status="NOT_MEASURED_EXECUTION_FAILED")

    raw = external_response if external_response is not None else solver_response
    assert raw is not None  # noqa: S101 - one of the two responses is always set
    with clock.stage(StageV11.PARSING):
        # An external short-circuit response is common-format JSON and is ALWAYS read by the
        # common parser; an adapter-specific parser (e.g. B0's native schema) reads solver text
        # only.
        parsed = parse_raw_response(raw) if external_response is not None else parse(raw)
    with clock.stage(StageV11.VERIFICATION):
        verified = verify(case, delivery_contract, binding, parsed)
    clock.skip(StageV11.RENDERING, "MEASURED_JOINTLY_WITH_VERIFICATION")
    clock.skip(StageV11.FALLBACK, "MEASURED_JOINTLY_WITH_VERIFICATION")
    timing = clock.finish()
    energy_obs = meter.stop()
    failed = inv.outcome not in (
        ExecutionOutcome.COMPLETED, ExecutionOutcome.NOT_INVOKED_SHORT_CIRCUIT
    )  # fmt: skip
    memory = (
        sampler.stop("PARTIAL_EXECUTION_FAILED" if failed else "MEASURED")
        if sampler is not None
        else not_measured_memory()
    )
    text = inv.result.raw_text if inv.result is not None else None
    record = RunRecordV11(
        binding=binding,
        execution=ExecutionRecord(
            adapter=ident,
            inference=inference,
            inference_sha256=inference.sha256,
            invocation_policy=invocation_policy,
            short_circuit=sc,
            response_origin=origin,
            outcome=inv.outcome,
            error_type=inv.error_type,
            error_detail=inv.error_detail,
            start_kind=inv.start_kind,
            generation_index=inv.generation_index,
            lifecycle_after=adapter.state,
        ),
        prompt=prompt,
        tokens=TokenRecord(
            input_tokens=input_tokens,
            generated_tokens=generated,
            context=context,
            output_characters=None if text is None else len(text),
            output_utf8_bytes=None if text is None else len(text.encode("utf-8")),
        ),
        solver_response=solver_response,
        external_response=external_response,
        raw_response=raw,
        raw_sha256=raw.raw_sha256,
        parse_result=parsed,
        verification=verified.result,
        delivered=verified.delivered,
        delivery_attribution=attribution(origin, verified.delivered),
        timing=timing,
        resources=ResourceRecordV11(memory=memory, energy=energy_obs),
    )
    return FinalizedRunRecordV11(record=record, content_hash=record_content_hash_v11(record))


__all__ = [
    "NOTICE",
    "SHORT_CIRCUIT_CONDITIONS",
    "ExecutionRecord",
    "FinalizedRunRecordV11",
    "RunRecordV11",
    "execute_attempt",
]
