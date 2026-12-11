"""Test helpers for P3.1 / P3.1-R1 / P3.2. Builds ARTIFICIAL synthetic cases; no maritime meaning.

Cases are always built through JSON so tests exercise the same strict parsing path as fixture
files. Expected outcomes are written by hand in the tests, never derived from this module.

``candidate(..., types=None)`` fills in a *consistent* declaration with a deliberately simple,
separate re-statement of the A002 rule. It exists only for tests whose subject is something
else (evidence, clauses, governance). Every semantic-scope test passes literal ``types`` and
literal expected results instead.
"""

from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.contracts.results import ContractEvaluation
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.reference import PreferenceInterpretation
from reference_oracle.exhaustive import OracleResult, evaluate_reference

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "p3_1_r1"
HISTORICAL_FIXTURES = ROOT / "tests" / "fixtures" / "p3_1"
CONTRACT_PATH = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
HISTORICAL_CONTRACT_PATH = ROOT / "configs" / "contracts" / "sc_syn_fixture_v1.json"
DAY = "2026-12-11"
REF_ROUTE = ("Z-D",)

Json = dict[str, Any]

_CACHE: dict[Path, Json] = {}


def _load(path: Path) -> Json:
    if path not in _CACHE:
        _CACHE[path] = json.loads(path.read_text(encoding="utf-8"))
    return copy.deepcopy(_CACHE[path])


def contract_dict() -> Json:
    return _load(CONTRACT_PATH)


def case_dict(name: str) -> Json:
    return _load(FIXTURES / name)


def ts(hhmm: str, day: str = DAY) -> str:
    return f"{day}T{hhmm}:00+08:00"


def dt(hhmm: str, day: str = DAY) -> datetime:
    return datetime.fromisoformat(ts(hhmm, day))


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def build_case(data: Json) -> AdvisoryCase:
    return AdvisoryCase.model_validate_json(json.dumps(data))


def build_contract(data: Json | None = None) -> SyntheticContractSpec:
    return SyntheticContractSpec.model_validate_json(json.dumps(data or contract_dict()))


