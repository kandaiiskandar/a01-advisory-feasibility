"""AC00.1: supplied V1.0 research package is preserved byte-for-byte (DR13, DR17).

Positive check against the live workspace plus negative controls on a synthetic mini-package,
so that a passing result is evidence that tampering would actually be detected.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

import verify_source_integrity as vsi

pytestmark = pytest.mark.integration

# Governing documents named in the P3.0 instructions; each must be covered by the manifest.
GOVERNING_SOURCES = (
    "CLAUDE.md",
    "AGENTS.md",
    "RESEARCH_CONTEXT.md",
    "IMPLEMENTATION_PLAN.md",
    "ACCEPTANCE_CRITERIA.md",
    "SOURCE_REGISTER.md",
    "docs/implementation/DECISION_REGISTER.md",
    "docs/implementation/TRACEABILITY_MATRIX.md",
    "docs/implementation/KNOWN_LIMITATIONS.md",
    "docs/research/D01_LITERATURE_FINDINGS.md",
    "docs/research/D02_MATHEMATICAL_FOUNDATIONS.md",
    "docs/research/D03_CAPABILITY_VERIFICATION.md",
    "docs/research/D04_FORMAL_SPECIFICATION.md",
    "docs/research/D05_PASS_1_ADVISORY_TASK.md",
    "docs/research/D05_PASS_2_DATASET_DESIGN.md",
    "docs/research/D05_PASS_3_IMPLEMENTATION.md",
    "docs/prior_research/AAI2026_RESEARCH_CONTEXT.md",
    "docs/prior_research/AAI2026_DATASET_PROVENANCE.md",
)


def test_live_workspace_matches_manifest(repo_root: Path) -> None:
    results = vsi.verify(repo_root)
    assert [r for r in results if not r.ok] == []
    assert len(results) == 28  # 19 Markdown documents + 9 PDFs in the V1.0 manifest


def test_governing_sources_and_pdfs_are_covered(repo_root: Path) -> None:
    covered = {r.path for r in vsi.verify(repo_root)}
    assert set(GOVERNING_SOURCES) <= covered
    pdfs = [p for p in covered if p.startswith("references/") and p.endswith(".pdf")]
    assert len(pdfs) == 9  # P02-P10; the P01 PDF is documented as missing


# ---------------------------------------------------------------- negative controls ----


@pytest.fixture
def mini_package(tmp_path: Path) -> Path:
    files = {"docs/research/D04.md": b"formal spec\n", "docs/implementation/REG.md": b"| DR01 |\n"}
    lines = []
    for rel, data in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes(data)
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
    (tmp_path / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return tmp_path


def _status(root: Path) -> dict[str, tuple[bool, str]]:
    return {r.path: (r.ok, r.detail) for r in vsi.verify(root)}


def test_untouched_mini_package_passes(mini_package: Path) -> None:
    assert all(ok for ok, _ in _status(mini_package).values())
    assert vsi.main([str(mini_package)]) == 0


def test_silently_repaired_source_is_detected(mini_package: Path) -> None:
    (mini_package / "docs/research/D04.md").write_bytes(b"formal spec (silently repaired)\n")
    assert _status(mini_package)["docs/research/D04.md"] == (False, "hash mismatch")
    assert vsi.main([str(mini_package)]) == 1


def test_appended_register_is_detected(mini_package: Path) -> None:
    reg = mini_package / "docs/implementation/REG.md"
    reg.write_bytes(reg.read_bytes() + b"| DR17 | appended in place |\n")
    assert _status(mini_package)["docs/implementation/REG.md"] == (False, "hash mismatch")


def test_missing_source_is_detected(mini_package: Path) -> None:
    (mini_package / "docs/research/D04.md").unlink()
    assert _status(mini_package)["docs/research/D04.md"] == (False, "missing")
    assert vsi.main([str(mini_package)]) == 1


@pytest.mark.parametrize(
    "manifest_text",
    [
        "not-a-hash  file.md\n",
        f"{'a' * 64} file.md\n",  # single-space separator
        f"{'A' * 64}  file.md\n",  # uppercase hex is not the shasum output format
        f"{'a' * 64}  file.md\n{'b' * 64}  file.md\n",  # duplicate path
    ],
)
def test_malformed_manifest_is_rejected(manifest_text: str) -> None:
    with pytest.raises(ValueError, match=r"malformed|duplicate"):
        vsi.parse_manifest(manifest_text)
