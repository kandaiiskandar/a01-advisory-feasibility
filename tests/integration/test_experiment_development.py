"""P3.7 development driver on the hand-worked fixtures (smoke data is exercised in the
verification log 16). Development evidence only; B0 and scripted mocks, no model."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import run_experiment_development as dev

pytestmark = pytest.mark.integration


def test_fixture_run_is_reproducible_and_evaluated_after_finalization(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert dev.main(["--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "content hashes identical across runs: True" in out
    assert "resume executed=0" in out
    for run in ("run1", "run2"):
        ev = json.loads((tmp_path / run / "evaluation_manifest.json").read_text())
        assert ev["audit_trail"][1]["event"] == "ARTIFACTS_VERIFIED"
        assert ev["audit_trail"][-1]["event"] == "NO_BACK_FLOW_CONFIRMED"
