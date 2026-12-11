"""T0-T3 on smoke_v1 and the hand-worked fixture with independent checks (P3.4; A006 s. 11-15).

DEVELOPMENT EVIDENCE ONLY (disposable smoke data; no model invoked). Asserted software
properties: every transformation succeeds deterministically with a stable original-case hash;
T2 and T3 list exactly the production effective admissible set and T3 the T2 set; compared with
the independent oracle (A01-ORACLE-1.1.0, evaluated after the transformations) there are no
false admissions or false restrictions for T2/T3; no preservation defect and no leakage problem
is found. These properties are structural; they do not establish solver sufficiency.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import build_smoke_dataset as build
import run_representations_development as dev

pytestmark = pytest.mark.integration
GIT = ("0" * 40, False)


@pytest.fixture(scope="module")
def summary(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    root = tmp_path_factory.mktemp("smoke_repr")
    build.build(root, git_identity=GIT)
    return dev.evaluate(root)


def test_all_cases_run_without_problems(summary: dict[str, Any]) -> None:
    assert summary["reference_semantics"] == "A01-ORACLE-1.1.0"
    assert summary["smoke_cases"] == 35
    assert summary["fixture_cases"] == 1
    assert summary["problems"] == 0
    assert summary["case_hash_stable"] == 36
    assert summary["t3_retains_t2"] == 36


@pytest.mark.parametrize("rid", ["T2", "T3"])
def test_masked_sets_equal_production_and_reference(summary: dict[str, Any], rid: str) -> None:
    s = summary["smoke"][rid]
    assert s["candidate_set_equals_production"] == 35
    assert s["false_admissions"] == 0
    assert s["false_restrictions"] == 0
    assert s["loss_of_representability"] == 0
    assert s["defects"] == {}
    assert s["leakage_problems"] == 0
    assert s["nondeterministic"] == 0


@pytest.mark.parametrize("rid", ["T0", "T1"])
def test_unmasked_representations_restrict_nothing(summary: dict[str, Any], rid: str) -> None:
    s = summary["smoke"][rid]
    assert s["false_restrictions"] == 0
    assert s["empty_sets"] == 0
    assert s["defects"] == {}
    assert s["leakage_problems"] == 0


def test_no_numeric_loss_where_none_is_defined(summary: dict[str, Any]) -> None:
    for case in summary["cases"]:
        for row in case["representations"].values():
            report = row["report"]
            statuses = {i["status"] for i in report["interpretations"]}
            if report["abstraction_loss"] is not None:
                assert len(report["interpretations"]) == 1
                assert statuses <= {"PRESERVED", "UTILITY_LOSS"}
            if "ORDINAL_NOT_NUMERIC" in statuses:
                assert report["abstraction_loss"] is None


def test_examples_are_written_without_protected_content(tmp_path: Path) -> None:
    written = dev.write_examples(tmp_path)
    assert len(written) == 4 * len(dev.EXAMPLE_FIXTURES)
    for path in written:
        text = path.read_text(encoding="utf-8")
        assert "CANARY" not in text
        assert "measurement" not in text
