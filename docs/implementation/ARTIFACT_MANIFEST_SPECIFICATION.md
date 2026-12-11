# Artifact manifest specification `A01-ARTIFACT-1.0` (A004/DS-06)

**Status:**
- Implemented: model `a01.domain.artifacts.ArtifactManifest` and JSON Schema `schemas/artifact_manifest.schema.json`.
- Producer: `scripts/build_smoke_dataset.py` (via `a01.generators.manifests`).
- Tests: `tests/unit/domain/test_p3_2_schemas.py` and `tests/integration/test_smoke_dataset.py`.

The original research manifest `MANIFEST.sha256` (V1.0 originals) is unchanged and separate.

## 1. Purpose

An external artifact is kept outside Git by default (DR20). Examples are a generated dataset, administrative metadata, protected references and a finalized run output. It is identified **by content**: a committed manifest lists every file with its SHA-256, size and record count, together with the code, contract and configuration identities needed to regenerate or audit it.

## 2. Fields

| Field | Meaning |
|---|---|
| `schema_version` | `A01-ARTIFACT-1.0` |
| `artifact_id`, `artifact_version` | stable identity (e.g. `A01-SYN-SMOKE-PUBLIC`, `1.0.0`) |
| `artifact_kind` | `PUBLIC_DATASET`, `ADMINISTRATIVE_METADATA`, `PROTECTED_REFERENCE`, `HISTORICAL_READ_ONLY` or `RUN_OUTPUT` |
| `access_classification` | determined by the kind: `PUBLIC_SOLVER_VISIBLE`, `ADMINISTRATIVE`, `PROTECTED`, `READ_ONLY_HISTORICAL` or `FINALIZED_RUN_OUTPUT` (validator) |
| `dataset_track`, `purpose` | `A01-SYN`, `A01-HIST` or `A01-DOM`; `SMOKE`, `DEVELOPMENT`, `CALIBRATION`, `HELD_OUT` or `FIXTURE` |
| `case_schema_version` | e.g. `A01-1.3` |
| `contract` | `contract_id`, SemVer `version`, `sha256` of the contract file bytes |
| `evaluation_clock` | `REQUEST_TIME` (A004/DS-02) |
| `generator` | `name`, `version` (`a01-syn-generator` 1.0.0) |
| `source_identity` | `SOURCE_CONTENT_SHA256` (see §4) |
| `generation_config_sha256`, `random_seed` | **administrative and protected manifests only**; forbidden in public manifests (validator) |
| `files[]` | relative `path` (no leading `/`, no `.`, `..` or empty segments), `sha256`, `size_bytes`, `record_count` (JSONL lines, else null) and `media_type`. Paths are unique |
| `counts` | cases; and, where meaningful, parent groups, template groups, leakage components and rejected attempts |
| `limitations` | human-readable scope statements |

## 3. Determinism

- **Payloads** are written as canonical JSON: UTF-8, sorted keys, compact separators, NaN forbidden. JSONL has one record per line with a trailing newline. `cells.json` uses indent 2. Case-level records are sorted by case id; the generation log and the cell register are in configuration order.
- **No execution timestamps** are written anywhere: not in payloads, not in manifests.
- **Content identity.** The canonical identity of a manifest is the SHA-256 of its canonical bytes.
- **Rebuild tests.** Rebuilding from the same source, configuration and seed is byte-identical (`test_rebuild_is_byte_identical`). The committed manifests equal a fresh rebuild in every field except the git fields (`test_committed_manifests_match_the_rebuild`).

## 4. Source identity (commit equivalent)

`source_sha256` is the SHA-256 over the sorted list of generation-relevant files. For each file it hashes `path NUL content NUL`. The files are:
- generator modules;
- domain models;
- oracle modules;
- the build script;
- the contract.

The generation configuration is **excluded** from this list and is hashed separately (`generation_config_sha256`). That keeps a seed-bearing file out of the public manifest.

`git_base_commit` and `git_tree_dirty` record the commit the working tree was based on and whether it had uncommitted tracked changes at generation time. They are provenance only. The reproducibility key is `source_sha256`, which ties the data to the exact code even when it is generated before the commit that adds that code, as happens in P3.2.

## 5. Location and committed files

| Kind | Payload directory (gitignored) | Committed manifest |
|---|---|---|
| Public | `data/synthetic/smoke_v1/` | `smoke_v1.public.manifest.json` |
| Administrative | `data/administrative/smoke_v1/` | `smoke_v1.administrative.manifest.json` |
| Protected | `data/protected_references/smoke_v1/` | `smoke_v1.protected.manifest.json` |

**Verification.** To verify a payload, rebuild with `uv run --locked python scripts/build_smoke_dataset.py` (optionally with `--output-root DIR`) and compare the hashes with the committed manifests.
