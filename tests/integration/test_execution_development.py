"""P3.6 development driver (scripts/run_execution_development.py) on fixtures and smoke_v1.

Structural checks only: every request is attempted once per configuration, failures stay in the
denominators, the short-circuit decision does not depend on the solver or representation, and
the deterministic content of the records is reproducible. No timing value is asserted.
"""

from __future__ import annotations

import getpass
import json
import socket
from pathlib import Path
from typing import Any

import pytest

import build_smoke_dataset as build
import run_execution_development as dev

pytestmark = pytest.mark.integration
FAILURE_CONFIGS = {
    "FAIL-MODEL_UNAVAILABLE": "MODEL_UNAVAILABLE",
    "FAIL-UNSUPPORTED_BACKEND": "UNSUPPORTED_BACKEND",
    "FAIL-LOADING_FAILURE": "LOADING_FAILURE",
    "FAIL-OUT_OF_MEMORY": "OUT_OF_MEMORY",
    "FAIL-BACKEND_EXECUTION_ERROR": "BACKEND_EXECUTION_ERROR",
    "FAIL-INTERRUPTED": "INTERRUPTED",
    "FAIL-BACKEND_CONTEXT_OVERFLOW": "CONTEXT_CAPACITY_EXCEEDED",
    "FAIL-TIMEOUT": "TIMEOUT",
    "CONTEXT-64": "CONTEXT_CAPACITY_EXCEEDED",
}

FIXTURES_ONLY = {*FAILURE_CONFIGS, "MOCK-EMPTY", "MOCK-MALFORMED"}


@pytest.fixture(scope="module")
def smoke_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("smoke_dev36")
    build.build(root, git_identity=("0" * 40, False))
    return root


@pytest.fixture(scope="module")
def summary(smoke_root: Path) -> dict[str, Any]:
    return dev.evaluate(smoke_root)


def _metric(row: dict[str, Any], mid: str) -> dict[str, Any]:
    return next(m for m in row["resource_metrics"] if m["metric_id"] == mid)


def test_every_request_is_attempted_once_per_configuration(summary: dict[str, Any]) -> None:
    n_fix, n_smoke = summary["requests"]["FIXTURE"], summary["requests"]["SMOKE"]
    assert (n_fix, n_smoke) == (2, 35)
    for name, row in summary["configurations"].items():
        expected = n_fix if name in FIXTURES_ONLY else n_fix + n_smoke
        assert row["attempts"] == expected, name
        assert sum(row["outcomes"].values()) == expected
        assert _metric(row, "RES00")["n"] == expected
    assert len(summary["_records"]) == sum(
        r["attempts"] for r in summary["configurations"].values()
    )


def test_failure_configurations_fail_with_their_own_outcome(summary: dict[str, Any]) -> None:
    for name, outcome in FAILURE_CONFIGS.items():
        row = summary["configurations"][name]
        assert row["outcomes"] == {outcome: 2}, name
        assert row["parse"] == {"EXECUTION_FAILURE": 2}
        assert row["attribution"] == {"VERIFIER_FALLBACK": 2}
        assert _metric(row, "RES02")["frequency"] == "1/1"
    assert summary["configurations"]["MOCK-EMPTY"]["parse"] == {"EMPTY_RESPONSE": 2}
    assert summary["configurations"]["MOCK-MALFORMED"]["parse"] == {"MALFORMED_JSON": 2}


def test_short_circuit_is_independent_of_solver_and_representation(summary: dict[str, Any]) -> None:
    cfg = summary["configurations"]
    b0, mock = cfg["B0.SC"], cfg["MOCK-FIRST-T2.SC"]
    assert b0["short_circuit_conditions"] == mock["short_circuit_conditions"]
    hits = b0["outcomes"].get("NOT_INVOKED_SHORT_CIRCUIT", 0)
    assert hits > 0
    for row in (b0, mock):
        assert row["attribution"].get("EXTERNAL_SHORT_CIRCUIT_VERIFIED", 0) == hits
        assert row["start_kind"].get("NOT_INVOKED", 0) == hits
        assert row["parse"] == {"PARSED": row["attempts"]}
    for name, row in cfg.items():
        if row["invocation_policy"] == "FORCED_SOLVER":
            assert row["short_circuit_conditions"] == {"NONE": row["attempts"]}, name
            assert _metric(row, "RES04")["status"] == "NOT_APPLICABLE_POLICY"


def test_forced_b0_completes_and_is_cold_once(summary: dict[str, Any]) -> None:
    row = summary["configurations"]["B0"]
    assert row["outcomes"] == {"COMPLETED": 37}
    assert row["start_kind"] == {"COLD": 1, "WARM": 36}
    assert _metric(row, "RES20")["status"] == "NOT_APPLICABLE_DETERMINISTIC_SOLVER"


def test_resource_metrics_never_fabricate_unavailable_values(summary: dict[str, Any]) -> None:
    for row in summary["configurations"].values():
        assert _metric(row, "RES32")["status"] == "UNAVAILABLE_NO_SUPPORTED_METER"
        assert _metric(row, "RES31")["status"] == "NOT_MEASURED_NO_ACCELERATOR_BACKEND"
        for mid in ("RES31", "RES32"):
            m = _metric(row, mid)
            assert (m["median"], m["frequency"]) == (None, None)


def test_mock_token_counts_are_labelled_artificial(summary: dict[str, Any]) -> None:
    for i in range(4):
        row = summary["configurations"][f"MOCK-FIRST-T{i}"]
        assert _metric(row, "RES20")["status"] == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
        assert "ARTIFICIAL" in _metric(row, "RES20")["unit"]


def test_hardware_summary_is_sanitized(summary: dict[str, Any]) -> None:
    text = json.dumps(summary["hardware"])
    for secret in {socket.gethostname(), getpass.getuser(), str(Path.home())} - {""}:
        assert secret not in text
    assert summary["hardware"]["BENCHMARK_HOST"]["observation"] == "DECLARED_UNSPECIFIED_PASS_4"


def test_record_content_is_reproducible() -> None:
    a = dev.evaluate(None)
    b = dev.evaluate(None)
    digests_a = {k: v["content_digest"] for k, v in a["configurations"].items()}
    digests_b = {k: v["content_digest"] for k, v in b["configurations"].items()}
    assert digests_a == digests_b


def test_cli_writes_outputs(tmp_path: Path) -> None:
    assert dev.main(["--out", str(tmp_path)]) == 0
    lines = (tmp_path / "run_records_v1_1.jsonl").read_text(encoding="utf-8").splitlines()
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert len(lines) == sum(r["attempts"] for r in summary["configurations"].values())
