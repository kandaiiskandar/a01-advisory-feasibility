"""Deterministic serialization and ``A01-ARTIFACT-1.0`` manifest construction (A004/DS-06).

Canonical JSON: UTF-8, sorted keys, compact separators, no NaN, one record per line for JSONL and
a trailing newline. No wall-clock timestamp is written anywhere, so regeneration from the same
source, configuration and seed is byte-identical. See ARTIFACT_MANIFEST_SPECIFICATION.md.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from a01.domain.artifacts import ArtifactFile, ArtifactManifest, SourceIdentity


def canonical(obj: Any) -> str:
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def jsonl_bytes(records: Iterable[Any]) -> bytes:
    return "".join(canonical(r) + "\n" for r in records).encode("utf-8")


def json_bytes(obj: Any) -> bytes:
    return (
        json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_entry(directory: Path, name: str) -> ArtifactFile:
    data = (directory / name).read_bytes()
    jsonl = name.endswith(".jsonl")
    return ArtifactFile(
        path=name,
        sha256=sha256_bytes(data),
        size_bytes=len(data),
        record_count=data.count(b"\n") if jsonl else None,
        media_type="application/jsonl" if jsonl else "application/json",
    )


def source_identity(
    root: Path, files: Sequence[str], git_base_commit: str, git_tree_dirty: bool
) -> SourceIdentity:
    """SHA-256 over sorted ``path NUL content NUL`` of the generation-relevant source files."""
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\0" + (root / rel).read_bytes() + b"\0")
    return SourceIdentity(
        kind="SOURCE_CONTENT_SHA256",
        source_sha256=h.hexdigest(),
        files=tuple(sorted(files)),
        git_base_commit=git_base_commit,
        git_tree_dirty=git_tree_dirty,
    )


def manifest_bytes(manifest: ArtifactManifest) -> bytes:
    return json_bytes(manifest.model_dump(mode="json"))
