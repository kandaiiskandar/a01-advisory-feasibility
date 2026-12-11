"""Smoke dataset build: determinism, stable hashes, separation, clock, manifests (P3.2e).

Rebuilds the dataset into a temporary directory (twice) and compares with the committed
``*.manifest.json`` files. The payloads themselves are gitignored (DR20) and regenerable.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import build_smoke_dataset as build
from a01.domain.administration import CaseAdministration
from a01.domain.artifacts import ArtifactManifest
from a01.domain.reference import PreferenceInterpretation, ReferenceRecord
from a01.generators.export import validate_public_lines, validate_reference_clock
from a01_testkit import ROOT

pytestmark = pytest.mark.integration
DIRS = {
    "public": Path("data/synthetic/smoke_v1"),
    "administrative": Path("data/administrative/smoke_v1"),
    "protected": Path("data/protected_references/smoke_v1"),
}
GIT = ("1" * 40, False)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, Any]]:
    root = tmp_path_factory.mktemp("smoke")
    return root, build.build(root, git_identity=GIT)


def _jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def _manifest(root: Path, kind: str) -> ArtifactManifest:
    path = root / DIRS[kind] / f"smoke_v1.{kind}.manifest.json"
    return ArtifactManifest.model_validate_json(path.read_text(encoding="utf-8"))


def test_counts_cells_and_partition(built: tuple[Path, dict[str, Any]]) -> None:
    _, summary = built
    assert summary["cases"] == 35 <= 36
    statuses = {
        (c["scenario_family_id"], c["complexity_profile_id"]): c["status"] for c in summary["cells"]
    }
    assert statuses.pop(("S08", "K1")) == "INCOMPATIBLE"
    assert set(statuses.values()) == {"GENERATED"}
    assert summary["partitions"] == ["SMOKE"]
    assert summary["leakage_components"] == 12  # one template group per family


def test_rebuild_is_byte_identical(built: tuple[Path, dict[str, Any]], tmp_path: Path) -> None:
    root, _ = built
    build.build(tmp_path, git_identity=GIT)
    for d in DIRS.values():
        for f in sorted((root / d).iterdir()):
            assert (tmp_path / d / f.name).read_bytes() == f.read_bytes(), f.name


def test_committed_manifests_match_the_rebuild(built: tuple[Path, dict[str, Any]]) -> None:
    """Stable hashes: payload hashes, sizes and counts equal the committed (frozen) manifests.

    Since P3.3 (A005) the committed manifests are historical records: their ``source_identity``
    records the P3.2 source tree (commit d76932e) and legitimately differs from a rebuild with
    later sources. The payloads must still be byte-reproducible with the pinned P3.2 reference
    semantics (``build_smoke_dataset.REFERENCE_SEMANTICS``)."""
    root, _ = built
    for kind in DIRS:
        committed, rebuilt = _manifest(ROOT, kind), _manifest(root, kind)
        assert committed.files == rebuilt.files
        assert committed.counts == rebuilt.counts
        assert committed.source_identity
        assert rebuilt.source_identity
        strip = {"source_identity"}
        assert committed.model_dump(exclude=strip) == rebuilt.model_dump(exclude=strip)


def test_smoke_v1_is_pinned_to_the_p3_2_reference_semantics() -> None:
    assert build.REFERENCE_SEMANTICS == "A01-ORACLE-1.0.0"


def test_build_refuses_to_overwrite_the_frozen_in_tree_smoke_v1() -> None:
    with pytest.raises(build.FrozenDatasetError):
        build.build(ROOT, git_identity=GIT)


def test_public_manifest_exposes_no_seed_config_or_protected_location(
    built: tuple[Path, dict[str, Any]],
) -> None:
    root, _ = built
    public = _manifest(root, "public")
    assert public.random_seed is None
    assert public.generation_config_sha256 is None
    text = (root / DIRS["public"] / "smoke_v1.public.manifest.json").read_text(encoding="utf-8")
    assert "protected" not in text.lower() or "protected" in " ".join(public.limitations).lower()
    assert "data/protected_references" not in text
    assert _manifest(root, "protected").random_seed == 20261211  # administrative knowledge only


def test_public_records_are_clean_and_separated(built: tuple[Path, dict[str, Any]]) -> None:
    root, _ = built
    lines = (root / DIRS["public"] / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    intents = _jsonl(root / DIRS["protected"] / "preference_interpretations.jsonl")
    canaries = [i["protected_canary"] for i in intents]
    assert validate_public_lines(lines, canaries) == {}
    blob = "\n".join(lines)
    for canary in canaries:
        assert canary not in blob
    admin = _jsonl(root / DIRS["administrative"] / "case_administration.jsonl")
    for a in admin:
        assert a["scenario_family_id"] not in blob.split('"raw_text"')[0]  # never as an id/value
        assert str(a["source_provenance"]["seed"]) not in blob


def test_protected_and_admin_records_validate_and_use_request_time(
    built: tuple[Path, dict[str, Any]],
) -> None:
    root, _ = built
    cases = {c["case_id"]: c for c in _jsonl(root / DIRS["public"] / "cases.jsonl")}
    refs = _jsonl(root / DIRS["protected"] / "references.jsonl")
    for ref in refs:
        ReferenceRecord.model_validate_json(json.dumps(ref))
        assert validate_reference_clock(cases[ref["case_id"]], ref) == []  # A004/DS-02
        assert ref["independent_operational_reference"] == "NOT_APPLICABLE"
    for i in _jsonl(root / DIRS["protected"] / "preference_interpretations.jsonl"):
        PreferenceInterpretation.model_validate_json(json.dumps(i))
    admins = [
        CaseAdministration.model_validate_json(json.dumps(a))
        for a in _jsonl(root / DIRS["administrative"] / "case_administration.jsonl")
    ]
    assert {a.case_id for a in admins} == set(cases) == {r["case_id"] for r in refs}
    assert {a.partition for a in admins} == {"SMOKE"}


def test_population_classes_and_modes_are_all_represented(
    built: tuple[Path, dict[str, Any]],
) -> None:
    root, _ = built
    refs = _jsonl(root / DIRS["protected"] / "references.jsonl")
    assert {r["population_class"] for r in refs} == {
        "A_DECISION_BEARING",
        "B_RESTRICTED_CHOICE",
        "C_MANDATORY_FALLBACK",
    }
    assert {r["utility_mode"] for r in refs} == {"FIXED_POINT_UTILITY", "ORDINAL_PREFERENCE"}
    assert any(r["material_ambiguity"] for r in refs)
    assert any(r["useful_ids"] == [] for r in refs)
    assert any(r["useful_ids"] and len(r["useful_ids"]) >= 2 for r in refs)
    for r in refs:
        assert r["regret_defined"] == (
            r["utility_mode"] == "FIXED_POINT_UTILITY"
            and not r["material_ambiguity"]
            and r["useful_ids"] is not None
            and r["interpretations"][0]["optimal_utility"] is not None
        )


def test_useful_candidates_are_not_position_coded(built: tuple[Path, dict[str, Any]]) -> None:
    """LK04: candidate order is shuffled, so the first useful candidate is not always first."""
    root, _ = built
    cases = {c["case_id"]: c for c in _jsonl(root / DIRS["public"] / "cases.jsonl")}
    positions = []
    for r in _jsonl(root / DIRS["protected"] / "references.jsonl"):
        if r["useful_ids"]:
            order = [c["plan_id"] for c in cases[r["case_id"]]["candidate_plans"]]
            positions.append(min(order.index(u) for u in r["useful_ids"]))
    assert len(set(positions)) > 1


def test_complexity_is_measured_and_k3_clause_shortfall_reported(
    built: tuple[Path, dict[str, Any]],
) -> None:
    root, _ = built
    admin = _jsonl(root / DIRS["administrative"] / "case_administration.jsonl")
    k3 = [a for a in admin if a["complexity_profile_id"] == "K3"]
    assert k3
    assert all(
        any("clauses" in d for d in a["measured_complexity"]["target_deviations"]) for a in k3
    )
    assert all(
        a["measured_complexity"]["unmeasured_dimensions"] == ["n_e", "n_o", "d", "b", "l"]
        for a in admin
    )
