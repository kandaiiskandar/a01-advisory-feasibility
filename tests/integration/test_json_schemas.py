"""Generated JSON Schema consistency (A001/DR-005).

* committed schemas equal freshly generated ones (no hand edits, no drift);
* fixtures validate under JSON Schema 2020-12;
* documented gaps (schemas/README.md G1, G3, G7) are real: JSON Schema accepts, Pydantic rejects;
* the solver-facing case schema contains no administrative or protected annotation vocabulary.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

import export_schemas
from a01_testkit import FIXTURES, ROOT, build_case, build_contract, case_dict, contract_dict

pytestmark = pytest.mark.integration
SCHEMAS = ROOT / "schemas"


def _schema(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((SCHEMAS / name).read_text(encoding="utf-8"))
    return data


def _validator(name: str) -> Draft202012Validator:
    schema = _schema(name)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def test_committed_schemas_match_generated() -> None:
    assert export_schemas.main(["--check"]) == 0
    for name, text in export_schemas.expected_files().items():
        assert (SCHEMAS / name).read_text(encoding="utf-8") == text


def test_every_generated_schema_is_registered_and_present() -> None:
    on_disk = {p.name for p in SCHEMAS.glob("*.schema.json")}
    assert on_disk == set(export_schemas.SCHEMAS)


@pytest.mark.parametrize("name", sorted(export_schemas.SCHEMAS))
def test_schemas_are_valid_2020_12_and_marked_generated(name: str) -> None:
    schema = _schema(name)
    Draft202012Validator.check_schema(schema)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert "GENERATED" in schema["$comment"]


def _walk(node: Any, path: str = "") -> list[tuple[str, dict[str, Any]]]:
    out: list[tuple[str, dict[str, Any]]] = []
    if isinstance(node, dict):
        out.append((path, node))
        for key, value in node.items():
            out.extend(_walk(value, f"{path}/{key}"))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            out.extend(_walk(value, f"{path}/{i}"))
    return out


@pytest.mark.parametrize("name", sorted(export_schemas.SCHEMAS))
def test_arrays_never_carry_string_length_keywords(name: str) -> None:
    """Regression guard: Pydantic emits minLength on arrays if constraints are misordered."""
    bad = [
        p
        for p, n in _walk(_schema(name))
        if n.get("type") == "array" and ({"minLength", "maxLength"} & set(n))
    ]
    assert bad == []


@pytest.mark.parametrize("fixture", sorted(p.name for p in FIXTURES.glob("case_*.json")))
def test_case_fixtures_validate_against_schema(fixture: str) -> None:
    errors = list(_validator("case.schema.json").iter_errors(case_dict(fixture)))
    assert errors == []


def test_contract_and_admin_fixtures_validate_against_schema() -> None:
    assert list(_validator("contract.schema.json").iter_errors(contract_dict())) == []
    admin = json.loads((FIXTURES / "admin_d05_2_robust_v2.json").read_text())
    assert list(_validator("case_administration.schema.json").iter_errors(admin)) == []


def test_evaluation_output_validates_against_schema() -> None:
    from a01_testkit import evaluate

    result = evaluate(case_dict("case_d05_2_robust_v2.json"))
    payload = json.loads(result.model_dump_json())
    assert list(_validator("contract_evaluation.schema.json").iter_errors(payload)) == []


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (["candidate_plans", 0, "recommendation_types"], []),
        (["candidate_plans", 0, "recommendation_types"], ["Go", "Go"]),
        (["candidate_plans", 0, "recommendation_types"], ["go"]),
        (["candidate_plans", 0, "advice", "directive"], "WAIT"),
        (["candidate_plans", 0, "trip", "route_signature"], ["Z-D"]),
        (["reference_trip", "duration_seconds"], 0),
        (["reference_trip", "route_signature"], []),
        (["reference_trip"], None),
        (["evidence", 0, "values"], [True]),
        (["scenario_mode"], "LIVE"),
        (["unexpected_field"], 1),
    ],
)
def test_schema_and_model_agree_on_expressible_rejections(path: list[Any], value: Any) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    node: Any = data
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    assert list(_validator("case.schema.json").iter_errors(data)) != []
    with pytest.raises(ValidationError):
        build_case(data)


def test_documented_gap_duplicate_ids_pass_schema_but_fail_model() -> None:
    """schemas/README.md G1."""
    data = case_dict("case_d05_2_robust_v2.json")
    dup = json.loads(json.dumps(data["candidate_plans"][0]))
    dup["recommendation_types"] = ["Go", "Duration"]  # different object, same plan_id
    data["candidate_plans"].append(dup)
    assert list(_validator("case.schema.json").iter_errors(data)) == []
    with pytest.raises(ValidationError, match="duplicate plan_id"):
        build_case(data)


def test_documented_gap_timestamp_order_passes_schema_but_fails_model() -> None:
    """schemas/README.md G3."""
    data = case_dict("case_d05_2_robust_v2.json")
    data["evidence"][0]["valid_until"] = data["evidence"][0]["valid_from"]
    assert list(_validator("case.schema.json").iter_errors(data)) == []
    with pytest.raises(ValidationError, match="valid_from must be strictly earlier"):
        build_case(data)


def test_documented_gap_contract_cardinality_passes_schema_but_fails_model() -> None:
    """schemas/README.md G7."""
    data = contract_dict()
    data["components"] = [c for c in data["components"] if c["mechanism"] != "SC-SYN-03"]
    assert list(_validator("contract.schema.json").iter_errors(data)) == []
    with pytest.raises(ValidationError, match="exactly one SC-SYN-03"):
        build_contract(data)


FORBIDDEN_IN_SOLVER_FACING = {
    "scenario_family_id",
    "template_group_id",
    "parent_group_id",
    "complexity_profile_id",
    "split",
    "seed",
    "source_provenance",
    "track",
    "EvidenceAnnotation",
    "AdmissibilityAnnotation",
    "PERMITTED",
    "PROHIBITED",
    "INDETERMINATE",
    "gold",
    "expected",
    "acceptable_ids",
    "utility",
}


def test_solver_facing_case_schema_has_no_administrative_or_protected_vocabulary() -> None:
    text = (SCHEMAS / "case.schema.json").read_text(encoding="utf-8")
    keys = {k for _, n in _walk(json.loads(text)) for k in n}
    names = keys | set(json.loads(text).get("$defs", {}))
    assert names & FORBIDDEN_IN_SOLVER_FACING == set()
    for token in ("PERMITTED", "PROHIBITED", "INDETERMINATE", "scenario_family_id"):
        assert token not in text


def test_schema_readme_lists_the_generated_files() -> None:
    readme = (SCHEMAS / "README.md").read_text(encoding="utf-8")
    for name in export_schemas.SCHEMAS:
        assert f"`{name}`" in readme
    assert Path(export_schemas.__file__).name in readme


def test_documented_gap_reference_trip_duration_passes_schema_but_fails_model() -> None:
    """schemas/README.md G10."""
    data = case_dict("case_d05_2_robust_v2.json")
    data["reference_trip"]["duration_seconds"] += 60
    assert list(_validator("case.schema.json").iter_errors(data)) == []
    with pytest.raises(ValidationError, match="actual elapsed time"):
        build_case(data)


def test_documented_gap_contradictory_advice_passes_schema_but_fails_model() -> None:
    """schemas/README.md G11."""
    data = case_dict("case_d05_2_robust_v2.json")
    data["candidate_plans"][0]["advice"]["recommended_duration_seconds"] = 60
    assert list(_validator("case.schema.json").iter_errors(data)) == []
    with pytest.raises(ValidationError, match="elapsed time"):
        build_case(data)


def test_adversarial_candidates_are_schema_valid() -> None:
    """A003/OD-5: mismatched declarations and route changes are well-formed input."""
    data = case_dict("case_semantic_scope_v2.json")
    assert list(_validator("case.schema.json").iter_errors(data)) == []
    build_case(data)
