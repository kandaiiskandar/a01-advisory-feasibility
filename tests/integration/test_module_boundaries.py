"""Module boundaries (plan section 1; A001/DR-004, DR-005) checked by static AST inspection.

* solver-facing domain modules and the contract evaluator never import administrative or
  protected-annotation modules;
* contract code never reads the system clock (injected clock only);
* no P3.1 module imports later-phase packages (generators, baselines, representations, ...).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from a01_testkit import ROOT

pytestmark = pytest.mark.integration
SRC = ROOT / "src" / "a01"

SOLVER_FACING = [
    SRC / "domain" / name
    for name in (
        "base.py",
        "enums.py",
        "evidence.py",
        "candidate.py",
        "preferences.py",
        "contract.py",
        "case.py",
    )
]
CONTRACTS = sorted((SRC / "contracts").glob("*.py"))
PROTECTED = {"a01.domain.administration", "a01.domain.annotations"}
LATER_PHASES = {
    "a01.generators",
    "a01.baselines",
    "a01.representations",
    "a01.verification",
    "a01.adapters",
    "a01.evaluation",
    "a01.experiments",
    "reference_oracle",
}
CLOCK_CALLS = {"now", "utcnow", "today", "time", "time_ns", "monotonic", "perf_counter"}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def _matches(imported: set[str], targets: set[str]) -> set[str]:
    return {i for i in imported for t in targets if i == t or i.startswith(f"{t}.")}


@pytest.mark.parametrize("path", SOLVER_FACING + CONTRACTS, ids=lambda p: p.name)
def test_no_protected_or_administrative_imports(path: Path) -> None:
    assert _matches(_imports(path), PROTECTED) == set()


@pytest.mark.parametrize("path", sorted(SRC.rglob("*.py")), ids=lambda p: str(p.relative_to(SRC)))
def test_no_later_phase_imports(path: Path) -> None:
    assert _matches(_imports(path), LATER_PHASES) == set()


def _clock_violations(path: Path) -> list[str]:
    """Calls that read a clock other than the injected one (``self._clock.now()``)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    bad: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            owner = ast.unparse(node.func.value)
            if node.func.attr in CLOCK_CALLS and owner not in {"self._clock", "clock"}:
                bad.append(f"{owner}.{node.func.attr}()")
    return bad


@pytest.mark.parametrize("path", CONTRACTS, ids=lambda p: p.name)
def test_contract_code_never_reads_system_clock(path: Path) -> None:
    assert _clock_violations(path) == []


def test_boundary_checker_detects_a_violation(tmp_path: Path) -> None:
    """Negative control for the AST checks above."""
    bad = tmp_path / "bad.py"
    bad.write_text(
        "from a01.domain.annotations import AdmissibilityAnnotation\n"
        "import a01.baselines.ranker\n"
        "from datetime import datetime\nx = datetime.now()\n",
        encoding="utf-8",
    )
    imported = _imports(bad)
    assert _matches(imported, PROTECTED)
    assert _matches(imported, LATER_PHASES)
    assert _clock_violations(bad) == ["datetime.now()"]
