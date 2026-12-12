# P3.7 report: integration and reproducibility infrastructure (Amendment 009)

**Recommendation: CONDITIONAL GO** for the researcher's review of P3.7 as development infrastructure (§7). This is **not** a GO for Pass 4: the readiness register lists open decisions, reviews and experimental work. Nothing here is evidence for H1–H6.

## 1. Summary

| Component | State | Evidence |
|---|---|---|
| A008 acceptance; pilot departure constraint | recorded | A009 §1 |
| R8-05 artifact integrity (`A01-EXEC-ARTIFACT-1.0`) | implemented | content hash vs full artifact SHA-256; 5 tamper tests |
| R8-07 memory measures | documented; worker HWM added | A009 §3 (never summed) |
| UR05 solver isolation (Seatbelt) | implemented and audited **on the macOS dev host** | 17/17 denial probes DENIED, 3/3 positive controls ALLOWED, misconfiguration negative control detected |
| UR05 transformation/verifier OS isolation | **not implemented; open** | static boundaries and evaluation ordering only |
| Process execution and termination | implemented | non-cooperative worker and its descendant killed (SIGTERM→SIGKILL), 0 survivors, no reuse, cold reload, partial/OOM/flood typed |
| LM binding `A01-BINDING-1.1` | implemented; **artificial manifests only** | approval gate refuses all real execution |
| Runner, manifests, evaluation boundary | implemented | resume, reruns, duplicates, tampering, ordering, no back-flow; 333-attempt development run reproducible |
| Integration scenarios (A009 §12) | covered | runner and P3.5/P3.6 tests (`EXPERIMENT_RUNNER_SPECIFICATION.md` §5) |
| Human review packet | generated; **all NOT_REVIEWED** | `docs/review/HUMAN_REVIEW_PACKET.md` |
| Pass 4 readiness register | written; no defaults | `PASS_4_READINESS_REGISTER.md` |
| P3.6 freeze | 53 entries | `HISTORICAL_ARTIFACTS_P3_6.sha256` |

## 2. Deliverables

**Code (`src/a01/experiments/`):**
- `isolation.py`: stage, profile, worker process, audit;
- `worker_main.py`: in-sandbox entry point;
- `worker_adapter.py`: `IsolatedWorkerAdapter`;
- `artifacts.py`;
- `lm_binding.py`;
- `runner.py`.

The existing modules are unchanged (verified by an empty diff vs `88cfefe` over every other `a01` package, log 07).

**Scripts:**
- `run_experiment_development.py`;
- `build_human_review_packet.py`;
- `export_schemas.py`, which gains four schemas: experiment config, execution artifact, LM binding, model approval.

**Tests:**
- `tests/integration/test_isolated_execution.py`;
- `test_experiment_runner.py`;
- `test_experiment_development.py`;
- `tests/unit/experiments/test_artifacts_and_lm_binding.py`;
- `tests/unit/test_human_review_packet.py`.

Updated tests: module boundaries, scaffold, historical artifacts, schema README, and the LK10 skip text (now "UNTESTED … not a genuine held-out tuning control until the scientific protocol is executed").

**Documents:**
- in `docs/implementation/`: AMENDMENT_009, RUNTIME_ISOLATION_PROTOCOL, PROCESS_EXECUTION_PROTOCOL, LM_BINDING_SPECIFICATION, EXPERIMENT_RUNNER_SPECIFICATION, EXPERIMENT_MANIFEST_SPECIFICATION, PASS_4_READINESS_REGISTER, P3_7_IMPLEMENTATION_PLAN;
- `docs/review/HUMAN_REVIEW_PACKET.md`;
- this report and `P3_IMPLEMENTATION_FINAL_SUMMARY.md`;
- register updates: DR98–DR107, limitations 41–48, the blockers P3.7 update, traceability P37-01..08, and the reference-isolation addendum.

## 3. Verification (`docs/reports/p3_7_verification/`, fresh environment)

All 17 logs were produced at commit `cd9324b` in a fresh environment (`uv sync --locked`; Python 3.12.16, macOS 26.2 arm64) and sanitized (no host, user or path data; checked).

| Log | Check | Result |
|---|---|---|
| 01 | environment, lock check | uv 0.13.14; lock consistent; fresh sync |
| 02 | full test suite | **2783 passed, 1 skipped** (LK10, "UNTESTED", by design) |
| 03 | by marker | unit 1591, integration 886, property 23, regression 63, leakage 220 + 1 skipped; no unmarked tests |
| 04 | thorough Hypothesis profile (2000 examples) | 23 passed |
| 05 | ruff check, ruff format, mypy strict | clean; mypy 174 files clean |
| 06 | schemas | 30 checked, 0 stale; history p3_1..p3_6 intact |
| 07 | integrity | MANIFEST 28/28; historical manifests 17/13/30/40/55/47/53 OK; **empty diff vs `88cfefe`** over the V1.0 originals, all earlier historical manifests, configs, fixtures, schema history, Amendments 001–008, P3.0–P3.6 reports and logs, data, every `a01` package except `experiments`, and `reference_oracle` |
| 08 | smoke_v1 rebuild | payloads match the frozen manifests; in-tree overwrite refused (`FrozenDatasetError`, exit 1) |
| 09 | P3.7 mutation checks | **20/20 killed**. I5 and I6 were detected by a 240 s timeout: without SIGKILL, or without the individual kill of an escaped descendant, the run hangs. Two mutants (I6, A6) survived the first run and led to new tests (§4.8). Sources restored. |
| 10 | B0 development | identical to P3.4 |
| 11 | production vs oracle audit | 41 cases, 0 discrepancies |
| 12 | representations development | 16/16 examples identical |
| 13 | verification development | output identical to P3.6; 16/16 fixture content hashes identical to P3.5 |
| 14 | `make check` | lint, format, types, schemas, 2783 tests and the 28-entry integrity check all pass |
| 15 | P3.6 execution development | 18/18 configuration digests identical across two runs; no identifying data |
| 16 | P3.7 runner development (fixtures + smoke, 37 cases, 9 configurations, 333 attempts per run) | isolation audit passed (17/17 denied, 3/3 allowed); isolated B0 raw text identical to in-process B0 for 37/37 cases; resume re-executed 0 of 333; evaluation trail in the required order; one reference load per case; content hashes identical across runs, artifact hashes differ (measurements); no identifying data |
| 17 | review packet | current; 0 decisions other than NOT_REVIEWED |

