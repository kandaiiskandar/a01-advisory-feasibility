"""Production evaluator versus the independent oracle (A004/DS-05), after the oracle was
validated on hand-worked fixtures (tests/regression/test_oracle_hand_worked.py).

Any discrepancy is reported with its field and both values; the test fails rather than adjusting
either side. A sensitivity check proves the comparison detects a deliberately wrong oracle.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import compare_production_oracle as audit_mod
import reference_oracle.contract_reference as oracle_contract

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def smoke(tmp_path_factory: pytest.TempPathFactory) -> Path:
    import build_smoke_dataset as build

    root = tmp_path_factory.mktemp("agree")
    build.build(root, git_identity=("2" * 40, False))
    return root / "data/synthetic/smoke_v1/cases.jsonl"


def test_production_agrees_with_oracle_on_fixtures_and_smoke(smoke: Path) -> None:
    report = audit_mod.audit(smoke)
    assert report["cases_compared"] == 6 + 35  # 5 R1 fixtures + 1 P3.2 fixture + smoke
    assert report["discrepancies"] == [], report["discrepancies"]


def test_comparison_detects_a_deliberately_wrong_oracle(
    smoke: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    wrong = {k: dict(v) for k, v in oracle_contract.GOVERNANCE_SCOPES.items()}
    wrong["C2"]["CAUTION"] = oracle_contract.FULL
    monkeypatch.setattr(oracle_contract, "GOVERNANCE_SCOPES", wrong)
    report = audit_mod.audit(smoke)
    assert report["discrepancies"]
    assert {d["field"].split(".")[-1] for d in report["discrepancies"]} >= {"scope_permitted"}
