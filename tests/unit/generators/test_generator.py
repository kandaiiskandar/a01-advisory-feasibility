"""Generator determinism, structure and independently verified invariants (A004; P3.2c)."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest

from a01.domain.case import AdvisoryCase
from a01.generators.profiles import FAMILIES, GOVERNANCE, INCOMPATIBLE, PROFILE_IDS, PROFILES
from a01.generators.synthetic import GenerationInfeasibleError, cell_seed, generate_case
from a01_testkit import contract_dict
from reference_oracle.exhaustive import OracleResult, evaluate_reference
from reference_oracle.family_invariants import check_family

pytestmark = pytest.mark.unit
SEED = 20261211
CELLS = [(f, k) for f in FAMILIES for k in PROFILE_IDS if (f, k) not in INCOMPATIBLE]


def _trips(case: dict) -> Iterator[dict]:  # type: ignore[type-arg]
    return (c["trip"] for c in case["candidate_plans"] if c["trip"] is not None)


def test_compatibility_register_has_exactly_the_source_incompatibility() -> None:
    assert set(INCOMPATIBLE) == {("S08", "K1")}
    assert len(CELLS) == 35
    assert set(GOVERNANCE) == {(f, k) for f in FAMILIES for k in PROFILE_IDS}


def test_incompatible_cell_is_refused_not_forced() -> None:
    with pytest.raises(GenerationInfeasibleError, match="INCOMPATIBLE_CELL"):
        generate_case("S08", "K1", SEED, 0)


@pytest.mark.parametrize(("family", "profile"), CELLS)
def test_generation_is_deterministic(family: str, profile: str) -> None:
    a = generate_case(family, profile, SEED, 0)
    b = generate_case(family, profile, SEED, 0)
    assert json.dumps(a.case, sort_keys=True) == json.dumps(b.case, sort_keys=True)
    assert a.intent == b.intent
    assert a.seed == b.seed == cell_seed(SEED, family, profile, 0)


def test_attempts_and_master_seeds_change_the_draw() -> None:
    a = generate_case("S01", "K2", SEED, 0)
    assert generate_case("S01", "K2", SEED, 1).case["case_id"] != a.case["case_id"]
    assert generate_case("S01", "K2", SEED + 1, 0).case["case_id"] != a.case["case_id"]


@pytest.mark.parametrize(("family", "profile"), CELLS)
def test_family_invariant_verified_by_the_independent_oracle(family: str, profile: str) -> None:
    g = generate_case(family, profile, SEED, 0)
    result = evaluate_reference(g.case, contract_dict(), g.intent)
    ok, detail = check_family(family, result, g.case, g.intent)
    assert ok, detail
    assert result.outputs.pattern_status == "DEFINED"
    assert g.case["governance"]["state"] == GOVERNANCE[(family, profile)]


@pytest.mark.parametrize(("family", "profile"), CELLS)
def test_structural_dataset_rules(family: str, profile: str) -> None:
    g = generate_case(family, profile, SEED, 0)
    case = g.case
    AdvisoryCase.model_validate_json(json.dumps(case))
    assert case["schema_version"] == "A01-1.3"
    assert len(case["candidate_plans"]) == PROFILES[profile].candidates
    for trip in _trips(case):  # A004/DS-01: one continuous segment, departure to return
        (seg,) = trip["exposure_segments"]
        assert (seg["start"], seg["end"]) == (trip["departure_time"], trip["return_time"])
        assert trip["estimated_fuel_burden"] in {"LOW", "MEDIUM", "HIGH"}
    assert all(r["issued_at"] <= case["request_time"] for r in case["evidence"])
    assert re.fullmatch(r"A01S-[0-9a-f]{12}", case["case_id"])
    assert all(re.fullmatch(r"P-[0-9a-f]{6}", c["plan_id"]) for c in case["candidate_plans"])
    assert g.intent["case_id"] == case["case_id"]


def test_unspecified_postponement_is_never_generated_with_a_delay() -> None:
    """A004 NQ-3 is open: mixed cases always carry an explicit postponement label."""
    for family, profile in CELLS:
        g = generate_case(family, profile, SEED, 0)
        has_delay = any(c["trip"] is None for c in g.case["candidate_plans"])
        labels = {i["postponement"] for i in g.intent["interpretations"]}
        if has_delay:
            assert "POSTPONEMENT_UNSPECIFIED" not in labels


def test_ordinal_go_versus_delay_cells_exist() -> None:
    mixed = [
        (f, k)
        for f, k in CELLS
        if any(c["trip"] is None for c in generate_case(f, k, SEED, 0).case["candidate_plans"])
    ]
    assert mixed == [("S08", "K3"), ("S10", "K3"), ("S11", "K3"), ("S12", "K3")]


def test_bounded_regeneration_logs_rejections(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A failing invariant is retried at most max_attempts times and every attempt is logged."""
    import build_smoke_dataset as build

    def picky(
        family: str, result: OracleResult, case: Mapping[str, Any], intent: Mapping[str, Any]
    ) -> tuple[bool, str]:
        if family == "S01":
            return False, "forced rejection (test)"
        return check_family(family, result, case, intent)

    monkeypatch.setattr(build, "check_family", picky)
    summary = build.build(tmp_path, git_identity=("0" * 40, True))
    s01 = [c for c in summary["cells"] if c["scenario_family_id"] == "S01"]
    assert all(c["status"] == "FAILED_AFTER_MAX_ATTEMPTS" and c["attempts"] == 8 for c in s01)
    assert summary["rejected_attempts"] == 24
    assert summary["cases"] == 32
    log = (tmp_path / "data/administrative/smoke_v1/generation_log.jsonl").read_text().splitlines()
    assert sum("forced rejection" in line for line in log) == 24
