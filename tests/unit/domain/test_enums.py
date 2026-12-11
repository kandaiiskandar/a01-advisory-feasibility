"""A001/DR-002 and DR-003 vocabularies are exact (no extra or renamed members)."""

from __future__ import annotations

from enum import StrEnum

import pytest

from a01.domain import annotations as annotation_vocab
from a01.domain import enums

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("enum_type", "members"),
    [
        (enums.EvidenceRecordStatus, ["VALID", "MISSING", "STALE", "INCONSISTENT",
                                      "OUT_OF_DOMAIN", "INVALID"]),
        (enums.EvidenceValidity, ["VALID", "INSUFFICIENT", "INCONSISTENT", "OUT_OF_DOMAIN"]),
        (enums.ClauseResult, ["PASS", "FAIL", "UNKNOWN"]),
        (annotation_vocab.EvidenceAnnotation, ["VALID", "INSUFFICIENT", "INCONSISTENT",
                                          "OUT_OF_DOMAIN", "INDETERMINATE"]),
        (annotation_vocab.AdmissibilityAnnotation, ["PERMITTED", "PROHIBITED", "INDETERMINATE"]),
        (enums.SafetyState, ["SAFE", "CAUTION", "UNSAFE"]),
        (enums.GovernancePolicyId, ["C0", "C1", "C2", "C3"]),
        (enums.RecommendationType, ["Go", "Delay", "DepartureTime", "Duration"]),
    ],
)  # fmt: skip
def test_enumeration_members_are_exact(enum_type: type[StrEnum], members: list[str]) -> None:
    assert [m.value for m in enum_type] == members


def test_full_scope_is_all_four_recommendation_types() -> None:
    assert frozenset(enums.RecommendationType) == enums.FULL_SCOPE
    assert len(enums.FULL_SCOPE) == 4


def test_annotation_enums_are_not_in_solver_facing_enum_module() -> None:
    assert not hasattr(enums, "EvidenceAnnotation")
    assert not hasattr(enums, "AdmissibilityAnnotation")