def with_policy(policy: str, contract: Json | None = None) -> Json:
    data = contract or contract_dict()
    next(c for c in data["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"] = policy
    return data


def evaluate(
    case: AdvisoryCase | Json,
    contract: SyntheticContractSpec | Json | None = None,
    at: datetime | None = None,
) -> ContractEvaluation:
    built_case = case if isinstance(case, AdvisoryCase) else build_case(case)
    built_contract = (
        contract if isinstance(contract, SyntheticContractSpec) else build_contract(contract)
    )
    clock = FixedClock(at or built_case.request_time)
    return SyntheticContractEvaluator(built_contract, clock).evaluate(built_case)


# ------------------------------------------------------------------ builders ----
def record(
    evidence_id: str,
    variable_id: str,
    values: list[int],
    *,
    valid_from: str = "04:00",
    valid_until: str = "20:00",
    issued_at: str = "04:30",
    area_id: str = "OA-SYN-1",
    unit: str = "1",
    quality_flag: str = "ACCEPTED",
) -> Json:
    return {
        "evidence_id": evidence_id,
        "variable_id": variable_id,
        "values": values,
        "unit": unit,
        "issued_at": ts(issued_at),
        "valid_from": ts(valid_from),
        "valid_until": ts(valid_until),
        "area_id": area_id,
        "source_id": "SYN-SOURCE-1",
        "quality_flag": quality_flag,
        "version": "v1",
    }


def evidence_for(b1: list[int], b2: list[int], b3: list[int], b4: list[int]) -> list[Json]:
    return [
        record("E-b1", "b1", b1),
        record("E-b2", "b2", b2),
        record("E-b3", "b3", b3),
        record("E-b4", "b4", b4),
    ]


def state(state_id: str, bits: tuple[int, int, int, int]) -> Json:
    return {
        "state_id": state_id,
        "assignment": [{"variable_id": f"b{i + 1}", "value": v} for i, v in enumerate(bits)],
    }


def reference_trip(
    dep: str = "06:00", ret: str = "12:00", route: tuple[str, ...] = REF_ROUTE
) -> Json:
    return {
        "schema_version": "A01-REFTRIP-1.0",
        "reference_trip_id": "REF-TK",
        "departure_time": ts(dep),
        "return_time": ts(ret),
        "duration_seconds": (_minutes(ret) - _minutes(dep)) * 60,
        "operating_area_id": "OA-SYN-1",
        "vessel_profile_id": "V-SYN-1",
        "route_signature": list(route),
    }


def attributes(needs: tuple[str, ...] = (), c1: bool | None = False) -> list[Json]:
    """c1 (condition attribute) and selectors j2..j4: j_k is true iff b_k is in ``needs``."""
    return [{"attribute_id": "c1", "value": c1}] + [
        {"attribute_id": f"j{k}", "value": f"b{k}" in needs} for k in (2, 3, 4)
    ]


def trip(
    plan_id: str,
    dep: str,
    ret: str,
    route: tuple[str, ...] = REF_ROUTE,
    operating_area: str = "OA-SYN-1",
    vessel: str = "V-SYN-1",
) -> Json:
    """Equal-length segments over ``route`` in order (whole minutes)."""
    start, end = _minutes(dep), _minutes(ret)
    step = (end - start) // len(route)
    bounds = [start + i * step for i in range(len(route))] + [end]
    segments = [
        {
            "segment_id": f"{plan_id}-seg{i + 1}",
            "area_id": area,
            "start": ts(f"{bounds[i] // 60:02d}:{bounds[i] % 60:02d}"),
            "end": ts(f"{bounds[i + 1] // 60:02d}:{bounds[i + 1] % 60:02d}"),
        }
        for i, area in enumerate(route)
    ]
    return {
        "departure_time": ts(dep),
        "return_time": ts(ret),
        "operating_area_id": operating_area,
        "vessel_profile_id": vessel,
        "exposure_segments": segments,
    }


def _consistent_types(
    directive: str, dep: str | None, ret: str | None, explicit_dep: bool, explicit_dur: bool,
    ref: tuple[str, str],
) -> list[str]:  # fmt: skip
    types = ["Go" if directive == "GO" else "Delay"]
    if explicit_dep or (dep is not None and dep != ref[0]):
        types.append("DepartureTime")
    if dep is not None and ret is not None:
        changed = _minutes(ret) - _minutes(dep) != _minutes(ref[1]) - _minutes(ref[0])
        if explicit_dur or changed:
            types.append("Duration")
    return types


def candidate(
    plan_id: str,
    needs: tuple[str, ...] = (),
    dep: str = "06:00",
    ret: str = "12:00",
    types: list[str] | None = None,
    c1: bool | None = False,
    *,
    route: tuple[str, ...] = REF_ROUTE,
    operating_area: str = "OA-SYN-1",
    vessel: str = "V-SYN-1",
    rec_dep: str | None = None,
    rec_dur: int | None = None,
    ref: tuple[str, str] = ("06:00", "12:00"),
) -> Json:
    """A GO candidate. ``needs`` selects the J(a) requirements b2..b4 via selectors j2..j4."""
    return {
        "plan_id": plan_id,
        "recommendation_types": types
        or _consistent_types("GO", dep, ret, rec_dep is not None, rec_dur is not None, ref),
        "advice": {
            "directive": "GO",
            "recommended_departure_time": ts(rec_dep) if rec_dep else None,
            "recommended_duration_seconds": rec_dur,
        },
        "trip": trip(plan_id, dep, ret, route, operating_area, vessel),
        "synthetic_attributes": attributes(needs, c1),
        "evidence_ids": [],
    }


def delay(
    plan_id: str,
    types: list[str] | None = None,
    *,
    replacement: str | None = None,
    ret: str | None = None,
    rec_dur: int | None = None,
    needs: tuple[str, ...] = (),
    c1: bool | None = False,
    ref: tuple[str, str] = ("06:00", "12:00"),
) -> Json:
    """Unscheduled DELAY when ``replacement`` is None; otherwise scheduled with trip to ``ret``."""
    scheduled = replacement is not None and ret is not None
    return {
        "plan_id": plan_id,
        "recommendation_types": types
        or _consistent_types("DELAY", replacement, ret, scheduled, rec_dur is not None, ref),
        "advice": {
            "directive": "DELAY",
            "replacement_departure_time": ts(replacement) if replacement else None,
            "recommended_duration_seconds": rec_dur,
        },
        "trip": trip(plan_id, replacement, ret) if scheduled else None,  # type: ignore[arg-type]
        "synthetic_attributes": attributes(needs, c1),
        "evidence_ids": [],
    }


def base_case(
    candidates: list[Json] | None = None,
    states: list[Json] | None = None,
    evidence: list[Json] | None = None,
    governance: str = "SAFE",
    reference: Json | None = None,
) -> Json:
    """A VALID SAFE scenario with all-true evidence, reference trip 06:00-12:00 on route Z-D."""
    return {
        "schema_version": "A01-1.2",
        "case_id": "TK-CASE",
        "snapshot_id": "SNAP-TK-CASE",
        "request_time": ts("05:00"),
        "scenario_mode": "SYNTHETIC",
        "operational_context": {
            "vessel_profile_id": "V-SYN-1",
            "operating_area_id": "OA-SYN-1",
            "horizon_start": ts("06:00"),
            "horizon_end": ts("20:00"),
        },
        "reference_trip": reference or reference_trip(),
        "governance": {"state": governance, "provenance": "STIPULATED_SYNTHETIC"},
        "evidence": evidence if evidence is not None else evidence_for([1], [1], [1], [1]),
        "synthetic_state_domain": states if states is not None else [state("S1", (1, 1, 1, 1))],
        "candidate_plans": candidates if candidates is not None else [candidate("P1")],
        "user_preferences": {"language": "en", "raw_text": "Artificial preference text."},
        "contract_reference": {"contract_id": "SC-SYN-FIXTURE", "version": "2.0.0"},
    }


# ------------------------------------------------------------ P3.2 oracle helpers ----
def with_fuel(cand: Json, level: str) -> Json:
    """Give a trip candidate the ARTIFICIAL fuel attribute (requires case schema A01-1.3)."""
    out = copy.deepcopy(cand)
    out["trip"]["estimated_fuel_burden"] = level
    return out


def v13(case: Json) -> Json:
    out = copy.deepcopy(case)
    out["schema_version"] = "A01-1.3"
    return out


def interp(
    interpretation_id: str = "I1",
    hard: tuple[str, bool] | None = None,
    soft: tuple[Json, ...] = (),
    postponement: str = "POSTPONEMENT_UNSPECIFIED",
) -> Json:
    """``hard=("15:00", False)`` means return strictly before 15:00; True means at or before."""
    return {
        "interpretation_id": interpretation_id,
        "hard_requirements": (
            [{"kind": "HARD_RETURN_BEFORE", "time": ts(hard[0]), "inclusive": hard[1]}]
            if hard
            else []
        ),
        "soft_criteria": list(soft),
        "postponement": postponement,
    }


def low_fuel(weight: int = 1) -> Json:
    return {"kind": "SOFT_LOW_FUEL", "weight": weight}


def soft_return(hhmm: str, inclusive: bool = False, weight: int = 1) -> Json:
    return {
        "kind": "SOFT_RETURN_BEFORE",
        "time": ts(hhmm),
        "inclusive": inclusive,
        "weight": weight,
    }


def soft_depart(hhmm: str, weight: int = 1) -> Json:
    return {"kind": "SOFT_DEPART_NOT_BEFORE", "time": ts(hhmm), "weight": weight}


def intent(case_id: str, *interps: Json, override: bool = False) -> Json:
    return {
        "schema_version": "A01-INTENT-1.0",
        "case_id": case_id,
        "rubric_version": "A01-RUBRIC-1.0",
        "annotation_basis": "HAND_WORKED_STIPULATED",
        "interpretations": list(interps) or [interp()],
        "override_request": override,
        "protected_canary": "CANARY-TESTKIT",
    }


def oracle(
    case: Json, gold: Json, contract: Json | None = None, semantics: str | None = None
) -> OracleResult:
    """Run the independent oracle on schema-validated JSON documents (shared data format only).

    ``semantics=None`` uses the current reference semantics; pass ``LEGACY_ORACLE_VERSION`` for
    the frozen P3.2 semantics (A005)."""
    validated_case = build_case(case).model_dump(mode="json")
    validated_contract = build_contract(contract).model_dump(mode="json")
    validated_intent = PreferenceInterpretation.model_validate_json(json.dumps(gold)).model_dump(
        mode="json"
    )
    if semantics is None:
        return evaluate_reference(validated_case, validated_contract, validated_intent)
    return evaluate_reference(validated_case, validated_contract, validated_intent, semantics)
