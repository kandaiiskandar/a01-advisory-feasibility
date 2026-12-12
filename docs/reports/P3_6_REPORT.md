# P3.6 report: solver adapters, execution and resource instrumentation (Amendment 008)

**Authorization:** "P3.5 Acceptance and P3.6 Implementation Authorization" (December 2026).
**Base:** `043d11a`.
**Status:** implemented and verified on synthetic development data; committed locally, not pushed. P3.6 stops here.

ARTIFICIAL synthetic research software. Nothing below validates H1–H6, natural-language generalization, operational maritime safety, model sufficiency or resource efficiency.
- No language model was downloaded, loaded or executed.
- No model was selected.
- No pilot was generated.
- No held-out reference was accessed.
- No experiment was run.

The only solvers are B0 0.2.0 and scripted mocks (`SCRIPTED_MOCK_NOT_AI`). Every timing, memory and token value below is an infrastructure observation on the development host (DEV_HOST), not a benchmark, edge or model result.

## 1. Summary

- **P3.5 acceptance and corrections recorded** (A008 §§1–3).
  - Counterfactual binding is corrected to `A01-CFB-1.1`. CF-C1: derived-scope exceedance from rho_derived only; declaration mismatch, undefined scope (null, never False) and governance-only binding are separate. CF-C2: three binding rates with exact numerators and denominators.
  - CFB-1.0 is kept unchanged for history. The A008 negative control is implemented exactly. Hand-worked fixtures with nonzero binding are added.
  - `SYN-EXPIRY/1` is provisionally accepted, with an immediate-departure boundary test.
  - The new audit `A01-DELIVERY-AUDIT-1.0` separates contract admissibility from delivery-time eligibility; they are consistent on fixtures and smoke_v1.
  - The future dataset constraint (trip-authorizing departures strictly after the delivery instant) is recorded.
- **T0-SEM** (`A01-T0-SEM-1.0`).
  - Relation-sensitive back-parsing of the controlled T0 grammar, compared with a relational model built from the original case and contract.
  - A 44-entry rule-relation register.
  - 41/41 hand-written mutants are detected; P3.4 coverage misses 22 of them.
  - 863/863 systematic population mutants are detected.
  - The claim covers the controlled grammar only. **Human review is still required.**
- **P3.6b: adapters.**
  - Generic interface `A01-ADAPTER-1.0`: lifecycle, identity, public-only `GenerationRequest`, declared `A01-INFERENCE-1.0` (no constrained decoding, grammar or retries), unmodified raw text, typed errors.
  - The B0 adapter is identical in behaviour to P3.5 (regression on smoke_v1 and fixtures).
  - Scripted mocks with every failure mode.
- **P3.6c: prompts and tokens.**
  - `A01-PROMPT-1.0` = the exact T0–T3 solver text + the fixed `A01-OUTPUT-INSTR-1.0`; text, hash, characters and bytes are recorded.
  - Tokenizer interface `A01-TOKEN-1.0`: model tokenizer only; mock counts are labelled ARTIFICIAL.
  - Context check `A01-CONTEXT-1.0`: overflow is a failure. No truncation.
- **P3.6d: resources.**
  - Monotonic, non-overlapping stage timing with a separate end-to-end time; cold/warm.
  - Memory: baseline, sampled peak, peak increment, lifetime high-water mark, children; accelerator not measured.
  - Energy: UNAVAILABLE, never zero.
  - Hardware profiles DEV_HOST (observed, no identifying data), BENCHMARK_HOST and TARGET_EDGE_PROFILE (declared, all null).
  - Model register with bands B0, M-MOCK, M1–M4; nothing selected or invented.
- **P3.6e: execution.**
  - `execute_attempt` (`A01-EXECUTION-1.0`) and run record `A01-RUN-1.1`, which embeds the frozen 1.0 objects.
  - FORCED_SOLVER and CONTRACT_SHORT_CIRCUIT (`A01-SHORT-CIRCUIT-1.0`, A006 §1 defaults), independent of the representation, with external responses kept separate.
  - Ten typed outcomes; one attempt, zero retries.
  - Resource metric register `A01-RESOURCE-METRICS-1.0` (nearest-rank median and p95).
- **Freeze.** P3.5 records are pinned in `HISTORICAL_ARTIFACTS_P3_5.sha256` (47 entries, including 20 schema copies). Six new schemas; the 20 existing schemas are unchanged.

## 2. Deliverables

| Requested (A008 §20) | File |
|---|---|
| implementation plan | `docs/implementation/P3_6_IMPLEMENTATION_PLAN.md` |
| amendment | `docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md` |
| solver adapter specification | `docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md` |
| model manifest specification | `docs/implementation/MODEL_MANIFEST_SPECIFICATION.md` |
| prompt and tokenization protocol | `docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md` |
| resource measurement protocol | `docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md` |
| hardware profile specification | `docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md` |
| execution policy register | `docs/implementation/EXECUTION_POLICY_REGISTER.md` |
| T0 semantic review | `docs/implementation/T0_SEMANTIC_REVIEW.md` |
| report | this file |
| updated traceability, decisions, metrics, limitations, blockers | `TRACEABILITY_LOG.md` (P36-01–11), `DECISION_REGISTER_AMENDMENTS.md` (DR85–DR97), `METRIC_REGISTER.md` §7, `KNOWN_LIMITATIONS_AMENDMENTS.md` (33–40), `BLOCKERS_AND_MISSING_INPUTS.md`, `REFERENCE_ISOLATION_DESIGN.md` (P3.6 addendum) |
| also added | `COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md` (the CFB-1.0 protocol is frozen) |
| source-review ZIP | `review_bundles/A01_P3_6_source_review_<commit>.zip` (not committed) |

**Code:**
- `src/a01/adapters/{base,solvers,prompting,tokenization,resources,hardware,models}.py`
- `src/a01/verification/execution.py`
- `src/a01/evaluation/{counterfactual,delivery_eligibility,t0_semantics,resource_metrics}.py`
- `configs/models/model_register_v0_1.json`
- `scripts/run_execution_development.py`; `scripts/run_verification_development.py` (adds the CFB-1.1 and audit lines)

**Schemas:** `run_record_v1_1`, `adapter_identity`, `inference_config`, `model_register`, `hardware_profile`, `resource_metric`.

The traceability matrix (`TRACEABILITY_MATRIX.md`) is a V1.0 original and stays unchanged; phase traceability is in `TRACEABILITY_LOG.md`, as in earlier phases.

## 3. Decisions recorded (A008)

- **§§1–3:** CFB-1.1 (CF-C1, CF-C2); SYN-EXPIRY/1 provisional acceptance, the delivery-eligibility distinction and the pilot departure constraint; T0-SEM (controlled grammar only; human review required).
- **§§4–17:** the infrastructure decisions, recorded in A008 §4 and in DR85–DR97.
- **Routine decisions** (§19; A008 §5, open to review):
  - R8-01: short-circuit responses use the A006 §1 defaults.
  - R8-02: external responses always use the common parser.
  - R8-03: `delivery_attribution`.
  - R8-04: LANGUAGE_MODEL adapters cannot be bound under the frozen binding.
  - R8-05: run record `A01-RUN-1.1`; the content hash excludes measurements.
  - R8-06: nearest-rank quantiles.
  - R8-07: RES33 peak increment.
  - R8-08: a separate resource register, with `A01-METRICS-1.0` unchanged.
  - R8-09: the artificial mock tokenizer and template are labelled.
  - R8-10: timeout semantics (cancel, mark failed, cold reload).

## 4. Verification (actual results; fresh environment `uv sync --locked`; logs in `docs/reports/p3_6_verification/`)

Run on 2026-12-12 with Python 3.12.16 and uv 0.13.14. Base `043d11a`, with the P3.6 changes uncommitted at verification time.

| Log | Check | Result |
|---|---|---|
| 01 | environment, `uv lock --check`, fresh `uv sync --locked` | pass |
| 02 | full pytest | **2651 passed, 1 skipped**. LK10 is NOT APPLICABLE and was skipped, not passed. Its skip text still says "through P3.5"; the reason is unchanged. |
| 03 | by marker | unit 1568; integration 777; property 23; regression 63; leakage 220 + 1 skipped. Unmarked: none (exit 5 = no tests collected). |
| 04 | thorough Hypothesis (2000 examples per property) | 23 properties pass in 83.9 s |
| 05 | ruff check, ruff format, mypy strict | clean: 170 files formatted; mypy reports no issues in 161 source files |
| 06 | schema export check | 26 schemas, 0 stale (20 unchanged, 6 new). History: p3_1 4, p3_1_r1 4, p3_2 7, p3_3 9, p3_4 12, p3_5 20. |
| 07 | integrity | `verify_source_integrity` 28/28. `shasum -c`: MANIFEST 28; historical P3.1 17, P3.1-R1 13, P3.2 30, P3.3 40, P3.4 55, **P3.5 47**. Empty `git diff` vs `043d11a` over the frozen inputs: originals, earlier manifests, contract/generation/baseline/representation configs, fixtures, schema history, A001–A007, P3.0–P3.5 reports, plans, logs and examples, CFB-1.0 protocol, data, B0/representation/contract/domain/generator sources, the frozen verification modules, scoring, metrics, reference oracle. |
| 08 | smoke_v1 rebuild (legacy semantics pinned) | 7/7 payload hashes equal the frozen manifests. In-tree overwrite refused (`FrozenDatasetError`, exit 1). |
| 09 | mutation checks | **P3.6: 33/33 killed.** X1–X20: hidden retry, overflow invoked, forced short-circuit, external parser, timeout state, attribution, swallowed error, discarded partial text, cold/warm, LM binding, e2e as sum of stages, zero energy, estimated tokens, capacity boundary, budget, prompt order, truncation, invented manifest, host name, adapter isolation. R1–R3: quantile, denominators, empty population. C1–C5: CFB-1.1. S1–S3: T0-SEM. D1–D2: delivery audit. **P3.5 harness rerun: 30/30 killed.** Source hashes identical before and after. |
| 10 | B0 0.2.0 development | identical to `p3_4_verification/10` |
| 11 | production vs oracle audit | 41 cases, 0 discrepancies |
| 12 | representation development | 0 problems; 16/16 P3.4 examples regenerate byte-identically |
| 13 | verification development | 296 runs, 296 records, 296 scores. Output other than the new CFB-1.1 and audit lines is **identical** to the frozen P3.5 log. 16/16 committed P3.5 fixture records regenerate with identical content hashes. |
| 14 | `make check` | pass (exit 0) |
| 15 | execution development | 281 attempts in 18 configurations (§5). A second run gives identical content digests for 18/18. No host name, user name or home path in the outputs. |

**Findings during P3.6** (all fixed before the logs above were produced):
1. **External responses read by the B0 parser.** The first development run found that, under CONTRACT_SHORT_CIRCUIT with B0, the external common-format response was parsed by B0's native adapter parser. Result: SCHEMA_INVALID on 12 attempts, then verifier fallback. External responses now always use the common parser (A008 R8-02). Regression test `test_external_responses_use_the_common_parser_even_for_b0`; mutant X4.
2. **Timeout state leak in the scripted mock.** After a timeout and reload, the mock's release event stayed set, so the second FAIL-TIMEOUT attempt completed. `_load` now clears it, and a regression assertion was added to the timeout test.
3. **Surviving mutant D2** (other rejections classified as expiry). The audit tests had no case mixing expiry and non-expiry codes. The classification was extracted as `classify()` and covered with hand-chosen code sets; D2 is now killed.
4. **Frozen binding.** Adding LANGUAGE_MODEL to `SolverIdentity` made two frozen schemas stale. It was reverted; LM adapters are refused instead (R8-04).
5. **Lint incident.** A broad `ruff --fix` for unused `noqa` comments removed legitimate comments from eight committed files. They were restored from `043d11a` with `git checkout`; log 07's empty diff confirms it.
6. **Log 08 probe.** As in P3.5, the runner template first called the frozen-dataset probe without `--output-root`, which tests argparse. The template was corrected and log 08 was regenerated: the guard refuses with exit 1.

**Not executed:**
- language-model download, loading or inference;
- model-tokenizer token counts (development counts are ARTIFICIAL);
- accelerator memory and energy measurement (no backend or meter);
- benchmark-host or edge-profile measurements;
- process-level isolation or termination (UR05; P3.7);
- held-out, pilot or natural-text evaluation;
- hypothesis tests, confidence intervals or sufficiency thresholds (none authorized);
- human T0 semantic review;
- native-speaker review (UR10);
- any scientific experiment.

## 5. Development results (DEVELOPMENT EVIDENCE ONLY; DEV_HOST; B0 and scripted mocks; not a benchmark)

**Population.** Requests: smoke_v1 35 + 2 hand-worked fixtures. Failure configurations use the 2 fixtures only.
**DEV_HOST.** Darwin 26.2 arm64, Apple M3 Pro (11 cores), 38 654 705 664 bytes RAM, Python 3.12.16, no accelerator backend.
**Settings.** Memory sampling interval 5 ms. Token counts for prompt mocks are ARTIFICIAL (whitespace units).

| Configuration | Policy | Attempts | Outcomes | Delivery attribution | Start |
|---|---|---|---|---|---|
| B0 | FORCED | 37 | COMPLETED 37 | solver 37 | cold 1, warm 36 |
| B0.SC | SHORT_CIRCUIT | 37 | COMPLETED 25, NOT_INVOKED 12 (INSUFFICIENT 6, INCONSISTENT 3, NO-ADMISSIBLE 3) | solver 25, external 12 | cold 1, warm 24, not invoked 12 |
| MOCK-FIRST-T0 / T1 | FORCED | 37 each | COMPLETED 37 | solver 11, fallback 26 | cold 1, warm 36 |
| MOCK-FIRST-T2 / T3 | FORCED | 37 each | COMPLETED 37 | solver 37 | cold 1, warm 36 |
| MOCK-FIRST-T2.SC | SHORT_CIRCUIT | 37 | COMPLETED 25, NOT_INVOKED 12 (same conditions as B0.SC) | solver 25, external 12 | cold 1, warm 24, not invoked 12 |
| FAIL-MODEL_UNAVAILABLE / UNSUPPORTED_BACKEND / LOADING_FAILURE | FORCED | 2 each | the named outcome, 2 | fallback 2 | not invoked 2 |
| FAIL-OUT_OF_MEMORY / INTERRUPTED / TIMEOUT | FORCED | 2 each | the named outcome, 2 | fallback 2 | cold 2 (forced reload) |
| FAIL-BACKEND_EXECUTION_ERROR | FORCED | 2 | BACKEND_EXECUTION_ERROR 2 | fallback 2 | cold 1, warm 1 |
| FAIL-BACKEND_CONTEXT_OVERFLOW | FORCED | 2 | CONTEXT_CAPACITY_EXCEEDED 2 | fallback 2 | cold 1, warm 1 |
| MOCK-EMPTY / MOCK-MALFORMED | FORCED | 2 each | COMPLETED 2; parse EMPTY_RESPONSE / MALFORMED_JSON | fallback 2 | cold 1, warm 1 |
| CONTEXT-64 (declared artificial capacity 64) | FORCED | 2 | CONTEXT_CAPACITY_EXCEEDED 2 (pre-check; solver not called) | fallback 2 | not invoked 2 |

**Notes on these results:**
- The "first listed plan" mock is the same deterministic script for T0–T3. The 11-vs-37 difference follows from the representations' definitions: T0/T1 list all candidates, while T2/T3 list only the production effective admissible set (REPRESENTATION_REGISTER.md). It is not a property of any model and not a representation result.
- The short-circuit conditions are identical for B0.SC and MOCK-FIRST-T2.SC, and agree with B0's own non-advisory statuses on smoke.
- Every failed attempt stays in every denominator and is delivered as a verifier fallback.

**Resource observations** (DEV_HOST; nearest-rank median / p95; ns unless stated; not a benchmark):

| Configuration | e2e all | e2e warm | solver stage | input units (ARTIFICIAL) | peak RSS increment (bytes) |
|---|---|---|---|---|---|
| B0 | 2 808 083 / 5 061 084 | 2 369 834 / 5 061 084 | 1 252 875 / 2 894 541 | n/a (deterministic solver) | 147 456 / 1 081 344 |
| MOCK-FIRST-T0 | 3 778 834 / 4 843 250 | 3 772 125 / 4 843 250 | 85 333 / 95 792 | 2400 / 2627 | 81 920 / 180 224 |
| MOCK-FIRST-T1 | 4 645 333 / 5 758 083 | 4 645 333 / 5 758 083 | 47 958 / 56 792 | 2668 / 2913 | 98 304 / 212 992 |
| MOCK-FIRST-T2 | 4 807 917 / 6 205 458 | 4 807 917 / 6 205 458 | 50 375 / 139 334 | 2503 / 2747 | 81 920 / 180 224 |
| MOCK-FIRST-T3 | 5 090 042 / 8 464 417 | 5 090 042 / 8 464 417 | 61 125 / 152 791 | 2638 / 3028 | 65 536 / 245 760 |
| FAIL-TIMEOUT (0.2 s) | 209 171 125 / 215 903 916 | – | 205 056 625 / 211 324 834 | 2154 / 2380 | 65 536 / 180 224 |

- Accelerator memory: NOT_MEASURED_NO_ACCELERATOR_BACKEND, for every configuration.
- Energy: UNAVAILABLE_NO_SUPPORTED_METER (null, never 0), for every configuration.
- Absolute sampled peak RSS (RES30) rises across the run, from ≈56 MB to ≈75 MB, because the driver keeps all records in memory. RES33 isolates each attempt's own increment.
- Timings vary between runs; only the content digests are reproducible.
- These values describe the Python infrastructure with deterministic or scripted solvers, not model inference.

**Counterfactual binding and delivery audit** (log 13; evaluation-only):

| Measure | Fixtures | smoke_v1 |
|---|---|---|
| CFB-1.1 activation | 1/2 | 8/35 |
| CFB-1.1 derived-scope exceedance | 1/1 | 0/4 |
| CFB-1.1 binding among mappable CAUTION | 1/1 | 0/4 |
| CFB-1.1 binding per CAUTION request | 1/1 | 0/8 |
| CFB-1.1 binding per request | 1/2 | 0/35 |
| `A01-DELIVERY-AUDIT-1.0`: reference-acceptable ADVISE plans eligible | 2/2 | 20/20 |
| `A01-DELIVERY-AUDIT-1.0`: admissible plans eligible | 5/5 | 69/69 |
| consistent | yes | yes |

The CFB-1.0 lines are reproduced unchanged.

## 6. Tests added or changed

New:
- `tests/unit/adapters/test_adapter_base.py`: lifecycle, inference config, request and result validation, typed errors.
- `tests/unit/adapters/test_prompting_and_tokens.py`: exact payload, output block, reason codes vs register, token statuses, context boundaries.
- `tests/unit/adapters/test_resources_hardware_models.py`:
  - stage clock and timing validators;
  - sampler on an in-process allocation; child-process high-water mark and exit code;
  - file size never used as memory; energy unavailable;
  - DEV_HOST without identifying data; declared profiles; model register and manifests.
- `tests/unit/evaluation/test_resource_metrics.py`: nearest-rank hand values, denominators with failures, statuses, empty populations.
- `tests/unit/evaluation/test_t0_semantics.py` and `tests/integration/test_t0_semantics_population.py`: T0-SEM.
- `tests/unit/evaluation/test_delivery_eligibility.py`: immediate-departure boundary, audit, classification.
- `tests/integration/test_execution_attempts.py`:
  - B0 regression vs P3.5;
  - prompt mocks; failure taxonomy; empty and malformed; timeout with cold reload; cold/warm; context overflow;
  - short-circuit conditions, independence and the common parser for external responses (incl. B0); forced never short-circuits; agreement with B0 defaults on smoke;
  - tampering, content hash, round trip, configuration errors, LM binding refusal.
- `tests/integration/test_execution_development.py`: driver counts, failure configurations, short-circuit independence, unavailable metrics, artificial tokens, sanitized hardware, reproducible digests, CLI outputs.
- `tests/leakage/test_adapter_isolation.py`: import allowlist, I/O allowlist, no network, prompt = wrapper + payload.

Changed:
- `test_counterfactual.py`: CFB-1.1, keeping the CFB-1.0 tests.
- `test_verification_development.py`: CFB-1.1 lines; reference-useful advice is delivery-eligible.
- `test_module_boundaries.py`, `test_verification_isolation.py`, `test_package_scaffold.py`: adapters implemented; only `execution.py` imports them.
- `test_historical_artifacts.py`: P3.5 manifest.

## 7. Limitations (full list: `KNOWN_LIMITATIONS_AMENDMENTS.md` 25–40)

- No model was run. All resource values are DEV_HOST observations of deterministic or scripted software.
- Token counts in development runs are ARTIFICIAL (whitespace) mock units, not model tokens.
- Memory: sampling can miss short peaks; `ru_maxrss` is a lifetime peak; accelerator memory is not measured; in-process figures include the orchestrator.
- An in-process timeout cannot kill a non-cooperative backend; a process boundary is needed (P3.7).
- Energy is unavailable.
- T0-SEM covers the controlled grammar and the registered relation categories only. The same implementer wrote the grammar, the register and the checker. Human review has not been done.
- Delivery-eligibility consistency is shown on smoke_v1 and fixtures only.
- A language model cannot be bound yet (frozen binding).
- Isolation remains static and in-process. UR05 is open.

## 8. Remaining human-review requirements

1. **T0-SEM human review** (`T0_SEMANTIC_REVIEW.md` §6). A representative sample, a reviewer other than the implementer, and confirmation of the 44 rule-register meanings. Required before any experiment.
2. **Independent review (limitation 28).** The verifier predicates, `SYN-EXPIRY/1`, the scorer, CFB-1.1 and the delivery-eligibility audit against D04/D05.
3. **Review of the routine decisions** R8-01–R8-10 in A008 §5, especially:
   - the short-circuit response defaults;
   - the external-response parser;
   - `delivery_attribution`;
   - the LM binding refusal;
   - the nearest-rank convention;
   - RES33.
4. **UR10.** Malay rendering text; B0 parser coverage.

## 9. Recommendation: CONDITIONAL GO

**P3.6 is ready for review.** Every §20 deliverable is in place:
- the CFB-1.1 corrections;
- the SYN-EXPIRY/1 boundary and audit;
- T0-SEM software;
- the adapter interface, B0 and mock adapters;
- the model register and manifests;
- the prompt, tokenizer and context protocol;
- timing, memory and energy instrumentation;
- hardware profiles;
- invocation policies and failure taxonomy;
- run record 1.1;
- the resource metric register;
- schemas, freeze, documents, registers, development run and verification logs.

The full verification passes: 2651 tests, the thorough property profile, 33/33 P3.6 mutants and 30/30 P3.5 mutants. P3.6 does not validate H1–H6 and shows no property of any model.

Conditions for later phases (each needs explicit researcher authorization):
1. **T0-SEM human review** (`T0_SEMANTIC_REVIEW.md` §6) before any experiment that uses T0.
2. **UR05.** Runtime isolation and process-level termination (P3.7) before held-out evaluation. P3.6 isolation is static and in-process.
3. **LM-BIND.** A versioned binding admitting LANGUAGE_MODEL solvers, tied to a SELECTED manifest, before any model execution.
4. **Pass 4 decisions:**
   - model selection and manifests (with each model's tokenizer, chat template and context capacity);
   - BENCHMARK_HOST and TARGET_EDGE_PROFILE;
   - inference configuration;
   - invocation policy;
   - the pilot departure constraint, with `A01-DELIVERY-AUDIT-1.0` rerun on the pilot.
5. **Independent review** (limitation 28) and review of the routine decisions R8-01–R8-10.
6. **UR10** stays open.

P3.6 stops here. No push.
