"""Supported contract semantics and case-contract binding checks (layer L2; A001/DR-003, DR-005).

Binding failures are malformed or ambiguous configurations: they raise, rather than being
silently defaulted or reported as evidence insufficiency.
"""

from __future__ import annotations

from datetime import datetime

from a01.contracts.errors import (
    ContractBindingError,
    ContractMismatchError,
    UnsupportedContractVersionError,
)
from a01.domain.case import AdvisoryCase
from a01.domain.contract import BOOLEAN_DOMAIN, SyntheticContractSpec

#: Only the frozen R1 composition is supported. ``SC-SYN-COMPOSE/1`` (P3.1) is historical.
SUPPORTED_SEMANTICS_VERSIONS: frozenset[str] = frozenset({"SC-SYN-COMPOSE/2"})


def check_supported(contract: SyntheticContractSpec) -> None:
    if contract.semantics_version not in SUPPORTED_SEMANTICS_VERSIONS:
        raise UnsupportedContractVersionError(contract.semantics_version)


def bind(case: AdvisoryCase, contract: SyntheticContractSpec, evaluation_time: datetime) -> None:
    """Raise unless ``case`` can be evaluated against ``contract`` at ``evaluation_time``."""
    check_supported(contract)
    if case.contract_reference != contract.reference:
        raise ContractMismatchError(
            f"case {case.case_id} references {case.contract_reference.contract_id}@"
            f"{case.contract_reference.version}, supplied {contract.contract_id}@{contract.version}"
        )
    if evaluation_time.tzinfo is None or evaluation_time.utcoffset() is None:
        raise ContractBindingError("evaluation_time must be timezone-aware")
    if evaluation_time < case.request_time:
        raise ContractBindingError("evaluation_time must not precede request_time")

    variables = contract.variable_ids
    for state in case.synthetic_state_domain:
        assigned = set(state.assignment_map)
        if assigned != variables:
            raise ContractBindingError(
                f"state {state.state_id} must assign exactly the contract variables; "
                f"missing {sorted(variables - assigned)}, unknown {sorted(assigned - variables)}"
            )
        outside = {v for v, x in state.assignment_map.items() if x not in BOOLEAN_DOMAIN}
        if outside:
            raise ContractBindingError(
                f"state {state.state_id} assigns non-Boolean values to {sorted(outside)}"
            )

    attributes = set(contract.attribute_ids)
    selectors = set(contract.selector_attribute_ids)
    for cand in case.candidate_plans:
        declared = {a.attribute_id for a in cand.synthetic_attributes}
        if declared != attributes:
            raise ContractBindingError(
                f"candidate {cand.plan_id} must declare exactly the contract attributes; "
                f"missing {sorted(attributes - declared)}, unknown {sorted(declared - attributes)}"
            )
        undefined = sorted(
            a.attribute_id
            for a in cand.synthetic_attributes
            if a.attribute_id in selectors and a.value is None
        )
        if undefined:
            raise ContractBindingError(
                f"candidate {cand.plan_id} must give definite values to selector attributes "
                f"{undefined}"
            )
