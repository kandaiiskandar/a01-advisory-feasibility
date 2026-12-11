"""Independent exhaustive reference oracle for A01-SYN (A004/DS-05).

Separately organized evaluation infrastructure, NOT part of the deployable ``a01`` wheel and NOT
SPATA. It imports nothing from ``a01`` (enforced by tests/integration/test_module_boundaries.py):
it shares only the data format of the schema-validated JSON documents and the declarative
contract, and re-implements the written semantics (D04, D05, A001-A004) independently.
"""

ORACLE_VERSION = "A01-ORACLE-1.1.0"
"""Current reference semantics (A005): NQ-3 alternative (c), NQ-4 OUT_OF_DOMAIN fallback, and
numerical regret only for exactly one fixed-point interpretation."""

LEGACY_ORACLE_VERSION = "A01-ORACLE-1.0.0"
"""P3.2 semantics, kept only to reproduce the frozen ``smoke_v1`` references (A005/BL-08)."""

SUPPORTED_SEMANTICS = (LEGACY_ORACLE_VERSION, ORACLE_VERSION)
