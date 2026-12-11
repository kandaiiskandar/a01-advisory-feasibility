"""Case schema (layer L1): validated, versioned, strict; malformed input is rejected.

Covers CT10 (empty semantic type), CT11 (duplicate IDs), invalid timestamp relationships,
malformed units and strict typing (A001/DR-005).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from a01.domain.case import CASE_SCHEMA_VERSION, AdvisoryCase
from a01_testkit import Json, base_case, build_case, candidate, case_dict, record, state, ts

pytestmark = pytest.mark.unit

FIXTURES = [
    "case_semantic_scope_v2.json",
    "case_d05_2_robust_v2.json",
    "case_d05_3_regression_v2.json",
    "case_conditional_v2.json",
    "case_governance_caution_v2.json",
]


@pytest.mark.parametrize("name", FIXTURES)
def test_fixture_cases_validate(name: str) -> None:
    case = build_case(case_dict(name))
    assert isinstance(case, AdvisoryCase)
    assert case.schema_version == "A01-1.2"
    assert CASE_SCHEMA_VERSION == "A01-1.3"
    assert case.scenario_mode.value == "SYNTHETIC"


def test_unsupported_case_schema_version_rejected() -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    data["schema_version"] = "A01-2.0"
    with pytest.raises(ValidationError, match="schema_version"):
        build_case(data)


# --------------------------------------------------------------- CT11 duplicate ids ----
def _dup_plan(d: Json) -> None:
    d["candidate_plans"].append(dict(d["candidate_plans"][0]))


def _dup_evidence(d: Json) -> None:
    d["evidence"].append(dict(d["evidence"][0]))


def _dup_state_id(d: Json) -> None:
    d["synthetic_state_domain"].append(state("S1", (0, 0, 0, 0)))


def _dup_state_assignment(d: Json) -> None:
    d["synthetic_state_domain"].append(state("S9", (1, 1, 1, 0)))


def _dup_segment(d: Json) -> None:
    seg = d["candidate_plans"][0]["trip"]["exposure_segments"][0]
    d["candidate_plans"][0]["trip"]["exposure_segments"].append(dict(seg))


def _dup_attribute(d: Json) -> None:
    d["candidate_plans"][0]["synthetic_attributes"].append({"attribute_id": "c1", "value": True})


def _dup_type(d: Json) -> None:
    d["candidate_plans"][0]["recommendation_types"] = ["Go", "Go"]


def _dup_state_variable(d: Json) -> None:
    d["synthetic_state_domain"][0]["assignment"].append({"variable_id": "b1", "value": 0})


def _dup_values(d: Json) -> None:
    d["evidence"][0]["values"] = [1, 1]


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_dup_plan, "duplicate plan_id"),
        (_dup_evidence, "duplicate evidence_id"),
        (_dup_state_id, "duplicate state_id"),
        (_dup_state_assignment, "identical assignments"),
        (_dup_segment, "duplicate segment_id"),
        (_dup_attribute, "duplicate attribute_id"),
        (_dup_type, "duplicate members"),
        (_dup_state_variable, "more than once"),
        (_dup_values, "duplicate members"),
    ],
)
def test_duplicate_identifiers_rejected(mutate: Callable[[Json], None], message: str) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        build_case(data)


# ---------------------------------------------------- invalid timestamp relationships ----
def _set(path: list[Any], value: Any) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        node: Any = d
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value

    return mutate


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_set(["evidence", 0, "valid_until"], ts("04:00")), "valid_from must be strictly earlier"),
        (_set(["evidence", 0, "valid_until"], ts("03:00")), "valid_from must be strictly earlier"),
        (_set(["evidence", 0, "observed_at"], ts("04:45")), "observed_at must not be later"),
        (_set(["evidence", 0, "issued_at"], ts("05:01")), "issued after request_time"),
        (_set(["operational_context", "horizon_end"], ts("06:00")), "horizon_start must be"),
        (_set(["request_time"], ts("06:30")), "request_time must not be later than horizon"),
        (
            _set(["candidate_plans", 0, "trip", "return_time"], ts("06:00")),
            "departure_time must be",
        ),
        (
            _set(["candidate_plans", 0, "trip", "exposure_segments", 0, "end"], ts("15:00")),
            "outside \\[departure_time, return_time\\]",
        ),
        (
            _set(["candidate_plans", 0, "trip", "exposure_segments", 0, "end"], ts("06:00")),
            "segment start must be strictly earlier",
        ),
    ],
)
def test_invalid_timestamp_relationships_rejected(
    mutate: Callable[[Json], None], message: str
) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        build_case(data)


def test_evidence_issued_exactly_at_request_time_is_allowed() -> None:
    """Boundary: issued_at == request_time is allowed; any later issue time is future leakage."""
    data = case_dict("case_d05_2_robust_v2.json")
    data["evidence"][0]["observed_at"] = ts("05:00")
    data["evidence"][0]["issued_at"] = ts("05:00")
    build_case(data)  # exactly at request time is allowed
    data["evidence"][0]["observed_at"] = ts("05:30")
    data["evidence"][0]["issued_at"] = ts("05:30")
    with pytest.raises(ValidationError, match="issued after request_time"):
        build_case(data)


def test_overlapping_segments_rejected() -> None:
    cand = candidate("P1", dep="06:00", ret="12:00")
    cand["trip"]["exposure_segments"] = [
        {"segment_id": "s1", "area_id": "Z-A", "start": ts("06:00"), "end": ts("09:00")},
        {"segment_id": "s2", "area_id": "Z-B", "start": ts("08:59"), "end": ts("12:00")},
    ]
    with pytest.raises(ValidationError, match="overlap"):
        build_case(base_case(candidates=[cand]))
    cand["trip"]["exposure_segments"][1]["start"] = ts(
        "09:00"
    )  # touching half-open segments are fine
    build_case(base_case(candidates=[cand]))


@pytest.mark.parametrize(
    "field_path",
    [
        ["request_time"],
        ["evidence", 0, "valid_from"],
        ["candidate_plans", 0, "trip", "departure_time"],
        ["operational_context", "horizon_start"],
        ["reference_trip", "departure_time"],
    ],
)
def test_naive_datetimes_rejected(field_path: list[Any]) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    node: Any = data
    for key in field_path[:-1]:
        node = node[key]
    node[field_path[-1]] = node[field_path[-1]].replace("+08:00", "")
    with pytest.raises(ValidationError, match="timezone"):
        build_case(data)


# --------------------------------------------------------------- CT10 semantic types ----
@pytest.mark.parametrize("types", [[], ["go"], ["GO"], ["Go", "Teleport"], ["Departure Time"]])
def test_empty_or_unknown_recommendation_types_rejected(types: list[str]) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    data["candidate_plans"][0]["recommendation_types"] = types
    with pytest.raises(ValidationError):
        build_case(data)


# --------------------------------------------------------------- strictness ----
@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_set(["evidence", 0, "values"], [True]), "valid integer"),
        (_set(["evidence", 0, "values"], ["1"]), "valid integer"),
        (_set(["evidence", 0, "values"], []), "at least 1"),
        (_set(["synthetic_state_domain", 0, "assignment", 0, "value"], True), "valid integer"),
        (_set(["candidate_plans", 0, "synthetic_attributes", 0, "value"], 1), "valid boolean"),
        (_set(["evidence", 0, "unit"], ""), "pattern"),
        (_set(["evidence", 0, "unit"], "m s"), "pattern"),
        (_set(["case_id"], " bad id"), "pattern"),
        (_set(["evidence", 0, "quality_flag"], "OK"), "ACCEPTED"),
        (_set(["governance", "provenance"], "CLASSIFIER"), "STIPULATED_SYNTHETIC"),
        (_set(["scenario_mode"], "LIVE"), "SYNTHETIC"),
        (_set(["candidate_plans", 0, "evidence_ids"], ["E-missing"]), "unknown evidence ids"),
        (_set(["synthetic_state_domain"], []), "at least 1"),
        (_set(["candidate_plans"], []), "at least 1"),
    ],
)
def test_malformed_input_rejected(mutate: Callable[[Json], None], message: str) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        build_case(data)


def test_unknown_fields_rejected_everywhere() -> None:
    for path in (
        [],
        ["operational_context"],
        ["evidence", 0],
        ["candidate_plans", 0],
        ["candidate_plans", 0, "trip"],
        ["candidate_plans", 0, "advice"],
        ["reference_trip"],
        ["synthetic_state_domain", 0],
        ["user_preferences"],
    ):
        data = case_dict("case_d05_2_robust_v2.json")
        node: Any = data
        for key in path:
            node = node[key]
        node["scenario_family_id"] = "S08"  # an administrative field smuggled into the case
        with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
            build_case(data)


def test_evidence_may_be_empty_at_schema_level() -> None:
    """Absence of evidence is an evaluation question (MISSING), not malformed input."""
    case = build_case(base_case(evidence=[]))
    assert case.evidence == ()


def test_value_outside_boolean_domain_is_not_a_schema_error() -> None:
    """Domain membership is contract-relative and is reported as OUT_OF_DOMAIN, not rejected."""
    case = build_case(base_case(evidence=[record("E-b1", "b1", [2])]))
    assert case.evidence[0].values == (2,)
