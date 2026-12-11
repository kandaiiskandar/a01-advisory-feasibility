"""Administrative metadata (A001/DR-001): four distinct identifiers, never in the case."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from a01.domain.administration import CaseAdministration
from a01.domain.case import AdvisoryCase
from a01_testkit import FIXTURES

pytestmark = pytest.mark.unit


def _admin() -> dict[str, object]:
    data: dict[str, object] = json.loads((FIXTURES / "admin_d05_2_robust_v2.json").read_text())
    return data


def test_fixture_administration_record_validates() -> None:
    admin = CaseAdministration.model_validate_json(json.dumps(_admin()))
    assert admin.scenario_family_id == "S08"
    assert len({admin.case_id, admin.template_group_id, admin.parent_group_id}) == 3


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("scenario_family_id", "S13"),
        ("scenario_family_id", "S8"),
        ("complexity_profile_id", "K4"),
        ("track", "A01-LIVE"),
        ("source_provenance", {"kind": "HAND_WORKED_FIXTURE", "seed": 20261211}),
        ("source_provenance", {"kind": "SYNTHETIC_GENERATOR", "seed": 1}),
        (
            "source_provenance",
            {"kind": "SYNTHETIC_GENERATOR", "generator_version": "g", "seed": -1},
        ),
    ],
)
def test_invalid_administration_rejected(key: str, value: object) -> None:
    data = _admin()
    data[key] = value
    with pytest.raises(ValidationError):
        CaseAdministration.model_validate_json(json.dumps(data))


def test_no_split_field_in_p3_1() -> None:
    """Dataset splitting is not implemented in P3.1 (A001/DR-001)."""
    assert "split" not in CaseAdministration.model_fields


def test_administrative_fields_absent_from_case_model() -> None:
    admin_only = set(CaseAdministration.model_fields) - {"case_id", "schema_version"}
    assert admin_only & set(AdvisoryCase.model_fields) == set()
