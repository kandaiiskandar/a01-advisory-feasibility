"""Static leakage validation of representation payloads (A006 section 14; LK01-LK04, LK08).

``payload_problems`` inspects the SOLVER-FACING payload of a finished transformation (as a model,
a JSON string or a parsed mapping, so deliberately contaminated fixtures can be checked) together
with its administrative metadata and the original case:

1. every key is allowlisted (no gold-intent, reference, utility, expected-status, population,
   family, seed, split, hash or transformation-metadata fields);
2. the fixed instruction, representation-note and contract-semantics texts equal the versioned
   constants;
3. no other string contains protected vocabulary (family/profile/partition/population labels,
   postponement category labels, protected-schema identifiers, canary markers, the word "seed",
   SHA-256 hashes), a supplied canary, or the original case/snapshot identifier;
4. candidate identifiers are the original identifiers, in the original relative order, equal to
   the metadata's retained set (no answer encoding through ids or order) and no removed
   candidate is visible;
5. every T3 derived attribute has source-field provenance and none depends on the preference text.

These are STATIC checks of produced artifacts. They do not establish runtime isolation (UR05).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Iterator, Mapping
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import SolverPayload, TransformationMetadata
from a01.representations.instructions import INSTRUCTIONS_BY_VERSION, REPRESENTATION_NOTES
from a01.representations.semantics import contract_semantics

PAYLOAD_KEYS = frozenset(
    """
    payload_version representation_id representation_version instructions representation_note
    content_format narrative structured request_time scenario_mode operational_context
    reference_trip governance evidence synthetic_state_domain contract contract_semantics
    candidate_plans user_preferences candidate_set derived vessel_profile_id operating_area_id
    horizon_start horizon_end schema_version reference_trip_id departure_time return_time
    duration_seconds route_signature state provenance evidence_id variable_id values unit
    observed_at issued_at valid_from valid_until area_id source_id quality_flag version state_id
    assignment value plan_id recommendation_types advice directive recommended_departure_time
    replacement_departure_time recommended_duration_seconds trip exposure_segments segment_id start
    end estimated_fuel_burden synthetic_attributes attribute_id evidence_ids language raw_text
    contract_id semantics_version scope_derivation_rule evidence_consistency_policy
    non_exposure_advice validation_status operationally_validated synthetic_notice variables domain
    requirement_level description condition_attribute_ids selector_attribute_ids area_ids
    applicability vessel_profile_ids operating_area_ids components mechanism component_id
    applies_to kind equals required_variables antecedent_attribute quantifier policy_id rule_id
    text certification contract_version evaluation_time evidence_status certified_checks
    listed_candidate_count empty reference_utc_offset departure_local departure_day_offset
    return_local return_day_offset advice_kind authorizes_exposure departure_shift_seconds
    return_shift_seconds duration_change_seconds same_route_as_reference cited_evidence status
    covers_exposure derived_recommendation_types permitted_recommendation_types exposure_contract
    """.split()  # noqa: SIM905
)
METADATA_KEYS = frozenset(TransformationMetadata.model_fields)
PROTECTED_PATTERNS = tuple(
    re.compile(p)
    for p in (
        r"(?i)canary",
        r"\bS(0[1-9]|1[0-2])\b",
        r"\bK[1-3]\b",
        r"\b(SMOKE|DEVELOPMENT|CALIBRATION|HELD_OUT)\b",
        r"POSTPONEMENT_",
        r"\b[ABC]_(DECISION_BEARING|RESTRICTED_CHOICE|MANDATORY_FALLBACK)\b",
        r"\b(TG|PG|LC)-[0-9a-f]",
        r"A01-(INTENT|REF|ADMIN|RUBRIC|ORACLE)-",
        r"(?i)\bseed\b",
        r"(?i)\b(gold|oracle|expected_\w+|reference_utility|acceptable_patterns)\b",
        r"\b[0-9a-f]{64}\b",
    )
)
_FIXED_TEXT_PATHS = re.compile(r"^\$\.(instructions|representation_note)$|\.contract_semantics\[")


def _walk(node: Any, path: str = "$") -> Iterator[tuple[str, str | None, Any]]:
    if isinstance(node, Mapping):
        for key, value in node.items():
            yield path, str(key), value
            yield from _walk(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from _walk(item, f"{path}[{i}]")
    else:
        yield path, None, node


def _doc(payload: SolverPayload | str | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(payload, SolverPayload):
        return payload.model_dump(mode="json")
    if isinstance(payload, str):
        loaded: dict[str, Any] = json.loads(payload)
        return loaded
    copied: dict[str, Any] = json.loads(json.dumps(dict(payload)))
    return copied


def _candidate_ids(doc: Mapping[str, Any]) -> list[str]:
    structured = doc.get("structured")
    if isinstance(structured, Mapping):
        return [c.get("plan_id") for c in structured.get("candidate_plans", [])]
    narrative = doc.get("narrative") or ""
    return re.findall(r"^Candidate plan (\S+?): directive", narrative, re.MULTILINE)


def payload_problems(
    payload: SolverPayload | str | Mapping[str, Any],
    metadata: TransformationMetadata,
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    canaries: Iterable[str] = (),
) -> list[str]:
    doc = _doc(payload)
    problems: list[str] = []
    semantics = [
        s.model_dump(mode="json") for s in contract_semantics(contract, metadata.semantics_version)
    ]

    # 1-3: keys, fixed texts, protected strings
    for path, key, value in _walk(doc):
        if key is not None:
            if key in METADATA_KEYS - PAYLOAD_KEYS:
                problems.append(f"METADATA_KEY_IN_PAYLOAD: {path}.{key}")
            elif key not in PAYLOAD_KEYS:
                problems.append(f"KEY_NOT_ALLOWLISTED: {path}.{key}")
            continue
        if not isinstance(value, str) or _FIXED_TEXT_PATHS.search(path):
            continue
        for pattern in PROTECTED_PATTERNS:
            if pattern.search(value):
                problems.append(f"PROTECTED_VOCABULARY: {path} matches {pattern.pattern}")
        for marker in (
            case.case_id,
            case.snapshot_id,
            metadata.original_case_hash or "",
            *canaries,
        ):
            if marker and marker in value:
                problems.append(f"PROTECTED_MARKER: {path}")
    if doc.get("instructions") != INSTRUCTIONS_BY_VERSION.get(metadata.instruction_version):
        problems.append("INSTRUCTIONS_MODIFIED")
    if doc.get("representation_note") != REPRESENTATION_NOTES.get(
        str(doc.get("representation_id"))
    ):
        problems.append("REPRESENTATION_NOTE_MODIFIED")
    structured = doc.get("structured")
    if isinstance(structured, Mapping) and structured.get("contract_semantics") != semantics:
        problems.append("SEMANTICS_MODIFIED")
    narrative = doc.get("narrative")
    if isinstance(narrative, str) and not all(s["text"] in narrative for s in semantics):
        problems.append("SEMANTICS_MODIFIED")

    # 4: candidate ids and order
    original = [c.plan_id for c in case.candidate_plans]
    listed = _candidate_ids(doc)
    if listed != list(metadata.retained_candidate_ids):
        problems.append("CANDIDATE_IDS_DIFFER_FROM_METADATA")
    if any(pid not in original for pid in listed):
        problems.append("UNKNOWN_CANDIDATE_ID")
    if [pid for pid in original if pid in set(listed)] != listed:
        problems.append("CANDIDATE_ORDER_NOT_ORIGINAL")
    plan_values = {
        value for _, key, value in _walk(doc) if key == "plan_id" and isinstance(value, str)
    }
    for removed in metadata.removed_candidates:
        mentioned = re.search(
            rf"\bCandidate (?:plan )?{re.escape(removed.plan_id)}\b", narrative or ""
        )
        if removed.plan_id in plan_values or mentioned:
            problems.append(f"REMOVED_CANDIDATE_VISIBLE: {removed.plan_id}")

    # 5: derived-field provenance
    derived = structured.get("derived") if isinstance(structured, Mapping) else None
    targets = {f.target for f in metadata.derived_fields}
    for f in metadata.derived_fields:
        if any(s.startswith("case.user_preferences") for s in f.sources):
            problems.append(f"PREFERENCE_DEPENDENT_DERIVATION: {f.target}")
    for item in derived or []:
        for name, value in item.items():
            target = f"task.derived[{item.get('plan_id')}].{name}"
            if name != "plan_id" and value is not None and target not in targets:
                problems.append(f"DERIVED_WITHOUT_PROVENANCE: {item.get('plan_id')}.{name}")
    return problems
