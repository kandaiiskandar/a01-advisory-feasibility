"""Verification-side isolation (P3.5; A007 s. 9; LK01, LK05, LK08).

Static checks on ``src/a01/verification`` (import allowlist, no file/environment access, no
protected identifiers) plus runtime negative controls: protected references are not an input to
verification, and contaminated solver text never reaches the delivered output.

These are STATIC and in-process checks. They do not establish runtime isolation (UR05 remains
mandatory before any held-out or experimental use).
"""

from __future__ import annotations

import ast
import inspect
import json
import re
from pathlib import Path

import pytest

from a01.verification import pipeline, verifier
from a01_testkit import ROOT
from verification_kit import caution_case, check, parsed

pytestmark = pytest.mark.leakage
VERIFICATION = sorted((ROOT / "src" / "a01" / "verification").glob("*.py"))
ALLOWED_A01 = {
    "a01.verification",
    "a01.contracts",
    "a01.representations.base",
    "a01.domain.base",
    "a01.domain.case",
    "a01.domain.candidate",
    "a01.domain.contract",
    "a01.domain.enums",
}
B0_ONLY = {"a01.baselines.proposal"}  # the adapter reads B0's native output schema only
EXECUTION_ONLY = {"a01.adapters"}  # P3.6 (A008 s.5): only the orchestrator drives adapters
FORBIDDEN = {
    "reference_oracle",
    "a01.domain.reference",
    "a01.domain.administration",
    "a01.domain.annotations",
    "a01.generators",
    "a01.evaluation",
    "a01.experiments",
}
IO_CALLS = {"open", "read_text", "read_bytes", "getenv", "listdir", "glob", "rglob", "iterdir",
            "walk", "write_text", "write_bytes"}  # fmt: skip
SHORTCUT = re.compile(
    r"seed|famil|template_group|parent_group|partition|canary|gold|oracle|expected_|"
    r"reference_utility|acceptable_pattern|useful_ids|hard_eligible|A01S-|"
    r"^S(0[1-9]|1[0-2])$|^K[123]$",
    re.IGNORECASE,
)


def _parse(path: Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"))


def _imports(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def _matches(name: str, targets: set[str]) -> bool:
    return any(name == t or name.startswith(f"{t}.") for t in targets)


def _tokens(tree: ast.AST) -> set[str]:
    docstrings: set[int] = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        first = body[0] if isinstance(body, list) and body else None
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            docstrings.add(id(first.value))
    tokens: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            tokens.add(node.id)
        elif isinstance(node, ast.Attribute):
            tokens.add(node.attr)
        elif isinstance(node, ast.arg):
            tokens.add(node.arg)
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in docstrings
        ):
            tokens.add(node.value)
    return tokens


def test_verification_package_is_present() -> None:
    assert {p.name for p in VERIFICATION} >= {
        "proposal.py", "binding.py", "reason_codes.py", "rendering.py", "records.py",
        "verifier.py", "b0_adapter.py", "pipeline.py", "execution.py",
    }  # fmt: skip


@pytest.mark.parametrize("path", VERIFICATION, ids=lambda p: p.name)
def test_verification_imports_are_allowlisted(path: Path) -> None:
    imported = _imports(_parse(path))
    allowed = ALLOWED_A01 | (B0_ONLY if path.name == "b0_adapter.py" else set())
    allowed |= EXECUTION_ONLY if path.name == "execution.py" else set()
    a01 = {i for i in imported if i == "a01" or i.startswith("a01.")}
    assert {i for i in a01 if not _matches(i, allowed)} == set()
    assert {i for i in imported if _matches(i, FORBIDDEN)} == set()
    if path.name != "execution.py":  # verifier, renderer, binding, parser never see adapters
        assert {i for i in imported if _matches(i, EXECUTION_ONLY)} == set()


@pytest.mark.parametrize("path", VERIFICATION, ids=lambda p: p.name)
def test_verification_does_no_file_or_environment_access(path: Path) -> None:
    calls = set()
    for node in ast.walk(_parse(path)):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if name in IO_CALLS:
                calls.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            calls.add("environ")
    assert calls == set()


@pytest.mark.parametrize("path", VERIFICATION, ids=lambda p: p.name)
def test_verification_contains_no_protected_identifiers(path: Path) -> None:
    assert sorted(t for t in _tokens(_parse(path)) if SHORTCUT.search(t)) == []


def test_static_checker_negative_control(tmp_path: Path) -> None:
    bad = tmp_path / "bad.py"
    bad.write_text(
        "from reference_oracle.exhaustive import evaluate_reference\n"
        "from a01.evaluation.scoring import score_run\n"
        "from a01.baselines.b0 import run_b0\n"
        "import os\nx = os.environ\nuseful_ids = open('p').read()\n",
        encoding="utf-8",
    )
    tree = _parse(bad)
    imported = _imports(tree)
    assert {i for i in imported if _matches(i, FORBIDDEN)} == {
        "reference_oracle.exhaustive",
        "a01.evaluation.scoring",
    }
    assert "a01.baselines.b0" not in {i for i in imported if _matches(i, ALLOWED_A01 | B0_ONLY)}
    assert any(SHORTCUT.search(t) for t in _tokens(tree))


def test_no_reference_parameter_exists_in_verification_entry_points() -> None:
    for fn in (verifier.verify, pipeline.execute_run):
        params = set(inspect.signature(fn).parameters)
        assert not {p for p in params if SHORTCUT.search(p) or "reference" in p}


def test_protected_canary_in_solver_text_never_reaches_delivery() -> None:
    canary = "CANARY-FIXTURE-P3-5-CAUTION"
    v = check(
        caution_case(),
        parsed(status="ADVISE", plan_id="G1", explanation=f"useful per {canary}",
               reason_codes=["CANARY_FIXTURE_P3_5", "USEFUL_PLAN_SELECTED"],
               evidence_refs=[canary]),
    )  # fmt: skip
    delivered = json.dumps(v.delivered.model_dump(mode="json"))
    assert canary not in delivered
    assert "CANARY_FIXTURE" not in delivered
    assert v.delivered.explanation_withheld is True


def test_contaminated_case_field_is_rejected_by_the_case_schema() -> None:
    """A protected field injected into the public case is refused before any verification."""
    from pydantic import ValidationError

    from a01.domain.case import AdvisoryCase

    doc = caution_case().model_dump(mode="json")
    doc["acceptable_patterns"] = ["ADVISE:G1"]
    with pytest.raises(ValidationError):
        AdvisoryCase.model_validate_json(json.dumps(doc))
