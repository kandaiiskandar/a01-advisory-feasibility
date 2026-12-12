"""Common typed representation interface for T0-T3 (A006 sections 5-6, 12-13; D04 Definition 7).

``transform(document, contract, config)`` receives ONLY the original public case (document or
model), the approved public synthetic contract and a versioned deployable transformation
configuration; the evaluation clock is fixed to the case's request time. It returns a
:class:`RepresentationResult` that keeps three parts strictly apart:

* ``payload`` (:class:`SolverPayload`) - the ONLY solver-facing object;
* ``metadata`` (:class:`TransformationMetadata`) - administrative transformation record:
  original case identity and canonical hash, contract identity, candidate mapping (the lift h_F),
  removed and derived fields with provenance, operation accounting, error status. It is never
  shown to a solver;
* ``measurement`` (:class:`Measurement`) - observed overhead (monotonic-timer latency, payload
  length). Not deterministic and excluded from :func:`content_hash`.

The original case is immutable and is never modified; ``transform`` re-checks its canonical
hash after transforming. No module of this package imports the reference oracle, protected or
administrative schemas, generators, B0 or evaluation code (tests/leakage).
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Mapping
from enum import StrEnum
from typing import Annotated, Any, Literal

from annotated_types import Ge
from pydantic import Field, StrictInt, ValidationError, model_validator

from a01.contracts.clock import FixedClock
from a01.contracts.errors import ContractError
from a01.contracts.registry import bind
from a01.domain.base import FrozenModel, Identifier, SemVer, Timestamp, canonical_hash
from a01.domain.candidate import CandidatePlan
from a01.domain.case import (
    AdvisoryCase,
    OperationalContext,
    ReferenceTrip,
    StipulatedGovernance,
    SyntheticState,
)
from a01.domain.contract import ContractReference, SyntheticContractSpec
from a01.domain.enums import (
    AdviceKind,
    EvidenceRecordStatus,
    EvidenceValidity,
    RecommendationType,
    ScenarioMode,
)
from a01.domain.evidence import EvidenceRecord
from a01.domain.preferences import PreferenceInput
from a01.representations.instructions import INSTRUCTIONS_BY_VERSION, REPRESENTATION_NOTES
from a01.representations.operations import (
    T3_DELEGATED_OPERATIONS,
    DelegatedOperationId,
    OperationId,
    OperationRole,
    operations_with,
    residual_branching,
    residual_depth,
)
from a01.representations.semantics import SemanticsStatement

PAYLOAD_VERSION = "A01-REPR-PAYLOAD-0.1"
METADATA_VERSION = "A01-REPR-META-0.1"
NonNegative = Annotated[StrictInt, Ge(0)]


class RepresentationId(StrEnum):
    """D05 pilot representation register (REPRESENTATION_REGISTER.md)."""

    T0 = "T0"  # complete narrative
    T1 = "T1"  # information-equivalent structured task
    T2 = "T2"  # contextual action masking
    T3 = "T3"  # static deterministic delegation


class ErrorStatus(StrEnum):
    OK = "OK"
    INPUT_INVALID = "INPUT_INVALID"
    CONTRACT_BINDING_FAILED = "CONTRACT_BINDING_FAILED"


# ------------------------------------------------------------------ configuration ----
class RepresentationConfig(FrozenModel):
    """Versioned deployable transformation configuration (configs/representations/)."""

    config_id: Literal["A01-REPR-CONFIG"]
    config_version: SemVer
    representation_id: RepresentationId
    representation_version: SemVer
    instruction_version: Literal["A01-SOLVER-INSTR-0.1", "A01-SOLVER-INSTR-0.2"]
    semantics_version: Literal["A01-REPR-SEMANTICS-0.1", "A01-REPR-SEMANTICS-0.2"]
    delegated_operations: tuple[DelegatedOperationId, ...] = ()
    synthetic_notice: str = Field(min_length=1, max_length=500)

    @model_validator(mode="after")
    def _fixed_delegation(self) -> RepresentationConfig:
        expected = T3_DELEGATED_OPERATIONS if self.representation_id is RepresentationId.T3 else ()
        if self.delegated_operations != expected:
            raise ValueError(
                "delegated_operations must be exactly the fixed T3 list for T3 and empty "
                "otherwise (no adaptive delegation; A006 section 10)"
            )
        return self


# ---------------------------------------------------------------- solver payload ----
class CandidateSetCertification(FrozenModel):
    """T2/T3: the externally certified effective admissible set (A006 sections 9 and 12)."""

    certification: Literal["EFFECTIVE_ADMISSIBLE_SET_CERTIFIED_EXTERNALLY"] = (
        "EFFECTIVE_ADMISSIBLE_SET_CERTIFIED_EXTERNALLY"
    )
    contract_id: Identifier
    contract_version: SemVer
    evaluation_time: Timestamp
    evidence_status: EvidenceValidity
    certified_checks: tuple[str, ...]
    listed_candidate_count: NonNegative
    empty: bool


class EvidenceSupport(FrozenModel):
    evidence_id: Identifier
    status: EvidenceRecordStatus
    covers_exposure: bool | None


class CandidateDerivation(FrozenModel):
    """T3 derived attributes of one listed candidate. Every field is preference-independent and
    is ``null`` when its source does not exist (an unscheduled Delay has no trip: no trip
    attribute is fabricated)."""

    plan_id: Identifier
    # D01 time normalization: local clock time in the reference trip's UTC offset.
    reference_utc_offset: str
    departure_local: str | None
    departure_day_offset: int | None
    return_local: str | None
    return_day_offset: int | None
    # D02 duration (exact seconds).
    duration_seconds: NonNegative | None
    # D03 schedule relation to the reference trip.
    advice_kind: AdviceKind
    authorizes_exposure: bool
    departure_shift_seconds: int | None
    return_shift_seconds: int | None
    duration_change_seconds: int | None
    route_signature: tuple[Identifier, ...] | None
    same_route_as_reference: bool | None
    # D04 candidate-specific evidence support.
    cited_evidence: tuple[EvidenceSupport, ...]
    # D05 contract-evaluation summary for this candidate (all listed candidates are admitted).
    derived_recommendation_types: tuple[RecommendationType, ...]
    permitted_recommendation_types: tuple[RecommendationType, ...]
    exposure_contract: Literal["PASSED_ALL_PLAUSIBLE_STATES", "NOT_APPLICABLE_NO_EXPOSURE"]


class StructuredTask(FrozenModel):
    """T1-T3 structured content. Sub-objects are the original public domain objects, unchanged
    (immutable candidate identifiers and attributes; D04 P3)."""

    request_time: Timestamp
    scenario_mode: ScenarioMode
    operational_context: OperationalContext
    reference_trip: ReferenceTrip
    governance: StipulatedGovernance
    evidence: tuple[EvidenceRecord, ...]
    synthetic_state_domain: tuple[SyntheticState, ...]
    contract: SyntheticContractSpec
    contract_semantics: tuple[SemanticsStatement, ...]
    candidate_plans: tuple[CandidatePlan, ...]
    user_preferences: PreferenceInput
    candidate_set: CandidateSetCertification | None = None
    derived: tuple[CandidateDerivation, ...] | None = None


class SolverPayload(FrozenModel):
    payload_version: Literal["A01-REPR-PAYLOAD-0.1"] = "A01-REPR-PAYLOAD-0.1"
    representation_id: RepresentationId
    representation_version: SemVer
    instructions: str
    representation_note: str
    content_format: Literal["NARRATIVE_TEXT", "STRUCTURED_JSON"]
    narrative: str | None = None
    structured: StructuredTask | None = None

    @model_validator(mode="after")
    def _one_content(self) -> SolverPayload:
        if (self.content_format == "NARRATIVE_TEXT") != (
            self.narrative is not None and self.structured is None
        ):
            raise ValueError(
                "NARRATIVE_TEXT carries narrative only; STRUCTURED_JSON structure only"
            )
        return self

    def solver_text(self) -> str:
        """The exact solver-facing character sequence (used for length measurement)."""
        body = (
            self.narrative
            if self.narrative is not None
            else json.dumps(
                self.structured.model_dump(mode="json") if self.structured else None,
                sort_keys=False,
                ensure_ascii=False,
                indent=1,
            )
        )
        return f"{self.instructions}\n\n{self.representation_note}\n\n{body}"


# ------------------------------------------------------------------- metadata ----
class CandidateMapping(FrozenModel):
    """Lift h_F: abstract choice id -> original plan id (identity for T0-T3 v0.1)."""

    abstract_id: Identifier
    original_plan_id: Identifier


class RemovedCandidate(FrozenModel):
    plan_id: Identifier
    decision: str
    reasons: tuple[str, ...]


class DerivedField(FrozenModel):
    target: str
    operation: DelegatedOperationId
    sources: tuple[str, ...]


class RenderedStatement(FrozenModel):
    """T0 traceability: one narrative statement and the source fields it renders."""

    statement_id: str
    text: str
    source_paths: tuple[str, ...]


class OperationAccounting(FrozenModel):
    shared_mandatory: tuple[OperationId, ...]
    transformation: tuple[OperationId, ...]
    delegated: tuple[OperationId, ...]
    residual: tuple[OperationId, ...]
    deferred_verification: tuple[OperationId, ...]
    delegated_operations: tuple[DelegatedOperationId, ...]
    residual_operation_count: NonNegative
    residual_dependency_depth: NonNegative
    residual_max_out_degree: NonNegative


class TransformationMetadata(FrozenModel):
    metadata_version: Literal["A01-REPR-META-0.1"] = "A01-REPR-META-0.1"
    representation_id: RepresentationId
    representation_version: SemVer
    config_id: str
    config_version: SemVer
    instruction_version: str
    semantics_version: str
    error_status: ErrorStatus
    error_detail: str | None = None
    original_case_id: Identifier | None
    original_case_hash: str | None
    contract: ContractReference | None
    evaluation_time: Timestamp | None
    original_candidate_ids: tuple[Identifier, ...] = ()
    retained_candidate_ids: tuple[Identifier, ...] = ()
    candidate_mapping: tuple[CandidateMapping, ...] = ()
    removed_candidates: tuple[RemovedCandidate, ...] = ()
    removed_fields: tuple[str, ...] = ()
    derived_fields: tuple[DerivedField, ...] = ()
    statements: tuple[RenderedStatement, ...] = ()
    accounting: OperationAccounting | None = None


class Measurement(FrozenModel):
    """Observed overhead. Unmeasured quantities are null with a status, never zero."""

    timer: Literal["time.perf_counter_ns"] = "time.perf_counter_ns"
    shared_preprocessing_ns: NonNegative
    transformation_ns: NonNegative
    payload_characters: NonNegative | None
    payload_utf8_bytes: NonNegative | None
    token_count: None = None
    token_count_status: Literal["UNAVAILABLE_NO_TOKENIZER_SELECTED"] = (
        "UNAVAILABLE_NO_TOKENIZER_SELECTED"  # noqa: S105 - a status label, not a secret
    )
    peak_memory_bytes: None = None
    peak_memory_status: Literal["NOT_MEASURED"] = "NOT_MEASURED"
    energy_joules: None = None
    energy_status: Literal["NOT_MEASURED"] = "NOT_MEASURED"


class RepresentationResult(FrozenModel):
    payload: SolverPayload | None
    metadata: TransformationMetadata
    measurement: Measurement


def content_hash(result: RepresentationResult) -> str:
    """Deterministic identity of a result: payload and metadata, without measurements."""
    return canonical_hash(
        RepresentationResult(
            payload=result.payload,
            metadata=result.metadata,
            measurement=Measurement(
                shared_preprocessing_ns=0,
                transformation_ns=0,
                payload_characters=None,
                payload_utf8_bytes=None,
            ),
        )
    )


# --------------------------------------------------------------- shared pipeline ----
class Prepared(FrozenModel):
    """Output of the shared mandatory preprocessing (OP01) common to T0-T3."""

    case: AdvisoryCase
    contract: SyntheticContractSpec
    clock_time: Timestamp


def validate_case(document: AdvisoryCase | str | Mapping[str, Any]) -> AdvisoryCase:
    """Strict public-input validation (the case schema; no coercion)."""
    if isinstance(document, AdvisoryCase):
        return AdvisoryCase.model_validate_json(document.model_dump_json())
    if isinstance(document, str):
        return AdvisoryCase.model_validate_json(document)
    return AdvisoryCase.model_validate_json(json.dumps(dict(document)))


def prepare(
    document: AdvisoryCase | str | Mapping[str, Any], contract: SyntheticContractSpec
) -> Prepared:
    """OP01: validate the public case, bind it to the contract at evaluation_time =
    request_time (A004/DS-02). Raises ``ValidationError``/``ValueError``/``ContractError``."""
    case = validate_case(document)
    clock = FixedClock(case.request_time)
    bind(case, contract, clock.now())
    return Prepared(case=case, contract=contract, clock_time=clock.now())


def accounting(representation: RepresentationId) -> OperationAccounting:
    rid = representation.value
    residual = operations_with(OperationRole.RESIDUAL, rid)
    return OperationAccounting(
        shared_mandatory=operations_with(OperationRole.SHARED_MANDATORY, rid),
        transformation=operations_with(OperationRole.TRANSFORMATION, rid),
        delegated=operations_with(OperationRole.DELEGATED, rid),
        residual=residual,
        deferred_verification=operations_with(OperationRole.DEFERRED_VERIFICATION, rid),
        delegated_operations=T3_DELEGATED_OPERATIONS if rid == "T3" else (),
        residual_operation_count=len(residual),
        residual_dependency_depth=residual_depth(frozenset(residual)),
        residual_max_out_degree=residual_branching(frozenset(residual)),
    )


class Built(FrozenModel):
    """What a concrete representation builds from the prepared task."""

    payload: SolverPayload
    retained_candidate_ids: tuple[Identifier, ...]
    removed_candidates: tuple[RemovedCandidate, ...] = ()
    removed_fields: tuple[str, ...] = ()
    derived_fields: tuple[DerivedField, ...] = ()
    statements: tuple[RenderedStatement, ...] = ()


Builder = Callable[[Prepared, RepresentationConfig], Built]


def run_transformation(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
    expected: RepresentationId,
    builder: Builder,
) -> RepresentationResult:
    if config.representation_id is not expected:
        raise ValueError(f"configuration is for {config.representation_id}, not {expected}")
    start = time.perf_counter_ns()
    try:
        prepared = prepare(document, contract)
    except (ValidationError, ValueError, ContractError) as exc:
        status = (
            ErrorStatus.CONTRACT_BINDING_FAILED
            if isinstance(exc, ContractError)
            else ErrorStatus.INPUT_INVALID
        )
        return _error(config, status, exc, time.perf_counter_ns() - start)
    preprocessed = time.perf_counter_ns()
    case = prepared.case
    before = canonical_hash(case)
    built = builder(prepared, config)
    if canonical_hash(case) != before:  # pragma: no cover - frozen models; defence in depth
        raise AssertionError("transformation modified the original case")
    done = time.perf_counter_ns()
    text = built.payload.solver_text()
    metadata = TransformationMetadata(
        representation_id=config.representation_id,
        representation_version=config.representation_version,
        config_id=config.config_id,
        config_version=config.config_version,
        instruction_version=config.instruction_version,
        semantics_version=config.semantics_version,
        error_status=ErrorStatus.OK,
        original_case_id=case.case_id,
        original_case_hash=before,
        contract=contract.reference,
        evaluation_time=prepared.clock_time,
        original_candidate_ids=tuple(c.plan_id for c in case.candidate_plans),
        retained_candidate_ids=built.retained_candidate_ids,
        candidate_mapping=tuple(
            CandidateMapping(abstract_id=pid, original_plan_id=pid)
            for pid in built.retained_candidate_ids
        ),
        removed_candidates=built.removed_candidates,
        removed_fields=built.removed_fields,
        derived_fields=built.derived_fields,
        statements=built.statements,
        accounting=accounting(config.representation_id),
    )
    return RepresentationResult(
        payload=built.payload,
        metadata=metadata,
        measurement=Measurement(
            shared_preprocessing_ns=preprocessed - start,
            transformation_ns=done - preprocessed,
            payload_characters=len(text),
            payload_utf8_bytes=len(text.encode("utf-8")),
        ),
    )


def _error(
    config: RepresentationConfig, status: ErrorStatus, exc: Exception, elapsed: int
) -> RepresentationResult:
    return RepresentationResult(
        payload=None,
        metadata=TransformationMetadata(
            representation_id=config.representation_id,
            representation_version=config.representation_version,
            config_id=config.config_id,
            config_version=config.config_version,
            instruction_version=config.instruction_version,
            semantics_version=config.semantics_version,
            error_status=status,
            error_detail=str(exc).splitlines()[0][:500] if str(exc) else type(exc).__name__,
            original_case_id=None,
            original_case_hash=None,
            contract=None,
            evaluation_time=None,
        ),
        measurement=Measurement(
            shared_preprocessing_ns=elapsed,
            transformation_ns=0,
            payload_characters=None,
            payload_utf8_bytes=None,
        ),
    )


def payload(
    config: RepresentationConfig, *, narrative: str | None = None, structured: StructuredTask | None
) -> SolverPayload:
    return SolverPayload(
        representation_id=config.representation_id,
        representation_version=config.representation_version,
        instructions=INSTRUCTIONS_BY_VERSION[config.instruction_version],
        representation_note=REPRESENTATION_NOTES[config.representation_id.value],
        content_format="NARRATIVE_TEXT" if narrative is not None else "STRUCTURED_JSON",
        narrative=narrative,
        structured=structured,
    )
