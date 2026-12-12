"""Module boundaries (plan section 1; A001/DR-004, DR-005) checked by static AST inspection.

* solver-facing domain modules and the contract evaluator never import administrative or
  protected-annotation modules;
* contract code never reads the system clock (injected clock only);
* no module imports later-phase packages (baselines, representations, verification, ...);
* P3.2 (A004/DS-05, DS-07): the deployable ``a01`` package never imports the independent
  ``reference_oracle``; the oracle imports NO ``a01`` module at all; generators import only
  ``a01.domain`` and ``a01.generators`` (never ``a01.contracts``); solver-facing modules and the
  contract evaluator never import the protected reference schemas or the generators.
* P3.3 (A005/BD-06): the deployable baseline ``a01.baselines`` imports only allowlisted
  solver-facing modules (tests/leakage/test_b0_isolation.py); ``a01.evaluation`` is imported
  by no ``a01`` module except ``a01.evaluation`` itself (the B0-ORACLE-INTENT diagnostic is
  evaluation-only).
* P3.4 (A006 section 14): ``a01.representations`` is now implemented and is no longer a
  later-phase package; its own import allowlist is checked in
  tests/leakage/test_representation_isolation.py. ``a01.evaluation`` may import it.
* P3.5 (A007 section 9): ``a01.verification`` is now implemented and is no longer a later-phase
  package; its allowlist (no protected, administrative, generator, evaluation or oracle import;
  only ``b0_adapter`` reads the B0 output schema) is in
  tests/leakage/test_verification_isolation.py. Only ``a01.evaluation`` may import both
  ``a01.verification`` and the protected reference schemas.
* P3.6 (A008 s.5, s.16): ``a01.adapters`` is now implemented and is no longer a later-phase
  package. Adapters receive public solver input only: they never import the verifier, the
  evaluation package, protected or administrative modules, generators or the oracle (allowlist
  in tests/leakage/test_adapter_isolation.py). Only ``a01.adapters`` itself and the
  orchestrator ``a01.verification.execution`` import ``a01.adapters``.
These are static checks. They do NOT establish runtime isolation (A004/DS-07).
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
PROTECTED = {
    "a01.domain.administration",
    "a01.domain.annotations",
    "a01.domain.reference",
    "a01.generators",
}
ORACLE = ROOT / "reference_oracle"
GENERATORS = sorted((SRC / "generators").glob("*.py"))
LATER_PHASES = {
    "a01.evaluation",
    "a01.experiments",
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
    # P3.7: a01.experiments is the top orchestration layer; it alone may import evaluation
    # (after finalization) and nothing imports it.
    if path.parent.name == "experiments":
        later: set[str] = set()
    elif path.parent.name == "evaluation":
        later = LATER_PHASES - {"a01.evaluation"}
    else:
        later = LATER_PHASES
    assert _matches(_imports(path), later) == set()


@pytest.mark.parametrize("path", sorted(SRC.rglob("*.py")), ids=lambda p: str(p.relative_to(SRC)))
def test_deployable_package_never_imports_the_oracle(path: Path) -> None:
    assert _matches(_imports(path), {"reference_oracle"}) == set()


@pytest.mark.parametrize("path", sorted(ORACLE.glob("*.py")), ids=lambda p: p.name)
def test_oracle_imports_no_a01_module(path: Path) -> None:
    """Stricter than A004/DS-05 (which allows shared schemas): the oracle reads JSON only."""
    assert _matches(_imports(path), {"a01"}) == set()


def test_oracle_package_is_not_empty() -> None:
    assert len(sorted(ORACLE.glob("*.py"))) >= 6


@pytest.mark.parametrize("path", GENERATORS, ids=lambda p: p.name)
def test_generators_import_only_domain_and_generators(path: Path) -> None:
    a01_imports = {i for i in _imports(path) if i == "a01" or i.startswith("a01.")}
    allowed = {"a01.domain", "a01.generators"}
    assert {i for i in a01_imports if not _matches({i}, allowed)} == set()
    assert _matches(_imports(path), {"reference_oracle", "a01.contracts"}) == set()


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


@pytest.mark.parametrize("path", sorted(SRC.rglob("*.py")), ids=lambda p: str(p.relative_to(SRC)))
def test_only_evaluation_imports_the_verifier(path: Path) -> None:
    """P3.5: solver-facing code (domain, contracts, baselines, representations, generators)
    never imports the verifier; only verification itself and evaluation do."""
    if path.parent.name in {"verification", "evaluation"}:
        return
    # P3.7: the orchestration layer may finalize records; the sandboxed worker may not.
    if path.parent.name == "experiments" and path.name != "worker_main.py":
        return
    assert _matches(_imports(path), {"a01.verification"}) == set()


@pytest.mark.parametrize("path", sorted(SRC.rglob("*.py")), ids=lambda p: str(p.relative_to(SRC)))
def test_only_the_orchestrator_imports_the_adapters(path: Path) -> None:
    """P3.6: adapters are driven only by ``a01.verification.execution``; P3.7 adds the
    isolated worker (``a01.experiments``), whose worker code runs inside the sandbox."""
    if path.parent.name in ("adapters", "experiments") or path.relative_to(SRC).as_posix() == (
        "verification/execution.py"
    ):
        return
    assert _matches(_imports(path), {"a01.adapters"}) == set()


def test_boundary_checker_detects_a_violation(tmp_path: Path) -> None:
    """Negative control for the AST checks above."""
    bad = tmp_path / "bad.py"
    bad.write_text(
        "from a01.domain.annotations import AdmissibilityAnnotation\n"
        "from a01.domain.reference import ReferenceRecord\n"
        "import a01.adapters.model\nimport reference_oracle.exhaustive\n"
        "from datetime import datetime\nx = datetime.now()\n",
        encoding="utf-8",
    )
    imported = _imports(bad)
    assert _matches(imported, PROTECTED) == {
        "a01.domain.annotations",
        "a01.domain.annotations.AdmissibilityAnnotation",
        "a01.domain.reference",
        "a01.domain.reference.ReferenceRecord",
    }
    assert _matches(imported, {"a01.adapters"})
    assert _matches(imported, {"reference_oracle"})
    assert _matches(imported, {"a01"})
    assert _clock_violations(bad) == ["datetime.now()"]
