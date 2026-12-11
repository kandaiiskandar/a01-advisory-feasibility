"""B0: the deployable conventional deterministic baseline (A005/BD-01). Offline, no language model.

``run_b0`` receives only the original public case (as a document or a validated model), the
public synthetic contract and the approved deployable configuration. It validates the input,
evaluates the production contract with the fixed clock ``evaluation_time = request_time``
(A004/DS-02), parses the raw preference text itself and returns a raw, unverified proposal.
There is no parameter through which a structured intent, a reference or any protected or
administrative data could be supplied; the diagnostic that uses a supplied intent lives in the
evaluation-only module ``a01.evaluation.b0_oracle_intent``.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from pydantic import ValidationError

from a01.baselines.config import DEFAULT_CONFIG, B0Config
from a01.baselines.decision import B0_VERSION, decide
from a01.baselines.parser import parse_preferences
from a01.baselines.proposal import ProposalStatus, RawAdvisoryProposal, ReasonCode, RenderedText
from a01.baselines.templates import MESSAGES, PREFIX
from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.errors import ContractError
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec


def _invalid(config: B0Config) -> RawAdvisoryProposal:
    message = MESSAGES[ReasonCode.INPUT_INVALID]
    return RawAdvisoryProposal(
        execution_path="B0",
        solver_version=B0_VERSION,
        config_id=config.config_id,
        config_version=config.config_version,
        case_id=None,
        evaluation_time=None,
        evidence_validity=None,
        governance_state=None,
        status=ProposalStatus.ABSTAIN,
        plan_id=None,
        reason_codes=(ReasonCode.INPUT_INVALID,),
        renderings=tuple(
            RenderedText(language=lang, text=PREFIX[lang] + message[lang]) for lang in ("en", "ms")
        ),
    )


def validate_case(document: AdvisoryCase | str | Mapping[str, Any]) -> AdvisoryCase:
    """Strict public-input validation (the case schema; no coercion)."""
    if isinstance(document, AdvisoryCase):
        return AdvisoryCase.model_validate_json(document.model_dump_json())
    if isinstance(document, str):
        return AdvisoryCase.model_validate_json(document)
    return AdvisoryCase.model_validate_json(json.dumps(dict(document)))


def run_b0(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: B0Config = DEFAULT_CONFIG,
) -> RawAdvisoryProposal:
    try:
        case = validate_case(document)
        evaluator = SyntheticContractEvaluator(contract, FixedClock(case.request_time))
        evaluation = evaluator.evaluate(case)
    except (ValidationError, ValueError, ContractError):
        return _invalid(config)
    intent = parse_preferences(case.user_preferences.raw_text, case.reference_trip.departure_time)
    return decide(case, evaluation, intent, config, "B0")
