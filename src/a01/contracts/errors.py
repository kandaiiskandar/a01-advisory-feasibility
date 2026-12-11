"""Typed errors for malformed configuration or case-contract binding (layer L2).

Well-formed but unusable evidence is never an exception: it is reported as a status.
"""

from __future__ import annotations


class ContractError(Exception):
    """Base class for contract configuration and binding failures."""


class UnsupportedContractVersionError(ContractError):
    """The contract declares composition semantics this code does not implement (CT12)."""


class ContractMismatchError(ContractError):
    """The case references a different contract id/version than the one supplied (CT12)."""


class ContractBindingError(ContractError):
    """The case is structurally incompatible with the contract vocabulary or the clock."""
