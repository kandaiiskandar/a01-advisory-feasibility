"""P3.2 schema extensions (A004): case A01-1.3, admin 1.1, protected intent/reference, manifests."""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest
from pydantic import ValidationError

from a01.domain.administration import CaseAdministration
from a01.domain.artifacts import ArtifactManifest
from a01.domain.case import AdvisoryCase
from a01.domain.reference import AcceptablePattern, PreferenceInterpretation
from a01_testkit import base_case, candidate, intent, interp, low_fuel, v13, with_fuel

pytestmark = pytest.mark.unit
SHA = "0" * 64


def _case(doc: dict[str, Any]) -> AdvisoryCase:
    return AdvisoryCase.model_validate_json(json.dumps(doc))


def test_fuel_attribute_requires_a01_1_3() -> None:
    fuelled = base_case(candidates=[with_fuel(candidate("A"), "LOW")])
    with pytest.raises(ValidationError, match=r"requires case schema_version A01-1\.3"):
        _case(fuelled)
    assert _case(v13(fuelled)).candidate_plans[0].trip.estimated_fuel_burden == "LOW"  # type: ignore[union-attr]
    assert _case(base_case()).schema_version == "A01-1.2"  # R1 documents stay valid


def _admin(**kw: Any) -> dict[str, Any]:
    doc = {
        "schema_version": "A01-ADMIN-1.1",
        "case_id": "C1",
        "track": "A01-SYN",
        "scenario_family_id": "S01",
        "template_group_id": "TG-S01",
        "parent_group_id": "PG-1",
        "complexity_profile_id": "K1",
        "source_provenance": {
            "kind": "SYNTHETIC_GENERATOR",
            "generator_version": "1.0.0",
            "seed": 1,
        },
        "partition": "SMOKE",
        "leakage_component_id": "LC-1",
    }
    return doc | kw


def test_admin_versions() -> None:
    CaseAdministration.model_validate_json(json.dumps(_admin()))
    with pytest.raises(ValidationError, match="requires partition"):
        CaseAdministration.model_validate_json(json.dumps(_admin(partition=None)))
    with pytest.raises(ValidationError, match="has no partition"):
        CaseAdministration.model_validate_json(json.dumps(_admin(schema_version="A01-ADMIN-1.0")))


def test_intent_rejects_duplicate_interpretations_and_soft_kinds() -> None:
    PreferenceInterpretation.model_validate_json(
        json.dumps(intent("C1", interp(soft=(low_fuel(),))))
    )
    with pytest.raises(ValidationError):
        PreferenceInterpretation.model_validate_json(
            json.dumps(intent("C1", interp("I1"), interp("I1")))
        )
    with pytest.raises(ValidationError):
        PreferenceInterpretation.model_validate_json(
            json.dumps(intent("C1", interp(soft=(low_fuel(), low_fuel(2)))))
        )


def test_advise_pattern_carries_exactly_one_plan() -> None:
    AcceptablePattern.model_validate_json(json.dumps({"status": "ADVISE", "plan_id": "A"}))
    for bad in ({"status": "ADVISE"}, {"status": "ABSTAIN", "plan_id": "A"}):
        with pytest.raises(ValidationError):
            AcceptablePattern.model_validate_json(json.dumps(bad))


def _manifest(**kw: Any) -> dict[str, Any]:
    doc = {
        "schema_version": "A01-ARTIFACT-1.0",
        "artifact_id": "X",
        "artifact_version": "1.0.0",
        "artifact_kind": "PROTECTED_REFERENCE",
        "access_classification": "PROTECTED",
        "dataset_track": "A01-SYN",
        "purpose": "SMOKE",
        "case_schema_version": "A01-1.3",
        "contract": {"contract_id": "SC-SYN-FIXTURE", "version": "2.0.0", "sha256": SHA},
        "evaluation_clock": "REQUEST_TIME",
        "random_seed": 5,
        "generation_config_sha256": SHA,
        "files": [
            {
                "path": "references.jsonl",
                "sha256": SHA,
                "size_bytes": 1,
                "record_count": 1,
                "media_type": "application/jsonl",
            }
        ],
        "counts": {"cases": 1},
    }
    return doc | kw


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"access_classification": "PUBLIC_SOLVER_VISIBLE"}, "requires access"),
        (
            {"artifact_kind": "PUBLIC_DATASET", "access_classification": "PUBLIC_SOLVER_VISIBLE"},
            "must not expose the seed",
        ),
        (
            {
                "files": [
                    {
                        "path": "../x.jsonl",
                        "sha256": SHA,
                        "size_bytes": 1,
                        "record_count": 1,
                        "media_type": "application/jsonl",
                    }
                ]
            },
            "relative",
        ),
        (
            {
                "files": [
                    {
                        "path": "/abs.jsonl",
                        "sha256": SHA,
                        "size_bytes": 1,
                        "record_count": 1,
                        "media_type": "application/jsonl",
                    }
                ]
            },
            "relative",
        ),
    ],
)
def test_manifest_rules(change: dict[str, Any], message: str) -> None:
    ArtifactManifest.model_validate_json(json.dumps(_manifest()))
    with pytest.raises(ValidationError, match=message):
        ArtifactManifest.model_validate_json(json.dumps(_manifest(**change)))


def test_public_manifest_cannot_reference_protected_paths() -> None:
    doc = _manifest(
        artifact_kind="PUBLIC_DATASET",
        access_classification="PUBLIC_SOLVER_VISIBLE",
        random_seed=None,
        generation_config_sha256=None,
    )
    ArtifactManifest.model_validate_json(json.dumps(doc))
    doc = copy.deepcopy(doc)
    doc["files"][0]["path"] = "protected_references/r.jsonl"
    with pytest.raises(ValidationError, match="protected locations"):
        ArtifactManifest.model_validate_json(json.dumps(doc))
