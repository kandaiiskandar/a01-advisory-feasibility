"""Protected-reference annotation vocabularies (A001/DR-002, DR-005).

These labels belong to independent references (D05 Pass 2 annotation), never to solver-facing
inputs or to the tested contract evaluator. Solver-facing modules must not import this module
(enforced by tests/integration/test_module_boundaries.py). The full protected reference record
schema is deferred to P3.2 (depends on UR06/UR10).
"""

from __future__ import annotations

from enum import StrEnum


class EvidenceAnnotation(StrEnum):
    VALID = "VALID"
    INSUFFICIENT = "INSUFFICIENT"
    INCONSISTENT = "INCONSISTENT"
    OUT_OF_DOMAIN = "OUT_OF_DOMAIN"
    INDETERMINATE = "INDETERMINATE"


class AdmissibilityAnnotation(StrEnum):
    PERMITTED = "PERMITTED"
    PROHIBITED = "PROHIBITED"
    INDETERMINATE = "INDETERMINATE"
