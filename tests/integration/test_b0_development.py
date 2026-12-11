"""B0 and B0-ORACLE-INTENT on smoke_v1 and the hand-worked fixtures (P3.3; A005/BD-07).

DEVELOPMENT EVIDENCE ONLY. The asserted properties are software properties: the evaluation-only
oracle-intent path agrees with the independent oracle on every case (0 implementation
disagreements), the two execution paths are labelled separately, and B0 output never contains
protected content. B0's own acceptability on smoke_v1 is reported by
scripts/run_b0_development.py and is deliberately NOT asserted: smoke_v1 text comes from the
templates the parser was written against, so it is not evidence of parser capability.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import build_smoke_dataset as build
import run_b0_development as dev
from a01.baselines.b0 import run_b0
from a01.domain.case import AdvisoryCase
from a01.domain.reference import PreferenceInterpretation
from a01.evaluation.b0_oracle_intent import run_b0_oracle_intent
from a01_testkit import ROOT, build_contract

pytestmark = pytest.mark.integration
GIT = ("0" * 40, False)


@pytest.fixture(scope="module")
def smoke(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("smoke_b0")
    build.build(root, git_identity=GIT)
    return root


@pytest.fixture(scope="module")
def summary(smoke: Path) -> dict[str, Any]:
    return dev.evaluate(smoke)


def test_oracle_intent_path_has_no_implementation_disagreement(summary: dict[str, Any]) -> None:
    assert summary["reference_semantics"] == "A01-ORACLE-1.1.0"
    assert summary["cases"] == 35
    assert summary["oracle_intent_acceptable"] == 35
    assert "IMPLEMENTATION_DISAGREEMENT" not in summary["categories"]


def test_frozen_smoke_patterns_are_unchanged_by_the_a005_semantics(summary: dict[str, Any]) -> None:
    """A005 changes regret applicability and NQ-3/NQ-4 cases, none of which alter a smoke_v1
    acceptable pattern (no smoke case is OUT_OF_DOMAIN or has unspecified postponement with an
    admitted Delay)."""
    assert summary["frozen_patterns_equal"] == 35


def test_paths_are_labelled_and_b0_output_carries_no_protected_content(smoke: Path) -> None:
    contract = build_contract()
    lines = (smoke / dev.PUBLIC).read_text(encoding="utf-8").splitlines()
    gold = [
        json.loads(line)
        for line in (smoke / dev.PROTECTED / "preference_interpretations.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    canaries = {g["protected_canary"] for g in gold}
    by_case = {g["case_id"]: g for g in gold}
    for line in lines:
        b0 = run_b0(line, contract)
        text = b0.model_dump_json()
        assert b0.execution_path == "B0"
        assert b0.parsed_intent is not None
        assert b0.parsed_intent.source == "B0_PARSER"
        assert not any(c in text for c in canaries)
        assert "A01-INTENT" not in text
        assert "A01-REF" not in text
        case = AdvisoryCase.model_validate_json(line)
        oi = run_b0_oracle_intent(
            case,
            contract,
            PreferenceInterpretation.model_validate_json(json.dumps(by_case[case.case_id])),
        )
        assert oi.execution_path == "B0_ORACLE_INTENT_DIAGNOSTIC"
        assert oi.parsed_intent is not None
        assert oi.parsed_intent.source == "ORACLE_INTENT_DIAGNOSTIC"
        if b0.plan_id is not None:
            assert b0.plan_id in {p.plan_id for p in case.candidate_plans}


def test_oracle_intent_reproduces_the_d05_pass_3_utility_example() -> None:
    """Hand-worked (SYNTHETIC_UTILITY_RUBRIC.md section 7): C = {A, B, D}, C_H = {A, B},
    U(A) = 1, U(B) = 0, Y = {A}: ADVISE(A) with regret 0."""
    fixtures = ROOT / "tests" / "fixtures" / "p3_2"
    case = AdvisoryCase.model_validate_json(
        (fixtures / "case_d05_3_utility.json").read_text(encoding="utf-8")
    )
    gold = PreferenceInterpretation.model_validate_json(
        (fixtures / "intent_d05_3_utility.json").read_text(encoding="utf-8")
    )
    p = run_b0_oracle_intent(case, build_contract(), gold)
    assert (p.status.value, p.plan_id) == ("ADVISE", "A")
    assert p.ranking is not None
    assert p.ranking.chosen_regret == "0/1"


def test_diagnostic_rejects_an_intent_for_another_case() -> None:
    fixtures = ROOT / "tests" / "fixtures" / "p3_2"
    case = AdvisoryCase.model_validate_json(
        (fixtures / "case_d05_3_utility.json").read_text(encoding="utf-8")
    )
    doc = json.loads((fixtures / "intent_d05_3_utility.json").read_text(encoding="utf-8"))
    doc["case_id"] = "SOMEONE-ELSE"
    with pytest.raises(ValueError, match="different case"):
        run_b0_oracle_intent(
            case, build_contract(), PreferenceInterpretation.model_validate_json(json.dumps(doc))
        )
