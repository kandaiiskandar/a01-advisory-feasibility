# Artifact and version-control policy (DR20)

**Status:** approved researcher decision, A002/SR-06. Implemented in P3.1-R1 as **documentation and ignore rules only**. No dataset generator, partitioning, oracle, run harness or model download exists or is authorized.

## What is committed

| Kind | Location |
|---|---|
| Source code | `src/`, `scripts/` |
| Versioned configurations | `configs/` (historical versions are kept; never edited in place) |
| Generated JSON Schemas | `schemas/` (current) and `schemas/history/<phase>/` (frozen) |
| Research documentation, amendments, reports | `docs/` |
| Small ARTIFICIAL hand-worked fixtures | `tests/fixtures/<phase>/` (historical phases kept byte-identical) |
| Approved smoke-test fixtures | `data/fixtures/` (none yet) |
| Integrity manifests | `MANIFEST.sha256` (V1.0 originals), `docs/implementation/HISTORICAL_ARTIFACTS.sha256` (frozen research records), `*.manifest.json` / `*.sha256` under `data/` and `results/` |

## What is kept outside Git by default

Enforced in `.gitignore`:

| Kind | Location |
|---|---|
| Large generated datasets | `data/synthetic/**` |
| Raw historical data (e.g. AAI2026 CSVs) | `data/raw/**`, `data/historical/**` |
| Domain-reviewed payloads | `data/domain_reviewed/**` |
| Protected held-out reference payloads | `data/protected_references/**` |
| Run outputs and large experimental results | `results/runs/**`, `results/summaries/**` |
| Model weights and caches | `models/`, `weights/`, `.cache/`, `*.safetensors`, `*.gguf`, `*.ckpt`, `*.onnx` |

The following stay tracked in those directories:
- `README.md`;
- `.gitkeep`;
- `*.manifest.json`;
- `*.sha256`.

An externally stored artifact is identified by an immutable SHA-256 manifest that is committed. The manifest format is decided in the phase that first produces such an artifact; P3.2 is the earliest.

## Reference isolation is not provided by this policy

**Ignore rules and directory layout are not isolation.** A01 requires that protected held-out references stay outside solver-accessible execution boundaries. Enforcement is a run-harness responsibility in a later phase. Examples:
- a separate process or container that does not mount `data/protected_references/`;
- an evaluator-only credential.

The existing safeguards are static only:
- `tests/integration/test_module_boundaries.py`: solver-facing modules never import administrative or annotation modules;
- `tests/leakage/`: solver-facing schemas and fixtures carry no protected fields.

None of them constrains what a running solver process could read from disk.

## Historical artifacts

P3.1 records are frozen. Their hashes are pinned in `docs/implementation/HISTORICAL_ARTIFACTS.sha256` and checked by `tests/integration/test_historical_artifacts.py`. The frozen records are:
- fixtures;
- the v1 contract;
- P3.1 schemas;
- reports;
- Amendments 001–002;
- the original P3.1 plan.

Revisions are always new versioned files: `*_v2.json`, `tests/fixtures/p3_1_r1/`, `schemas/history/`.

## P3.2 update (A004/DS-06, DS-07)

- The external-artifact manifest format is now `A01-ARTIFACT-1.0` (`ARTIFACT_MANIFEST_SPECIFICATION.md`).
- `data/administrative/**` is added to the ignore rules.
- The disposable smoke set's payloads are kept outside Git. Its three manifests are committed:
  - `data/synthetic/smoke_v1/smoke_v1.public.manifest.json`;
  - `data/administrative/smoke_v1/smoke_v1.administrative.manifest.json`;
  - `data/protected_references/smoke_v1/smoke_v1.protected.manifest.json`.
- The payloads are regenerable bit-for-bit with `scripts/build_smoke_dataset.py`.
- P3.1-R1 records are frozen in `HISTORICAL_ARTIFACTS_P3_1_R1.sha256`.
- Runtime reference isolation is still not provided (`REFERENCE_ISOLATION_DESIGN.md` §3).
