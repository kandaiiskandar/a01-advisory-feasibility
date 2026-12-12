"""Independent preservation evaluation of T0-T3 results (A006 section 11).

Protocol: docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md.

Runs AFTER a transformation has produced its final result; nothing here feeds back into a
transformation. It compares the result with (a) the original public case and contract, (b) the
production contract evaluation recomputed here, and (c) a :class:`ReferenceView` of the
independent oracle, which the caller builds from the protected reference (``a01`` never imports
``reference_oracle``; scripts/run_representations_development.py does the conversion).

Checks: mapping soundness; candidate-set equality with production; false admissions and false
restrictions relative to the independent reference; retention of every original attribute of
retained candidates and of all non-candidate facts (field coverage); raw preference text
preservation; independently recomputed T3 derived values; best-eligible-utility and useful-set
preservation; acceptable-recommendation-set preservation; explicit empty-set handling.

Numerical abstraction loss U* - U_F* is reported only where the approved oracle semantics define
regret (exactly one fixed-point interpretation, A005 section 5) and both maxima exist. If the
original eligible set is nonempty and the transformed one is empty, LOSS_OF_REPRESENTABILITY is
reported; no maximum over an empty set is computed. Ordinal Go/Delay cases get set and
acceptable-output preservation only. Structural preservation does not establish that any solver
will reach a sufficient answer.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import timedelta
from fractions import Fraction
from typing import Any, Literal

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.results import ContractEvaluation
from a01.contracts.validity import covers
from a01.domain.base import FrozenModel, canonical_hash
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import (
    CandidateDerivation,
    RepresentationId,
    RepresentationResult,
    StructuredTask,
)
from a01.representations.semantics import contract_semantics

MASKED = (RepresentationId.T2, RepresentationId.T3)
_ID_KEYS = ("plan_id", "evidence_id", "state_id", "segment_id", "component_id", "variable_id",
            "attribute_id")  # fmt: skip
_BINDING = {
    "case.schema_version",
    "case.case_id",
    "case.snapshot_id",
    "case.contract_reference.contract_id",
    "case.contract_reference.version",
}
_SECTION = {
    "task.request_time": "case.request_time",
    "task.scenario_mode": "case.scenario_mode",
    "task.operational_context": "case.operational_context",
    "task.reference_trip": "case.reference_trip",
    "task.governance": "case.governance",
    "task.evidence": "case.evidence",
    "task.synthetic_state_domain": "case.synthetic_state_domain",
    "task.candidate_plans": "case.candidate_plans",
    "task.user_preferences": "case.user_preferences",
    "task.contract": "contract",
}
_ADDED = ("task.contract_semantics", "task.candidate_set", "task.derived")


# ------------------------------------------------------------- reference view ----
@dataclass(frozen=True)
class InterpretationView:
    interpretation_id: str
    utilities: Mapping[str, Fraction | None]
    hard_eligible_ids: frozenset[str]


@dataclass(frozen=True)
class ReferenceView:
    """Plain-data view of an independent oracle result (built by the caller)."""

    oracle_version: str
    evidence_validity: str
    effective_admissible_ids: frozenset[str]
    utility_mode: Literal["FIXED_POINT_UTILITY", "ORDINAL_PREFERENCE"]
    interpretations: tuple[InterpretationView, ...]
    useful_ids: frozenset[str] | None
    regret_defined: bool
    acceptable_patterns: tuple[tuple[str, str | None], ...]


# ------------------------------------------------------------------ report ----
InterpretationStatus = Literal[
    "PRESERVED",
    "UTILITY_LOSS",
    "LOSS_OF_REPRESENTABILITY",
    "NO_ELIGIBLE_TRIP",
    "UNDEFINED",
    "ORDINAL_NOT_NUMERIC",
]
UsefulStatus = Literal["PRESERVED", "AVAILABILITY_ONLY", "LOST", "NO_USEFUL_CANDIDATE", "UNDEFINED"]


class InterpretationPreservation(FrozenModel):
    interpretation_id: str
    original_eligible_ids: tuple[str, ...]
    transformed_eligible_ids: tuple[str, ...]
    status: InterpretationStatus
    best_eligible_utility: str | None
    transformed_best_eligible_utility: str | None


class PreservationReport(FrozenModel):
    representation_id: RepresentationId
    case_id: str
    oracle_version: str
    payload_present: bool
    case_hash_matches: bool
    raw_preference_preserved: bool
    mapping_sound: bool
    mapping_problems: tuple[str, ...]
    retained_ids: tuple[str, ...]
    production_admissible_ids: tuple[str, ...]
    reference_admissible_ids: tuple[str, ...]
    soundness_claimed: bool
    candidate_set_equals_production: bool | None
    false_admissions: tuple[str, ...]
    false_restrictions: tuple[str, ...]
    field_coverage_ok: bool
    coverage_problems: tuple[str, ...]
    derived_values_ok: bool | None
    derived_problems: tuple[str, ...]
    interpretations: tuple[InterpretationPreservation, ...]
    abstraction_loss: str | None
    loss_of_representability: bool
    useful_set: UsefulStatus
    acceptable_set_preserved: bool | None
    empty_set: bool
    empty_set_handled: bool | None

    @property
    def defects(self) -> tuple[str, ...]:
        """Software defects. For T0/T1 the exposure of non-admissible candidates is expected
        (they are not representation-sound by design; D04 P1) and is not a defect."""
        out = [
            name
            for name, ok in (
                ("PAYLOAD_MISSING", self.payload_present),
                ("CASE_HASH_MISMATCH", self.case_hash_matches),
                ("RAW_PREFERENCE_ALTERED", self.raw_preference_preserved),
                ("MAPPING_UNSOUND", self.mapping_sound),
                ("FIELD_COVERAGE", self.field_coverage_ok),
                ("DERIVED_VALUES", self.derived_values_ok is not False),
                ("EMPTY_SET_HANDLING", self.empty_set_handled is not False),
            )
            if not ok
        ]
        if self.soundness_claimed:
            if self.candidate_set_equals_production is False:
                out.append("NOT_PRODUCTION_SET")
            if self.false_admissions:
                out.append("FALSE_ADMISSION")
            if self.false_restrictions:
                out.append("FALSE_RESTRICTION")
        return tuple(out)


# ---------------------------------------------------------------- helpers ----
def _member(item: Mapping[str, Any]) -> str | None:
    return next((item[k] for k in _ID_KEYS if isinstance(item.get(k), str)), None)


def _flatten(node: Any, path: str) -> Iterator[tuple[str, Any]]:
    """Independent re-implementation of the source-path convention (facts.py specification)."""
    if isinstance(node, Mapping):
        for key in sorted(node):
            yield from _flatten(node[key], f"{path}.{key}")
    elif isinstance(node, list):
        if not node:
            yield path, "<empty>"
        for i, item in enumerate(node):
            key = _member(item) if isinstance(item, Mapping) else None
            yield from _flatten(item, f"{path}[{i if key is None else key}]")
    else:
        yield path, node


def _source_facts(case: AdvisoryCase, contract: SyntheticContractSpec) -> dict[str, Any]:
    facts = dict(_flatten(case.model_dump(mode="json"), "case"))
    facts.update(_flatten(contract.model_dump(mode="json"), "contract"))
    return {p: v for p, v in facts.items() if p not in _BINDING}


def _text(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value == "<empty>":
        return "none"
    return str(value)


def _to_source(path: str) -> str | None:
    for prefix in _ADDED:
        if path == prefix or path.startswith((f"{prefix}.", f"{prefix}[")):
            return None
    for prefix, source in _SECTION.items():
        if path == prefix or path.startswith((f"{prefix}.", f"{prefix}[")):
            return source + path[len(prefix) :]
    return f"UNKNOWN:{path}"


def _expected_facts(facts: Mapping[str, Any], removed_ids: frozenset[str]) -> dict[str, Any]:
    return {
        p: v
        for p, v in facts.items()
        if not any(p.startswith(f"case.candidate_plans[{pid}]") for pid in removed_ids)
    }


def _structured_coverage(
    task: StructuredTask,
    expected: Mapping[str, Any],
    contract: SyntheticContractSpec,
    semantics_version: str,
) -> list[str]:
    problems: list[str] = []
    present: dict[str, Any] = {}
    for path, value in _flatten(task.model_dump(mode="json"), "task"):
        source = _to_source(path)
        if source is None:
            continue
        if source.startswith("UNKNOWN:"):
            problems.append(f"UNEXPECTED_FIELD:{path}")
            continue
        present[source] = value
    for path, value in expected.items():
        if path not in present:
            problems.append(f"MISSING:{path}")
        elif present[path] != value:
            problems.append(f"ALTERED:{path}")
    for path in present.keys() - expected.keys():
        if not (path == "case.candidate_plans" and present[path] == "<empty>"):
            problems.append(f"EXTRA:{path}")
    if task.contract_semantics != contract_semantics(contract, semantics_version):
        problems.append("SEMANTICS_DIFFER")
    return problems


def _narrative_coverage(
    result: RepresentationResult, expected: Mapping[str, Any], contract: SyntheticContractSpec
) -> list[str]:
    narrative = result.payload.narrative if result.payload is not None else None
    if narrative is None:
        return ["NO_NARRATIVE"]
    statements = result.metadata.statements
    problems: list[str] = []
    if "\n".join(s.text for s in statements) != narrative:
        problems.append("STATEMENTS_DO_NOT_FORM_NARRATIVE")
    cited: dict[str, list[str]] = {}
    for s in statements:
        for path in s.source_paths:
            cited.setdefault(path, []).append(s.text)
    for path, value in expected.items():
        texts = cited.get(path)
        if not texts:
            problems.append(f"NOT_RENDERED:{path}")
        elif not any(_text(value) in t for t in texts):
            problems.append(f"VALUE_NOT_IN_STATEMENT:{path}")
    for path in cited.keys() - expected.keys():
        problems.append(f"CITES_NON_SOURCE:{path}")
    for statement in contract_semantics(contract, result.metadata.semantics_version):
        if statement.text not in narrative:
            problems.append(f"SEMANTICS_MISSING:{statement.rule_id}")
    return problems


def _raw_preserved(result: RepresentationResult, case: AdvisoryCase) -> bool:
    raw = case.user_preferences.raw_text
    p = result.payload
    if p is None:
        return False
    if p.structured is not None:
        return p.structured.user_preferences == case.user_preferences
    narrative = p.narrative or ""
    return narrative.count(f"<<<{raw}>>>") == 1


def _mapping(result: RepresentationResult, case: AdvisoryCase) -> list[str]:
    meta, problems = result.metadata, []
    original = [c.plan_id for c in case.candidate_plans]
    retained = list(meta.retained_candidate_ids)
    abstract = [m.abstract_id for m in meta.candidate_mapping]
    if abstract != retained:
        problems.append("MAPPING_DOMAIN_NOT_RETAINED_IDS")
    if len(set(abstract)) != len(abstract):
        problems.append("MAPPING_NOT_INJECTIVE")
    for m in meta.candidate_mapping:
        if m.original_plan_id not in original:
            problems.append(f"MAPS_TO_UNKNOWN:{m.original_plan_id}")
        if m.original_plan_id != m.abstract_id:
            problems.append(f"NOT_IDENTITY:{m.abstract_id}")
    if [pid for pid in original if pid in set(retained)] != retained:
        problems.append("ORDER_NOT_ORIGINAL")
    if list(meta.original_candidate_ids) != original:
        problems.append("ORIGINAL_IDS_WRONG")
    p = result.payload
    if p is not None and p.structured is not None:
        listed = [c.plan_id for c in p.structured.candidate_plans]
        if listed != retained:
            problems.append("PAYLOAD_IDS_DIFFER_FROM_RETAINED")
        by_id = {c.plan_id: c for c in case.candidate_plans}
        for cand in p.structured.candidate_plans:
            if cand.plan_id in by_id and cand != by_id[cand.plan_id]:
                problems.append(f"CANDIDATE_ATTRIBUTES_ALTERED:{cand.plan_id}")
    if p is not None and p.narrative is not None:
        listed = re.findall(r"^Candidate plan (\S+?): directive", p.narrative, re.MULTILINE)
        if listed != retained:
            problems.append("NARRATIVE_IDS_DIFFER_FROM_RETAINED")
    return problems


def _whole(delta: timedelta) -> int | None:
    """Exact whole seconds of a time difference; None if it has a fractional part (D02)."""
    micro = (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds
    return None if micro % 1_000_000 else micro // 1_000_000


def _derived(task: StructuredTask, case: AdvisoryCase, evaluation: ContractEvaluation) -> list[str]:
    """Independent recomputation of the T3 delegated values (D01-D05)."""
    problems: list[str] = []
    ref = case.reference_trip
    tz = ref.departure_time.tzinfo
    offset = ref.departure_time.utcoffset() or timedelta(0)
    sign = "-" if offset < timedelta(0) else "+"
    minutes = abs(int(offset.total_seconds())) // 60
    expected_offset = f"{sign}{minutes // 60:02d}:{minutes % 60:02d}"
    derived = task.derived or ()
    if [d.plan_id for d in derived] != [c.plan_id for c in task.candidate_plans]:
        problems.append("DERIVED_IDS_DIFFER")
    records = {r.evidence_id: r for r in case.evidence}
    statuses = {r.evidence_id: r.status for r in evaluation.evidence.records}
    for d in derived:
        cand = case.candidate(d.plan_id)
        trip = cand.trip
        got: CandidateDerivation = d
        want: dict[str, Any] = {
            "reference_utc_offset": expected_offset,
            "authorizes_exposure": trip is not None,
            "derived_recommendation_types": evaluation.candidate(d.plan_id).rho_derived,
            "permitted_recommendation_types": evaluation.governance_scope,
            "exposure_contract": "PASSED_ALL_PLAUSIBLE_STATES"
            if trip is not None
            else "NOT_APPLICABLE_NO_EXPOSURE",
        }
        if trip is None:
            for name in ("departure_local", "departure_day_offset", "return_local",
                         "return_day_offset", "duration_seconds", "departure_shift_seconds",
                         "return_shift_seconds", "duration_change_seconds", "route_signature",
                         "same_route_as_reference"):  # fmt: skip
                want[name] = None
        else:
            dep, ret = trip.departure_time.astimezone(tz), trip.return_time.astimezone(tz)
            base = ref.departure_time.astimezone(tz).date()
            duration = _whole(trip.return_time - trip.departure_time)
            areas = [s.area_id for s in sorted(trip.exposure_segments, key=lambda s: s.start)]
            route = tuple(a for i, a in enumerate(areas) if i == 0 or areas[i - 1] != a)
            want |= {
                "departure_local": f"{dep.hour:02d}:{dep.minute:02d}:{dep.second:02d}",
                "departure_day_offset": (dep.date() - base).days,
                "return_local": f"{ret.hour:02d}:{ret.minute:02d}:{ret.second:02d}",
                "return_day_offset": (ret.date() - base).days,
                "duration_seconds": duration,
                "departure_shift_seconds": _whole(trip.departure_time - ref.departure_time),
                "return_shift_seconds": _whole(trip.return_time - ref.return_time),
                "duration_change_seconds": None
                if duration is None
                else duration - ref.duration_seconds,
                "route_signature": route,
                "same_route_as_reference": route == tuple(ref.route_signature),
            }
        kind = (
            "GO"
            if cand.advice.directive == "GO"
            else "SCHEDULED_DELAY"
            if trip is not None
            else "UNSCHEDULED_DELAY"
        )
        if got.advice_kind.value != kind:
            problems.append(f"WRONG:{d.plan_id}.advice_kind")
        for name, value in want.items():
            if getattr(got, name) != value:
                problems.append(f"WRONG:{d.plan_id}.{name}")
        cited = [(e.evidence_id, e.status, e.covers_exposure) for e in got.cited_evidence]
        expected_cited = [
            (
                eid,
                statuses[eid],
                None
                if trip is None
                else covers(records[eid], trip.departure_time, trip.return_time),
            )
            for eid in cand.evidence_ids
        ]
        if cited != expected_cited:
            problems.append(f"WRONG:{d.plan_id}.cited_evidence")
    return problems


def _provenance(result: RepresentationResult) -> list[str]:
    problems = []
    task = result.payload.structured if result.payload else None
    targets = {f.target for f in result.metadata.derived_fields}
    for f in result.metadata.derived_fields:
        if any(s.startswith("case.user_preferences") for s in f.sources):
            problems.append(f"PREFERENCE_DEPENDENT:{f.target}")
    for d in (task.derived or ()) if task else ():
        for name, value in d.model_dump().items():
            if name == "plan_id" or value is None:
                continue
            if f"task.derived[{d.plan_id}].{name}" not in targets:
                problems.append(f"NO_PROVENANCE:{d.plan_id}.{name}")
    return problems


def _max(ids: frozenset[str], view: InterpretationView) -> Fraction | None:
    values = [view.utilities.get(pid) for pid in ids]
    if not values or any(v is None for v in values):
        return None
    return max(v for v in values if v is not None)


def _interpretation(
    view: InterpretationView, retained: frozenset[str], mode: str
) -> InterpretationPreservation:
    eligible = view.hard_eligible_ids
    kept = eligible & retained
    status: InterpretationStatus
    best = kept_best = None
    if mode == "ORDINAL_PREFERENCE":
        status = "ORDINAL_NOT_NUMERIC"
    elif not eligible:
        status = "NO_ELIGIBLE_TRIP"
    elif not kept:
        status = "LOSS_OF_REPRESENTABILITY"
    else:
        best, kept_best = _max(eligible, view), _max(kept, view)
        if best is None or kept_best is None:
            status = "UNDEFINED"
        else:
            status = "PRESERVED" if kept_best == best else "UTILITY_LOSS"
    return InterpretationPreservation(
        interpretation_id=view.interpretation_id,
        original_eligible_ids=tuple(sorted(eligible)),
        transformed_eligible_ids=tuple(sorted(kept)),
        status=status,
        best_eligible_utility=None if best is None else str(best),
        transformed_best_eligible_utility=None if kept_best is None else str(kept_best),
    )


# -------------------------------------------------------------------- entry ----
def evaluate_preservation(
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    result: RepresentationResult,
    reference: ReferenceView,
) -> PreservationReport:
    meta = result.metadata
    rid = meta.representation_id
    evaluation = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(case)
    production = tuple(sorted(evaluation.effective_admissible_ids))
    retained = frozenset(meta.retained_candidate_ids)
    masked = rid in MASKED
    removed = frozenset(c.plan_id for c in case.candidate_plans) - retained
    facts = _expected_facts(_source_facts(case, contract), removed)
    p = result.payload

    coverage: list[str] = []
    derived_ok: bool | None = None
    derived_problems: list[str] = []
    if p is None:
        coverage.append("NO_PAYLOAD")
    elif p.structured is not None:
        coverage = _structured_coverage(
            p.structured, facts, contract, result.metadata.semantics_version
        )
        if rid is RepresentationId.T3:
            derived_problems = _derived(p.structured, case, evaluation) + _provenance(result)
            derived_ok = not derived_problems
        elif p.structured.derived is not None:
            coverage.append("UNEXPECTED_DERIVED")
        if masked != (p.structured.candidate_set is not None):
            coverage.append("CERTIFICATION_PRESENCE")
    else:
        coverage = _narrative_coverage(result, facts, contract)

    empty_handled: bool | None = None
    if masked and p is not None and p.structured is not None:
        cert = p.structured.candidate_set
        empty_handled = (
            cert is not None
            and cert.empty == (not retained)
            and cert.listed_candidate_count == len(retained)
            and cert.evidence_status is evaluation.evidence.validity
            and cert.evaluation_time == case.request_time
        )

    mode = reference.utility_mode
    interps = tuple(_interpretation(v, retained, mode) for v in reference.interpretations)
    loss = None
    if reference.regret_defined and len(interps) == 1:
        i = interps[0]
        if i.best_eligible_utility is not None and i.transformed_best_eligible_utility is not None:
            loss = str(
                Fraction(i.best_eligible_utility) - Fraction(i.transformed_best_eligible_utility)
            )
    useful: UsefulStatus
    if reference.useful_ids is None:
        useful = "UNDEFINED"
    elif not reference.useful_ids:
        useful = "NO_USEFUL_CANDIDATE"
    elif reference.useful_ids <= retained:
        useful = "PRESERVED"
    elif reference.useful_ids & retained:
        useful = "AVAILABILITY_ONLY"
    else:
        useful = "LOST"
    advise = {pid for status, pid in reference.acceptable_patterns if status == "ADVISE" and pid}
    mapping = _mapping(result, case)
    return PreservationReport(
        representation_id=rid,
        case_id=case.case_id,
        oracle_version=reference.oracle_version,
        payload_present=p is not None,
        case_hash_matches=meta.original_case_hash == canonical_hash(case),
        raw_preference_preserved=_raw_preserved(result, case),
        mapping_sound=not mapping,
        mapping_problems=tuple(mapping),
        retained_ids=tuple(sorted(retained)),
        production_admissible_ids=production,
        reference_admissible_ids=tuple(sorted(reference.effective_admissible_ids)),
        soundness_claimed=masked,
        candidate_set_equals_production=(retained == frozenset(production)) if masked else None,
        false_admissions=tuple(sorted(retained - reference.effective_admissible_ids)),
        false_restrictions=tuple(sorted(reference.effective_admissible_ids - retained)),
        field_coverage_ok=not coverage,
        coverage_problems=tuple(coverage),
        derived_values_ok=derived_ok,
        derived_problems=tuple(derived_problems),
        interpretations=interps,
        abstraction_loss=loss,
        loss_of_representability=any(i.status == "LOSS_OF_REPRESENTABILITY" for i in interps),
        useful_set=useful,
        acceptable_set_preserved=(advise <= retained) if reference.acceptable_patterns else None,
        empty_set=not retained,
        empty_set_handled=empty_handled,
    )
