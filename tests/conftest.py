"""Shared pytest configuration.

A deterministic Hypothesis profile makes property tests reproducible by default: seeds are
derandomized, no example database is written, and there is no wall-clock deadline, so results
never depend on machine speed.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from hypothesis import settings

settings.register_profile(
    "a01-deterministic", derandomize=True, database=None, print_blob=True, deadline=None
)
# Opt-in larger budget for occasional deeper runs: pytest --hypothesis-profile=a01-thorough
settings.register_profile(
    "a01-thorough", parent=settings.get_profile("a01-deterministic"), max_examples=2000
)
settings.load_profile("a01-deterministic")

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT
