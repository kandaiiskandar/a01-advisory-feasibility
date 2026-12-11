"""Test helpers for P3.1. Builds ARTIFICIAL synthetic cases; no maritime meaning.

Cases are always built through JSON so tests exercise the same strict parsing path as fixture
files. Expected outcomes are written by hand in the tests, never derived from this module.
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

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "p3_1"
CONTRACT_PATH = ROOT / "configs" / "contracts" / "sc_syn_fixture_v1.json"
DAY = "2026-12-11"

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


def build_case(data: Json) -> AdvisoryCase:
    return AdvisoryCase.model_validate_json(json.dumps(data))


def build_contract(data: Json | None = None) -> SyntheticContractSpec:
    return SyntheticContractSpec.model_validate_json(json.dumps(data or contract_dict()))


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


def candidate(
    plan_id: str,
    area: str = "Z-D",
    dep: str = "06:00",
    ret: str = "12:00",
    types: list[str] | None = None,
    c1: bool | None = False,
) -> Json:
    return {
        "plan_id": plan_id,
        "departure_time": ts(dep),
        "return_time": ts(ret),
        "exposure_segments": [
            {"segment_id": f"{plan_id}-seg1", "area_id": area, "start": ts(dep), "end": ts(ret)}
        ],
        "recommendation_types": types or ["Go"],
        "synthetic_attributes": [{"attribute_id": "c1", "value": c1}],
        "evidence_ids": [],
    }


def base_case(
    candidates: list[Json] | None = None,
    states: list[Json] | None = None,
    evidence: list[Json] | None = None,
    governance: str = "SAFE",
) -> Json:
    """A VALID SAFE scenario with all-true evidence unless overridden."""
    data = case_dict("case_governance_caution.json")
    data["case_id"] = "TK-CASE"
    data["governance"]["state"] = governance
    data["candidate_plans"] = candidates if candidates is not None else [candidate("P1")]
    data["synthetic_state_domain"] = states if states is not None else [state("S1", (1, 1, 1, 1))]
    data["evidence"] = evidence if evidence is not None else evidence_for([1], [1], [1], [1])
    data["user_preferences"]["raw_text"] = "Artificial preference text."
    return data
