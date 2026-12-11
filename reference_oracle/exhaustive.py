"""Oracle entry point: exhaustive reference for one original case (A004/DS-05).

``evaluate_reference(case, contract, intent)`` enumerates every candidate and every plausible
state exactly. Inputs are plain JSON documents: the solver-facing case, the declarative contract
and the PROTECTED gold interpretation. ``intent=None`` evaluates the contract layer only (used for
the P3.1-R1 fixtures, which have no gold interpretation).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from reference_oracle import ORACLE_VERSION, SUPPORTED_SEMANTICS
from reference_oracle.contract_reference import ContractReference, evaluate_contract
from reference_oracle.outputs import OutputReference, acceptable_outputs
from reference_oracle.preference_reference import PreferenceReference, evaluate_preferences

Json = Mapping[str, Any]


@dataclass(frozen=True)
class OracleResult:
    oracle_version: str
    case_id: str
    evaluation_time: str
    contract: ContractReference
    preferences: PreferenceReference
    outputs: OutputReference


def evaluate_reference(
    case: Json, contract: Json, intent: Json, semantics: str = ORACLE_VERSION
) -> OracleResult:
    """``semantics`` selects the versioned reference semantics (A005); the default is current."""
    if semantics not in SUPPORTED_SEMANTICS:
        raise ValueError(f"unsupported reference semantics {semantics}")
    if intent["case_id"] != case["case_id"]:
        raise ValueError("protected interpretation belongs to a different case")
    contract_ref = evaluate_contract(case, contract)
    prefs = evaluate_preferences(case, contract_ref, intent, semantics)
    return OracleResult(
        oracle_version=semantics,
        case_id=case["case_id"],
        evaluation_time=case["request_time"],
        contract=contract_ref,
        preferences=prefs,
        outputs=acceptable_outputs(contract_ref, prefs),
    )


def evaluate_contract_only(case: Json, contract: Json) -> ContractReference:
    return evaluate_contract(case, contract)
