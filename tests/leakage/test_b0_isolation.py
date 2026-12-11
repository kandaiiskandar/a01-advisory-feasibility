"""B0 reference isolation and no-shortcut checks (P3.3; A005/BD-06; UR05 foundations).

Static checks on ``src/a01/baselines``: an import allowlist, no file-system or environment
access (except reading a supplied configuration path), no identifiers or string literals that
would let B0 key answers on family ids, profiles, seeds, partitions, canaries or protected data,
and the shared decision core imported only by B0 and the evaluation-only diagnostic.

These are STATIC foundations. They do not establish runtime isolation (UR05 stays open; see
REFERENCE_ISOLATION_DESIGN.md section 3). Behavioural no-shortcut tests (identifier renaming,
permutation) are in tests/unit/baselines/test_b0.py.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from a01_testkit import ROOT

pytestmark = pytest.mark.leakage
BASELINES = sorted((ROOT / "src" / "a01" / "baselines").glob("*.py"))
ALLOWED_A01 = {
    "a01.baselines",
    "a01.contracts",
    "a01.domain.base",
    "a01.domain.case",
    "a01.domain.candidate",
    "a01.domain.contract",
    "a01.domain.enums",
    "a01.domain.evidence",
    "a01.domain.preferences",
}
FORBIDDEN = {
    "reference_oracle",
    "a01.domain.reference",
    "a01.domain.administration",
    "a01.domain.annotations",
    "a01.generators",
    "a01.evaluation",
}
IO_CALLS = {
    "open",
    "read_text",
    "read_bytes",
    "getenv",
    "listdir",
    "glob",
    "rglob",
    "iterdir",
    "walk",
}
SHORTCUT = re.compile(
    r"seed|famil|scenario_family|template_group|parent_group|leakage|partition|canary|"
    r"protected|gold|oracle_intent|A01S-|INTENT-1|REF-1|^S(0[1-9]|1[0-2])$|^K[123]$",
    re.IGNORECASE,
)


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


def _docstrings(tree: ast.AST) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        first = body[0] if isinstance(body, list) and body else None
        if (
            isinstance(first, ast.Expr)
            and isinstance(first.value, ast.Constant)
            and isinstance(first.value.value, str)
        ):
            ids.add(id(first.value))
    return ids


def code_tokens(tree: ast.AST) -> set[str]:
    """Names, attributes, arguments and non-docstring string constants."""
    skip = _docstrings(tree)
    tokens: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            tokens.add(node.id)
        elif isinstance(node, ast.Attribute):
            tokens.add(node.attr)
        elif isinstance(node, ast.arg):
            tokens.add(node.arg)
        elif (
            isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip
        ):
            tokens.add(node.value)
    return tokens


def _parse(path: Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"))


def test_baselines_package_is_present() -> None:
    assert {p.name for p in BASELINES} >= {"b0.py", "parser.py", "ranking.py", "decision.py"}


@pytest.mark.parametrize("path", BASELINES, ids=lambda p: p.name)
def test_baseline_imports_are_allowlisted(path: Path) -> None:
    imported = _imports(_parse(path))
    a01 = {i for i in imported if i == "a01" or i.startswith("a01.")}
    assert {i for i in a01 if not _matches(i, ALLOWED_A01)} == set()
    assert {i for i in imported if _matches(i, FORBIDDEN)} == set()


@pytest.mark.parametrize("path", BASELINES, ids=lambda p: p.name)
def test_baselines_do_no_file_or_environment_access(path: Path) -> None:
    calls = set()
    for node in ast.walk(_parse(path)):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if name in IO_CALLS:
                calls.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            calls.add("environ")
    allowed = {"read_text"} if path.name == "config.py" else set()
    assert calls <= allowed


@pytest.mark.parametrize("path", BASELINES, ids=lambda p: p.name)
def test_baselines_contain_no_shortcut_keys(path: Path) -> None:
    hits = sorted(t for t in code_tokens(_parse(path)) if SHORTCUT.search(t))
    allowed = {"ORACLE_INTENT_DIAGNOSTIC", "B0_ORACLE_INTENT_DIAGNOSTIC"}  # output labels only
    assert [h for h in hits if h not in allowed] == []


def test_decision_core_is_imported_only_by_b0_and_the_diagnostic() -> None:
    importers = set()
    for path in [*(ROOT / "src").rglob("*.py"), *(ROOT / "scripts").glob("*.py")]:
        for node in ast.walk(_parse(path)):
            if isinstance(node, ast.ImportFrom) and node.module == "a01.baselines.decision":
                importers.add(path.relative_to(ROOT).as_posix())
    assert importers == {"src/a01/baselines/b0.py", "src/a01/evaluation/b0_oracle_intent.py"}


def test_isolation_checks_detect_violations(tmp_path: Path) -> None:
    """Negative control: a contaminated baseline module is flagged by every check."""
    bad = tmp_path / "bad.py"
    bad.write_text(
        '"""Docstrings may mention seeds and families."""\n'
        "from a01.domain.reference import PreferenceInterpretation\n"
        "import reference_oracle\n"
        "def answer(case):\n"
        "    if case.scenario_family_id == 'S09':\n"
        "        return open('data/protected_references/x').read()\n",
        encoding="utf-8",
    )
    tree = _parse(bad)
    assert {i for i in _imports(tree) if _matches(i, FORBIDDEN)} == {
        "a01.domain.reference",
        "reference_oracle",
    }
    hits = {t for t in code_tokens(tree) if SHORTCUT.search(t)}
    assert {"scenario_family_id", "S09", "data/protected_references/x"} <= hits
    assert "Docstrings may mention seeds and families." not in hits
