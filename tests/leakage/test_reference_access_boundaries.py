"""LK02 (static part): solver-facing code has no path to protected references (A004/DS-07).

Static import analysis plus a check that no solver-facing source mentions the protected data
location. Runtime isolation (a solver process that cannot read data/protected_references/) is
NOT established here; REFERENCE_ISOLATION_DESIGN.md requires runtime access-denial testing
before any held-out evaluation.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from a01_testkit import ROOT

pytestmark = pytest.mark.leakage
SRC = ROOT / "src" / "a01"
SOLVER_FACING = sorted(
    p
    for p in [*(SRC / "domain").glob("*.py"), *(SRC / "contracts").glob("*.py")]
    if p.name not in {"administration.py", "annotations.py", "reference.py", "artifacts.py"}
)


def _imports(path: Path) -> set[str]:
    out: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
    return out


@pytest.mark.parametrize("path", SOLVER_FACING, ids=lambda p: p.name)
def test_solver_facing_code_cannot_import_references(path: Path) -> None:
    banned = (
        "reference_oracle",
        "a01.domain.reference",
        "a01.generators",
        "a01.domain.administration",
    )
    assert not [i for i in _imports(path) if i.startswith(banned)]


@pytest.mark.parametrize("path", SOLVER_FACING, ids=lambda p: p.name)
def test_solver_facing_code_never_names_the_protected_location(path: Path) -> None:
    assert "protected_references" not in path.read_text(encoding="utf-8")


def test_negative_control_detects_a_reference_import(tmp_path: Path) -> None:
    bad = tmp_path / "solver.py"
    bad.write_text("from reference_oracle.exhaustive import evaluate_reference\n", encoding="utf-8")
    assert "reference_oracle.exhaustive" in _imports(bad)
