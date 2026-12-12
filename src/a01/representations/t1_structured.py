"""T1: information-equivalent structured task (A006 section 8).

The original public task as explicit structured fields: every solver-relevant fact of the case
and the contract is carried unchanged (the sub-objects are the original domain objects), the raw
preference statement is unchanged, and the public contract-semantics statements are the same
text T0 renders. No preference interpretation, admissibility result or ranking is computed.
Only the request-binding identifiers (``facts.BINDING_FIELDS``) are not rendered, exactly as in
every other representation. Information equivalence does not imply equivalent model performance.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from a01.domain.candidate import CandidatePlan
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import (
    Built,
    CandidateDerivation,
    CandidateSetCertification,
    Prepared,
    RepresentationConfig,
    RepresentationId,
    RepresentationResult,
    StructuredTask,
    payload,
    run_transformation,
)
from a01.representations.facts import BINDING_FIELDS
from a01.representations.semantics import SEMANTICS_VERSION, contract_semantics


def structured_task(
    prepared: Prepared,
    candidates: tuple[CandidatePlan, ...],
    candidate_set: CandidateSetCertification | None = None,
    derived: tuple[CandidateDerivation, ...] | None = None,
    semantics_version: str = SEMANTICS_VERSION,
) -> StructuredTask:
    case = prepared.case
    return StructuredTask(
        request_time=case.request_time,
        scenario_mode=case.scenario_mode,
        operational_context=case.operational_context,
        reference_trip=case.reference_trip,
        governance=case.governance,
        evidence=case.evidence,
        synthetic_state_domain=case.synthetic_state_domain,
        contract=prepared.contract,
        contract_semantics=contract_semantics(prepared.contract, semantics_version),
        candidate_plans=candidates,
        user_preferences=case.user_preferences,
        candidate_set=candidate_set,
        derived=derived,
    )


def _build(prepared: Prepared, config: RepresentationConfig) -> Built:
    case = prepared.case
    return Built(
        payload=payload(
            config,
            structured=structured_task(
                prepared, case.candidate_plans, semantics_version=config.semantics_version
            ),
        ),
        retained_candidate_ids=tuple(c.plan_id for c in case.candidate_plans),
        removed_fields=BINDING_FIELDS,
    )


def transform(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
) -> RepresentationResult:
    return run_transformation(document, contract, config, RepresentationId.T1, _build)