**Unexplained event.** Once during P3.7f, one full-suite run did not finish: it stayed CPU-bound inside the test process (Hypothesis loaded) for about 12 minutes before I stopped it. The test involved was not identified. The next six full-suite runs, including three watched runs with verbose logging, and the verification run all finished normally in about 37 s. It is recorded as unreproduced.

**Not run or not available:**
- no language-model or accelerator test (none authorized);
- no isolation test on another OS (unavailable);
- no human review.

## 4. Problems found and fixed during P3.7

1. **Seatbelt abort at start-up (exit 134).** The profile needed read access to `/` and to the cryptexes.
2. **Python `-I` drops the script directory from `sys.path`.** The worker now inserts it explicitly. Launching the resolved interpreter path bypassed the venv, so the venv path is launched instead.
3. **Unclosed pipes** caused ResourceWarnings, which the suite treats as errors. The pipes are now closed at finalization.
4. **Races between the reaping, termination and finalization threads.** They caused a wrong `exit_status`, and a timed-out worker's report could arrive after the attempt was sealed. Fixed with reap, termination and finalization locks, idempotent finalization, and synchronous finalization on `cancel()`. Termination tests passed 3/3 repeated runs afterwards.
5. **Label clash:** `A01-ARTIFACT-1.0` already named the A004 external-artifact manifest, so the execution artifact became `A01-EXEC-ARTIFACT-1.0` before anything was published.
6. **Mutation-harness hang.** Mutant I5 (no SIGKILL) makes a non-cooperative worker unkillable, so blocking reaping waits forever. The harness now has a per-mutant timeout and counts a hang as detection; it kills only its own stray processes.
7. **Intermittent failure: root cause found and fixed.** The stray-process check in `test_non_cooperative_worker_and_descendants_are_terminated` matched any process whose command line *contained* `worker_main.py`. A shell whose own command text mentioned that file name (an editing command) was therefore counted as a surviving worker. This was reproduced deterministically by running the test from such a shell. The check now matches only an argument that *ends with* `worker_main.py`, and the reproduction passes. The termination code was not at fault.
8. **Two mutants survived the first mutation run, exposing test gaps.**
   - I6 (descendants not killed individually) survived because no test had a descendant outside the process group. A new fixture `fixture:noncooperative_escape` (the child calls `setsid()`) and a new test now cover it.
   - A6 (artificial manifest approvable) survived because no test attached an approval to an artificial binding. A new test covers it.
   - The harness clean-up also matched command text; it now matches argument names.
9. **Bundle check found a test portability defect (after the verification logs).** `test_manifests_separate_solver_visible_and_protected_information` assumed the tree is a git repository. In the extracted review bundle the runner correctly records `commit: UNAVAILABLE`, and the test now expects exactly that outside a repository. This was a test-only change, made after the logs in `p3_7_verification/` were produced. Afterwards the full suite passed in the repository and the bundle check below was repeated.

## 5. Answers to A009 requirements not covered above

- **§5 "subprocess, chdir or allowlist alone is insufficient":** isolation is kernel-enforced, and the negative control shows that widening the profile is detected.
- **§6 unavailable checks:** on a host without `sandbox-exec`, the isolation tests SKIP with the reason `UNAVAILABLE`, and the runner refuses isolated configurations. Nothing is marked passed.
- **§11 B0-ORACLE-INTENT:** it remains evaluation-only. The runner never calls it, and `a01` never imports the oracle.

## 6. Limitations

See `KNOWN_LIMITATIONS_AMENDMENTS.md` 41–48. The most important:
- isolation is verified on one macOS host, and `sandbox-exec` is deprecated;
- the transformation and verifier steps are not OS-isolated;
- isolated attempts are always cold;
- the LM binding has only been tested with artificial manifests;
- the review packet is unreviewed;
- one full-suite stall was not reproduced (§3).

The P3.5 and P3.6 mutation harnesses were not rerun: the sources they mutate are byte-identical to `88cfefe` (log 07).

## 7. Recommendation

**CONDITIONAL GO** for accepting P3.7 as development infrastructure, on these conditions:
1. The researcher accepts Seatbelt on macOS as the isolation mechanism for the development host, or names another platform. The benchmark host must repeat the audit.
2. The researcher decides how the transformation and verifier steps are to be isolated (UR05 remainder).
3. Human and independent reviews are carried out with `HUMAN_REVIEW_PACKET.md`.
4. Pass 4 decisions are taken through `PASS_4_READINESS_REGISTER.md`.

P3.7 is complete. No further phase is started.
