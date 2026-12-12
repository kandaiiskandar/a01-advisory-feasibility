# Amendment 009: integration and reproducibility protocol (P3.7)

Status: implemented in P3.7 (development scope). Authority: the researcher's "P3.6 Acceptance and P3.7 Implementation Authorization" (December 2026). Amendments 001–008, the V1.0 originals, the historical manifests, the frozen schemas and smoke_v1 are unchanged. This amendment adds infrastructure only. It adds no research algorithm and does not expand B0, T0–T3, the contract or SPATA.

## 1. Acceptance of Amendment 008 (with qualifications)

The researcher accepted the following:
- CFB-1.1;
- `SYN-EXPIRY/1`, as an artificial scope;
- the delivery-eligibility audit;
- the T0-SEM software;
- the adapter and resource infrastructure;
- R8-01..R8-10.

Some items remain outstanding:
- Human T0 review, independent verifier review and UR10 are still open. `docs/review/HUMAN_REVIEW_PACKET.md` is prepared, and every item in it is NOT_REVIEWED.
- Mutation testing is not human validation.

**Pilot departure constraint (PILOT-DEP):** trip-authorizing pilot cases need departure > simulated delivery time. The delivery-eligibility audit must be rerun on the pilot dataset before any pilot result is interpreted (see `PASS_4_READINESS_REGISTER.md`).

## 2. R8-05: two artifact identities (`A01-EXEC-ARTIFACT-1.0`)

| Identity | Scope | Purpose |
|---|---|---|
| `content_hash` (`record_content_hash_v11`, unchanged) | the A01-RUN-1.1 record without `timing` and `resources` | deterministic content identity; identical content reproduces identically |
| `artifact_sha256` | the whole stored artifact: identity, finalized record **including** timing, memory and energy observations, the content hash and the worker process report | integrity of measured results |

- **Canonical serialization:** `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`, encoded as UTF-8.
- **Hash input:** `artifact_sha256` is the SHA-256 of that serialization of `{artifact_version, identity, finalized, worker_report}`.
- **Tampering:** changing a measurement leaves `content_hash` valid and breaks `artifact_sha256`; changing content breaks both. Both cases are tested.
- **Versioning:** the label `A01-ARTIFACT-1.0` already belongs to the A004 external-artifact manifest, so the execution artifact is `A01-EXEC-ARTIFACT-1.0`.
- **Frozen versions:** `A01-RUN-1.0` and `A01-RUN-1.1` are unchanged.

## 3. R8-07: memory measures (never summed)

| Measure | Process | Scope | Field |
|---|---|---|---|
| Baseline RSS and sampled peak RSS (absolute) | orchestrator (in-process solvers) | one attempt, sampled | `resources.memory.baseline_rss_bytes`, `sampled_peak_rss_bytes` |
| Per-attempt increment | orchestrator | one attempt | derived as sampled peak minus baseline (RES33) |
| Process-lifetime high-water mark | orchestrator | process lifetime (before and after the attempt) | `process_hwm_before/after_bytes` |
| Children and descendants | orchestrator children | sampled | `child_processes_observed`, `largest_child_rss_bytes` |
| Solver-worker high-water mark | isolated worker | lifetime of that one worker (= one attempt) | `worker_report.worker_hwm_bytes` (`wait4` `ru_maxrss`) |
| Cold vs warm | either | per attempt | `execution.start_kind` (isolated workers are always COLD) |
| Accelerator | none | — | `NOT_MEASURED_NO_ACCELERATOR_BACKEND` |

These measures overlap: the orchestrator and worker measures cover different processes, and a high-water mark contains the sampled peaks. They are reported side by side and never added together. Resource thresholds stay `NOT_SET_PASS_4`.

## 4. Decisions

| ID | Decision | Document |
|---|---|---|
| A9-01 | Solver isolation uses macOS Seatbelt (`sandbox-exec`) with a deny-by-default profile and a staged copy of approved code (`A01-ISOLATION-1.0`). Subprocess, chdir or allowlist alone is rejected. | `RUNTIME_ISOLATION_PROTOCOL.md` |
| A9-02 | A runtime isolation audit runs 17 denial probes and 3 positive controls from inside the sandbox. A misconfiguration negative control must be detected. An unavailable mechanism is never a pass. | same |
| A9-03 | One worker process per attempt, under the protocol `A01-WORKER-1.0`. Termination is process-group SIGTERM, then SIGKILL after 0.5 s; observed descendants are killed; the worker is reaped and survivors are counted; input and output are bounded; failed workers are never reused; no retries; late output is discarded. | `PROCESS_EXECUTION_PROTOCOL.md` |
| A9-04 | The LM binding `A01-BINDING-1.1` uses the execution classes ARTIFICIAL_BINDING_TEST and APPROVED_MODEL_EXECUTION. Real execution is refused unless a researcher approval of the exact manifest is in the registry, and the registry is empty. `A01-BINDING-1.0` is unchanged. | `LM_BINDING_SPECIFICATION.md` |
| A9-05 | The runner `A01-RUNNER-1.0` and configuration `A01-EXPERIMENT-CONFIG-1.0` give a deterministic schedule, append-only sealed artifacts, resume without retry, explicit reruns as new attempts, and refusal of duplicates and of a changed configuration. | `EXPERIMENT_RUNNER_SPECIFICATION.md` |
| A9-06 | The execution manifest `A01-EXEC-MANIFEST-1.0`, the solver-visible manifest, and the protected evaluation manifest `A01-EVAL-MANIFEST-1.0` with an ordered audit trail. | `EXPERIMENT_MANIFEST_SPECIFICATION.md` |
| A9-07 | Evaluation boundary order: public input → isolated solver → verify → finalize and seal → manifest → verify every artifact → load references → score → confirm no back-flow. References come only from a caller-supplied provider; `a01` never imports the oracle. | runner spec §4 |
| A9-08 | The human review packet is generated from committed sources, with every item NOT_REVIEWED. | `docs/review/HUMAN_REVIEW_PACKET.md` |
| A9-09 | The Pass 4 readiness register has explicit statuses and no defaults. | `PASS_4_READINESS_REGISTER.md` |
| A9-10 | P3.6 records are frozen (`HISTORICAL_ARTIFACTS_P3_6.sha256`, 53 entries). | test_historical_artifacts |

## 5. Not authorized and not done

The following were not done:
- no model was selected or downloaded, and no inference was run;
- no pilot or held-out data was generated, and no experiment was run;
- no thresholds were set, no H1–H6 claim is made and no maritime threshold was invented;
- no SPATA work was done, and Pass 4 was not started.

All runner executions are software tests on fixtures and smoke data with B0 and scripted mocks.
