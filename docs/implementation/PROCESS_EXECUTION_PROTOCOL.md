# Process execution protocol `A01-WORKER-1.0` (A009 §7)

Implementation: `WorkerProcess` (`src/a01/experiments/isolation.py`), `IsolatedWorkerAdapter` (`worker_adapter.py`), orchestration by the unchanged `execute_attempt` (P3.6).

## 1. Lifecycle (one attempt)

1. **Stage.** The adapter builds one read-only code stage when it loads.
2. **Request.** Each attempt gets a fresh `attempt-*` directory: `in/request.json` (≤ 8 MiB, typed request: protocol, solver key, canonical `GenerationRequest`, optional contract), an empty `out/`, and `profile.sb`.
3. **Spawn.** `Popen([sandbox-exec, -f, profile, python, -I, -B, worker_main.py, in, out], start_new_session=True)`: a new process group with a minimal environment.
4. **Output.** Bounded pump threads read stdout (≤ 1 MiB; overflow → `OUTPUT_LIMIT`, then termination) and stderr (tail kept). Output that arrives after finalization is discarded: no late results.
5. **Typed response.**
   - Exit 0: raw text → `GenerationResult`.
   - Typed failure: the first stderr line `A01-WORKER-OUTCOME: <X>` with exit codes 3–9 → `OUT_OF_MEMORY`, `BACKEND_EXECUTION_ERROR`, `CONTEXT_CAPACITY_EXCEEDED`, `MODEL_UNAVAILABLE`, `UNSUPPORTED_BACKEND`, `LOADING_FAILURE` or `INTERRUPTED`. Any partial stdout is preserved unmodified.
   - Unknown failure → `BACKEND_EXECUTION_ERROR`.
6. **Timeout.** `execute_attempt` enforces the attempt timeout. It calls `adapter.cancel()`, which terminates **and finalizes synchronously**, so the worker report exists before the attempt is sealed. The adapter is then marked FAILED, and the next attempt reloads cold.
7. **Termination.**
   - Snapshot the descendants (psutil).
   - Send `killpg(SIGTERM)` and wait up to 0.5 s.
   - Then `killpg(SIGKILL)`, and kill every observed descendant individually, including any that left the group.
   - Reap with `os.wait4`; this also gives the worker's own `ru_maxrss`.
   - `psutil.wait_procs` counts survivors.
   - Termination is serialized by a lock, and finalization is idempotent and thread-safe.
8. **Cleanup.** The attempt directory is removed, and the cost is recorded (`cleanup_ns`). On close, the stage is removed.

## 2. Guarantees and evidence

| Guarantee | Evidence |
|---|---|
| A non-cooperative worker (ignores SIGTERM, forks a child that ignores SIGTERM, sleeps forever) is killed with its descendants | `signal_sequence == [SIGTERM, SIGKILL]`, `descendants_observed ≥ 1`, `survivors_after_termination == 0`, and no `worker_main.py` process is left (test) |
| A failed worker is never reused; no hidden retries | each timed-out attempt is `start_kind == COLD`, `lifecycle_after == FAILED`; `attempts == 1`, `retries == 0` |
| No interference with the next attempt | B0 completes normally after two non-cooperative timeouts |
| Partial output is preserved | `partial_then_crash` keeps the exact partial text; `OUTPUT_LIMIT` output is ≤ 1 MiB |
| OOM is typed | `MemoryError` in the worker → `OUT_OF_MEMORY` |
| Attempt directories are private and removed | only `code/` remains in the stage between attempts |
| Termination and cleanup costs are recorded | `termination_ns`, `cleanup_ns`, `worker_wall_ns` in `worker_report`, covered by the artifact SHA-256 |
| Isolated B0 equals in-process B0 | identical raw text, verification decision and delivered output on the fixtures (test) |

**Observed on the development host (not a benchmark):**
- isolated B0 attempt: about 0.13 s wall time, worker HWM about 41 MB;
- non-cooperative termination: about 0.51 s, dominated by the 0.5 s grace period.

## 3. Limitations

- The 0.5 s grace period is a development default, not a Pass 4 threshold.
- A descendant that daemonizes *between* the descendant snapshot and the group kill could escape the individual kill. It would still be confined by the inherited sandbox profile. That has not been observed, and it is not tested.
- Each attempt pays a process-spawn cost; with a real model, loading cost would dominate. Cold-only isolated execution is a policy choice for Pass 4.
