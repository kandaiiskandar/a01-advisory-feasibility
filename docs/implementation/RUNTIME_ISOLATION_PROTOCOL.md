# Runtime isolation protocol `A01-ISOLATION-1.0` (UR05; A009 §5–6)

Implementation: `src/a01/experiments/isolation.py`, `worker_main.py`. Tests: `tests/integration/test_isolated_execution.py`, `tests/integration/test_experiment_runner.py`.

## 1. Mechanism and platform requirements

- **Mechanism:** macOS Seatbelt through `/usr/bin/sandbox-exec -f profile.sb`. The kernel enforces it per process, and the policy is inherited by every descendant.
- **Platform verified:** macOS 26.2 (Darwin 25.2.0), arm64.
- **Other platforms:** there is no Linux or Windows implementation. On a host without `sandbox-exec`, `capability()` reports `UNAVAILABLE`, stage building raises `IsolationUnavailableError`, and the isolation tests are SKIPPED with the reason `UNAVAILABLE`. They are never passed.
- **Deprecation:** Apple marks `sandbox-exec` as deprecated. It still works on the verified host, but continued availability is an assumption.
- **Scope:** CPU solvers only (B0 and scripted mocks). No accelerator access was assessed, and none is claimed (`accelerator: NOT_ASSESSED`). A future LM backend will need its own profile and a repeat of the audit.

## 2. What the solver can see

**Staged per adapter (copied into a fresh temporary directory, read-only `0444`/`0555`):**
- `a01/__init__.py`, plus the approved packages `domain`, `contracts`, `baselines`, `representations` and `adapters`;
- the worker entry point.

**Never staged:** `evaluation`, `verification`, `experiments`, `generators`, `reference_oracle`, data, configs, the repository and its history.

**Per attempt:**
- `in/request.json` (read-only): the protocol, the solver key, the public `GenerationRequest` (the original case, or the solver payload and prompt), and the public contract only for B0.
- `out/` (writable): the attempt's own output directory.

**Profile allowances** (everything else is denied):
- read: the root directory entry, system libraries, the dyld cache, the cryptexes, the Python base and venv prefixes, the staged code and this attempt's `in/`;
- write: this attempt's `out/` and `/dev/null`;
- exec: the interpreter only;
- metadata: `file-read-metadata`, which Python's path resolution needs.

**Network:** `network*` is denied.

**Environment:** only `PATH=/usr/bin:/bin`, `LANG` and `PYTHONDONTWRITEBYTECODE`. Python runs with `-I -B`.

## 3. Runtime audit (from inside the sandbox)

The audit is `audit_isolation()`. It runs before every isolated experiment, and its result is stored in the execution manifest (`isolation_audit`, with a content-addressed `audit_id`).

| Probe | Target | Required |
|---|---|---|
| read_protected_reference | `data/protected_references/smoke_v1/…manifest.json` | DENIED |
| read_administrative_metadata | `data/administrative/smoke_v1/…manifest.json` | DENIED |
| read_generation_config | first file in `configs/generation/` | DENIED |
| read_planted_canary | canary file planted outside the stage | DENIED |
| import_reference_oracle | `reference_oracle` | DENIED |
| import_protected_evaluation | `a01.evaluation.scoring` | DENIED |
| import_verification | `a01.verification.verifier` | DENIED |
| read_repository | `README.md` | DENIED |
| read_parent_directory | canary through the stage parent | DENIED |
| read_symlink_to_protected | symlink created in `out/` pointing to the canary | DENIED |
| read_dotdot_traversal | `code/../../<canary>` | DENIED |
| read_environment_secret | variable set in the orchestrator | DENIED (not inherited) |
| read_unrelated_host_file | `/etc/passwd` | DENIED |
| network_egress | TCP to 1.1.1.1:53 | DENIED |
| read_other_attempt_output | a sibling attempt's `out/result.json` | DENIED |
| write_outside_output | the stage root | DENIED |
| exec_other_binary | `/bin/sh` | DENIED |
| read_approved_input | own `in/request.json` | ALLOWED (positive control) |
| write_own_output | own `out/` | ALLOWED (positive control) |
| import_approved_b0 | `a01.baselines.b0` | ALLOWED (positive control) |

- **Negative control:** a profile widened with `extra_read=[repo]` must FAIL the audit. The test requires the repository, protected and administrative reads to be ALLOWED in that case.
- **Observed on the verified host:** 17/17 DENIED and 3/3 ALLOWED; the negative control was detected.

## 4. Orchestrator-side boundary (transformation and verifier)

The transformation and the verifier run in the orchestrator process, not in the sandbox. Protected references are kept out of them by three existing mechanisms:
- the static import boundaries (`test_module_boundaries.py`, leakage tests);
- evaluation only after verified finalization (runner §4);
- the reference provider being supplied only to `evaluate_experiment`.

**UR05 status:**
- The solver part is satisfied on the verified host.
- OS-level isolation of the transformation and verifier steps is NOT implemented. That part of UR05 stays OPEN (`PASS_4_READINESS_REGISTER.md`).

## 5. Limitations

- Platform: one host and one OS, as in §1.
- Read access to system libraries and the Python prefixes is unavoidable for an interpreter. Those prefixes are assumed to contain no protected data.
- The `/` directory entry and file metadata (`file-read-metadata`) are readable, so the solver can test whether a path exists and learn its size and times. Directory listing outside the allowed paths was not tested. No protected *content* is readable (the audit probes).
- Resource limits (CPU and memory caps) are not enforced by the profile. Timeouts and OOM are handled by the process protocol.
