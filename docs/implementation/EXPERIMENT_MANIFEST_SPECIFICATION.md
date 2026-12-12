# Experiment manifest specification (A009 §10)

The runner writes the first two manifests. Evaluation writes the third, only after verified finalization.

## 1. Execution manifest `A01-EXEC-MANIFEST-1.0` (`execution_manifest.json`)

| Field | Content |
|---|---|
| `status`, `runner_version` | `FINALIZED`, `A01-RUNNER-1.0` |
| `experiment_id`, `experiment_version`, `experiment_config_sha256` | experiment identity |
| `dataset` | `dataset_id`, `split`, `dataset_manifest_sha256`, `case_selection_sha256` |
| `versions` | run record A01-RUN-1.1, artifact A01-EXEC-ARTIFACT-1.0, binding A01-BINDING-1.0, execution, adapter interface, inference config, prompt, resource, verifier, renderer, isolation, contract |
| `solvers`, `representations` | adapter id@version/kind and representation ids actually present in the records |
| `configurations`, `inference_sha256` | the full configurations and their inference hashes |
| `scheduling` | policy, `seeds: NONE_NO_RANDOMNESS`, the exact request order |
| `source` | git `commit`, `dirty` (a boolean only; no paths), `uv_lock_sha256` |
| `hardware` | `A01-HARDWARE-1.0` DEV_HOST observation (no host name, user name or path) |
| `backend` | `NONE_B0_AND_SCRIPTED_MOCKS` |
| `resource_thresholds` | `NOT_SET_PASS_4` |
| `attempts` | requested, completed records, distinct requests, reruns, outcome counts (failures explicit) |
| `outputs` | `attempts_sha256` (file bytes), `content_hashes_sha256`, `artifact_sha256s_sha256` (ordered lists) |
| `isolation_audit` | full audit result plus `audit_id` (SHA-256 of the result), or null if no configuration is isolated |
| `reference_semantics_for_later_evaluation` | `A01-ORACLE-1.1.0` (a label only; no reference content) |

Metric versions are recorded in the evaluation manifest, because scoring happens there.

## 2. Solver-visible manifest `A01-SOLVER-VISIBLE-MANIFEST-1.0`

This manifest holds only: the experiment id, the contract id@version, each configuration's id, representation and inference hash, and the output format `A01-PROPOSAL-1.0`.

A test checks that it contains no `ORACLE`, `reference`, `protected`, `score` or `canary` text. Isolated workers never receive it anyway; it documents what a solver may know.

## 3. Protected evaluation manifest `A01-EVAL-MANIFEST-1.0`

| Field | Content |
|---|---|
| `access` | `PROTECTED_EVALUATION_ONLY` |
| `execution_manifest_sha256` | binds the evaluation to the finalized execution |
| `reference_semantics`, `scoring_version`, `metric_registry_version` | `A01-ORACLE-1.1.0`, `A01-SCORING-1.0`, `A01-METRICS-1.0` |
| `audit_trail` | ordered events: requested → artifacts verified (count, attempts hash) → references loaded (SHA-256 per case reference) → scored (evaluation output hash) → no back-flow confirmed |

## 4. Historical reproducibility

- smoke_v1, its manifests and all historical manifests are unchanged.
- P3.6 records are frozen in `HISTORICAL_ARTIFACTS_P3_6.sha256`.
- The smoke rebuild and the freeze guard are re-verified in `docs/reports/p3_7_verification/`.
