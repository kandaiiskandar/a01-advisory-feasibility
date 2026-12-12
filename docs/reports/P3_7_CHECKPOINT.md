# P3.7 checkpoint (usage limit reached; P3.7 NOT complete)

Authorization: "P3.6 Acceptance and P3.7 Implementation Authorization". Base `88cfefe`. Not pushed.

## Completed (committed)
- **P3.7a-b** (`c809938`): Seatbelt (`sandbox-exec`) deny-by-default solver worker
  (`src/a01/experiments/isolation.py`, `worker_main.py`, `worker_adapter.py`); runtime audit with
  17 denial probes + 3 positive controls + misconfiguration negative control; process-group
  SIGTERM->SIGKILL termination with descendant kill, wait4 reaping, survivor check, bounded I/O,
  cleanup cost; non-cooperative fixture; `tests/integration/test_isolated_execution.py`.
- **P3.7c (partial)** (this commit): `artifacts.py` (A01-EXEC-ARTIFACT-1.0: content hash vs full
  artifact SHA-256, tamper tests) and `lm_binding.py` (A01-BINDING-1.1, artificial manifests only,
  approval gate refuses all real execution); `tests/unit/experiments/`.

## Outstanding
1. Verifier/representation OS isolation (A009 s.5): solver worker only is OS-isolated; UR05 stays
   OPEN for the orchestrator-side transformation and verifier boundary.
2. P3.7d experiment runner (config, schedule, resume/duplicate detection, experiment manifest
   split solver-visible vs protected, evaluation boundary audit trail).
3. P3.7e integration scenarios (A009 s.12) and reproducibility audit; schemas for new models.
4. P3.7f docs: Amendment 009, protocols/specs listed in A009 s.16, human-review packet, Pass 4
   readiness register, P3.7 report, final summary; register updates; verification logs; bundle.

## Resume
`git log --oneline -3`; venv: `uv sync --locked`; check `uv run --locked pytest -q`,
`ruff check .`, `mypy`. Continue with item 2 in `src/a01/experiments/runner.py`, reusing
`execute_attempt`, `isolated_adapter`, `seal`/`verify_artifact`, `score_run` (evaluation only after
all artifacts verify).

## Verification at this checkpoint
Full suite 2701 passed, 1 skipped (LK10); ruff and mypy clean. One earlier full-suite run had a
single failure that did not reproduce in two reruns (its test was not captured): treat as a
possible intermittent failure, most likely in the timing-sensitive isolated-execution tests,
to be investigated first on resume.

## Resolution (after resumption)
P3.7 was completed after this checkpoint; see `P3_7_REPORT.md`. The intermittent failure was traced to a test defect (a stray-process check matching shell command text) and fixed (report section 4.7).
