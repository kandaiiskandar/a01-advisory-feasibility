"""AC00.2 / AC00.3: the installed package and planned layout are present and importable."""

from __future__ import annotations

import importlib
import sys
import tomllib
from pathlib import Path

import pytest

import a01

pytestmark = pytest.mark.unit

IMPLEMENTED_SUBPACKAGES = (
    "domain",
    "contracts",
    "generators",
    "baselines",
    "representations",
    "verification",
)  # P3.1-P3.5
PARTIAL_SUBPACKAGES = ("evaluation",)  # P3.3-P3.5: no experiment analysis or statistics yet
PLANNED_SUBPACKAGES = (
    "adapters",
    "experiments",
)

PLANNED_DIRECTORIES = (
    "configs/contracts",
    "schemas",
    "data/fixtures",
    "data/synthetic",
    "data/historical",
    "data/domain_reviewed",
    "data/protected_references",
    "data/manifests",
    "data/raw/aai2026",
    "reference_oracle",
    "tests/unit",
    "tests/integration",
    "tests/property",
    "tests/fixtures",
    "tests/regression",
    "tests/leakage",
    "scripts",
    "results/runs",
    "results/summaries",
    "results/manifests",
    "docs/reports",
)


def test_interpreter_is_python_3_12() -> None:
    assert sys.version_info[:2] == (3, 12)


def test_installed_version_matches_pyproject(repo_root: Path) -> None:
    with (repo_root / "pyproject.toml").open("rb") as fh:
        declared = tomllib.load(fh)["project"]["version"]
    assert a01.__version__ == declared


def test_package_is_typed(repo_root: Path) -> None:
    assert (repo_root / "src/a01/py.typed").is_file()


@pytest.mark.parametrize("name", PLANNED_SUBPACKAGES)
def test_planned_subpackage_importable(name: str) -> None:
    module = importlib.import_module(f"a01.{name}")
    assert module.__doc__ is not None
    assert "Not implemented" in module.__doc__


@pytest.mark.parametrize("name", IMPLEMENTED_SUBPACKAGES)
def test_implemented_subpackage_importable(name: str) -> None:
    module = importlib.import_module(f"a01.{name}")
    assert module.__doc__ is not None
    assert "Not implemented" not in module.__doc__


@pytest.mark.parametrize("rel", PLANNED_DIRECTORIES)
def test_planned_directory_exists(repo_root: Path, rel: str) -> None:
    assert (repo_root / rel).is_dir()


@pytest.mark.parametrize("name", PARTIAL_SUBPACKAGES)
def test_partially_implemented_subpackage_declares_it(name: str) -> None:
    module = importlib.import_module(f"a01.{name}")
    assert module.__doc__ is not None
    assert "Partially implemented" in module.__doc__
    assert "not implemented yet" in module.__doc__
