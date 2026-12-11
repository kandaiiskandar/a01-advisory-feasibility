"""Historical research records stay byte-identical (A003; user instruction for P3.1-R1).

P3.1 fixtures, the v1 contract config, the P3.1 generated schemas and the reviewed reports and
amendments are frozen. Their SHA-256 hashes are pinned in
docs/implementation/HISTORICAL_ARTIFACTS.sha256 (a companion to MANIFEST.sha256, which covers the
V1.0 originals and is checked by scripts/verify_source_integrity.py).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS.sha256"


def _entries() -> list[tuple[str, str]]:
    out = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, path = line.split(maxsplit=1)
            out.append((digest, path.strip()))
    return out


def test_manifest_covers_every_historical_fixture_and_schema() -> None:
    paths = {p for _, p in _entries()}
    expected = {
        "configs/contracts/sc_syn_fixture_v1.json",
        *(f"tests/fixtures/p3_1/{f.name}" for f in (ROOT / "tests/fixtures/p3_1").glob("*.json")),
        *(f"schemas/history/p3_1/{f.name}" for f in (ROOT / "schemas/history/p3_1").glob("*.json")),
    }
    assert expected <= paths
    assert len(expected) == 10


@pytest.mark.parametrize(("digest", "path"), _entries(), ids=[p for _, p in _entries()])
def test_historical_artifact_is_unchanged(digest: str, path: str) -> None:
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


def test_historical_schemas_are_not_regenerated() -> None:
    """The exporter writes only to schemas/*.json; history/ is outside its output set."""
    current = {p.name for p in (ROOT / "schemas").glob("*.schema.json")}
    historical = {p.name for p in (ROOT / "schemas/history/p3_1").glob("*.schema.json")}
    assert current == historical  # same four artifact kinds, versioned separately
