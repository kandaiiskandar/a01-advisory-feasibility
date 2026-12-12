"""Historical research records stay byte-identical (A003; user instruction for P3.1-R1).

P3.1 fixtures, the v1 contract config, the P3.1 generated schemas and the reviewed reports and
amendments are frozen. Their SHA-256 hashes are pinned in
docs/implementation/HISTORICAL_ARTIFACTS.sha256 (a companion to MANIFEST.sha256, which covers the
V1.0 originals and is checked by scripts/verify_source_integrity.py).

P3.2 (A004) additionally freezes the P3.1-R1 records (v2 contract, R1 fixtures, R1 schemas,
Amendment 003, R1 report) in the companion HISTORICAL_ARTIFACTS_P3_1_R1.sha256. The P3.1 manifest
itself is unchanged.

P3.4 (A006 section 15) freezes the P3.3 records (A005, P3.3 plan/report/logs, B0 ranking and
diagnostic specifications, the B0 configuration, the B0 v0.1.0 source and grammar copies and the
P3.3 schema copies) in HISTORICAL_ARTIFACTS_P3_3.sha256.

P3.5 (A007 section 20) freezes the P3.4 records (A006, P3.4 plan/report/logs/examples, the
representation register, field mapping, preservation protocol and delegation register, the B0
0.2.0 parser audit and grammar, the T0-T3 v0.1 configurations and the P3.4 schema copies) in
HISTORICAL_ARTIFACTS_P3_4.sha256. Living registers are not frozen.

P3.6 (A008 section 20) freezes the P3.5 records (A007, P3.5 plan/report/logs/examples, the
verifier protocol, common output specification, reason-code register, scope-preserving
rendering, the CFB-1.0 counterfactual protocol, the P3.5 fixture and the 20 P3.5 schema copies)
in HISTORICAL_ARTIFACTS_P3_5.sha256. The metric register stays a living register.

P3.7 (A009) freezes the P3.6 records (A008, P3.6 plan/report/logs, the solver adapter, model
manifest, prompt/tokenization, resource measurement, hardware profile, CFB-1.1 and T0 semantic
review documents, the P3.6 fixture and the 26 P3.6 schema copies) in
HISTORICAL_ARTIFACTS_P3_6.sha256. The execution-policy register stays a living register.

P4.1-R1 (A010) freezes the P3.7 records (A009, P3.7 plan/checkpoint/report/logs, the experiment
manifest/runner, LM binding, process execution and runtime isolation documents, the Pass 3 final
summary and the 30 P3.7 schema copies) and the P4.1 audit records in
HISTORICAL_ARTIFACTS_P3_7.sha256. The Pass 4 readiness register and the generated human review
packet stay living documents.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS.sha256"
R1_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_1_R1.sha256"
P32_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_2.sha256"
P33_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_3.sha256"
P34_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_4.sha256"
P35_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_5.sha256"
P36_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_6.sha256"
P37_MANIFEST = ROOT / "docs" / "implementation" / "HISTORICAL_ARTIFACTS_P3_7.sha256"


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


def test_p3_2_manifest_covers_the_frozen_p3_2_records() -> None:
    """A005/BD-08: A004, P3.2 report/plan/logs, smoke_v1 manifests and config, P3.2 fixtures and
    the P3.2 schema copies."""
    paths = {p for _, p in _entries(P32_MANIFEST)}
    expected = {
        "docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md",
        "docs/reports/P3_2_REPORT.md",
        "docs/implementation/P3_2_IMPLEMENTATION_PLAN.md",
        "configs/generation/smoke_v1.json",
        "data/synthetic/smoke_v1/smoke_v1.public.manifest.json",
        "data/administrative/smoke_v1/smoke_v1.administrative.manifest.json",
        "data/protected_references/smoke_v1/smoke_v1.protected.manifest.json",
        *(
            f"docs/reports/p3_2_verification/{f.name}"
            for f in (ROOT / "docs/reports/p3_2_verification").iterdir()
        ),
        *(f"tests/fixtures/p3_2/{f.name}" for f in (ROOT / "tests/fixtures/p3_2").glob("*.json")),
        *(f"schemas/history/p3_2/{f.name}" for f in (ROOT / "schemas/history/p3_2").glob("*.json")),
    }
    assert expected == paths
    assert len(expected) == 30


def test_p3_3_manifest_covers_the_frozen_p3_3_records() -> None:
    """A006 section 15: the P3.3 records and the B0 v0.1.0 source identity."""
    paths = {p for _, p in _entries(P33_MANIFEST)}
    history = ROOT / "docs/implementation/history/b0_v0_1_0"
    expected = {
        "docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md",
        "docs/reports/P3_3_REPORT.md",
        "docs/implementation/P3_3_IMPLEMENTATION_PLAN.md",
        "docs/implementation/B0_RANKING_SPECIFICATION.md",
        "docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md",
        "configs/baselines/b0_v0_1.json",
        *(
            f"docs/reports/p3_3_verification/{f.name}"
            for f in (ROOT / "docs/reports/p3_3_verification").iterdir()
        ),
        *(
            f"docs/implementation/history/b0_v0_1_0/{f.name}"
            for f in history.iterdir()
            if f.name != "SOURCE_IDENTITY.md"
        ),
        *(f"schemas/history/p3_3/{f.name}" for f in (ROOT / "schemas/history/p3_3").glob("*.json")),
    }
    assert expected == paths
    assert len(expected) == 40


def test_p3_4_manifest_covers_the_frozen_p3_4_records() -> None:
    """A007 section 20: the P3.4 records, configurations and schema copies."""
    paths = {p for _, p in _entries(P34_MANIFEST)}
    impl = "docs/implementation"
    expected = {
        f"{impl}/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md",
        "docs/reports/P3_4_REPORT.md",
        f"{impl}/P3_4_IMPLEMENTATION_PLAN.md",
        f"{impl}/REPRESENTATION_REGISTER.md",
        f"{impl}/REPRESENTATION_FIELD_MAPPING.md",
        f"{impl}/REPRESENTATION_PRESERVATION_PROTOCOL.md",
        f"{impl}/DELEGATION_OPERATION_REGISTER.md",
        f"{impl}/B0_PARSER_AUDIT.md",
        f"{impl}/B0_SUPPORTED_GRAMMAR.md",
        *(f"configs/representations/t{i}_v0_1.json" for i in range(4)),
        *(f"docs/reports/p3_4_verification/{f.name}"
          for f in (ROOT / "docs/reports/p3_4_verification").iterdir()),
        *(f"docs/reports/p3_4_examples/{f.name}"
          for f in (ROOT / "docs/reports/p3_4_examples").iterdir()),
        *(f"schemas/history/p3_4/{f.name}" for f in (ROOT / "schemas/history/p3_4").glob("*.json")),
    }  # fmt: skip
    assert expected == paths
    assert len(expected) == 55


def test_p3_5_manifest_covers_the_frozen_p3_5_records() -> None:
    """A008 section 20: the P3.5 records, fixture and schema copies."""
    paths = {p for _, p in _entries(P35_MANIFEST)}
    impl = "docs/implementation"
    expected = {
        f"{impl}/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md",
        "docs/reports/P3_5_REPORT.md",
        f"{impl}/P3_5_IMPLEMENTATION_PLAN.md",
        f"{impl}/VERIFIER_PROTOCOL.md",
        f"{impl}/COMMON_OUTPUT_SPECIFICATION.md",
        f"{impl}/REASON_CODE_REGISTER.md",
        f"{impl}/SCOPE_PRESERVING_RENDERING.md",
        f"{impl}/COUNTERFACTUAL_BINDING_PROTOCOL.md",
        *(
            f"docs/reports/p3_5_verification/{f.name}"
            for f in (ROOT / "docs/reports/p3_5_verification").iterdir()
        ),
        *(
            f"docs/reports/p3_5_examples/{f.name}"
            for f in (ROOT / "docs/reports/p3_5_examples").iterdir()
        ),
        *(f"tests/fixtures/p3_5/{f.name}" for f in (ROOT / "tests/fixtures/p3_5").glob("*.json")),
        *(f"schemas/history/p3_5/{f.name}" for f in (ROOT / "schemas/history/p3_5").glob("*.json")),
    }
    assert expected == paths
    assert len(expected) == 47


def test_p3_6_manifest_covers_the_frozen_p3_6_records() -> None:
    """A009: the P3.6 records, fixture and schema copies."""
    paths = {p for _, p in _entries(P36_MANIFEST)}
    impl = "docs/implementation"
    expected = {
        f"{impl}/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md",
        "docs/reports/P3_6_REPORT.md",
        *(f"{impl}/{n}.md" for n in (
            "P3_6_IMPLEMENTATION_PLAN", "SOLVER_ADAPTER_SPECIFICATION",
            "MODEL_MANIFEST_SPECIFICATION", "PROMPT_AND_TOKENIZATION_PROTOCOL",
            "RESOURCE_MEASUREMENT_PROTOCOL", "HARDWARE_PROFILE_SPECIFICATION",
            "COUNTERFACTUAL_BINDING_PROTOCOL_V1_1", "T0_SEMANTIC_REVIEW")),
        *(f"docs/reports/p3_6_verification/{f.name}"
          for f in (ROOT / "docs/reports/p3_6_verification").iterdir()),
        *(f"tests/fixtures/p3_6/{f.name}" for f in (ROOT / "tests/fixtures/p3_6").glob("*.json")),
        *(f"schemas/history/p3_6/{f.name}" for f in (ROOT / "schemas/history/p3_6").glob("*.json")),
    }  # fmt: skip
    assert expected == paths
    assert len(expected) == 53


def test_p3_7_manifest_covers_the_frozen_p3_7_and_p4_1_records() -> None:
    """A010: the P3.7 records, the P4.1 audit records and the P3.7 schema copies."""
    paths = {p for _, p in _entries(P37_MANIFEST)}
    impl = "docs/implementation"
    expected = {
        f"{impl}/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md",
        *(f"docs/reports/{n}.md" for n in (
            "P3_7_REPORT", "P3_7_CHECKPOINT", "P3_IMPLEMENTATION_FINAL_SUMMARY")),
        *(f"{impl}/{n}.md" for n in (
            "P3_7_IMPLEMENTATION_PLAN", "EXPERIMENT_MANIFEST_SPECIFICATION",
            "EXPERIMENT_RUNNER_SPECIFICATION", "LM_BINDING_SPECIFICATION",
            "PROCESS_EXECUTION_PROTOCOL", "RUNTIME_ISOLATION_PROTOCOL")),
        *(f"docs/reports/p3_7_verification/{f.name}"
          for f in (ROOT / "docs/reports/p3_7_verification").iterdir()),
        *(f"docs/review/P4_1_{n}.md" for n in (
            "BILINGUAL_DELIVERY_EXAMPLES", "COMPLETE_PROMPT_EXAMPLES", "CONSOLIDATED_FINDINGS",
            "SOURCE_AUDIT_REPORT")),
        *(f"schemas/history/p3_7/{f.name}" for f in (ROOT / "schemas/history/p3_7").glob("*.json")),
    }  # fmt: skip
    assert expected == paths
    assert len(expected) == 62


ALL_ENTRIES = (
    _entries()
    + _entries(R1_MANIFEST)
    + _entries(P32_MANIFEST)
    + _entries(P33_MANIFEST)
    + _entries(P34_MANIFEST)
    + _entries(P35_MANIFEST)
    + _entries(P36_MANIFEST)
    + _entries(P37_MANIFEST)
)


@pytest.mark.parametrize(("digest", "path"), ALL_ENTRIES, ids=[p for _, p in ALL_ENTRIES])
def test_historical_artifact_is_unchanged(digest: str, path: str) -> None:
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


def test_historical_schemas_are_not_regenerated() -> None:
    """The exporter writes only to schemas/*.json; history/ is outside its output set."""
    current = {p.name for p in (ROOT / "schemas").glob("*.schema.json")}
    for phase, count in (
        ("p3_1", 4),
        ("p3_1_r1", 4),
        ("p3_2", 7),
        ("p3_3", 9),
        ("p3_4", 12),
        ("p3_5", 20),
        ("p3_6", 26),
        ("p3_7", 30),
    ):
        historical = {p.name for p in (ROOT / f"schemas/history/{phase}").glob("*.schema.json")}
        assert len(historical) == count
        assert historical <= current  # same artifact kinds still exported; P3.2 adds new kinds
