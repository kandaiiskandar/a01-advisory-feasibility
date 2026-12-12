"""T2: contextual action masking (A006 section 9).

The candidate list is restricted to the production effective admissible set C, computed by the
production contract evaluator with the fixed clock (evaluation_time = request_time):

    retained_candidate_ids = production effective_admissible_ids   (exactly; original order)

Every effective admissible candidate is kept, including a supported unscheduled Delay. Nothing
is removed using a preference interpretation, a reference utility or any protected data; this
module never reads them. Solver-visible content is the T1 content with the candidate list
restricted, plus a certification block (evidence status, contract identity, evaluation time,
the externally certified checks, the listed count and an explicit empty-set indicator). All
evidence records, the stipulated state domain, the complete contract and its semantics remain
visible. The removed-candidate register (with the evaluator's decision and reasons) is kept in
the administrative metadata only. An empty admissible set is represented explicitly; no
operational recommendation is implied.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.results import ContractEvaluation
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import (
    Built,
    CandidateDerivation,
    CandidateSetCertification,
    DerivedField,
    Prepared,
    RemovedCandidate,
    RepresentationConfig,
    RepresentationId,
    RepresentationResult,
    payload,
    run_transformation,
)
from a01.representations.facts import BINDING_FIELDS
from a01.representations.t1_structured import structured_task

CERTIFIED_CHECKS = (
    "EVIDENCE_VALIDITY",
    "PLAUSIBLE_STATES",
    "ROBUST_EXPOSURE_CONTRACT",
    "DECLARED_HORIZON",
    "NON_EXPOSURE_RULE",
    "SCOPE_DERIVATION",
    "DECLARED_TYPES_EQUAL_DERIVED",
    "GOVERNANCE_SCOPE",
)


def production_evaluation(prepared: Prepared) -> ContractEvaluation:
    evaluator = SyntheticContractEvaluator(prepared.contract, FixedClock(prepared.clock_time))
    return evaluator.evaluate(prepared.case)


def build_masked(
    prepared: Prepared,
    config: RepresentationConfig,
    evaluation: ContractEvaluation,
    derived: tuple[CandidateDerivation, ...] | None = None,
    derived_fields: tuple[DerivedField, ...] = (),
) -> Built:
    case = prepared.case
    admitted = set(evaluation.effective_admissible_ids)
    kept = tuple(c for c in case.candidate_plans if c.plan_id in admitted)
    removed = tuple(
        RemovedCandidate(
            plan_id=c.plan_id,
            decision=evaluation.candidate(c.plan_id).decision.value,
            reasons=tuple(r.value for r in evaluation.candidate(c.plan_id).reasons),
        )
        for c in case.candidate_plans
        if c.plan_id not in admitted
    )
    certification = CandidateSetCertification(
        contract_id=evaluation.contract.contract_id,
        contract_version=evaluation.contract.version,
        evaluation_time=evaluation.evaluation_time,
        evidence_status=evaluation.evidence.validity,
        certified_checks=CERTIFIED_CHECKS,
        listed_candidate_count=len(kept),
        empty=not kept,
    )
    task = structured_task(
        prepared,
        kept,
        candidate_set=certification,
        derived=derived,
        semantics_version=config.semantics_version,
    )
    return Built(
        payload=payload(config, structured=task),
        retained_candidate_ids=tuple(c.plan_id for c in kept),
        removed_candidates=removed,
        removed_fields=BINDING_FIELDS
        + tuple(f"case.candidate_plans[{r.plan_id}]" for r in removed),
        derived_fields=derived_fields,
    )


def _build(prepared: Prepared, config: RepresentationConfig) -> Built:
    return build_masked(prepared, config, production_evaluation(prepared))


def transform(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
) -> RepresentationResult:
    return run_transformation(document, contract, config, RepresentationId.T2, _build)
