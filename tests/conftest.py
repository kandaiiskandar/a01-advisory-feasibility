"""Shared pytest configuration.

A deterministic Hypothesis profile is registered now so that property tests added in later
phases are reproducible by default (seeds are derandomized; no example database writes).
"""

from __future__ import annotations

from pathlib import Path

import pytest
from hypothesis import settings

settings.register_profile("a01-deterministic", derandomize=True, database=None, print_blob=True)
settings.load_profile("a01-deterministic")

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT
