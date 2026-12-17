# P4.6-C0.1-P2-B — Common Interfaces and Integrity Inspection

| Field | Value |
|---|---|
| Phase | P4.6-C0.1, Pass 2, **Module B only** (P2-B) |
| Inspection date | 17 December 2026 |
| Repository | `a01-advisory-feasibility` (`<REPO>`), branch `main`, HEAD `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Inspector | Claude Code (research software engineer) |
| Mode | Static, read-only inspection. One Markdown report created. No code, test, application, inference or simulation executed. |
| Disposition | See §27 |

**Locator format.** `[repository-relative-path:line-start–line-end]`. Line numbers count every physical line of the file.

**Evidence classes (authorization §22):**

| Class | Meaning |
|---|---|
| VERIFIED_NORMATIVE_TEXT | Text read in a normative source |
| VERIFIED_SCHEMA_DEFINITION | Definition read in a schema file |
| VERIFIED_SOURCE_CODE | Code text read |
| STATIC_BEHAVIOUR_INFERENCE | The inspector's reading of code paths; **not executed** |
| VERIFIED_TEST_DEFINITION | A test's text exists; **does not mean it currently passes** |
| HISTORICALLY_REPORTED_TEST_RESULT | Result stated in a past report or log; not rerun |
| PROPOSED_REQUIREMENT | Requirement stated only in a proposal |
| CONFLICTING_CONTRACTS | Two sources or contracts disagree |
| NOT_LOCATED | Searched for and not found |
| UNVERIFIED_RUNTIME_BEHAVIOUR | Depends on runtime conditions not observed here |

---

## 1. Executive summary

### 1.1 Scope

P2-B inspected:
- **53 existing contract versions** (§5);
- **15 JSON schemas**;
- **21 implementation files** (19 under `src/a01/`, 2 under `scripts/`);
- **68 test definitions**, by name and where needed by assertion, from 5 test files. Another 8 test files were enumerated: 13 files hold 156 test functions in total, and targeted assertions were read in 2 of the 8.

All integrity checks passed (§3).

**Nothing was executed.** Every behavioural statement is a static reading of source code unless it is labelled as a historically reported test result.

### 1.2 Principal findings

1. **RUN-1.0 and RUN-1.1 are two separate, frozen record classes.**
   - RUN-1.1 adds an execution record, prompt, tokens, solver and external responses, delivery attribution, and a timing and resource block [src/a01/verification/execution.py:262–302].
   - It **embeds the unchanged BINDING-1.0 and the unchanged `VerificationResult` / `DeliveredOutput` classes**. Those classes fix `A01-REASON-1.0`, `A01-RENDER-1.0` and `A01-DELIVERED-1.0` as literals [src/a01/verification/records.py:146–151] [src/a01/verification/records.py:174–177] [src/a01/verification/execution.py:267–277].
2. **BINDING-1.1 is a separate contract family, not an extension of BINDING-1.0.**
   - `LMExecutionBinding` is an unrelated class: it has no `run_id`, snapshot, evaluation clock, representation binding or candidate mapping [src/a01/experiments/lm_binding.py:53–70].
   - No run record embeds it. Outside its own module and tests, no execution path calls it: `bind_lm` and `authorize_execution` are referenced only in `lm_binding.py`, its unit test and the schema exporter (STATIC_BEHAVIOUR_INFERENCE from a repository search).
   - BINDING-1.0 refuses `LANGUAGE_MODEL` [src/a01/verification/binding.py:47–53] [src/a01/verification/execution.py:374–394]. **No existing run contract can record a language-model execution.**
3. **The R1-RUNREC gap is narrower and more precise than the B2 digest states.**
   - `verify()` takes no render or reason version [src/a01/verification/verifier.py:287–292]. It always calls the rendering functions with their default `A01-RENDER-1.0` [src/a01/verification/verifier.py:409–409] [src/a01/verification/verifier.py:463–463] [src/a01/verification/rendering.py:350–357], and its reason handling uses the 1.0 register [src/a01/verification/verifier.py:44–45].
   - RENDER-1.1 and REASON-1.1 can therefore be selected only by calling those functions directly, which tests do [tests/regression/test_p4_1_r1_corrections.py:63–63]. **Neither can be applied during an execution or preserved in a run record.**
   - OUTPUT-INSTR-1.1, by contrast, is selected through the representation configuration and **is** recorded in `RUN-1.1.prompt.output_format_version` [src/a01/adapters/prompting.py:161–167] [src/a01/adapters/prompting.py:213–215].
   - R1-RUNREC is **not** a reset-record contract (contrary to [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:20–20]). It is the corrected-version integration requirement [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88].
4. **Actual input integrity is not enforced. Hashes are mostly recorded or computed, not verified.**
   - `dataset_manifest_sha256` is declared and echoed into the manifest, never checked [src/a01/experiments/runner.py:123–123] [src/a01/experiments/runner.py:390–390].
   - Case documents are parsed and their canonical hash is *computed* into the binding, with no expected value to compare against [src/a01/verification/execution.py:480–480] [src/a01/verification/binding.py:153–182].
   - The contract is matched by ID and version only [src/a01/experiments/runner.py:283–284].
   - Representation configurations are loaded by file name, unhashed [src/a01/experiments/runner.py:348–350].
   - Model file hashes are declarations inside a manifest; no code hashes actual model files [src/a01/adapters/models.py:33–36].
   - Resume re-verifies **stored execution artifacts only** [src/a01/experiments/runner.py:229–238].
5. **Hashing is consistent but not formally unified.** Four serializers share the same core rules: sorted keys, compact separators, `ensure_ascii=False`, UTF-8 [src/a01/domain/base.py:79–87] [src/a01/experiments/artifacts.py:35–38] [src/a01/verification/execution.py:305–309] [src/a01/generators/manifests.py:19–22]. Only the generator serializer sets `allow_nan=False`.
   - Time zones: `Timestamp` is an offset-preserving `AwareDatetime` [src/a01/domain/base.py:29–30]. Equal instants written with different offsets would therefore hash differently (STATIC_BEHAVIOUR_INFERENCE; UNVERIFIED_RUNTIME_BEHAVIOUR).
   - Execution order: the RUN-1.1 content hash includes `start_kind`, `generation_index` and `lifecycle_after` [src/a01/verification/execution.py:214–229] [src/a01/verification/execution.py:305–309]. Content identity therefore depends on execution order and adapter state, including whether a run was resumed.
6. **Attempt identity is partial.**
   - Existing identifiers: experiment, configuration, request (= case), attempt index, attempt ID (= `run_id`) [src/a01/experiments/artifacts.py:41–50] [src/a01/experiments/runner.py:246–247].
   - Session, repetition, retry and resume identifiers are **NOT_PRESENT**. `attempts` and `retries` are the literals 1 and 0 [src/a01/verification/execution.py:227–228].
   - A scheduled but unattempted unit is not recorded explicitly. It can be derived only from the schedule order in a manifest, and that manifest is written only at the end of a run [src/a01/experiments/runner.py:340–341] [src/a01/experiments/runner.py:411–419].
7. **Finalization is application-level append with `fsync`, not filesystem immutability.**
   - Attempts are appended, flushed and fsync'd [src/a01/experiments/runner.py:309–335].
   - The execution manifest and evaluation outputs are overwritten with `write_text`/`write_bytes` [src/a01/experiments/runner.py:250–251] [src/a01/experiments/runner.py:429–429] [src/a01/experiments/runner.py:497–497].
   - A torn final line would make `read_attempts` raise, blocking resume without any repair path (STATIC_BEHAVIOUR_INFERENCE).
8. **Isolation covers the solver worker only.**
   - Seatbelt (deny-by-default, no network, staged approved packages) confines the solver process [src/a01/experiments/isolation.py:1–24] [src/a01/experiments/isolation.py:126–145].
   - Representation, prompt construction, short-circuit evaluation and verification run unsandboxed in the orchestrator, under static import boundaries only [docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md:65–74].
   - `IN_PROCESS_DEVELOPMENT` configurations have no runtime isolation at all [src/a01/experiments/runner.py:104–108].
   - The UR05 remainder is confirmed as documented.
9. **There is no warm-worker capability.**
   - Each isolated generation launches a fresh process; there is no persistent process, reset, session or cache control [src/a01/experiments/worker_adapter.py:98–126].
   - `start_kind = WARM` means only that the adapter object was already `READY` [src/a01/verification/execution.py:411–426].
   - **Discrepancy:** A009 states "isolated workers are always COLD" [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:43–43]. Static reading indicates that later successful isolated attempts in one configuration are labelled `WARM`, because the runner reuses one adapter per configuration [src/a01/experiments/runner.py:312–329] [src/a01/experiments/worker_adapter.py:90–126]. This needs execution-based verification.
10. **Historical evidence is preserved, but the P3.7 run artifacts are not in the repository.**
    - P3.7 run1 is referenced by its attempts hash and was rescored at P4.1-R1 [docs/reports/P4_1_R1_REPORT.md:91–91] [docs/reports/P4_1_R1_REPORT.md:156–156]. The artifacts themselves sit outside version control (HISTORICALLY_REPORTED_TEST_RESULT).
    - REPRO-STALL remains an undiagnosed observation [docs/reports/P3_7_REPORT.md:78–78].

### 1.3 Counts

| Measure | Count | Where |
|---|---|---|
| Interface discrepancies recorded (unresolved) | **16** (ID-01 to ID-16) | §20 |
| Researcher decisions for C0.3 | **14** (RC-01 to RC-14) | §22 |
| Acceptance criteria | **27 PASS**, 0 FAIL, 0 BLOCKED. Six carry recorded coverage limitations. | §24 |

---

## 2. Researcher acceptance and authorization

**P2-A acceptance (researcher wording, preserved verbatim):**

> I accept the P4.6-C0.1-P2-A Normative Specifications and Governance Inspection Report within its documented inspection scope, including its recorded limitations.
>
> This acceptance acknowledges the inspection findings. It does not resolve NC-01–NC-12, approve RQ-01–RQ-18, establish scientific readiness or authorize implementation.

**P2-B authorization (verbatim):**

> I now separately authorize P4.6-C0.1-P2-B — Common Interfaces and Integrity Inspection.
>
> This authorization applies only to Module B of Pass 2.

As instructed, the acceptance is recorded here and no separate acceptance file was created.

**Boundaries:**
- The proposed B2 interface design is not an approved specification.
- NC-01–NC-12 and RQ-01–RQ-18 remain unresolved.
- Not authorized: RUN-1.2, BINDING-1.2 or INPUT-MANIFEST-1.0 implementation; schema or dependency-policy changes; runtime implementation; models; data; experiments; statistics; readiness closure; P2-C.

**Clarifications carried from the researcher's review of P2-A (§21 of the authorization).** P2-A is not edited.

| # | Clarification | Relevance to P2-B |
|---|---|---|
| 1 | A001/DR-001 already amends the interpretation of D04 §11; the need for a text amendment remains undecided | Carried forward (P2-D) |
| 2 | R1-RUNREC and WARM-WORKER are separate requirements | **Applied:** §8, §15 |
| 3 | AM02 proposes infinite failure-aware completion time; the capped deadline penalty originates in B5 | Carried forward (P2-E) |
| 4 | A P4.5-C master seed is reported; code, stream allocation and raw outputs are unavailable | Carried forward (P2-E) |
| 5 | A006 narrows operational T3 to static delegation; not automatically an implementation defect | Carried forward (P2-C) |

---

## 3. Repository and integrity preflight

| Item | Observed | P2-A §23 | Difference |
|---|---|---|---|
| Repository | `a01-advisory-feasibility`, root `<REPO>` | same | — |
| Branch / HEAD | `main` / `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`; 22 ahead of `origin/main` | same | none |
| Tracked modified / deleted / staged | 0 / 0 / 0 | 0 / 0 / 0 | none |
| Untracked entries | 35 | 35 | none |
| Registered-source directory | `docs/research/external_sources/P4_6_C0_R1/` | same | — |

**The P2-A report hash differs from the value P2-A recorded.** P2-A recorded `dd570c38…`, the hash measured before its own §23 was written. The final file hash is `7c9c7b4fff5a68ac…`. The report was not changed after delivery.

**Manifest verification (`shasum -a 256 -c`, read-only):**

| Manifest | Result |
|---|---|
| Repository `MANIFEST.sha256` | 28/28 OK; file SHA-256 prefix `36bfac8b772b9f1d` (unchanged) |
| Registered root `MANIFEST.sha256` | 23/23 OK |
| `R1_A/MANIFEST.sha256` | 6/6 OK |
| `R1_B/MANIFEST.sha256` | 10/10 OK |
| `R1_C/MANIFEST.sha256` | 3/3 OK |
| `registration/REGISTRATION_MANIFEST.sha256` | 4/4 OK |

No mandatory check failed.

---

## 4. Governing normative source inventory

| Source | Path (exact) | Sections inspected |
|---|---|---|
| D04 | `docs/research/D04_FORMAL_SPECIFICATION.md` | Def 5 (output and expiry), Def 9/10, §10.2 run record (via P2-A §7) |
| D05 Pass 3 | `docs/research/D05_PASS_3_IMPLEMENTATION.md` | runner and reproducibility (line 30) |
| A007 | `docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md` | §3 A007-01…17 |
| A008 | `…/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md` | §2, §4 [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:126–141] |
| A009 | `…/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md` | §§2–4 [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:21–61] |
| A010 | `…/AMENDMENT_010_P4_1_R1_CORRECTIONS.md` | §§11–13 [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:203–235] |
| Experiment manifest spec | `docs/implementation/EXPERIMENT_MANIFEST_SPECIFICATION.md` | all (46 lines) |
| LM binding spec | `docs/implementation/LM_BINDING_SPECIFICATION.md` | all (40 lines) |
| Runtime isolation protocol | `docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md` | §§4–5 |
| Model manifest spec | `docs/implementation/MODEL_MANIFEST_SPECIFICATION.md` | §3 |
| Runner spec | `docs/implementation/EXPERIMENT_RUNNER_SPECIFICATION.md` | §§2–3 |
| Process execution protocol | `docs/implementation/PROCESS_EXECUTION_PROTOCOL.md` | §§2–3 |
| Schema index | `schemas/README.md` | generated-schema mapping |
| Readiness register | `docs/implementation/PASS_4_READINESS_REGISTER.md` | UR05, LM-BIND, P37-D1…D8, R1-RUNREC |
| P3.7 historical records | `docs/reports/P3_7_REPORT.md`; `docs/reports/p3_7_verification/` (18 files) | §3, §6; log 16 tail |
| P4.1-R1 historical records | `docs/reports/P4_1_R1_REPORT.md`; `docs/reports/p4_1_r1_verification/` | §§2, 4, 5 |
| AM01 / AM02 | registered `R1_A/academic/` | AM01 line 321; AM02 line 75 |
| P4.6-B2 digest | registered `R1_B/design/P4_6_B2_DIGEST.md` | all (36 lines) |
| P2-A | `docs/review/…/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md` | §18 (P2-B requirements) |
| R1-D authority register | `…/registration/AUTHORITY_AND_COMPLETENESS_REGISTER.md` | AD-02, AD-05 [docs/research/external_sources/P4_6_C0_R1/registration/AUTHORITY_AND_COMPLETENESS_REGISTER.md:54–54] [docs/research/external_sources/P4_6_C0_R1/registration/AUTHORITY_AND_COMPLETENESS_REGISTER.md:57–57] |

**Name check.** All expected filenames exist as given. AM04 §10 and the P2-A request name no further interface documents. `SOLVER_ADAPTER_SPECIFICATION.md`, `PROMPT_AND_TOKENIZATION_PROTOCOL.md`, `RESOURCE_MEASUREMENT_PROTOCOL.md` and `HARDWARE_PROFILE_SPECIFICATION.md` exist [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:130–135] but were **not read** (§25).

---

## 5. Existing contract inventory

Authority key:
- **DRA** = decision recorded in an amendment;
- **IMPL** = implemented in development scope.

"Frozen" means byte copies in `schemas/history/` or historical manifests. Every schema is generated from the Pydantic model, so the schema mirrors the model [schemas/README.md:1–3].

| # | Contract ID | Version | Normative source | Schema path | Implementation path | Test path | Authority | Current status |
|---|---|---|---|---|---|---|---|---|
| 1 | A01-PROPOSAL | 1.0 | A007-01 | `schemas/common_proposal.schema.json` | `src/a01/verification/proposal.py` (CommonProposal) | `tests/unit/verification/test_proposal_parsing.py` | DRA (A007) | Active |
| 2 | A01-RAW-RESPONSE | 1.0 | A007-02 | `schemas/raw_solver_response.schema.json` | `proposal.py` (RawSolverResponse) [src/a01/verification/proposal.py:91–118] | same | DRA | Active |
| 3 | A01-PARSE | 1.0 | A007-02 | inside run-record schemas | `proposal.py` [src/a01/verification/proposal.py:38–39] | same | DRA | Active |
| 4 | A01-COMMON-JSON | 1.0 | A007-02 | inside run-record schemas | `proposal.py` | same | DRA | Active |
| 5 | A01-B0-ADAPTER | 1.0 | A007-04 | — | `proposal.py`, `b0_adapter.py` | `test_b0_adapter.py` | DRA | Active |
| 6 | **A01-RUN** | **1.0** | A007-15 | `schemas/run_record.schema.json` | `verification/records.py` [src/a01/verification/records.py:251–301] | `test_execution_attempts.py` (indirect) | DRA | Frozen; used as the scoring projection [src/a01/experiments/runner.py:448–455] |
| 7 | **A01-RUN** | **1.1** | A008 §§5–16 | `schemas/run_record_v1_1.schema.json` | `verification/execution.py` [src/a01/verification/execution.py:262–321] | `tests/integration/test_execution_attempts.py` | DRA | Active (runner) [src/a01/experiments/runner.py:393–393] |
| 8 | **A01-BINDING** | **1.0** | A007-03 | `schemas/execution_binding.schema.json` | `verification/binding.py` [src/a01/verification/binding.py:81–110] | `test_execution_attempts.py::test_language_model_adapters_cannot_be_bound` | DRA | Frozen; active in RUN-1.0/1.1 |
| 9 | **A01-BINDING** | **1.1** | A009 A9-04 | `schemas/lm_execution_binding.schema.json` | `experiments/lm_binding.py` [src/a01/experiments/lm_binding.py:53–111] | `tests/unit/experiments/test_artifacts_and_lm_binding.py` | DRA | Infrastructure only; not used by any execution path |
| 10 | A01-MODEL-APPROVAL | 1.0 | A009 A9-04 | `schemas/model_approval.schema.json` | `lm_binding.py` [src/a01/experiments/lm_binding.py:42–50] | same | DRA | No approval exists |
| 11 | A01-DELIVERED | 1.0 | A007 | `schemas/delivered_output.schema.json` | `records.py` [src/a01/verification/records.py:174–212] | verifier tests | DRA | Frozen literal |
| 12 | A01-VERIFIER | 1.0 | A007-05 | `schemas/verification_result.schema.json` | `records.py`, `verifier.py` | `test_verifier.py` | DRA | Frozen literal |
| 13 | A01-REJECT | 1.0 | A007-10 | same | `records.py` [src/a01/verification/records.py:34–34] | same | DRA | Frozen literal |
| 14 | A01-EXECUTION | 1.0 | A008 §13–14 | inside `run_record_v1_1` | `execution.py` [src/a01/verification/execution.py:214–246] | `test_execution_attempts.py` | DRA | Active |
| 15 | A01-SHORT-CIRCUIT | 1.0 | A008 §13 | inside `run_record_v1_1` | `execution.py` [src/a01/verification/execution.py:199–211] | same | DRA | Active |
| 16 | A01-EXEC-ARTIFACT | 1.0 | A009 §2 | `schemas/execution_artifact.schema.json` | `experiments/artifacts.py` [src/a01/experiments/artifacts.py:53–97] | `test_artifacts_and_lm_binding.py` | DRA | Active |
| 17 | A01-EXEC-MANIFEST | 1.0 | A009 A9-06 | — (untyped dict) | `runner.py` [src/a01/experiments/runner.py:371–429] | `test_experiment_runner.py` | DRA | Active; no schema (§9) |
| 18 | A01-SOLVER-VISIBLE-MANIFEST | 1.0 | A9-06 | — | `runner.py` [src/a01/experiments/runner.py:430–440] | same | DRA | Active |
| 19 | A01-EVAL-MANIFEST | 1.0 | A9-06 | — | `runner.py` [src/a01/experiments/runner.py:502–511] | same | DRA | Active |
| 20 | A01-RUNNER | 1.0 | A9-05 | — | `runner.py` [src/a01/experiments/runner.py:87–92] | same | DRA | Development scope only |
| 21 | A01-EXPERIMENT-CONFIG | 1.0 | A9-05 | `schemas/experiment_config.schema.json` | `runner.py` [src/a01/experiments/runner.py:104–146] | same | DRA | `split ∈ {FIXTURES, SMOKE_DEVELOPMENT}` only |
| 22 | A01-ADAPTER | 1.0 | A008 §5 | `schemas/adapter_identity.schema.json` | `adapters/base.py` [src/a01/adapters/base.py:150–160] | `test_adapter_base.py` | DRA | Active |
| 23 | A01-INFERENCE | 1.0 | A008 §5 | `schemas/inference_config.schema.json` | `adapters/base.py` [src/a01/adapters/base.py:120–148] | same | DRA | Active (`NO_RETRY` literal) |
| 24 | A01-PROMPT | 1.0 | A008 §7 | inside `run_record_v1_1` | `adapters/prompting.py` [src/a01/adapters/prompting.py:28–28] | `test_prompting_and_tokens.py` | DRA | Active |
| 25 | A01-CONTEXT | 1.0 | A008 §8 | inside `run_record_v1_1` | `adapters/tokenization.py` | same | DRA | Active |
| 26 | A01-TOKEN | 1.0 | A008 §7 | inside | `tokenization.py` | same | DRA | Active |
| 27 | A01-OUTPUT-INSTR | 1.0 | A008 §7 | enum in `run_record_v1_1` | `prompting.py` [src/a01/adapters/prompting.py:29–29] | same | DRA | Default; historical |
| 28 | A01-OUTPUT-INSTR | 1.1 | A010 §7 | enum in `run_record_v1_1` (line 967) | `prompting.py` [src/a01/adapters/prompting.py:57–57] | `test_p4_1_r1_corrections.py` | DRA | Selectable via instructions 0.2 |
| 29 | A01-MODEL-MANIFEST | 1.0 | A008 §6 | inside `model_register`, `lm_execution_binding` | `adapters/models.py` [src/a01/adapters/models.py:39–80] | `test_resources_hardware_models.py` | DRA | All `NOT_SELECTED_PASS_4` |
| 30 | A01-MODEL-REGISTER | 0.1 | A008 §6 | `schemas/model_register.schema.json` | `models.py` [src/a01/adapters/models.py:102–113] | same | DRA | Provisional |
| 31 | A01-HARDWARE | 1.0 | A008 §12 | `schemas/hardware_profile.schema.json` | `adapters/hardware.py` | same | DRA | Active |
| 32 | A01-RESOURCE | 1.0 | A008 §§9–11 | `schemas/resource_metric.schema.json` | `adapters/resources.py` | — | DRA | Active |
| 33 | A01-WORKER | 1.0 | A9-03 | — | `experiments/isolation.py`, `worker_main.py` [src/a01/experiments/isolation.py:47–47] | `test_isolated_execution.py` | DRA | Active |
| 34 | A01-ISOLATION | 1.0 | A9-01 | — | `isolation.py` [src/a01/experiments/isolation.py:46–46] | same | DRA | Active (macOS) |
| 35 | A01-ISOLATION-AUDIT | 1.0 | A9-02 | — | `isolation.py` [src/a01/experiments/isolation.py:342–351] | same | DRA | Active |
| 36–37 | A01-REASON | 1.0 / 1.1 | A007-08 / A010 §9 | 1.0 const in `verification_result` | `reason_codes.py` [src/a01/verification/reason_codes.py:42–42] [src/a01/verification/reason_codes.py:256–256] | `test_reason_codes.py`; `test_p4_1_r1_corrections.py` | DRA | 1.1 **not reachable from `verify`** |
| 38–39 | A01-RENDER | 1.0 / 1.1 | A007-09 / A010 §9 | 1.0 const in `verification_result` | `rendering.py` [src/a01/verification/rendering.py:40–45] | `test_rendering.py`; P4.1-R1 regression | DRA | 1.1 **not reachable from `verify`** |
| 40–41 | A01-SCORING | 1.0 / 1.1 | A007 / A010 §3 | `run_score.schema.json` / `run_score_v1_1.schema.json` | `evaluation/scoring.py`, `scoring_v11.py` | P4.1-R1 regression | DRA | Runner evaluates with 1.1 [src/a01/experiments/runner.py:507–507] |
| 42–43 | A01-METRICS | 1.0 / 1.1 | A007-12 / A010 §3–4 | `metric_value.schema.json` (1.0) | `metrics.py`, `metrics_v11.py` | same | DRA | Runner records 1.1 |
| 44–45 | A01-SOLVER-INSTR | 0.1 / 0.2 | A006 / A010 §5 | `representation_config.schema.json` | `representations/instructions.py` | P4.1-R1 regression | DRA | Selected by representation configuration |
| 46–47 | A01-REPR-SEMANTICS | 0.1 / 0.2 | A006 / A010 §2 | same | `representations/semantics.py` | same | DRA | Selected by representation configuration |
| 48–49 | Representation configuration (`A01-REPR-CONFIG`) | 0.1.0 / 0.2.0 | A006 / A010 §2 | same | `configs/representations/t{0..3}_v0_{1,2}.json` | same | DRA | Both present |
| 50 | A01-REPR-PAYLOAD | 0.1 | A006 | `solver_payload.schema.json` | `representations/base.py` | representation tests | DRA | Active |
| 51 | A01-REPR-META | 0.1 | A006 | `representation_result.schema.json` | `representations/base.py` [src/a01/representations/base.py:256–270] | same | DRA | Active |
| 52 | A01-ARTIFACT (dataset manifest) | 1.0 | A004/DS-06 | `schemas/artifact_manifest.schema.json` | `domain/artifacts.py` [src/a01/domain/artifacts.py:120–137] | `test_smoke_dataset.py` | DRA | Active |
| 53 | A01-RESOURCE-METRICS | 1.0 | A008 §17 | — | `evaluation/resource_metrics.py` | — | DRA | Active |

**Proposed contracts: no definition located in the repository (NOT_LOCATED).**

| Proposed contract | Source | Status |
|---|---|---|
| INPUT-MANIFEST-1.0 | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:13–15] | PROPOSED_REQUIREMENT. Name absent from `src/`, `schemas/` and `docs/implementation/`. |
| RUN-1.2 | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:19–19] | PROPOSED_REQUIREMENT |
| BINDING-1.2 | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:19–19] | PROPOSED_REQUIREMENT. "extend historical RUN-1.1" does not say which binding it extends (ID-03). |
| GENERATION-MANIFEST-2.0 | B4 | Out of P2-B scope (P2-D) |

---

## 6. RUN contract inspection

### 6.1 Field matrix

| Field or property | RUN-1.0 [src/a01/verification/records.py:251–277] | RUN-1.1 [src/a01/verification/execution.py:262–302] | Difference | Existing validation | Proposed B2 requirement [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:19–19] |
|---|---|---|---|---|---|
| Record version | REQUIRED literal `A01-RUN-1.0` | REQUIRED literal `A01-RUN-1.1` | Separate classes | Pydantic literal | RUN-1.2 |
| Synthetic notice | REQUIRED literal | REQUIRED literal | same | literal | — |
| Record identity (`run_id`) | DERIVED from `binding.run_id` | DERIVED from `binding.run_id`; equals the runner's `attempt_id` [src/a01/experiments/runner.py:330–332] | — | verification run ID must equal binding run ID | run and attempt identities |
| Case identity and hash | via binding: `case_id`, `case_hash`, `case_schema_version`, `snapshot_id` | same | none | binding hash checked [src/a01/verification/execution.py:297–298] | manifest hash |
| Configuration identity | `binding.solver.config_id` (synthesized `"{adapter}-{policy}"`, version `1.0.0`) [src/a01/verification/execution.py:388–389] | same, plus `execution.inference` and `inference_sha256` | RUN-1.1 adds inference | `inference_sha256` must equal the hash [src/a01/verification/execution.py:233–234] | configuration |
| Original input identity | `binding.representation.original_case_hash` | same | none | computed, not compared with an expected value | per-document verified hash |
| Representation identity | `binding.representation`: ID, version, config ID and version, `finalized_content_hash`, mapping [src/a01/verification/binding.py:63–78] | same | none | "only a TASK_REPRESENTATION has a config and a finalized hash" | semantics and instruction versions |
| Semantics / instruction version | NOT_PRESENT | NOT_PRESENT explicitly. Inside the hashed metadata only [src/a01/representations/base.py:256–270] | — | — | required |
| Output-instruction version | NOT_PRESENT | VERSION_DEPENDENT: `prompt.output_format_version` when a prompt is built [src/a01/adapters/prompting.py:213–215] | added in 1.1 | enum (1.0, 1.1) | required |
| Reason / render version | REQUIRED literal 1.0 in `verification` [src/a01/verification/records.py:149–150] | same literal 1.0 | none | literal | 1.1 required |
| Solver identity | `binding.solver`: ID, version, kind ∈ {DETERMINISTIC_BASELINE, SCRIPTED_MOCK_NOT_AI} [src/a01/verification/binding.py:47–53] | same, plus `execution.adapter` (`AdapterIdentity`, including `model_manifest_id/sha256`, `backend`) [src/a01/adapters/base.py:150–160] | adapter identity added | LANGUAGE_MODEL refused [src/a01/verification/execution.py:380–384] | solver kind |
| Model / backend identity | NOT_PRESENT | OPTIONAL in `AdapterIdentity` (null for B0 and mocks) | added | none (no manifest check) | model binding |
| Execution policy | `binding.invocation_policy`, `delivery_mode` | same, plus `execution.invocation_policy` (must agree) [src/a01/verification/execution.py:293–294] | consistency check | yes | — |
| Execution binding | REQUIRED BINDING-1.0 | REQUIRED BINDING-1.0 | none | binding validators [src/a01/verification/binding.py:81–110] | separate model, execution and evaluation bindings |
| Raw solver outcome | `raw_response`, `raw_sha256` | `solver_response`, `external_response`, `raw_response`, `raw_sha256` | origin split | "exactly the solver's or the external response" [src/a01/verification/execution.py:286–292] | — |
| Parsed proposal | REQUIRED `parse_result` | same | none | — | — |
| Verification outcome | REQUIRED `VerificationResult` | same class | none | binding hash match | — |
| Delivered response | REQUIRED `DeliveredOutput` (`A01-DELIVERED-1.0`) | same | none | delivery mode follows binding (1.0 only) | — |
| Outcome attribution | NOT_PRESENT | REQUIRED `delivery_attribution` [src/a01/verification/execution.py:278–285] | added (A010 §3) | must equal `attribution(origin, delivered)` | — |
| Execution status / outcome | NOT_PRESENT | REQUIRED `execution.outcome` (10 values) [src/a01/adapters/base.py:61–75] | added | origin/outcome consistency [src/a01/verification/execution.py:231–246] | status |
| Attempt / retry | NOT_PRESENT | `attempts: Literal[1]`, `retries: Literal[0]` [src/a01/verification/execution.py:227–228] | added | literal | attempt, session, order |
| Start kind / generation index | NOT_PRESENT | REQUIRED `start_kind`, `generation_index`, `lifecycle_after` | added | index iff invoked | session and reset evidence (WARM-WORKER) |
| Prompt | NOT_PRESENT | VERSION_DEPENDENT `FormattedPrompt` | added | present iff built [src/a01/verification/execution.py:299–301] | template arguments |
| Tokens / context | NOT_PRESENT (resources hold a fixed literal) | REQUIRED `TokenRecord` [src/a01/verification/execution.py:249–254] | added | status literals | — |
| Resource measurements | `ResourceRecord` with null and fixed status literals (`NOT_MEASURED_P3_6`) [src/a01/verification/records.py:237–249]; `stage_timings`, `end_to_end_wall_clock_ns` | `timing: TimingRecord`, `resources: ResourceRecordV11` (memory, energy) | substantive | — | measurements |
| Timestamps (wall clock) | NOT_PRESENT. Only the evaluation and simulated delivery times in the binding. | NOT_PRESENT (the same two binding times; durations only) | — | delivery not before evaluation [src/a01/verification/binding.py:98–100] | execution order |
| Content hash | `FinalizedRunRecord.content_hash` = canonical hash with timings blanked [src/a01/verification/records.py:279–297] | `FinalizedRunRecordV11.content_hash` = canonical dump **excluding** `timing` and `resources` [src/a01/verification/execution.py:305–321] | different exclusion mechanism | recomputed on validation | content identity |
| Complete artifact hash | NOT_PRESENT | NOT_PRESENT in RUN. Provided by `A01-EXEC-ARTIFACT-1.0` [src/a01/experiments/artifacts.py:53–69] | outside RUN | recomputed by `verify_artifact` | — |
| Finalization | `finalize()` before evaluation [src/a01/verification/records.py:300–301] | constructed in `execute_attempt` [src/a01/verification/execution.py:621–621]; re-sealed in `seal` [src/a01/experiments/artifacts.py:72–82] | — | hash validator | immutable records |

### 6.2 Schema validation vs runtime enforcement

**Schema files** (VERIFIED_SCHEMA_DEFINITION) encode types, enums and literals. For example, `run_record_v1_1.schema.json` pins `A01-RUN-1.1`, `A01-BINDING-1.0`, `A01-REASON-1.0`, `A01-RENDER-1.0` and `A01-DELIVERED-1.0`, and lists OUTPUT-INSTR 1.0 and 1.1 (schema lines 963–971).

**Pydantic validators** (VERIFIED_SOURCE_CODE) carry the cross-field rules. Schemas do not express them, so a third-party validator using only the JSON schema would accept records that the Pydantic model rejects (STATIC_BEHAVIOUR_INFERENCE). The rules are:
- hash equalities;
- origin consistency;
- binding and verification agreement;
- prompt presence.

### 6.3 Existing coverage of B2 RUN requirements

| B2 element | RUN-1.1 coverage |
|---|---|
| Run, case, configuration, solver kind, status, output, measurements | Present (subject to the identity caveats above) |
| Attempt | Present partially, through EXEC-ARTIFACT |
| Manifest hash | NOT_PRESENT in the record |
| Semantics, instruction, reasoning and rendering versions | Absent or fixed at 1.0 |
| Template arguments | NOT_PRESENT (only template ID, revision and source) |
| Model binding | NOT_PRESENT |
| Session, execution order | NOT_PRESENT |

---

## 7. BINDING contract inspection (AD-02; RQ-08)

| Property | BINDING-1.0 | BINDING-1.1 | Evidence | Relationship |
|---|---|---|---|---|
| 1. Purpose | Trusted orchestration envelope; the only source of case, snapshot, contract, clock and mapping the verifier accepts | Language-model identity and configuration binding with an approval gate | [src/a01/verification/binding.py:1–17] [src/a01/experiments/lm_binding.py:1–18] | Different purposes |
| 2. Fields | `run_id`, `case_id`, `case_hash`, `case_schema_version`, `snapshot_id`, `contract_id`, `contract_version`, evaluation clock and time, `simulated_delivery_time`, `solver` (`SolverIdentity`), `representation` (`RepresentationBinding` with mapping), `invocation_policy`, `delivery_mode` | `execution_class`, `solver_kind`, `case_id`, `case_sha256`, `contract_id`, `contract_version`, `configured_policy` (C1–C3), `invocation_policy`, `manifest` + SHA, `inference` + SHA, `hardware` + SHA, `prompt`, `approval` | [src/a01/verification/binding.py:81–96] [src/a01/experiments/lm_binding.py:53–70] | **Disjoint in part.** 1.1 has no run ID, snapshot, clocks, representation binding or mapping. 1.0 has no model, inference, hardware, prompt or approval. |
| 3. Owner | `verification/binding.py`; built by `execute_attempt` via `bind()` [src/a01/verification/execution.py:516–523] | `experiments/lm_binding.py`; built only by `bind_lm` | code search | Different modules |
| 4. Validation | delivery ≥ evaluation; delivery mode follows policy C2 [src/a01/verification/binding.py:98–109]; solver kind restricted to baseline and mock [src/a01/verification/binding.py:53–53] | manifest SELECTED; three SHA equalities; decoding and budget declared; model chat template matches manifest; observed hardware; artificial vs approved class rules [src/a01/experiments/lm_binding.py:72–111] | code | Independent rule sets |
| 5. Hash / identity | `binding_hash = canonical_hash(binding)` [src/a01/verification/binding.py:112–113]; checked by the run record [src/a01/verification/execution.py:297–298] | Component SHAs via `sha256_of` [src/a01/experiments/lm_binding.py:38–39]; no whole-binding hash function | code | Different identity semantics |
| 6. Relation to RUN | Embedded in RUN-1.0 and RUN-1.1 (`binding: ExecutionBinding`) | **Not referenced by any RUN contract** | [src/a01/verification/execution.py:267–267] | 1.1 is outside the run record |
| 7. Relation to MODEL-APPROVAL | none | Optional `approval`; APPROVED class requires a matching manifest ID and SHA [src/a01/experiments/lm_binding.py:102–110] | code | 1.1 only |
| 8. Relation to authorization | none (development registry restricts solvers [src/a01/experiments/runner.py:160–193]) | `authorize_execution` requires the approval to be in a caller-supplied registry [src/a01/experiments/lm_binding.py:135–141]; no registry file exists (STATIC_BEHAVIOUR_INFERENCE) | code; [docs/implementation/LM_BINDING_SPECIFICATION.md:29–31] | 1.1 only |
| 9. Failure | Pydantic `ValueError`; `UnsupportedSolverKindError` for LANGUAGE_MODEL [src/a01/verification/execution.py:374–384] | `ValueError` at validation; `ModelExecutionNotAuthorizedError` | code | — |
| 10. Historical versions | Frozen since P3.5; schema byte copies in `schemas/history/` | Introduced P3.7; frozen with the P3.7 schemas [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:233–233] | [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:60–61] | — |

**Determination (VERIFIED_SOURCE_CODE plus STATIC_BEHAVIOUR_INFERENCE).** BINDING-1.1 is a **separate contract family** that happens to share the "BINDING" label and the next version number:
- it does not subclass or embed BINDING-1.0;
- it cannot substitute for it in a run record;
- no orchestration path invokes it.

Its own docstring and spec state that BINDING-1.0 is "frozen and unchanged" [src/a01/experiments/lm_binding.py:3–8] [docs/implementation/LM_BINDING_SPECIFICATION.md:3–3]. **Version ordering does not imply inheritance here.**

**AM01 and AM02 references.**
- AM01: "Bind approved versions of … and applicable BINDING-1.1" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:321–321].
- AM02 lists "A01-BINDING-1.1" among "candidate corrected paths" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:75–75].

**Discrepancy (ID-02).** BINDING-1.1 is not a corrected version of BINDING-1.0 and is not wired to any run record. Binding it "alongside" corrected versions would require a run contract that does not yet exist. The documents are not modified.

**Candidate reconciliation options (not selected):**
- (a) a future run record carrying both an execution binding and a reference to, or embedding of, an LM binding;
- (b) a unified successor binding;
- (c) keep the families separate and link them by hash in a new attempt-level record.

Each option has compatibility implications for the frozen RUN-1.1 (§16).

---

## 8. Corrected-version and R1-RUNREC inspection (AD-05)

| Component | Historical version | Corrected version | Default behaviour | Selection mechanism | Recorded in RUN | Bound by BINDING | Compatibility status |
|---|---|---|---|---|---|---|---|
| Representation configuration | 0.1.0 | 0.2.0 | Chosen by file name in `SolverConfiguration.representation` [src/a01/experiments/runner.py:108–108] | configuration file | `binding.representation.representation_version` and `config_version` | via `finalized_content_hash` (BINDING-1.0) | Both coexist |
| REPR-SEMANTICS | 0.1 | 0.2 | from configuration [src/a01/representations/base.py:94–95] | configuration file | **Not explicit.** Present only in transformation metadata, which is hashed into `finalized_content_hash`; the metadata is not stored in RUN | indirectly (hash) | Recoverable only by re-transforming |
| SOLVER-INSTR | 0.1 | 0.2 | from configuration | configuration file | Not explicit (as above); prompt text recorded | indirectly | as above |
| OUTPUT-INSTR | 1.0 | 1.1 | **Determined by instruction version** (0.1 → 1.0; 0.2 → 1.1) [src/a01/adapters/prompting.py:161–167] | implicit via SOLVER-INSTR | **Yes:** `prompt.output_format_version` [src/a01/adapters/prompting.py:213–215] | no | Schema enum includes 1.1 |
| REASON | 1.0 | 1.1 | 1.0 everywhere in `verify` [src/a01/verification/verifier.py:44–45] [src/a01/verification/verifier.py:375–375] | function argument only (rendering) | Literal 1.0 [src/a01/verification/records.py:149–149] | no | **Cannot be recorded** |
| RENDER | 1.0 | 1.1 | `render_version=RENDER_VERSION` defaults [src/a01/verification/rendering.py:350–357] [src/a01/verification/rendering.py:410–414]; `verify` passes none [src/a01/verification/verifier.py:409–409] | direct call only | Literal 1.0 [src/a01/verification/records.py:150–150] | no | **Cannot be applied in execution or recorded** |
| SCORING | 1.0 | 1.1 | Runner evaluation hard-codes 1.1 [src/a01/experiments/runner.py:493–494] [src/a01/experiments/runner.py:507–507] | code (evaluation) | Not in RUN; in `evaluation_manifest.json` | no | 1.0 still importable |
| METRICS | 1.0 | 1.1 | Runner evaluation records 1.1 [src/a01/experiments/runner.py:508–508] | code | Evaluation manifest | no | as above |
| EXEC manifest "renderer" field | — | — | Records `RENDER_VERSION` = 1.0 [src/a01/experiments/runner.py:396–396] | constant | manifest | — | Accurate for current behaviour |

### 8.1 Capability trace

The five capabilities in the authorization are separate.

| Capability | OUTPUT-INSTR-1.1 | REPR-SEMANTICS-0.2 / SOLVER-INSTR-0.2 | REASON-1.1 / RENDER-1.1 | SCORING-1.1 / METRICS-1.1 |
|---|---|---|---|---|
| 1. Selected explicitly | yes (via configuration) | yes (configuration file) | **no** (no path through `verify` or `execute_attempt`) | not configurable (hard-coded) |
| 2. Applied during execution | yes | yes | **no** | n/a (evaluation) |
| 3. Preserved in the final record | yes | indirectly (hash only) | **no** (1.0 literals) | evaluation manifest only |
| 4. Independently verified afterward | prompt text and SHA recorded | only by recomputing the transformation | no | evaluation SHA recorded |
| 5. Reproducible from the record | yes, if the configuration files are available | requires the configuration file, which is **unhashed** in the run | no | yes, from attempts and references |

All entries are STATIC_BEHAVIOUR_INFERENCE from the cited code.

### 8.2 Precise remaining R1-RUNREC gap

The register states: "render/reason 1.1 and the output-instruction version are not yet part of a run-record contract (RUN-1.0 literals)" [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88]. A010 §12 confirms that run records carry `render_version = A01-RENDER-1.0` [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:226–226].

On inspection:
- **(i) Reason and render 1.1:** no execution-time selection mechanism and no field able to hold 1.1. This is the core gap.
- **(ii) Output instruction:** already recorded in RUN-1.1 when a prompt exists. That part of the register text appears satisfied for prompt solvers. For B0, no prompt exists and the field is absent by design. This is a refinement of the register reading; **the register status is not changed**.
- **(iii) Semantics and instruction versions:** recorded only indirectly. B2 asks for them explicitly [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:19–19].

**R1-RUNREC is distinct from WARM-WORKER.**
- R1-RUNREC concerns corrected-version selection, application and recording.
- WARM-WORKER concerns persistent execution, request-state reset and session evidence (P37-D5) [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50].
- The B2 sentence "R1-RUNREC records reset policy, session, attempt and observed reset outcome" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:20–20] conflates them. It is recorded as **CONFLICTING_CONTRACTS (ID-05)** and not repeated as a finding.

---

## 9. Manifest and actual-input integrity inspection

### 9.1 Existing manifests

| Manifest | Version | Purpose | Artifacts registered | Hash algorithm and input | Expected-hash source | Verification location and frequency | Failure handling | Relation to RUN / approval / resume | Metadata only or content |
|---|---|---|---|---|---|---|---|---|---|
| Repository `MANIFEST.sha256` | — (shasum text) | V1.0 originals | 28 files | SHA-256 of raw bytes | committed file | `tests/integration/test_source_integrity.py` (definition) and manual | test failure | none | content (raw bytes) |
| `HISTORICAL_ARTIFACTS_P3_*.sha256` | — | frozen historical records and schemas | per phase (e.g. P3.7: 62 files [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:230–233]) | SHA-256 raw bytes | committed | `test_historical_artifacts.py::test_historical_artifact_is_unchanged` [tests/integration/test_historical_artifacts.py:255–259] | test failure | none | content |
| Dataset manifest `A01-ARTIFACT-1.0` | 1.0 | external dataset artifacts (smoke_v1) | files with SHA, size, record count; `ContractIdentity.sha256`; `generation_config_sha256`; source identity [src/a01/domain/artifacts.py:77–137] | SHA-256 of raw file bytes [src/a01/generators/manifests.py:39–48]; the contract SHA is of raw contract file bytes (build script line 410) | computed at build time | `test_smoke_dataset.py::test_committed_manifests_match_the_rebuild` (definition) | test failure | **Not consulted by the runner** | content at build and test time only |
| Experiment configuration | `A01-EXPERIMENT-CONFIG-1.0` | binds `out_dir` to a configuration | configuration incl. `dataset_manifest_sha256` (declared) [src/a01/experiments/runner.py:115–146] | SHA-256 of canonical dump [src/a01/experiments/runner.py:144–146] | stored `experiment_config.json` | at each `run_experiment` call [src/a01/experiments/runner.py:276–281] | `ExperimentIntegrityError` | resume guard | metadata (configuration content) |
| Execution manifest | `A01-EXEC-MANIFEST-1.0` | finalized execution summary | configuration SHA, dataset ID/split/declared manifest SHA, case-selection SHA, versions, inference SHAs, schedule order, git and uv.lock SHA, hardware, attempt counts, outputs (attempts SHA, content-hash list SHA, artifact-SHA list SHA), isolation audit [src/a01/experiments/runner.py:382–427] | SHA-256 of raw `attempts.jsonl` bytes and canonical lists | computed at write | read by `evaluate_experiment` (attempts SHA) [src/a01/experiments/runner.py:466–468] | `EvaluationBoundaryError` | evaluation boundary | content of attempts; **metadata for inputs** |
| Solver-visible manifest | `A01-SOLVER-VISIBLE-MANIFEST-1.0` | public subset | configuration IDs, representation names, inference SHAs [src/a01/experiments/runner.py:430–440] | — | — | not verified | — | — | metadata |
| Evaluation manifest | `A01-EVAL-MANIFEST-1.0` | protected audit trail | execution manifest SHA, versions, ordered trail with reference and evaluation SHAs [src/a01/experiments/runner.py:502–511] | SHA-256 raw bytes and canonical | computed | not re-verified by code | — | after finalization | content |
| Model register / manifest | `A01-MODEL-REGISTER-0.1` / `A01-MODEL-MANIFEST-1.0` | model identity | `files: (path, sha256, size)` [src/a01/adapters/models.py:33–56] | declared hex strings | **declared only** | validators check presence and format only [src/a01/adapters/models.py:66–80] | `ValueError` | BINDING-1.1 manifest SHA | **metadata; no file hashing code** |
| Execution artifact | `A01-EXEC-ARTIFACT-1.0` | per-attempt integrity | identity, finalized record, worker report [src/a01/experiments/artifacts.py:53–69] | SHA-256 canonical | self-recorded | `verify_artifact` on every `read_attempts` (each run, resume and evaluation) [src/a01/experiments/runner.py:229–238] | `ArtifactIntegrityError` | resume and evaluation | content (self-consistency) |

### 9.2 Coverage of the four proposed integrity classes [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:13–14]

| Artifact class | Existing manifest coverage | Actual hash verification | Verification timing | Failure response | Missing capability |
|---|---|---|---|---|---|
| 1. Individual document content | Dataset manifest hashes JSONL files, not individual documents. The runner receives documents in memory. | **None at execution.** The binding records a *computed* `case_hash` of the parsed model [src/a01/verification/binding.py:167–167]. | none (build and test time only) | runner checks the `case_id` key only [src/a01/experiments/runner.py:285–289] | Per-document expected hash, trusted source, pre-execution and resume check |
| 2. Canonical contract content | Dataset manifest `ContractIdentity.sha256` (raw bytes) | **None at execution.** ID and version equality only [src/a01/experiments/runner.py:283–284] | — | `ExperimentIntegrityError` on ID/version mismatch | Canonical contract hash compared with a registered expectation |
| 3. Representation configuration content | none | **None.** Loaded by name [src/a01/experiments/runner.py:348–350]; `finalized_content_hash` covers the *output* of the transformation, not the configuration file | — | — | Configuration file hash check |
| 4. Model artifact files | Model manifest `files` (declared) | **None.** No code reads model files | — | — | File hashing, trusted registration, pre-load and resume verification |

### 9.3 Distinctions (authorization §11)

| Hash state | Examples |
|---|---|
| Recorded | `dataset_manifest_sha256`; model `FileHash.sha256`; `uv_lock_sha256` |
| Computed | `case_hash`, `original_case_hash`, `finalized_content_hash`, `inference_sha256`, prompt SHA, content and artifact hashes |
| Verified against an expected value | content hash (self, on validation); artifact SHA (self); `attempts_sha256` against the execution manifest at evaluation; experiment configuration SHA against the bound configuration; BINDING-1.1 component SHAs (self-consistency) |
| Trusted expected-hash source | **NOT_PRESENT** for inputs. B2 itself notes "Expected hashes require a trusted registration boundary" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:13–13]. |
| Authorization decision | development solver registry; isolation audit pass; `authorize_execution` (BINDING-1.1, unused) |

---

## 10. Hashing and canonicalization semantics

| Hash type | Input | Included / excluded fields | Serialization rules | Self-hash exclusion | Recomputation |
|---|---|---|---|---|---|
| `canonical_hash` (domain) | any Pydantic model | all fields, defaults and nulls included (`model_dump(mode="json")`) | `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)`, UTF-8 [src/a01/domain/base.py:79–87] | n/a | case, binding, contract |
| RUN-1.0 content | `RunRecord` | timings blanked by `model_copy`; `resources` included but constant [src/a01/verification/records.py:279–283] | as `canonical_hash` | separate wrapper | `FinalizedRunRecord` validator [src/a01/verification/records.py:293–297] |
| RUN-1.1 content | `RunRecordV11` | **excludes** `timing`, `resources`; **includes** `execution.start_kind`, `generation_index`, `lifecycle_after`, `error_detail`, tokens, prompt [src/a01/verification/execution.py:305–309] | same rules, inline | wrapper | `FinalizedRunRecordV11` validator |
| Representation content | `RepresentationResult` | measurements zeroed [src/a01/representations/base.py:304–315] | `canonical_hash` | n/a | binding |
| Inference SHA | `InferenceConfig` | all fields; `temperature` and `top_p` stored as **strings** to avoid float drift [src/a01/adapters/base.py:127–128]; `timeout_seconds` is a float | `canonical_json` [src/a01/adapters/base.py:146–148] | n/a | RUN-1.1 and BINDING-1.1 validators |
| Prompt SHA | exact prompt text | raw UTF-8 text [src/a01/adapters/prompting.py:230–231] | none (raw) | n/a | not recomputed by a validator |
| Raw response SHA | raw solver text | raw UTF-8 [src/a01/verification/proposal.py:106–106] | none | n/a | run-record validators |
| EXEC-ARTIFACT | `{artifact_version, identity, finalized, worker_report}` | everything except `artifact_sha256`; includes measurements and the worker report [src/a01/experiments/artifacts.py:61–69] | `canonical_bytes` [src/a01/experiments/artifacts.py:35–38] | yes | `verify_artifact` |
| Experiment configuration | `ExperimentConfig` dump | all | `canonical_bytes` [src/a01/experiments/runner.py:144–146] | n/a | bound-configuration check |
| Dataset files | raw file bytes | — | none (raw bytes) [src/a01/generators/manifests.py:39–48] | n/a | test only |
| Dataset JSONL / JSON | records | — | `canonical` with **`allow_nan=False`**; JSON files indented [src/a01/generators/manifests.py:19–32] | — | rebuild comparison (test) |
| Manifest files (written) | dict | — | `indent=2, sort_keys=True` [src/a01/experiments/runner.py:250–251] | — | `attempts_sha256` only |
| Model artifacts | — | — | **NOT_PRESENT** | — | — |

### 10.1 Semantic equivalence (STATIC_BEHAVIOUR_INFERENCE; UNVERIFIED_RUNTIME_BEHAVIOUR)

Identical semantic records do **not** necessarily produce identical hashes:
- **Timestamps.** `AwareDatetime` preserves the input offset [src/a01/domain/base.py:29–30]. The same instant written as `+08:00` vs `Z` would serialize differently.
- **Floats.** Floats follow Python `repr`. Non-finite floats are permitted outside the generator serializer.
- **Execution-order fields.** RUN-1.1 content depends on `start_kind` and `generation_index`, which depend on adapter state and schedule position [src/a01/verification/execution.py:411–426]. An interrupted-and-resumed run could therefore yield different content hashes from an uninterrupted run with identical inputs. Only the fresh-directory case is tested, in the definition `test_identical_configuration_reproduces_identical_content_hashes` [tests/integration/test_experiment_runner.py:123–123].
- **Version and default changes.** Adding or removing a default field changes every hash.

**Deterministic content identity** (`content_hash`) is distinct from **complete artifact identity** (`artifact_sha256`) [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:21–32].

**Missing or ambiguous rules for C0.3:**
- one normative canonicalization covering timestamp normalization, float and NaN policy, null versus absent, and tuple order;
- the content-hash scope with respect to execution-order fields;
- raw-bytes versus canonical hashing for each artifact class.

---

## 11. Existing execution lifecycle

| Stage | Responsible function | Input contract | Output contract | Validation | Failure behaviour | Persistence |
|---|---|---|---|---|---|---|
| 1. Initialization | `run_experiment` [src/a01/experiments/runner.py:262–275] | `ExperimentConfig` | `out_dir` | — | — | — |
| 2. Configuration validation | same [src/a01/experiments/runner.py:276–291] | stored configuration | bound `experiment_config.json` | SHA equality; contract ID/version; documents = selection; registry membership | `ExperimentIntegrityError` | written once |
| 3. Case loading | caller passes `documents` (in memory); `execute_attempt` parses [src/a01/verification/execution.py:480–480] | JSON text | `AdvisoryCase` | Pydantic strict | exception propagates (runner-level) [docs/implementation/EXPERIMENT_RUNNER_SPECIFICATION.md:41–41] | none |
| 4. Authorization checks | isolation audit [src/a01/experiments/runner.py:293–299]; development registry; `solver_identity` guard [src/a01/verification/execution.py:380–384] | `IsolationAudit` | — | audit passed | refuse | audit in manifest |
| 5. Representation | `represent(case)` → `transform` [src/a01/verification/execution.py:503–506] [src/a01/experiments/runner.py:348–350] | case, contract, configuration file | `RepresentationResult` | failed representation cannot be bound [src/a01/verification/binding.py:136–137] | `ValueError` | hash in binding |
| 6. Prompt construction | `format_prompt` [src/a01/verification/execution.py:508–510] | payload, template | `FormattedPrompt` | instruction block must match a version [src/a01/adapters/prompting.py:161–167] | `ValueError` | in RUN-1.1 |
| 7. Invocation decision | short-circuit evaluation [src/a01/verification/execution.py:483–491]; context check [src/a01/verification/execution.py:513–514] | contract, case | `ShortCircuitRecord`, `ContextCheck` | — | `NOT_INVOKED_SHORT_CIRCUIT` / `CONTEXT_CAPACITY_EXCEEDED` | in RUN-1.1 |
| 8. Solver execution | `_invoke` [src/a01/verification/execution.py:411–446]; isolated worker [src/a01/experiments/worker_adapter.py:98–126] | `GenerationRequest` | `GenerationResult` | lifecycle READY; input kind | typed outcomes; timeout → cancel and mark failed | raw text |
| 9. Parsing and mapping | `parse_raw_response` / B0 parser [src/a01/verification/execution.py:570–570] | `RawSolverResponse` | `ParseResult` | A01-PARSE-1.0 | parse status (not an exception) | in RUN |
| 10. Verification | `verify` [src/a01/verification/verifier.py:287–292] | case, contract, binding, parse | `Verified` | V01–V16 | `REJECTED_TO_FALLBACK` | in RUN |
| 11. Rendering and fallback | inside `verify` (RENDER-1.0) [src/a01/verification/verifier.py:409–409] [src/a01/verification/verifier.py:463–463] | — | `DeliveredOutput` | — | fallback | in RUN |
| 12. Resource recording | `StageClock`, `MemorySampler`, energy meter [src/a01/verification/execution.py:472–477] [src/a01/verification/execution.py:575–585] | — | timing and resources | status literals | partial status on failure | in RUN (excluded from content hash) |
| 13. Record finalization | `RunRecordV11` + content hash [src/a01/verification/execution.py:586–621] | all of the above | `FinalizedRunRecordV11` | cross-field validators | `ValueError` | — |
| 14. Artifact persistence | `seal` + `artifact_line` + append and fsync [src/a01/experiments/runner.py:331–335] | `AttemptIdentity` | `attempts.jsonl` line | rerun authorization for index > 1 [src/a01/experiments/artifacts.py:74–75] | exception propagates | append |
| 15. Manifests | `write_manifests` [src/a01/experiments/runner.py:371–441] | attempts | three JSON manifests (evaluation later) | re-verifies all artifacts | — | overwritten |
| 16. Protected evaluation | `evaluate_experiment` [src/a01/experiments/runner.py:458–512] | finalized artifacts and provider | `evaluation.jsonl`, evaluation manifest | manifest status, attempts SHA, every artifact verified before any reference | `EvaluationBoundaryError` | overwritten |

### 11.1 Actual flow (implemented behaviour only)

```mermaid
flowchart TD
  A[run_experiment: bind config / compare SHA] --> B[check contract id+version, documents = case_ids, registry]
  B --> C{any SEATBELT_WORKER config?}
  C -- yes --> C1[audit_isolation must pass]
  C -- no --> D
  C1 --> D[read_attempts: verify every stored artifact]
  D --> E[for each configuration: one adapter; for each case]
  E --> F{prior attempt and no new rerun authorization?}
  F -- yes --> E
  F -- no --> G[execute_attempt]
  subgraph ORCH [orchestrator process - NOT sandboxed]
    G --> G1[parse case document]
    G1 --> G2{CONTRACT_SHORT_CIRCUIT and condition holds?}
    G2 -- yes --> G7[external non-advisory response]
    G2 -- no --> G3[representation -> prompt -> tokens -> context check]
    G3 --> G4[bind BINDING-1.0]
    G7 --> G4
    G4 --> G5{invoke?}
    G5 -- yes --> W[[solver: in-process OR Seatbelt worker process per generation]]
    W --> G6[parse -> verify -> render RENDER-1.0 / fallback]
    G5 -- no --> G6
    G6 --> G8[RunRecordV11 + content_hash]
  end
  G8 --> H[seal EXEC-ARTIFACT; append line; fsync]
  H --> E
  E --> I[write_manifests: execution + solver-visible; overwrite]
  I --> J[[evaluate_experiment - separate call]]
  J --> J1[attempts SHA = manifest? verify all artifacts]
  J1 --> J2[load references via caller provider]
  J2 --> J3[score SCORING-1.1 -> evaluation.jsonl + eval manifest]
  X1[/NOT IMPLEMENTED: input-manifest verification, model file hashing, LM execution, warm worker reset, RENDER/REASON-1.1 in execution/]
```

The bracketed NOT IMPLEMENTED items come from §§8–9 and §15.

---

## 12. Attempt, retry and resume capabilities

| Identity | Existing name and semantics | Evidence |
|---|---|---|
| Experiment | `experiment_id` (+ `experiment_version`) | [src/a01/experiments/runner.py:115–122] |
| Configuration | `configuration_id` (`SolverConfiguration`); separately `binding.solver.config_id` = `"{adapter}-{policy}"` | [src/a01/experiments/runner.py:104–112] [src/a01/verification/execution.py:388–389] |
| Case | `case_id` | binding |
| Scheduled request | `(configuration_id, case_id)` tuple; `request_id` = case ID | [src/a01/experiments/runner.py:241–243] [src/a01/experiments/artifacts.py:47–47] |
| Run | `run_id` = `attempt_id` string | [src/a01/experiments/runner.py:330–332] |
| Attempt | `attempt_index ≥ 1`; `attempt_id = experiment:configuration:case:a<index>` | [src/a01/experiments/artifacts.py:41–50] [src/a01/experiments/runner.py:246–247] |
| Repetition | NOT_PRESENT (no seed or repetition dimension; scheduling "NO_RANDOMNESS") | [src/a01/experiments/runner.py:131–133] |
| Session | NOT_PRESENT | — |
| Retry | NOT_PRESENT (`retries: Literal[0]`, `retry_policy: NO_RETRY`) | [src/a01/verification/execution.py:227–228] [src/a01/adapters/base.py:135–135] |
| Resume | NOT_PRESENT as an identity; resume is behaviour only | — |

### 12.1 Capability matrix

| Situation | Behaviour (STATIC_BEHAVIOUR_INFERENCE unless noted) | Evidence |
|---|---|---|
| Interrupted run | Sealed attempts are kept; the next call skips them. No manifest is written for the interrupted run. | [src/a01/experiments/runner.py:309–341] [docs/implementation/EXPERIMENT_RUNNER_SPECIFICATION.md:41–41] |
| Duplicate records | Duplicate `attempt_id` → `ExperimentIntegrityError` | [src/a01/experiments/runner.py:235–237] |
| Failed attempt | Kept as a typed outcome; never silently retried | [src/a01/experiments/runner.py:317–320]; test definition [tests/integration/test_experiment_runner.py:131–131] |
| Timeout | `TIMEOUT`; cancel and mark failed; late output discarded; next attempt COLD | [src/a01/verification/execution.py:431–435]; [tests/integration/test_execution_attempts.py:252–252] |
| Invalid output | COMPLETED execution, parse status classifies | [src/a01/adapters/base.py:61–64]; [tests/integration/test_execution_attempts.py:241–241] |
| Context overflow | `CONTEXT_CAPACITY_EXCEEDED`, not invoked, no truncation | [src/a01/verification/execution.py:536–539]; [tests/integration/test_execution_attempts.py:287–287] |
| Loading failure | `LOADING_FAILURE`; `start_kind NOT_INVOKED` | [src/a01/verification/execution.py:413–423]; [tests/integration/test_execution_attempts.py:228–228] |
| Short-circuit | `NOT_INVOKED_SHORT_CIRCUIT`; external response recorded separately | [src/a01/verification/execution.py:531–535] |
| Missing resource measurements | explicit status values (`NOT_MEASURED…`, energy `UNAVAILABLE`) | [src/a01/verification/execution.py:576–585] |
| Partial artifact write | Torn last line → `verify_artifact` raises inside `read_attempts` → **every later run and evaluation refused**. No repair or quarantine path (UNVERIFIED_RUNTIME_BEHAVIOUR). | [src/a01/experiments/runner.py:229–238] [src/a01/experiments/artifacts.py:85–93] |
| Completed records | Skipped on resume, whatever their outcome | [src/a01/experiments/runner.py:317–320] |
| Retry or replacement | Only an explicit rerun authorization creates `a2…`. Earlier attempts are preserved, never replaced. The same authorization is idempotent. | [src/a01/experiments/runner.py:317–329] [docs/implementation/EXPERIMENT_RUNNER_SPECIFICATION.md:36–39] |
| Resume input re-verification | **Not performed.** Only stored artifacts and the bound configuration are verified. Documents, contract content, representation configurations and models are not re-hashed. | [src/a01/experiments/runner.py:276–298] |
| Unattempted scheduled units | Not recorded as units. Derivable only from `scheduling.order` vs attempts in the manifest, which is written at the end of a run. An interrupted run leaves no manifest. | [src/a01/experiments/runner.py:411–419] |

---

## 13. Record finalization and immutability

| Property | Actual behaviour | Class |
|---|---|---|
| How attempts are written | One canonical JSON line per attempt; file opened in append mode; `write`, `flush`, `os.fsync` per line [src/a01/experiments/runner.py:309–335] | VERIFIED_SOURCE_CODE |
| Atomicity | Per-line `fsync` limits loss to the in-flight line. No temp-file-and-rename and no write-ahead marker exist, so a crash mid-write can leave a torn line. | STATIC_BEHAVIOUR_INFERENCE |
| Overwrite of existing files | `attempts.jsonl` is append-only in code. `experiment_config.json` is written once. The execution and solver-visible manifests, `evaluation.jsonl` and the evaluation manifest are **overwritten** on each call. | [src/a01/experiments/runner.py:278–281] [src/a01/experiments/runner.py:429–440] [src/a01/experiments/runner.py:497–511] |
| Duplicate detection | by `attempt_id` | [src/a01/experiments/runner.py:235–237] |
| Independent verifiability | `verify_artifact` recomputes both identities from the stored line | [src/a01/experiments/artifacts.py:85–93] |
| Distinct content and measurement hashes | yes: `content_hash` vs `artifact_sha256` | [src/a01/experiments/artifacts.py:1–15]; definition [tests/unit/experiments/test_artifacts_and_lm_binding.py:81–81] |
| Corrections as separate versioned records | Rescoring under 1.1 wrote separate outputs (`scoring_1_0/`, `scoring_1_1/`) | HISTORICALLY_REPORTED_TEST_RESULT [docs/reports/P4_1_R1_REPORT.md:156–156] |
| Partial records | Partial solver text kept inside the record (`partial_then_crash`) | [docs/implementation/PROCESS_EXECUTION_PROTOCOL.md:32–32] (historical) |
| Append-only in practice | **Application convention only.** No filesystem permission, lock or immutability flag; another process can edit the file. Any edit would be detected by hash on the next read. | STATIC_BEHAVIOUR_INFERENCE |

**Requires later authorized verification:**
- torn-line behaviour;
- concurrent writers;
- manifest overwrite during resume;
- behaviour on full disks.

---

## 14. Public-pipeline isolation (UR05)

| Pipeline component | Public inputs | Potential protected access | Static restriction | Runtime restriction | Historical evidence | Remaining gap |
|---|---|---|---|---|---|---|
| Runner orchestrator (`run_experiment`) | config, documents, contract, representation files | whatever the OS user can read | does not import `reference_oracle`; reference provider not passed in | **none** | module-boundary test definitions | OS-level separation |
| Representation (T0–T3) | original case, contract, configuration | administrative and protected files, by filesystem | import allowlists; payload excludes administrative fields | **none** (orchestrator process) [docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md:65–74] | P3.4 leakage tests (definitions) | UR05 open |
| Prompt construction | payload | — | — | none | — | as above |
| Short-circuit evaluation | case, contract | — | production evaluator only | none | — | as above |
| Solver: `SEATBELT_WORKER` | `GenerationRequest` (case or prompt), public contract for B0 [src/a01/experiments/worker_adapter.py:98–106] | denied by profile | staged packages exclude evaluation, verification, experiments, generators [src/a01/experiments/isolation.py:49–50] | deny-by-default file access; network denied; exec limited [src/a01/experiments/isolation.py:126–145] | 17/17 denial probes, 3/3 positive (HISTORICALLY_REPORTED_TEST_RESULT [docs/reports/P3_7_REPORT.md:75–75]) | metadata readable [docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md:80–80]; macOS only; no accelerator coverage |
| Solver: `IN_PROCESS_DEVELOPMENT` | same | anything the process can read | import allowlist (adapters) | **none** | — | must be excluded or isolated for science (decision) |
| Verifier and rendering | original case, contract, binding, parse | — | no protected imports (A007-11) | none | verification leakage tests (definitions) | UR05 open |
| Evaluation (`evaluate_experiment`) | finalized artifacts | protected references, **by design** | runs only after verified finalization; provider supplied by caller | none (same OS user) | ordered audit trail | separation of custodian and process (proposed) |
| Generators | configuration, seeds | write protected references | separate packages; not staged | none | — | P2-D |

**Protection levels (authorization §16):**

| Level | Status |
|---|---|
| 1. Schema-level exclusion | Implemented: the case has no administrative fields; the administration document is separate |
| 2. Import restrictions | Implemented (test definitions) |
| 3. Path allowlists | Implemented for the worker profile |
| 4. Process sandboxing | Solver worker only |
| 5. Runtime filesystem denial | Solver worker only |
| 6. Network restrictions | Solver worker only |
| 7. Full public-pipeline isolation | **NOT_PRESENT** (UR05 remainder; P37-D2 [docs/implementation/PASS_4_READINESS_REGISTER.md:47–47]) |

No bypass, penetration test or runtime probe was attempted.

---

## 15. Worker and warm-reset interfaces

| Capability | Status | Evidence |
|---|---|---|
| Worker initialization | `_load` builds a staged code directory, once per adapter load | [src/a01/experiments/worker_adapter.py:90–96] |
| Request input / output | JSON body `{protocol, solver, request, contract}` on stdin; stdout raw text; stderr outcome line | [src/a01/experiments/worker_adapter.py:98–126] |
| Process lifetime | **one process per generation**; never reused | [src/a01/experiments/worker_adapter.py:1–9] [src/a01/experiments/isolation.py:15–20] |
| Request timeout | orchestrator `_Call.run(timeout)`; then `cancel` (SIGTERM, then SIGKILL after 0.5 s) | [src/a01/verification/execution.py:428–435] [src/a01/experiments/isolation.py:54–54] |
| Shutdown | `_close` → cancel and remove stage | [src/a01/experiments/worker_adapter.py:147–151] |
| Error propagation | typed `AdapterError` subclasses from worker outcome lines | [src/a01/experiments/worker_adapter.py:113–126] |
| Reset mechanism | NOT_PRESENT (only `reset_after_failure`, a lifecycle-state reset) | [src/a01/adapters/base.py:269–271] |
| Model residency | NOT_PRESENT (no model) | — |
| Session tracking | NOT_PRESENT | — |
| Isolation assumptions | Seatbelt profile per process | [src/a01/experiments/isolation.py:126–145] |

| Supports? | Answer |
|---|---|
| One process per invocation | **Yes** |
| Persistent warm execution | No |
| Multiple sequential requests per process | No |
| Explicit request-state reset | No |
| Independent session identity | No |
| Reset outcome recording | No |
| Cache-state control | No |
| Recovery after worker failure | Yes: next generation uses a new process; adapter reloaded after a failure |

**The boundary.** The existing interface (`SolverAdapter` lifecycle, `start_kind`, `generation_index`) gives a hook for distinguishing cold and warm *adapter* starts. It provides **no** persistent worker, reset protocol, session identity or reset evidence. All of WARM-WORKER (P37-D5) is new capability.

**Discrepancy (ID-09).**
- A009 states "isolated workers are always COLD" [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:43–43].
- `_invoke` labels an attempt WARM whenever the adapter is READY [src/a01/verification/execution.py:413–426]. `IsolatedWorkerAdapter` stays READY after a successful generation, and the runner reuses one adapter per configuration [src/a01/experiments/runner.py:312–329].
- Static reading therefore predicts `WARM` for the second and later successful isolated attempts in a configuration, even though each starts a fresh process.
- The only isolated test assertion checks failed workers (`COLD`) [tests/integration/test_isolated_execution.py:110–110].
- This is UNVERIFIED_RUNTIME_BEHAVIOUR and requires execution-based confirmation under a separate authorization.

---

## 16. Historical compatibility and reproducibility

| Question | Finding | Class |
|---|---|---|
| Historical record versions | RUN-1.0 (P3.5), RUN-1.1 (P3.6/P3.7), EXEC-ARTIFACT-1.0 (P3.7) | VERIFIED_SOURCE_CODE |
| Accepted by current readers | `read_attempts` and `verify_artifact` accept only EXEC-ARTIFACT-1.0 lines embedding RUN-1.1 [src/a01/experiments/artifacts.py:53–58] [src/a01/experiments/artifacts.py:85–93]. RUN-1.0 is used as the scoring projection [src/a01/experiments/runner.py:448–455]. | STATIC_BEHAVIOUR_INFERENCE |
| Historical defaults preserved | OUTPUT-INSTR-1.0 default; RENDER-1.0 and REASON-1.0 defaults; representation 0.1.0 configurations retained; "earlier versions … remain the defaults" [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:7–13] | VERIFIED_NORMATIVE_TEXT |
| Corrected versions needing explicit selection | representation 0.2.0, hence SOLVER-INSTR-0.2, REPR-SEMANTICS-0.2 and OUTPUT-INSTR-1.1; REASON and RENDER-1.1 (no execution path) | §8 |
| Old records without new mandatory fields | Strict closed models (`extra="forbid"`, literals) [src/a01/domain/base.py:66–76]. A RUN-1.2 class would need its own reader; a 1.1 reader rejects any new field. | STATIC_BEHAVIOUR_INFERENCE |
| Historical hashes reproducible | P4.1-R1 reported rescoring 333 P3.7 run1 attempts with 0 mismatches. The attempts SHA equals the P3.7 log value. | HISTORICALLY_REPORTED_TEST_RESULT [docs/reports/P4_1_R1_REPORT.md:91–91] [docs/reports/P4_1_R1_REPORT.md:156–156] |
| Schema changes invalidating evidence | Frozen byte copies in `schemas/history/p3_*`; tests `test_historical_schemas_are_not_regenerated` and `test_historical_artifact_is_unchanged` (definitions) [tests/integration/test_historical_artifacts.py:255–259]. Changing `FrozenModel` config or a default would change canonical dumps and therefore stored content hashes. | STATIC_BEHAVIOUR_INFERENCE |
| Compatibility tested | Test definitions exist: P4.1-R1 regression, historical artifacts, JSON schemas | VERIFIED_TEST_DEFINITION; not run here |
| Historical artifact location | P3.7 run1 and run2 attempts are **outside the repository** (scratch); referenced by hash only. run2 was not rescored [docs/reports/P4_1_R1_REPORT.md:172–172]. | HISTORICALLY_REPORTED_TEST_RESULT |
| REPRO-STALL | "Once during P3.7f, one full-suite run did not finish … about 12 minutes" [docs/reports/P3_7_REPORT.md:78–78]; open observation [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53]. Not closed. | HISTORICALLY_REPORTED_TEST_RESULT |

**Three separate statements:**
- **Historical verification (reported):** P3.7 reported 2783 passed and 1 skipped [docs/reports/P3_7_REPORT.md:61–61]. P4.1-R1 reported 2882 passed and 1 skipped [docs/reports/P4_1_R1_REPORT.md:148–148].
- **Present compatibility:** inferred from source inspection only.
- **Current verification:** **not performed**.

---

## 17. Existing implementation and test-definition evidence

| Test file | Definitions | Relevant definitions (names only; none executed) |
|---|---|---|
| `tests/unit/experiments/test_artifacts_and_lm_binding.py` | 11 | two identities; measurement tamper; content tamper; rerun authorization; artificial binding never authorized; 7 rejection cases; approval of exact manifest; BINDING-1.0 refuses LMs [tests/unit/experiments/test_artifacts_and_lm_binding.py:62–222] |
| `tests/integration/test_experiment_runner.py` | 11 | content-hash reproducibility; resume never retries; explicit rerun; duplicate, tamper and config change refused; isolation audit refusal; evaluation order; manifest separation [tests/integration/test_experiment_runner.py:104–250] |
| `tests/integration/test_execution_attempts.py` | 21 | typed failures; load failure; timeout/cold reload; cold-then-warm; context overflow; short-circuit; content hash excludes measurements; tamper; LM adapters cannot be bound [tests/integration/test_execution_attempts.py:125–536] |
| `tests/regression/test_p4_1_r1_corrections.py` | 15 | v0.2 metadata; OUTPUT-INSTR-1.1 reason guide; EVIDENCE_STALE 1.1; attribution [tests/regression/test_p4_1_r1_corrections.py:134–481] |
| `tests/integration/test_historical_artifacts.py` | 10 | historical manifests and schemas unchanged [tests/integration/test_historical_artifacts.py:66–259] |
| `tests/integration/test_isolated_execution.py` | 8 | worker termination; COLD after failure [tests/integration/test_isolated_execution.py:110–110] |
| Enumerated, not read in detail | `test_json_schemas.py` (20), `test_module_boundaries.py` (10), `test_source_integrity.py` (7), `test_adapter_base.py` (12), `test_prompting_and_tokens.py` (12), `tests/leakage/test_reference_access_boundaries.py` (3), `test_adapter_isolation.py` (8) | — |

**Not located:** no test definition exercises RENDER-1.1 or REASON-1.1 through `verify` or `execute_attempt`. Unsurprising, since no such path exists. Likewise none exercises input-content verification at resume, torn-line recovery, or isolated `start_kind` after a successful attempt.

---

## 18. P4.6-B2 requirement coverage matrix

**IP01–IP08 are not in the registered digest.** A repository-wide search found no occurrence. The B2 acceptance register "AC01–20" is summarized only [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:32–32]. The original IP and acceptance definitions are **ORIGINAL_REQUIREMENT_NOT_RECOVERED**.

| Proposed requirement | Existing normative basis | Existing implementation | Existing tests | Coverage status | Remaining gap | Future decision |
|---|---|---|---|---|---|---|
| IP01–IP08 | — | — | — | ORIGINAL_REQUIREMENT_NOT_RECOVERED | definitions | recover or re-specify (C0.3) |
| INPUT-MANIFEST-1.0: per-document hash | P37-D4 [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | none (computed case hash only) | none | DOCUMENTED_NOT_IMPLEMENTED | expected hash, trusted source, check | RC-04 |
| INPUT-MANIFEST: canonical contract hash | P37-D4 | ID/version check; dataset manifest raw contract SHA | smoke manifest rebuild (definition) | PARTIALLY_COVERED | execution-time check | RC-04 |
| INPUT-MANIFEST: representation configuration hash | P37-D4 | none | none | DOCUMENTED_NOT_IMPLEMENTED | — | RC-04 |
| INPUT-MANIFEST: model file hashes | P37-D4; MODEL-MANIFEST | declared `FileHash` only | presence validation | PARTIALLY_COVERED (declaration only) | file hashing | RC-04, P2-C |
| RUN-1.2 | R1-RUNREC [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | RUN-1.1 | RUN-1.1 tests | PROPOSED_EXTENSION | reason/render 1.1, explicit semantics and instruction versions, manifest hash, session, order | RC-01, RC-02 |
| BINDING-1.2 | — | BINDING-1.0 and 1.1 (separate) | both | CONFLICTING_SEMANTICS (which binding it extends) | — | RC-03 |
| Separate model, execution and evaluation bindings | — | model: BINDING-1.1; execution: BINDING-1.0; evaluation: NOT_PRESENT (evaluation manifest only) | — | PARTIALLY_COVERED | evaluation binding; link between them | RC-03 |
| Preflight verification | P37-D4 | configuration, contract ID, documents, isolation audit, artifact self-verification | runner tests | PARTIALLY_COVERED | input-content checks | RC-04 |
| Resume verification | P37-D4 | stored artifacts and bound configuration | runner tests | PARTIALLY_COVERED | input re-verification | RC-04 |
| Corrected-version integration | R1-RUNREC; A010 | OUTPUT-INSTR yes; REASON and RENDER no | P4.1-R1 regression | PARTIALLY_COVERED | §8.2 | RC-02 |
| Attempt preservation | A9-05 | append-only attempts; reruns as new attempts | runner tests | EXISTING_CAPABILITY (application level) | torn-line policy; filesystem immutability | RC-07 |
| Historical compatibility | A009, A010 | frozen schemas and manifests | historical tests | EXISTING_CAPABILITY | reader for future versions | RC-08 |
| Protected evaluation isolation | A9-07; UR05 | ordered evaluation boundary; solver sandbox | runner and leakage tests | PARTIALLY_COVERED | whole-pipeline isolation | RC-10 |
| Reset evidence (B2 line 20) | P37-D5 (WARM-WORKER) | none | none | CONFLICTING_SEMANTICS (attributed to R1-RUNREC) | all | RC-11 |
| Template arguments | — | template ID, revision, source only | prompt tests | PARTIALLY_COVERED | arguments (e.g. thinking flag) | P2-C |
| Downstream statistical identities | — | `request_id`, `configuration_id`, `attempt_index`, `content_hash` in `evaluation.jsonl` [src/a01/experiments/runner.py:487–494] | — | PARTIALLY_COVERED | session, order, unattempted units | RC-06, P2-E |
| Tamper tests (AC summary) | — | content and measurement tamper tests | definitions | PARTIALLY_COVERED (artifacts only) | input tamper tests | C0.3 |

---

## 19. Minimum justified extension assessment

### Category 1 — Reuse unchanged

| Existing component | Basis | Required future authorization |
|---|---|---|
| EXEC-ARTIFACT-1.0 two-identity sealing | [src/a01/experiments/artifacts.py:1–97] | none to reuse |
| Typed `ExecutionOutcome` and no-retry semantics | [src/a01/adapters/base.py:61–75] | — |
| Ordered evaluation boundary and audit trail | [src/a01/experiments/runner.py:458–512] | — |
| Seatbelt worker protocol for a single process per attempt | [src/a01/experiments/isolation.py:1–24] | — |
| Rerun-as-new-attempt policy | [src/a01/experiments/runner.py:317–329] | — |
| Frozen schema history mechanism | [tests/integration/test_historical_artifacts.py:255–259] | — |

### Category 2 — Extend existing contracts (versioned and compatible)

| Existing component | Observed limitation | Evidence | Readiness | AD / NC | Dependency | Candidate scope | Historical concern | Authorization |
|---|---|---|---|---|---|---|---|---|
| RUN-1.1 → successor | REASON/RENDER literals 1.0; no explicit semantics or instruction version | [src/a01/verification/records.py:146–151] | R1-RUNREC | AD-05 | RC-02 | new record version carrying selectable verification versions | new reader; keep 1.1 intact | C0.3 + implementation package |
| `verify()` | no render or reason parameter | [src/a01/verification/verifier.py:287–292] | R1-RUNREC | — | above | version parameter threaded to rendering | 1.0 outputs byte-identical | same |
| `ExecutionBinding` / `SolverIdentity` | refuses LANGUAGE_MODEL | [src/a01/verification/binding.py:53–53] | LM-BIND | AD-02 | RC-03 | successor binding or linkage to BINDING-1.1 | 1.0 frozen | same |
| Execution manifest | untyped dict; written only at end; overwritten | [src/a01/experiments/runner.py:371–429] | INPUT-INTEGRITY | — | RC-05 | typed schema; incremental or planned-unit record | P3.7 manifests | same |
| `AttemptIdentity` | no session or order | [src/a01/experiments/artifacts.py:41–50] | WARM-WORKER | — | RC-06 | optional fields in a new version | — | same |

### Category 3 — New capability required

| Requirement | Observed absence | Readiness | Authorization |
|---|---|---|---|
| Input manifest with trusted expected hashes; pre-execution and resume verification | §9.2 | INPUT-INTEGRITY | implementation package |
| Model file hashing | [src/a01/adapters/models.py:33–36] | MODEL, LM-BIND | after model selection (P2-C) |
| Persistent warm worker with reset, session and evidence | §15 | WARM-WORKER | implementation package |
| OS-level isolation of the transformation and verifier | [docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md:72–74] | UR05 | implementation package |
| Evaluation binding | §18 | IND-REV | C0.3 |
| Approval registry persistence | [src/a01/experiments/lm_binding.py:135–141] | LM-BIND | researcher decision |

### Category 4 — Researcher decision required

RC-01 to RC-14 (§22).

### Category 5 — Independent verification required (execution-based; separately authorized)

- isolated `start_kind` labelling (ID-09);
- torn-line resume behaviour (ID-08);
- timestamp and float hash stability (ID-07);
- content-hash dependence on resume order (ID-06);
- Seatbelt metadata exposure (directory listing untested) [docs/implementation/RUNTIME_ISOLATION_PROTOCOL.md:80–80];
- the REPRO-STALL disposition.

---

## 20. Unresolved interface discrepancies

| ID | Discrepancy | Evidence | Class |
|---|---|---|---|
| ID-01 | Version tables in AM01 and AM02 list BINDING-1.1 among corrected paths; it is a separate family not reachable from any run record | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:321–321] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:75–75] [src/a01/experiments/lm_binding.py:53–70] | CONFLICTING_CONTRACTS |
| ID-02 | No run contract can record a language-model execution: BINDING-1.0 refuses it and BINDING-1.1 is unlinked | [src/a01/verification/execution.py:374–394] | CONFLICTING_CONTRACTS |
| ID-03 | "RUN-1.2 and BINDING-1.2 extend historical RUN-1.1" does not identify the binding lineage | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:19–19] | PROPOSED_REQUIREMENT (ambiguous) |
| ID-04 | REASON-1.1 and RENDER-1.1 cannot be applied during execution or recorded | §8 | STATIC_BEHAVIOUR_INFERENCE |
| ID-05 | B2 attributes reset and session recording to R1-RUNREC; the register defines R1-RUNREC as version integration | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:20–20] [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | CONFLICTING_CONTRACTS |
| ID-06 | RUN-1.1 content hash includes execution-order and adapter-state fields | [src/a01/verification/execution.py:305–309] | STATIC_BEHAVIOUR_INFERENCE |
| ID-07 | Canonicalization: offset-preserving timestamps; NaN allowed outside generators; four serializers | §10 | STATIC_BEHAVIOUR_INFERENCE |
| ID-08 | Torn final line blocks all resume and evaluation; no recovery policy | [src/a01/experiments/runner.py:229–238] | UNVERIFIED_RUNTIME_BEHAVIOUR |
| ID-09 | A009 "isolated workers always COLD" vs static WARM labelling | [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:43–43] [src/a01/verification/execution.py:413–426] | CONFLICTING_CONTRACTS / UNVERIFIED_RUNTIME_BEHAVIOUR |
| ID-10 | `dataset_manifest_sha256` declared but never verified | [src/a01/experiments/runner.py:123–123] | STATIC_BEHAVIOUR_INFERENCE |
| ID-11 | Semantics and instruction versions absent from the run record (hash only) | [src/a01/verification/binding.py:63–78] | STATIC_BEHAVIOUR_INFERENCE |
| ID-12 | Execution manifest untyped, overwritten, written only at completion; no record of unattempted units | [src/a01/experiments/runner.py:371–429] | STATIC_BEHAVIOUR_INFERENCE |
| ID-13 | `IN_PROCESS_DEVELOPMENT` configurations bypass runtime isolation | [src/a01/experiments/runner.py:107–107] | VERIFIED_SOURCE_CODE |
| ID-14 | JSON schemas omit cross-field validators; schema-only validation is weaker than Pydantic | §6.2 | STATIC_BEHAVIOUR_INFERENCE |
| ID-15 | `binding.solver.config_id` is synthesized (`{adapter}-{policy}`, version 1.0.0), unrelated to the runner's `configuration_id` | [src/a01/verification/execution.py:388–389] [src/a01/experiments/runner.py:104–106] | STATIC_BEHAVIOUR_INFERENCE |
| ID-16 | IP01–IP08 and B2 AC01–AC20 definitions not recovered | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B2_DIGEST.md:30–32] | NOT_LOCATED |

---

## 21. Readiness and blocker crosswalk

No status is changed. Statuses are quoted from the register.

| Readiness ID | Recorded status | P2-B evidence | B6 blocker (proposed mapping) | Outstanding |
|---|---|---|---|---|
| R1-RUNREC | New Pass 4 requirement [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | §8 (gap precisely located) | BL10 | RC-01, RC-02 |
| LM-BIND | Infrastructure complete [docs/implementation/PASS_4_READINESS_REGISTER.md:16–16] | §7 (BINDING-1.1 unlinked) | BL07 | RC-03; model selection |
| INPUT-INTEGRITY | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | §9 (no input verification) | BL01, BL08 | RC-04 |
| WARM-WORKER | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | §15 (no capability) | BL11 | RC-11 |
| UR05 | Infrastructure complete (solver) / open [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15] | §14 | BL08, BL16 | RC-10 |
| REPRO-STALL | open observation [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53] | §16 | — | disposition |
| IND-REV | Independent review required | verifier and scoring unchanged | BL15 | reviewer |
| MODEL / BACKEND | Researcher decision required | model files unhashed | BL07, BL08 | P2-C |

---

## 22. Researcher decisions required for C0.3

| ID | Decision | Related |
|---|---|---|
| RC-01 | Versioning strategy for the successor run record (new class vs extension; reader policy for RUN-1.0 and 1.1) | R1-RUNREC; RQ-08 |
| RC-02 | How verification versions (reason, render) are selected and recorded per run | ID-04 |
| RC-03 | Binding architecture: relation between the execution binding, the LM binding (1.1) and any evaluation binding; meaning of "BINDING-1.2" | ID-01–03; AD-02 |
| RC-04 | Trusted expected-hash source and registration boundary for documents, contracts, representation configurations and models; verification at preflight and resume | INPUT-INTEGRITY; ID-10 |
| RC-05 | Execution-manifest typing, incremental writing, overwrite policy | ID-12 |
| RC-06 | Identity scheme: session, repetition, order, planned-but-unattempted units | §12; P2-E |
| RC-07 | Torn-record recovery or quarantine policy | ID-08 |
| RC-08 | Compatibility policy for frozen classes (`extra="forbid"`) under new versions | §16 |
| RC-09 | Normative canonicalization (timestamps, floats, NaN, nulls) and content-hash scope | ID-06, ID-07 |
| RC-10 | Whether in-process configurations are admissible for scientific runs; isolation scope for the transformation and verifier | ID-13; UR05 |
| RC-11 | Separation of reset and session evidence (WARM-WORKER) from R1-RUNREC; reset evidence contract | ID-05 |
| RC-12 | Meaning of `start_kind` for isolated and warm workers | ID-09 |
| RC-13 | Approval registry persistence and format for MODEL-APPROVAL | §7 |
| RC-14 | Relationship between `SolverIdentity.config_id` and runner `configuration_id` | ID-15 |

---

## 23. Dependencies for P2-C, P2-D and P2-E

| Module | Dependencies on P2-B |
|---|---|
| **P2-C** (computational and runtime) | Model manifest file hashing (§9); BINDING-1.1 relation to backend, tokenizer and template arguments (§7); worker lifecycle and warm-worker boundary (§15); `start_kind` semantics (ID-09); context and token contracts (A01-CONTEXT/TOKEN-1.0); dependency-policy vs backend proposal (P2-A) |
| **P2-D** (generator and lineage) | Dataset manifest `A01-ARTIFACT-1.0` and raw-file hashing (§9); per-document hashing requirement (RC-04); canonical serializer with `allow_nan=False` (§10); GENERATION-MANIFEST-2.0 is out of P2-B scope |
| **P2-E** (evaluation, resources, statistics) | Attempt and request identities in `evaluation.jsonl` (§12); unattempted-unit representation (RC-06); content-hash order dependence (ID-06); SCORING and METRICS 1.1 selection (§8); resource fields excluded from content hash (§10) |

---

## 24. Acceptance criteria assessment

| ID | Criterion | Result | Evidence / bounded coverage |
|---|---|---|---|
| IF-AC01 | Repository state recorded | PASS | §3 |
| IF-AC02 | Existing source integrity verified | PASS | §3: 28/28, 23/23, 6/6, 10/10, 3/3, 4/4 |
| IF-AC03 | Governing interface specifications identified | PASS (limitation) | §4. Four adapter, prompt, resource and hardware specifications located but not read |
| IF-AC04 | Existing contract versions inventoried | PASS | §5, 53 versions; proposed contracts separated |
| IF-AC05 | RUN-1.0 and RUN-1.1 semantics recovered | PASS | §6 |
| IF-AC06 | BINDING-1.0 semantics recovered | PASS | §7 |
| IF-AC07 | BINDING-1.1 semantics recovered | PASS | §7 |
| IF-AC08 | Binding contract relationships distinguished | PASS | §7 determination |
| IF-AC09 | R1-RUNREC gap identified | PASS | §8.2 |
| IF-AC10 | Corrected-version compatibility matrix established | PASS | §8 |
| IF-AC11 | Existing manifest capabilities identified | PASS | §9.1 |
| IF-AC12 | Actual-input integrity gaps identified | PASS | §9.2 |
| IF-AC13 | Hashing and canonicalization semantics recovered | PASS (limitation) | §10. Serialization edge cases inferred, not executed |
| IF-AC14 | Execution lifecycle traced | PASS | §11 table and diagram |
| IF-AC15 | Attempt identity and failure handling inspected | PASS | §12 |
| IF-AC16 | Retry and resume behaviour inspected | PASS (limitation) | §12. Torn-line behaviour inferred only |
| IF-AC17 | Record immutability and finalization inspected | PASS | §13 |
| IF-AC18 | Public/protected data boundaries inspected | PASS (limitation) | §14. `worker_main.py` and leakage test bodies not read in full |
| IF-AC19 | UR05 remaining scope identified | PASS | §14 |
| IF-AC20 | Worker interfaces and WARM-WORKER gaps distinguished | PASS | §15 |
| IF-AC21 | Historical compatibility constraints documented | PASS | §16 |
| IF-AC22 | Existing tests distinguished from historical test results | PASS | §§16–17 |
| IF-AC23 | B2 requirement coverage assessed | PASS (limitation) | §18. IP01–IP08 not recovered; retained as ORIGINAL_REQUIREMENT_NOT_RECOVERED |
| IF-AC24 | Minimum candidate extension scope identified | PASS | §19 |
| IF-AC25 | Unresolved decisions and discrepancies preserved | PASS | §§20, 22 |
| IF-AC26 | No unauthorized repository modification or execution | PASS (limitation) | §26. Self-attested for execution: no test or application command was run |
| IF-AC27 | Complete Markdown inspection report created | PASS | this file, §§1–27 |

**Totals:** 27 PASS, of which 6 carry recorded coverage limitations. 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE.

---

## 25. Audit limitations

1. **Static inspection only.** Every behavioural claim marked STATIC_BEHAVIOUR_INFERENCE or UNVERIFIED_RUNTIME_BEHAVIOUR needs execution-based confirmation under separate authorization.
2. **Partial reading.**
   - `verifier.py`, `rendering.py`, `reason_codes.py`, `proposal.py`, `resources.py`, `tokenization.py`, `worker_main.py` and `isolation.py` (lines 165–326) were read at the cited lines only, not in full.
   - `SOLVER_ADAPTER_SPECIFICATION.md`, `PROMPT_AND_TOKENIZATION_PROTOCOL.md`, `RESOURCE_MEASUREMENT_PROTOCOL.md` and `HARDWARE_PROFILE_SPECIFICATION.md` were not read.
3. **Test definitions.** Most test definitions were read by name. Assertions were read only where cited.
4. **Historical results** come from committed reports and logs. The P3.7 attempts files are outside the repository and were not inspected.
5. **The B2 digest is condensed.** IP and AC definitions were not recovered.
6. **Schemas were inspected** for pinned constants and selected enums, not field by field.

---

## 26. Final Git state and authorization compliance

| # | Check | Result |
|---|---|---|
| 1 | Report exists | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md` |
| 2 | Required sections present | §§1–27 |
| 3 | Locators valid | 262 unique locators. Every file exists and every range is in bounds (awk check). 11 ranges were corrected against actual line numbers before delivery. |
| 4 | Registered-source manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4. All OK. |
| 5 | Repository `MANIFEST.sha256` | 28/28 OK; file SHA prefix `36bfac8b772b9f1d` (unchanged) |
| 6 | Final Git state | `main` @ `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`, 22 ahead of `origin/main`; 0 modified, 0 staged; 36 untracked files (35 pre-existing + this report) |
| 7 | Pre-existing vs new | Only new path: this report. The other 35 untracked files are as recorded in P2-A §23. |
| 8 | Tracked source or config changed | none (0 status entries under `src/`, `tests/`, `schemas/`, `configs/`, `docs/implementation/`) |
| 9 | Existing reports and registers unchanged | Pass 1 `8778e12e6552cd8a`; R1-D `3bba541983aff3fe`; R1-D acceptance `fbe0506136dfd7be`; P2-A `7c9c7b4fff5a68ac` (all unchanged) |
| 10 | Staged, committed or pushed | nothing |
| 11 | Executed | No tests, application code, workers, inference, experiments or simulations. Commands used: `git` (read-only), `shasum -c`, `grep`, `sed -n`, `awk`, `wc`. Two in-place `sed` edits were applied to **this new report only** (locator fixes and expansion). |

**No separate acceptance file** was created. No dependency was installed, and no model was downloaded.

---

## 27. Final P2-B disposition

**P2-B: COMPLETE — CONDITIONAL GO for researcher review and C0.3 reconciliation.**

- The existing interfaces, bindings, manifests, hashing, lifecycle, isolation and worker boundaries are documented with source locators.
- 16 interface discrepancies and 14 C0.3 decisions are recorded, unresolved.
- No contract, schema, code, register or report was changed.
- Nothing was executed.
- P2-C is **not** started and requires separate authorization.
