"""Historical research records stay byte-identical (A003; user instruction for P3.1-R1).

P3.1 fixtures, the v1 contract config, the P3.1 generated schemas and the reviewed reports and
amendments are frozen. Their SHA-256 hashes are pinned in
docs/implementation/HISTORICAL_ARTIFACTS.sha256 (a companion to MANIFEST.sha256, which covers the
V1.0 originals and is checked by scripts/verify_source_integrity.py).

P3.2 (A004) additionally freezes the P3.1-R1 records (v2 contract, R1 fixtures, R1 schemas,
Amendment 003, R1 report) in the companion HISTORICAL_ARTIFACTS_P3_1_R1.sha256. The P3.1 manifest
itself is unchanged.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS.sha256"
R1_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_1_R1.sha256"


def _entries(manifest: Path = MANIFEST) -> list[tuple[str, str]]:
    out = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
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


def test_r1_manifest_covers_r1_contract_fixtures_and_schemas() -> None:
    paths = {p for _, p in _entries(R1_MANIFEST)}
    expected = {
        "configs/contracts/sc_syn_fixture_v2.json",
        "docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md",
        "docs/reports/P3_1_R1_REPORT.md",
        *(
            f"tests/fixtures/p3_1_r1/{f.name}"
            for f in (ROOT / "tests/fixtures/p3_1_r1").glob("*.json")
        ),
        *(
            f"schemas/history/p3_1_r1/{f.name}"
            for f in (ROOT / "schemas/history/p3_1_r1").glob("*.json")
        ),
    }
    assert expected == paths
    assert len(expected) == 13


ALL_ENTRIES = _entries() + _entries(R1_MANIFEST)


@pytest.mark.parametrize(("digest", "path"), ALL_ENTRIES, ids=[p for _, p in ALL_ENTRIES])
def test_historical_artifact_is_unchanged(digest: str, path: str) -> None:
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


def test_historical_schemas_are_not_regenerated() -> None:
    """The exporter writes only to schemas/*.json; history/ is outside its output set."""
    current = {p.name for p in (ROOT / "schemas").glob("*.schema.json")}
    for phase in ("p3_1", "p3_1_r1"):
        historical = {p.name for p in (ROOT / f"schemas/history/{phase}").glob("*.schema.json")}
        assert len(historical) == 4
        assert historical <= current  # same artifact kinds still exported; P3.2 adds new kinds
