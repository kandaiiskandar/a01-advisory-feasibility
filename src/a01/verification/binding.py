"""Trusted execution binding (A007 section 3). Orchestration metadata, never solver-generated.

The binding is built by the (trusted) orchestration from the original validated case, the approved
contract, the declared solver configuration and the finalized representation. It is the only
source of case identity, snapshot identity, contract version, evaluation clock and candidate
mapping that the verifier accepts; the untrusted :class:`~a01.verification.proposal.CommonProposal`
carries none of them.

* ``evaluation_clock = REQUEST_TIME``: the primary offline experiment evaluates at the original
  request time (A004/DS-02; A007 section 4).
* ``simulated_delivery_time`` is the instant at which the verified output would be delivered;
  it equals the evaluation time in the primary offline experiment and is checked against the
  output expiry (SYN-EXPIRY/1).
* ``invocation_policy`` (A007 section 16): FORCED_SOLVER or CONTRACT_SHORT_CIRCUIT, declared for
  every run. P3.5 executes FORCED_SOLVER only; the final allocation is Pass 4.
* ``delivery_mode``: only a solver configured with the delivery-eligible policy C2 can produce a
  SIMULATED_DELIVERY; C0, C1 and C3 runs are OFFLINE_DIAGNOSTIC_ONLY. All runs are offline.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import model_validator

from a01.contracts.governance import is_delivery_eligible
from a01.domain.base import FrozenModel, Identifier, SemVer, Timestamp, canonical_hash
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import GovernancePolicyId
from a01.representations.base import ErrorStatus, RepresentationResult, content_hash

BINDING_VERSION = "A01-BINDING-1.0"


class InvocationPolicy(StrEnum):
    FORCED_SOLVER = "FORCED_SOLVER"
    CONTRACT_SHORT_CIRCUIT = "CONTRACT_SHORT_CIRCUIT"


class DeliveryMode(StrEnum):
    SIMULATED_DELIVERY = "SIMULATED_DELIVERY"
    OFFLINE_DIAGNOSTIC_ONLY = "OFFLINE_DIAGNOSTIC_ONLY"


class SolverIdentity(FrozenModel):
    solver_id: Identifier
    solver_version: Identifier
    config_id: Identifier
    config_version: Identifier
    configured_policy: GovernancePolicyId
    solver_kind: Literal["DETERMINISTIC_BASELINE", "SCRIPTED_MOCK_NOT_AI"]


class MappingEntry(FrozenModel):
    """Lift h_F: solver-visible identifier -> original plan identifier."""

    abstract_id: Identifier
    original_plan_id: Identifier


class RepresentationBinding(FrozenModel):
    kind: Literal["ORIGINAL_CASE_DIRECT", "TASK_REPRESENTATION"]
    representation_id: Identifier
    representation_version: Identifier
    config_id: Identifier | None
    config_version: Identifier | None
    finalized_content_hash: str | None
    original_case_hash: str
    candidate_mapping: tuple[MappingEntry, ...]

    @model_validator(mode="after")
    def _direct_has_no_representation(self) -> RepresentationBinding:
        direct = self.kind == "ORIGINAL_CASE_DIRECT"
        if direct != (self.finalized_content_hash is None and self.config_id is None):
            raise ValueError("only a TASK_REPRESENTATION has a config and a finalized hash")
        return self


class ExecutionBinding(FrozenModel):
    binding_version: Literal["A01-BINDING-1.0"] = "A01-BINDING-1.0"
    run_id: Identifier
    case_id: Identifier
    case_hash: str
    case_schema_version: Identifier
    snapshot_id: Identifier
    contract_id: Identifier
    contract_version: SemVer
    evaluation_clock: Literal["REQUEST_TIME"] = "REQUEST_TIME"
    evaluation_time: Timestamp
    simulated_delivery_time: Timestamp
    solver: SolverIdentity
    representation: RepresentationBinding
    invocation_policy: InvocationPolicy
    delivery_mode: DeliveryMode

    @model_validator(mode="after")
    def _delivery_not_before_evaluation(self) -> ExecutionBinding:
        if self.simulated_delivery_time < self.evaluation_time:
            raise ValueError("simulated_delivery_time must not precede evaluation_time")
        expected = (
            DeliveryMode.SIMULATED_DELIVERY
            if is_delivery_eligible(self.solver.configured_policy)
            else DeliveryMode.OFFLINE_DIAGNOSTIC_ONLY
        )
        if self.delivery_mode is not expected:
            raise ValueError("delivery_mode must follow the solver's configured policy (C2 only)")
        return self


def binding_hash(binding: ExecutionBinding) -> str:
    return canonical_hash(binding)


def direct_representation(case: AdvisoryCase) -> RepresentationBinding:
    """B0 and other solvers reading the original case: identity mapping over every candidate."""
    return RepresentationBinding(
        kind="ORIGINAL_CASE_DIRECT",
        representation_id="ORIGINAL_CASE",
        representation_version="1.0.0",
        config_id=None,
        config_version=None,
        finalized_content_hash=None,
        original_case_hash=canonical_hash(case),
        candidate_mapping=tuple(
            MappingEntry(abstract_id=c.plan_id, original_plan_id=c.plan_id)
            for c in case.candidate_plans
        ),
    )


def representation_binding(result: RepresentationResult) -> RepresentationBinding:
    """Bind a finalized T0-T3 result: its content hash and its own lift mapping."""
    meta = result.metadata
    if meta.error_status is not ErrorStatus.OK or meta.original_case_hash is None:
        raise ValueError(f"cannot bind a failed representation ({meta.error_status.value})")
    return RepresentationBinding(
        kind="TASK_REPRESENTATION",
        representation_id=meta.representation_id.value,
        representation_version=meta.representation_version,
        config_id=meta.config_id,
        config_version=meta.config_version,
        finalized_content_hash=content_hash(result),
        original_case_hash=meta.original_case_hash,
        candidate_mapping=tuple(
            MappingEntry(abstract_id=m.abstract_id, original_plan_id=m.original_plan_id)
            for m in meta.candidate_mapping
        ),
    )


def bind(
    *,
    run_id: str,
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    solver: SolverIdentity,
    representation: RepresentationBinding,
    invocation_policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER,
    simulated_delivery_time: Timestamp | None = None,
) -> ExecutionBinding:
    """Trusted orchestration: bind a run to the original case and the approved contract."""
    return ExecutionBinding(
        run_id=run_id,
        case_id=case.case_id,
        case_hash=canonical_hash(case),
        case_schema_version=case.schema_version,
        snapshot_id=case.snapshot_id,
        contract_id=contract.contract_id,
        contract_version=contract.version,
        evaluation_time=case.request_time,
        simulated_delivery_time=simulated_delivery_time or case.request_time,
        solver=solver,
        representation=representation,
        invocation_policy=invocation_policy,
        delivery_mode=(
            DeliveryMode.SIMULATED_DELIVERY
            if is_delivery_eligible(solver.configured_policy)
            else DeliveryMode.OFFLINE_DIAGNOSTIC_ONLY
        ),
    )
