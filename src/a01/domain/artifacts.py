"""Versioned external artifact manifest ``A01-ARTIFACT-1.0`` (A004/DS-06).

A manifest identifies an artifact kept outside Git (DR20) by content: relative paths, SHA-256,
sizes and record counts. Canonical identity is the SHA-256 of the canonical JSON of the manifest,
which deliberately contains no execution timestamps. See
docs/implementation/ARTIFACT_MANIFEST_SPECIFICATION.md.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    Field,
    StrictBool,
    StrictInt,
    StringConstraints,
    model_validator,
)

from a01.domain.base import FrozenModel, Identifier, SemVer, duplicates
from a01.domain.enums import Track

Sha256 = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


def _safe_relative(path: str) -> str:
    parts = path.split("/")
    if path.startswith("/") or any(part in {"", ".", ".."} for part in parts):
        raise ValueError("artifact paths must be relative, without empty, '.' or '..' segments")
    return path


RelativePath = Annotated[
    str,
    StringConstraints(pattern=r"^[A-Za-z0-9._/-]{1,255}$"),
    AfterValidator(_safe_relative),
]
Count = Annotated[StrictInt, Field(ge=0)]


class ArtifactKind(StrEnum):
    PUBLIC_DATASET = "PUBLIC_DATASET"
    ADMINISTRATIVE_METADATA = "ADMINISTRATIVE_METADATA"
    PROTECTED_REFERENCE = "PROTECTED_REFERENCE"
    HISTORICAL_READ_ONLY = "HISTORICAL_READ_ONLY"
    RUN_OUTPUT = "RUN_OUTPUT"


class AccessClassification(StrEnum):
    PUBLIC_SOLVER_VISIBLE = "PUBLIC_SOLVER_VISIBLE"
    ADMINISTRATIVE = "ADMINISTRATIVE"
    PROTECTED = "PROTECTED"
    READ_ONLY_HISTORICAL = "READ_ONLY_HISTORICAL"
    FINALIZED_RUN_OUTPUT = "FINALIZED_RUN_OUTPUT"


EXPECTED_ACCESS: dict[ArtifactKind, AccessClassification] = {
    ArtifactKind.PUBLIC_DATASET: AccessClassification.PUBLIC_SOLVER_VISIBLE,
    ArtifactKind.ADMINISTRATIVE_METADATA: AccessClassification.ADMINISTRATIVE,
    ArtifactKind.PROTECTED_REFERENCE: AccessClassification.PROTECTED,
    ArtifactKind.HISTORICAL_READ_ONLY: AccessClassification.READ_ONLY_HISTORICAL,
    ArtifactKind.RUN_OUTPUT: AccessClassification.FINALIZED_RUN_OUTPUT,
}


class Purpose(StrEnum):
    SMOKE = "SMOKE"
    DEVELOPMENT = "DEVELOPMENT"
    CALIBRATION = "CALIBRATION"
    HELD_OUT = "HELD_OUT"
    FIXTURE = "FIXTURE"


class ArtifactFile(FrozenModel):
    path: RelativePath = Field(description="Relative to the manifest's own directory.")
    sha256: Sha256
    size_bytes: Count
    record_count: Count | None = Field(description="JSON Lines records; null if not JSONL.")
    media_type: Literal["application/jsonl", "application/json", "text/plain"]


class ContractIdentity(FrozenModel):
    contract_id: Identifier
    version: SemVer
    sha256: Sha256


class GeneratorIdentity(FrozenModel):
    name: Identifier
    version: Identifier


class SourceIdentity(FrozenModel):
    """Documented equivalent of a commit identity (A004/DS-06).

    ``source_sha256`` hashes the generation-relevant source files listed in ``files`` (sorted,
    ``path\\0content`` concatenated), so data is tied to the exact code even before it is
    committed. ``git_base_commit`` is the commit the working tree was based on and
    ``git_tree_dirty`` records whether uncommitted changes existed at generation time.
    """

    kind: Literal["SOURCE_CONTENT_SHA256"]
    source_sha256: Sha256
    files: tuple[RelativePath, ...]
    git_base_commit: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{40}$")]
    git_tree_dirty: StrictBool


class ArtifactCounts(FrozenModel):
    cases: Count
    parent_groups: Count | None = None
    template_groups: Count | None = None
    leakage_components: Count | None = None
    rejected_attempts: Count | None = None


class ArtifactManifest(FrozenModel):
    schema_version: Literal["A01-ARTIFACT-1.0"]
    artifact_id: Identifier
    artifact_version: SemVer
    artifact_kind: ArtifactKind
    access_classification: AccessClassification
    dataset_track: Track
    purpose: Purpose
    case_schema_version: Identifier
    contract: ContractIdentity
    evaluation_clock: Literal["REQUEST_TIME"]
    generator: GeneratorIdentity | None = None
    source_identity: SourceIdentity | None = None
    generation_config_sha256: Sha256 | None = None
    random_seed: Annotated[StrictInt, Field(ge=0)] | None = None
    files: Annotated[tuple[ArtifactFile, ...], Field(min_length=1)]
    counts: ArtifactCounts
    limitations: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _check(self) -> ArtifactManifest:
        if EXPECTED_ACCESS[self.artifact_kind] is not self.access_classification:
            raise ValueError(
                f"{self.artifact_kind} requires access {EXPECTED_ACCESS[self.artifact_kind]}"
            )
        dups = duplicates(f.path for f in self.files)
        if dups:
            raise ValueError(f"duplicate file paths: {dups}")
        if self.artifact_kind is ArtifactKind.PUBLIC_DATASET:
            # A deterministic public generator plus its seed or configuration reproduces the
            # protected references: both are administrative information (A004/DS-07).
            if self.random_seed is not None or self.generation_config_sha256 is not None:
                raise ValueError("public manifests must not expose the seed or configuration")
            if any("protected" in f.path.lower() for f in self.files):
                raise ValueError("public manifests must not reference protected locations")
        return self
