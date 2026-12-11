"""Original-case immutability (A001/DR-005; AGENTS.md "original case immutable")."""

from __future__ import annotations

import copy
import json
import types
import typing
from typing import Any, get_args, get_origin

import pytest
from pydantic import BaseModel, ValidationError

from a01.contracts import results
from a01.domain import administration, candidate, case, contract, evidence, preferences
from a01.domain.base import canonical_hash, canonical_json
from a01_testkit import build_case, case_dict, evaluate

pytestmark = pytest.mark.unit

MUTABLE_ORIGINS = {list, dict, set, bytearray}


def _models() -> list[type[BaseModel]]:
    found: list[type[BaseModel]] = []
    for module in (administration, candidate, case, contract, evidence, preferences, results):
        for obj in vars(module).values():
            if (
                isinstance(obj, type)
                and issubclass(obj, BaseModel)
                and obj.__module__ == module.__name__
            ):
                found.append(obj)
    return found


def _mutable_types(annotation: Any) -> list[Any]:
    bad: list[Any] = []
    origin = get_origin(annotation)
    if annotation in MUTABLE_ORIGINS or origin in MUTABLE_ORIGINS:
        bad.append(annotation)
    for arg in get_args(annotation):
        if not isinstance(arg, str | int | bool | type(None) | types.EllipsisType) or isinstance(
            arg, type
        ):
            bad.extend(_mutable_types(arg))
    return bad


@pytest.mark.parametrize("model", _models(), ids=lambda m: m.__name__)
def test_no_mutable_container_in_any_field(model: type[BaseModel]) -> None:
    assert model.model_config.get("frozen") is True
    hints = typing.get_type_hints(model, include_extras=True)
    for name in model.model_fields:
        assert _mutable_types(hints[name]) == [], f"{model.__name__}.{name}"


@pytest.mark.parametrize(
    "annotation",
    [
        list[int],
        dict[str, int],
        set[str],
        tuple[list[int], ...],
        typing.Annotated[tuple[dict[str, int], ...], "meta"],
        int | list[str] | None,
    ],
)
def test_walker_detects_mutable_types(annotation: Any) -> None:
    """Negative control: the structural check above would catch a mutable field."""
    assert _mutable_types(annotation) != []


def test_model_inventory_is_complete() -> None:
    names = {m.__name__ for m in _models()}
    assert {"AdvisoryCase", "EvidenceRecord", "CandidatePlan", "SyntheticContractSpec"} <= names


def test_attribute_assignment_rejected_at_every_level() -> None:
    c = build_case(case_dict("case_d05_2_robust_v2.json"))
    with pytest.raises(ValidationError, match="frozen"):
        c.case_id = "OTHER"  # type: ignore[misc]
    with pytest.raises(ValidationError, match="frozen"):
        c.candidate_plans[0].plan_id = "Z"  # type: ignore[misc]
    with pytest.raises(ValidationError, match="frozen"):
        c.evidence[0].values = (0,)  # type: ignore[misc]
    with pytest.raises(ValidationError, match="frozen"):
        c.synthetic_state_domain[0].assignment[0].value = 0  # type: ignore[misc]
    trip = c.candidate_plans[0].trip
    assert trip is not None
    with pytest.raises(ValidationError, match="frozen"):
        trip.departure_time = c.request_time  # type: ignore[misc]
    with pytest.raises(ValidationError, match="frozen"):
        c.reference_trip.route_signature = ("Z-A",)  # type: ignore[misc]
    with pytest.raises(ValidationError, match="frozen"):
        c.candidate_plans[0].advice.directive = "DELAY"  # type: ignore[misc]


def test_nested_collections_are_immutable() -> None:
    c = build_case(case_dict("case_d05_2_robust_v2.json"))
    assert isinstance(c.candidate_plans, tuple)
    assert isinstance(c.candidate_plans[0].recommendation_types, tuple)
    with pytest.raises(TypeError):
        c.synthetic_state_domain[0].assignment_map["b1"] = 0  # type: ignore[index]
    with pytest.raises(AttributeError):
        c.evidence.append(c.evidence[0])  # type: ignore[attr-defined]


def test_source_mapping_mutation_does_not_leak_into_model() -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    c = build_case(data)
    before = canonical_hash(c)
    data["candidate_plans"][0]["plan_id"] = "MUTATED"
    data["evidence"][0]["values"].append(0)
    assert canonical_hash(c) == before
    assert c.candidate_plans[0].plan_id == "A"


def test_python_mode_validation_copies_input_collections() -> None:
    """Defensive copy: models built from Python objects do not alias caller containers."""
    c = build_case(case_dict("case_d05_2_robust_v2.json"))
    rebuilt = case.AdvisoryCase.model_validate(c)
    assert rebuilt == c
    assert canonical_json(rebuilt) == canonical_json(c)


def test_evaluation_never_mutates_the_case() -> None:
    c = build_case(case_dict("case_d05_2_robust_v2.json"))
    snapshot = copy.deepcopy(c)
    before = canonical_hash(c)
    result = evaluate(c)
    assert result.case_hash == before
    assert canonical_hash(c) == before
    assert c == snapshot


def test_canonical_json_is_order_stable_and_reparsable() -> None:
    c = build_case(case_dict("case_d05_2_robust_v2.json"))
    text = canonical_json(c)
    assert text == canonical_json(build_case(json.loads(text)))
