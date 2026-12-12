"""Execution artifact integrity ``A01-EXEC-ARTIFACT-1.0`` (A009 s.2, R8-05).

Two DISTINCT identities per finalized attempt:

1. ``content_hash`` (``record_content_hash_v11``): deterministic CONTENT identity; it excludes the
   volatile timing and resource observations, so identical content reproduces identically;
2. ``artifact_sha256``: INTEGRITY of the complete stored artifact, INCLUDING the measured timing,
   memory, energy and worker-process observations.

Canonical serialization: ``json.dumps(model_dump(mode="json"), sort_keys=True,
separators=(",", ":"), ensure_ascii=False)`` encoded as UTF-8; ``artifact_sha256`` is the SHA-256
of that serialization of every field except ``artifact_sha256`` itself. A reproducible content
identity never substitutes for integrity protection of measured results: altering any
measurement leaves ``content_hash`` unchanged and invalidates ``artifact_sha256``.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Literal

from pydantic import Field

from a01.domain.base import FrozenModel, Identifier
from a01.verification.execution import FinalizedRunRecordV11, RunRecordV11, record_content_hash_v11

ARTIFACT_VERSION = "A01-EXEC-ARTIFACT-1.0"


class ArtifactIntegrityError(ValueError):
    """The stored artifact does not match its recorded identities."""


def canonical_bytes(payload: Any) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


class AttemptIdentity(FrozenModel):
    """Request-level and attempt-level identity: repeated attempts of one original request share
    ``request_id`` and never count as independent samples."""

    experiment_id: Identifier
    configuration_id: Identifier
    request_id: Identifier  # the original case identifier
    attempt_index: int = Field(ge=1)
    attempt_id: str = Field(min_length=1)
    rerun_authorization: str | None = None  # required for attempt_index > 1


class ExecutionArtifact(FrozenModel):
    artifact_version: Literal["A01-EXEC-ARTIFACT-1.0"] = "A01-EXEC-ARTIFACT-1.0"
    identity: AttemptIdentity
    finalized: FinalizedRunRecordV11
    worker_report: dict[str, Any] | None = None  # process-level observations (isolated workers)
    artifact_sha256: str


def _artifact_digest(identity: AttemptIdentity, finalized: FinalizedRunRecordV11,
                     worker_report: dict[str, Any] | None) -> str:  # fmt: skip
    payload = {
        "artifact_version": ARTIFACT_VERSION,
        "identity": identity.model_dump(mode="json"),
        "finalized": finalized.model_dump(mode="json"),
        "worker_report": worker_report,
    }
    return hashlib.sha256(canonical_bytes(payload)).hexdigest()


def seal(identity: AttemptIdentity, record: RunRecordV11,
         worker_report: dict[str, Any] | None = None) -> ExecutionArtifact:  # fmt: skip
    if identity.attempt_index > 1 and not identity.rerun_authorization:
        raise ValueError("a repeated attempt needs an explicit rerun authorization")
    finalized = FinalizedRunRecordV11(record=record, content_hash=record_content_hash_v11(record))
    return ExecutionArtifact(
        identity=identity,
        finalized=finalized,
        worker_report=worker_report,
        artifact_sha256=_artifact_digest(identity, finalized, worker_report),
    )


def verify_artifact(text: str) -> ExecutionArtifact:
    """Parse a stored artifact line and check BOTH identities; raise on any mismatch."""
    try:
        art = ExecutionArtifact.model_validate_json(text)
    except ValueError as exc:  # includes the content-hash validator of FinalizedRunRecordV11
        raise ArtifactIntegrityError(f"invalid artifact: {str(exc)[:300]}") from exc
    if _artifact_digest(art.identity, art.finalized, art.worker_report) != art.artifact_sha256:
        raise ArtifactIntegrityError(f"{art.identity.attempt_id}: artifact SHA-256 mismatch")
    return art


def artifact_line(art: ExecutionArtifact) -> str:
    return canonical_bytes(art.model_dump(mode="json")).decode("utf-8")
