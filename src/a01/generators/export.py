"""Public-export validation and dataset-level checks (A004/DS-01, DS-02, DS-07; LK01-LK04, LK09).

A public (solver-visible) case file is accepted only if every line:
  1. parses as a strict ``AdvisoryCase`` (``extra="forbid"`` at every level);
  2. uses only allowlisted keys at every nesting level (defence in depth against schema drift);
  3. contains no protected vocabulary in any string value (family, profile and partition labels,
     postponement and population labels, oracle and annotation terms, group-id prefixes);
  4. contains no protected canary and no ``CANARY`` marker at all;
  5. uses opaque, non-semantic identifiers;
  6. meets the dataset rules: one continuous exposure segment per exposure-authorizing trip
     (A004/DS-01) and no evidence issued after the request time (no future-as-forecast, LK09).
These are STATIC checks on files. They do not establish runtime isolation (A004/DS-07).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from datetime import datetime
from typing import Any

from a01.domain.case import AdvisoryCase

ALLOWED_KEYS = frozenset(
    {
        # AdvisoryCase
        "schema_version",
        "case_id",
        "snapshot_id",
        "request_time",
        "scenario_mode",
        "operational_context",
        "reference_trip",
        "governance",
        "evidence",
        "synthetic_state_domain",
        "candidate_plans",
        "user_preferences",
        "contract_reference",
        # operational context / reference trip / governance
        "vessel_profile_id",
        "operating_area_id",
        "horizon_start",
        "horizon_end",
        "reference_trip_id",
        "departure_time",
        "return_time",
        "duration_seconds",
        "route_signature",
        "state",
        "provenance",
        # evidence
        "evidence_id",
        "variable_id",
        "values",
        "unit",
        "observed_at",
        "issued_at",
        "valid_from",
        "valid_until",
        "area_id",
        "source_id",
        "quality_flag",
        "version",
        # states
        "state_id",
        "assignment",
        "value",
        # candidates
        "plan_id",
        "recommendation_types",
        "advice",
        "directive",
        "recommended_departure_time",
        "replacement_departure_time",
        "recommended_duration_seconds",
        "trip",
        "exposure_segments",
        "segment_id",
        "start",
        "end",
        "estimated_fuel_burden",
        "synthetic_attributes",
        "attribute_id",
        "evidence_ids",
        # preferences / contract reference
        "language",
        "raw_text",
        "contract_id",
    }
)
PROTECTED_PATTERNS = tuple(
    re.compile(p)
    for p in (
        r"\bS(0[1-9]|1[0-2])\b",
        r"\bK[1-3]\b",
        r"\b(SMOKE|DEVELOPMENT|CALIBRATION|HELD_OUT)\b",
        r"POSTPONEMENT_",
        r"\b[ABC]_(DECISION_BEARING|RESTRICTED_CHOICE|MANDATORY_FALLBACK)\b",
        r"(?i)canary",
        r"(?i)\b(gold|oracle|useful|admissib\w*|population|scenario_family|interpretation)\b",
        r"(?i)\b(expected|reference_utility|acceptable_patterns|hard_requirements)\b",
        r"\b(TG|PG|LC)-",
        r"(?i)\b(excluded_top|hidden_departure|state_dependent|robust_alternative|violator)\b",
        r"A01-(INTENT|REF|ADMIN|RUBRIC|ORACLE)-",
    )
)
ID_PATTERNS = {
    "case_id": re.compile(r"^A01S-[0-9a-f]{12}$"),
    "snapshot_id": re.compile(r"^SNAP-[0-9a-f]{12}$"),
    "plan_id": re.compile(r"^P-[0-9a-f]{6}$"),
    "evidence_id": re.compile(r"^E-[0-9a-f]{8}$"),
    "reference_trip_id": re.compile(r"^REF-[0-9a-f]{8}$"),
}


def _walk(node: Any, path: str = "$") -> Iterable[tuple[str, str | None, Any]]:
    if isinstance(node, Mapping):
        for key, value in node.items():
            yield path, str(key), value
            yield from _walk(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from _walk(item, f"{path}[{i}]")
    else:
        yield path, None, node


def case_problems(line: str, canaries: Iterable[str] = ()) -> list[str]:
    problems: list[str] = []
    for canary in canaries:
        if canary in line:
            problems.append("PROTECTED_CANARY_PRESENT")
    try:
        doc = json.loads(line)
        AdvisoryCase.model_validate_json(line)
    except ValueError as exc:
        return [*problems, f"SCHEMA_INVALID: {str(exc).splitlines()[0]}"]
    for path, key, value in _walk(doc):
        if key is not None and key not in ALLOWED_KEYS:
            problems.append(f"KEY_NOT_ALLOWLISTED: {path}.{key}")
        if key is None and isinstance(value, str):
            for pattern in PROTECTED_PATTERNS:
                if pattern.search(value):
                    problems.append(f"PROTECTED_VOCABULARY: {path} matches {pattern.pattern}")
        if key in ID_PATTERNS and isinstance(value, str) and not ID_PATTERNS[key].match(value):
            problems.append(f"NON_OPAQUE_ID: {path}.{key}={value}")
    problems += dataset_rule_problems(doc)
    return problems


def dataset_rule_problems(doc: Mapping[str, Any]) -> list[str]:
    """A004/DS-01 single continuous segment; LK09 no evidence issued after the request time."""
    problems = []
    request = datetime.fromisoformat(doc["request_time"])
    for cand in doc["candidate_plans"]:
        trip = cand["trip"]
        if trip is None:
            continue
        segs = trip["exposure_segments"]
        if len(segs) != 1 or (segs[0]["start"], segs[0]["end"]) != (
            trip["departure_time"],
            trip["return_time"],
        ):
            problems.append(f"NOT_SINGLE_CONTINUOUS_SEGMENT: {cand['plan_id']}")
    for rec in doc["evidence"]:
        if datetime.fromisoformat(rec["issued_at"]) > request:
            problems.append(f"EVIDENCE_ISSUED_AFTER_REQUEST: {rec['evidence_id']}")
    return problems


def validate_public_lines(lines: Iterable[str], canaries: Iterable[str]) -> dict[int, list[str]]:
    canary_list = list(canaries)
    report = {}
    for number, line in enumerate(lines, start=1):
        found = case_problems(line, canary_list)
        if found:
            report[number] = found
    return report


def validate_reference_clock(case: Mapping[str, Any], reference: Mapping[str, Any]) -> list[str]:
    """A004/DS-02: every reference is evaluated at the original request time."""
    problems = []
    if reference["evaluation_clock"] != "REQUEST_TIME":
        problems.append("EVALUATION_CLOCK_NOT_REQUEST_TIME")
    if datetime.fromisoformat(reference["evaluation_time"]) != datetime.fromisoformat(
        case["request_time"]
    ):
        problems.append("EVALUATION_TIME_DIFFERS_FROM_REQUEST_TIME")
    return problems
