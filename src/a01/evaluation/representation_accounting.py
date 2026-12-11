"""External structural accounting of a representation (A006 section 13; D04 section 8).

Counts are EXTERNAL and preference-independent: what the solver is shown and which reference
operations are left to it. They are not a model of any solver's internal reasoning, are not
combined into a scalar, and are not claimed to predict cost or quality. Structural workload,
payload length (``Measurement``) and observed resources stay separate; model-token counts
require the actual tokenizer and stay unavailable (null, never zero).

``residual_clause_evaluations`` is W_clause for the residual task (A005 section 3): the number of
candidate x plausible-state x applicable-clause evaluations the production evaluator performs for
the PRESENTED exposure-authorizing candidates, counted only where admissibility (OP05) is a
residual operation (T0/T1). For T2/T3 it is 0 because admissibility is certified externally. It
is not a substitute for the number of distinct clauses, which is reported separately.
"""

from __future__ import annotations

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.domain.base import FrozenModel
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import RepresentationId, RepresentationResult
from a01.representations.operations import OperationId


class StructuralCounts(FrozenModel):
    representation_id: RepresentationId
    presented_candidates: int
    presented_trip_candidates: int
    presented_unscheduled_delays: int
    presented_evidence_records: int
    presented_states: int
    contract_pointwise_clauses_presented: int
    residual_operations: tuple[OperationId, ...]
    residual_operation_count: int
    residual_dependency_depth: int
    residual_max_out_degree: int
    residual_clause_evaluations: int
    delegated_derived_values: int
    payload_characters: int | None
    payload_utf8_bytes: int | None
    token_count: None = None


def structural_counts(
    case: AdvisoryCase, contract: SyntheticContractSpec, result: RepresentationResult
) -> StructuralCounts:
    meta = result.metadata
    if meta.accounting is None:
        raise ValueError("no accounting for a failed transformation")
    retained = set(meta.retained_candidate_ids)
    presented = [c for c in case.candidate_plans if c.plan_id in retained]
    clause_evals = 0
    if OperationId.OP05 in meta.accounting.residual:
        evaluation = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(
            case
        )
        clause_evals = sum(
            len(evaluation.candidate(c.plan_id).clause_evaluations) for c in presented if c.trip
        )
    return StructuralCounts(
        representation_id=meta.representation_id,
        presented_candidates=len(presented),
        presented_trip_candidates=sum(1 for c in presented if c.trip is not None),
        presented_unscheduled_delays=sum(1 for c in presented if c.trip is None),
        presented_evidence_records=len(case.evidence),
        presented_states=len(case.synthetic_state_domain),
        contract_pointwise_clauses_presented=len(contract.pointwise_requirements),
        residual_operations=meta.accounting.residual,
        residual_operation_count=meta.accounting.residual_operation_count,
        residual_dependency_depth=meta.accounting.residual_dependency_depth,
        residual_max_out_degree=meta.accounting.residual_max_out_degree,
        residual_clause_evaluations=clause_evals,
        delegated_derived_values=len(meta.derived_fields),
        payload_characters=result.measurement.payload_characters,
        payload_utf8_bytes=result.measurement.payload_utf8_bytes,
    )
