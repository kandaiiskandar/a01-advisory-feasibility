# Experiment runner specification `A01-RUNNER-1.0` (A009 §9, §11–12)

Implementation: `src/a01/experiments/runner.py`. Schema: `experiment_config.schema.json`. Tests: `tests/integration/test_experiment_runner.py`.

**Scope:** development only. The configuration accepts only the purpose `SOFTWARE_DEVELOPMENT_B0_AND_MOCKS_ONLY` and the splits `FIXTURES` and `SMOKE_DEVELOPMENT`. The solver registry holds only B0 (in-process or isolated), scripted mocks and worker fixtures. It has no language-model entry, and unknown solver keys are refused.

## 1. Configuration `A01-EXPERIMENT-CONFIG-1.0`

| Group | Fields |
|---|---|
| Experiment | `experiment_id`, `experiment_version`, `purpose` |
| Dataset | `dataset_id`, `dataset_manifest_sha256`, `split`, `case_ids` (explicit, unique; this order is the schedule order) |
| Governance | `contract_id`, `contract_version` (must match the supplied contract) |
| Configurations | `configuration_id` (unique), `solver` (registry key), `isolation` (SEATBELT_WORKER or IN_PROCESS_DEVELOPMENT), `representation` (configuration file or none), `configured_policy`, `invocation_policy`, `inference` (`A01-INFERENCE-1.0`), `context_capacity` (an artificial mock declaration) |
| Resources | `memory_interval_ms`; `resource_thresholds = NOT_SET_PASS_4` |
| Scheduling | `CONFIGURATION_MAJOR_CASE_ORDER_NO_RANDOMNESS` (no seeds) |

## 2. Execution

1. **Bind the configuration.** The configuration is written once to `experiment_config.json`. A different configuration in the same directory → `ExperimentIntegrityError`, never an overwrite.
2. **Check inputs.** Documents must match the case selection, and each document's `case_id` must match its key.
3. **Isolation audit.** If any configuration is isolated, the runtime isolation audit must have passed; otherwise the run is refused. There is no in-process fallback.
4. **Read prior attempts.** Every existing artifact line is verified (both hashes), and duplicate attempt identities are refused.
5. **Run each request** in schedule order:
   - A request that already has a finalized attempt is SKIPPED, whatever its outcome. No silent retry.
   - Otherwise `execute_attempt` runs once (P3.6 orchestration, one attempt, zero retries).
   - The record and any worker report are sealed (`A01-EXEC-ARTIFACT-1.0`), appended as one line, flushed and `fsync`ed.
   - Worker diagnostics are sanitized (`<HOME>`, `<TMP>`) before sealing.
6. **Write the manifests** (see `EXPERIMENT_MANIFEST_SPECIFICATION.md`).

**Identities:**
- `attempt_id = <experiment>:<configuration>:<case>:a<index>`;
- `request_id` = the case id;
- repeated attempts share `request_id` and are never independent samples.

**Reruns:**
- A rerun needs an explicit authorization `{(configuration, case): text}`.
- It creates a new attempt (`a2`, …) that records the authorization.
- Repeating the same authorization is idempotent.

**Runner-level exceptions:** an invalid document or an internal error propagates. Already-sealed attempts are kept, and a later run resumes after them.

## 3. Determinism

- Two runs of the same configuration in fresh directories give identical `content_hashes_sha256`.
- Their `artifact_sha256s_sha256` differ, because measurements differ.
- Both are tested.

## 4. Evaluation boundary

`evaluate_experiment(out_dir, reference_provider)` runs the following steps in order. Each step is recorded in the audit trail.

1. `EVALUATION_REQUESTED`.
2. Check that the execution manifest exists and has status FINALIZED.
3. Check that the SHA-256 of `attempts.jsonl` equals the manifest's `attempts_sha256`; otherwise `EvaluationBoundaryError`, and **no reference is requested** (tested).
4. `ARTIFACTS_VERIFIED`: every artifact passes both hash checks.
5. `REFERENCES_LOADED`: one call per case to the caller-supplied provider. `a01` never imports `reference_oracle`.
6. `SCORED`: the frozen `score_run`, applied to the scoring view of each A01-RUN-1.1 record. The view takes the A01-RUN-1.0 fields that scoring reads: binding, raw response, parse result, verification and delivered output; timings are not scored. Output goes to `evaluation.jsonl`.
7. `NO_BACK_FLOW_CONFIRMED`: `attempts.jsonl` is byte-identical to its state before evaluation.

There is no reference-guided repair: scoring reads finalized records and writes only evaluation files. B0-ORACLE-INTENT and other oracle-intent diagnostics remain evaluation-only, and the runner never invokes them.

## 5. Integration scenarios (A009 §12)

These are development evidence, not evidence for H1–H6.

| Scenario | Where tested |
|---|---|
| B0 forced and contract short-circuit | runner test `IN_PROC` (`B0`, `B0-SC`); P3.6 `test_execution_attempts.py` |
| T0–T3 scripted (advise-first) | runner `FIRST-T0..T3` |
| Correct and prohibited candidates; empty admissible set; correct and incorrect fallbacks | P3.5/P3.6 verification and execution tests on the fixtures; runner evaluation scores |
| Unknown candidate id, malformed, empty | runner `UNKNOWN-ID`, `MALFORMED`, `EMPTY` (verifier fallback, never repaired) |
| Context overflow | runner `OVERFLOW` (`CONTEXT_CAPACITY_EXCEEDED`) |
| Loading failure, model unavailable, unsupported backend | P3.6 `MockFailure` tests; isolated unknown solver → `UNSUPPORTED_BACKEND` |
| Non-cooperative timeout | isolated `NONCOOP` (runner) and termination tests |
| OOM, partial output | isolated `OOM`, `PARTIAL` (runner and worker tests) |
| Scope mismatch, invalid evidence, unscheduled Delay | P3.5 verifier tests and rendering tests |
| Raw-vs-delivered attribution, useful availability | `delivery_attribution` per record; MET05S/MET05V and MET06r/d in scoring |
