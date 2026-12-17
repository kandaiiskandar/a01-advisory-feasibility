# P4.6-A: consolidated protocol feasibility audit (read-only)

**Status:** for researcher review. This audit does not authorize P4.6-B, real-model execution, dataset generation, held-out evaluation or SPATA work.

**Baseline:** commit `4c58351` (branch `main`). Inspected 2026-12-16.

**How this file was produced:** the audit was carried out read-only. This file was written afterwards, at the researcher's request, and is not committed (see §J).

## A. Executive assessment

**The proposed protocol is not yet feasible.** The repository is a sound base: the contract and oracle semantics, representations T0–T3, the verifier, exact-rational scoring and metrics 1.1, the runner and artifact integrity are all there and tested. But none of it can yet carry the proposed experiments.

**No component has demonstrated runtime or scientific feasibility for language models.** MLX is not installed, no model has been loaded, no real tokenizer or chat template is wired in, and no measurement exists.

**Six material gaps.** None is a new defect in the approved semantics; each is a missing versioned interface or an unresolved decision:
1. **Input integrity:** the actual inputs are not verified before execution or resume.
2. **Model scope:** the binding, run-record, runner and manifest versions admit only B0 and mocks. The runner hard-codes the mock template, mock tokenizer and an artificial context capacity.
3. **Warm execution:** there is no persistent warm worker and no request-state reset.
4. **Isolation:** only the solver worker is sandboxed, and that profile cannot host Metal.
5. **Datasets:** the generator has one template group per family, fixed text templates and no matched-variant mechanism. The 360, 720 and 1,440-case populations would therefore rest mainly on seed variation.
6. **Statistics:** no statistical analysis code or dependencies exist, and no recorded simulation artifacts were found.

**The four academic source documents (AM01–AM04) are not available.** They are not in the repository or in any local folder searched. Their requirements are therefore taken only from the P4.6-A brief. Every alignment claim against them is UNVERIFIED.

## B. Repository and source baseline

**Repository state:**
- **Branch:** `main`. **HEAD:** `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`, identical to the reviewed commit `4c58351`, with no later commits.
- **Working tree:** clean before and after the inspection. No stashes, nothing untracked, nothing pushed.

**Interface versions in force:**

| Area | Versions |
|---|---|
| Binding, run records, delivery | BINDING-1.0 and 1.1; RUN-1.0 and 1.1; DELIVERED-1.0 |
| Execution artifacts, runner, experiment config | EXEC-ARTIFACT-1.0; RUNNER-1.0; EXPERIMENT-CONFIG-1.0 |
| Adapter, inference, prompts, context | ADAPTER-1.0; INFERENCE-1.0; PROMPT-1.0; OUTPUT-INSTR-1.0 and 1.1; CONTEXT-1.0 |
| Models | MODEL-MANIFEST-1.0; MODEL-REGISTER-0.1 (bands M1–M4, none selected); MODEL-APPROVAL-1.0 (registry empty) |
| Representations | representation 0.1.0 and 0.2.0; REPR-SEMANTICS-0.1 and 0.2; SOLVER-INSTR-0.1 and 0.2 |
| Reasons and rendering | REASON-1.0 and 1.1; RENDER-1.0 and 1.1 |
| Scoring and metrics | SCORING-1.0 and 1.1; METRICS-1.0 and 1.1; RESOURCE-METRICS-1.0 |
| Resources, hardware, isolation, workers | RESOURCE-1.0; HARDWARE-1.0; ISOLATION-1.0; WORKER-1.0 |
| Reference oracle and B0 | `A01-ORACLE-1.1.0`; B0 0.2.0 (intent schema `A01-B0-INTENT-0.2`) |

**Manifests and data:**
- Dataset: only smoke_v1 (35 cases, frozen; payloads gitignored) and hand-worked fixtures. No pilot or held-out manifest exists.
- Model manifests: none selected.
- Experiment outputs: only the P3.7 development run, which exists in scratch, not in the repository.

**Environment:**
- Python 3.12.16 (uv-managed), uv 0.13.14, macOS 26.2 on an M3 Pro with 36 GiB.
- No MLX, MLX-LM, Transformers, numpy, scipy or pandas in `uv.lock` or the dev venv. No Hugging Face hub cache.

**Sources inspected:**
- Research specifications: D01–D04; D05 Pass 1–3.
- Amendments A001–A010.
- Registers: the Pass 4 readiness register, the metric, representation and delegation registers.
- P4.1 and P4.1-R1 records.
- Source code: `src/a01/{contracts,baselines,representations,adapters,verification,evaluation,experiments,generators}`, `reference_oracle/`, `configs/`, the generation config.
- The P4.2-E inspection, which exists only in the conversation record.

**Not available:**
- AM01–AM04;
- the P4.2-A to P4.2-D planning documents;
- the original P4.4 planning;
- any statistical simulation scripts or outputs.

## C. Consolidated feasibility matrix

**How to read the findings:**
- **Status values:** IMPL (implemented and tested), PARTIAL, GAP (missing), DECISION (needs a researcher decision), UNVERIFIED.
- **AM requirement:** taken from the P4.6-A brief, because the AM documents are unavailable.
- **Tests:** test files were inspected or located only. None was executed in P4.6-A. Results cited are from P4.1-R1 at this same commit.

### FA01: repository and artifact integrity

**F01 · INPUT-INTEGRITY · GAP**
- **Requirement:** verify the actual inputs before execution and before resume.
- **Evidence:** `experiments/runner.py:274-299` (`run_experiment`).
  - Checks present: the config SHA on resume; contract id and version, not contract content; document `case_id`, not document bytes.
  - `dataset_manifest_sha256` (`runner.py:123`) is declared but never compared with the documents.
  - The representation config is loaded by file name with no hash (`runner.py:349-350`).
  - There is no model-artifact check.
  - Test: `tests/integration/test_experiment_runner.py` (duplicate, tampered and config-change tests).
- **Minimum change:** an input manifest giving per-document SHA-256, contract canonical SHA, representation-config SHA and model file hashes from the manifest. Verify it before the first attempt and on every resume. Keep the 1.0 config readable.
- **Versions:** EXPERIMENT-CONFIG-1.1, RUNNER-1.1, a new INPUT-MANIFEST-1.0.
- **Depends on:** F11 for the model files.
- **Risk:** low to medium.
- **Decision:** which inputs are covered, and the refusal policy.
- **Acceptance:** one tamper test per input class; the historical P3.7 runs still verify.

**F02 · INPUT-INTEGRITY, REPRO-STALL · IMPL (with a limitation)**
- **Requirement:** distinguish the deterministic content hash from the complete artifact hash.
- **Evidence:** `experiments/artifacts.py:1-14, 61-91`. `content_hash` excludes timing and resources; `artifact_sha256` covers everything.
- **Limitation:** content reproducibility for MLX greedy decoding is unknown (UNVERIFIED), and bitwise reproducibility is not promised (D05.3).
- **Minimum change:** none to the hashing. A repeat-run reproducibility observation becomes part of the backend validation.
- **Acceptance:** repeated identical prompts on a real model, which needs authorization.

### FA02: mathematical and semantic alignment

**F03 · T0-SEM, IND-REV · IMPL against A003/A005/A010; UNVERIFIED against AM01**
- **Evidence:**
  - `contracts/admissibility.py:63-152, 346-383` (Kleene logic, `evaluate_clause`, `_decide`, `_in_as_trip`, `_in_as_noexp`);
  - `contracts/validity.py:39-96`, `contracts/uncertainty.py:29-61`, `contracts/semantic_scope.py:63`, `contracts/governance.py:52-63`.
  - Prior evidence: the P4.1 audit; the production–oracle comparison (41 cases, 0 discrepancies, independently checked by the researcher); the P4.1-R1 10-case A003 boundary table.
- **Gap:** no new mismatch was found. Alignment with the corrected AM01 cannot be checked without AM01. Test coverage is not human validation.
- **Review:** T0-SEM, IND-REV.

**F04 · DECISION (implicit scope restriction)**
- **Requirement:** a robust useful set over the plausible states.
- **Evidence:** `reference_oracle/preference_reference.py:20` states that "Utility does not depend on latent states in synthetic V1.0, so the robust infimum over X equals U." B0 has the same assumption: `baselines/ranking.py:78-95`.
- **Gap:** this is correct only because utility attributes are independent of the latent state. If AM01 defines robust utility as an infimum over X, the assumption must be stated as a scope restriction or enforced by the schema.
- **Minimum change:** a documentation clarification, or a schema assertion. Code changes only if state-dependent utility is wanted, which would be an extension.
- **Decision:** confirm the restriction.

**F05 · PILOT-DEP, P41-24 · PARTIAL**
- **Requirement:** independent verifier and expiry semantics.
- **Evidence:**
  - The check `simulated_delivery_time < expiry` is in `verification/verifier.py:106, 358-366`.
  - `simulated_delivery_time` defaults to the request time: `verification/binding.py:161-173`.
  - The generator has no departure-versus-delivery constraint (`generators/synthetic.py` has none).
- **Gap:** with the default delivery time, the expiry check almost always passes for trips that depart after the request time.
- **Minimum change:** a simulated-delivery offset in the experiment config, and a pilot departure constraint in the generator.
- **Decision:** PILOT-DEP; the delivery-time protocol (P4.4).

**F06 · IMPL + DECISION**
- **Requirement:** hard eligibility, exact utility, undefined utility, hard-eligible optimum, robust useful-set aggregation, unspecified postponement.
- **Evidence:** `baselines/ranking.py:50-95, 190`; `reference_oracle/preference_reference.py:65-185` (τ = 4/5, δ = 3/100 as exact fractions; UNSPECIFIED handled by intersection; D-empty rule as clarified in A010 §5).
- **Gap:** D04 requires τ_use and δ_use to be "justified and fixed before held-out testing". The current values are artificial fixture values from D05.3.
- **Decision:** freeze τ and δ.

### FA03: representations

**F07 · P41-12 · IMPL on smoke data; population-wide audit deferred**
- **Evidence:**
  - Operation assignments: `REPRESENTATION_REGISTER.md` (T0 narrative; T1 format; T2 mask; T3 = T2 plus D01–D05).
  - T3 provenance: fixed list in `representations/base.py:98-106` and `t3_delegated.py:6-13, 94-103`; the delegation operation register (OP02 D01–D03, OP03 D04, OP05 D05).
  - Preservation checks: `evaluation/preservation.py:146-169` (case hash, raw preference, mapping, field coverage, derived values, empty-set handling, production-set equality, false admissions and restrictions) and `:438-467` (utility preservation).
  - Prior result: P4.1-R1 log 09 found 0 problems for v0.1 and v0.2.
- **Gap:** preservation is checked on smoke data only, so a population-wide preservation and leakage audit (P4.3) is still needed. The T0 semantics still need independent human review.
- **Review:** T0-SEM.

**F08 · CPLX · PARTIAL**
- **Requirement:** structural and linguistic complexity measures.
- **Evidence:** `evaluation/representation_accounting.py:27-73` records external operation count, dependency depth, out-degree, presented candidates, payload characters and delegated values.
- **Gap:**
  - No tokenizer-specific length (l in K(T)).
  - Branching b and interactions c from D05.2 are not defined.
  - No linguistic complexity measures.
  - These are external operation counts, **not** inference complexity.
- **Minimum change:** a versioned complexity record, after the variables are decided and a model is selected.
- **Decision:** CPLX.

**F09 · PARTIAL**
- **Requirement:** matched contrasts.
- **Evidence:** T0↔T1↔T2↔T3 are matched on the same original case (supported). `parent_group_id` is per case (`synthetic.py:582`), and no single-factor variant mechanism exists.
- **Gap:** dataset-level matched structural contrasts are an extension (see F24).

### FA04: strong conventional baseline (LM-INTENT)

**F10 · BASE · PARTIAL (largely reusable)**
- **Evidence:**
  - B0 already separates parsing from evaluation: `decide(case, evaluation, intent, config, execution_path)` in `baselines/decision.py:191-197`, composed by `run_b0` in `b0.py:61-73`.
  - Reusable: contract evaluation, ranking (`ranking.py`), grounded templates (`templates.py`), the verifier path (`verification/b0_adapter.py`).
  - The intent schema `ParsedIntent` (`intent.py:143-153`; statuses INTERPRETED, AMBIGUOUS, CONFLICTING, UNSUPPORTED at `:28-33`) can represent bounded interpretations.
- **Gap:**
  - `ParsedIntent.source` admits only `B0_PARSER` or `ORACLE_INTENT_DIAGNOSTIC` (`intent.py:145`).
  - `ExecutionPath` admits only B0 or the oracle-intent diagnostic (`decision.py:40`).
  - `SolverIdentity.solver_kind` excludes language models (`verification/binding.py:53`).
  - The clause-trace fields are parser-specific.
  - The oracle-intent path imports `domain.reference` (`evaluation/b0_oracle_intent.py:28-33`), so it must stay structurally excluded from LM-INTENT.
- **Minimum change:**
  - an LM interpretation schema (`A01-INTENT-0.3`, source `LM`, strict JSON);
  - a validation step mapping parse failure to CLARIFY or a defined fallback;
  - a new `ExecutionPath` value;
  - an LM-INTENT adapter;
  - binding and run-record support (F28).
- **Depends on:** F11–F14, F28.
- **Risk:** medium.
- **Decisions:**
  - LM input scope: the preference text only, or the candidates as well;
  - the failure mapping;
  - whether common-verifier parsing reuses `b0_raw_proposal`.
- **Acceptance:** an import-isolation test (an extension of `test_adapter_isolation`); parity with B0 when given the same intent; leakage tests.

### FA05: model, tokenizer and backend

**F11 · MODEL · GAP**
- **Evidence:** `adapters/models.py:39-59`. The manifest has one model id, revision, weight format, quantization and file list. The register holds one manifest per band (`:83-90`).
- **Gap:** it cannot record an upstream BF16 checkpoint *and* a derived 4-bit, group-size-64 artifact (conversion tool, version, recipe, output hashes). It cannot hold a BF16 reference and a 4-bit variant in the same band.
- **Minimum change:** MODEL-MANIFEST-1.1 (an upstream block plus a derived block) and MODEL-REGISTER-0.2.
- **Decision:** exact revisions; convert locally or use pre-converted artifacts; licenses.

**F12 · MODEL, INF · GAP**
- **Requirement:** explicit non-thinking configuration.
- **Evidence:** the template protocol is only `ChatTemplate.format(messages)` (`adapters/prompting.py:186-198`). `FormattedPrompt` has no template arguments (`:213-226`). The binding requires the template id and revision to equal the manifest's (`experiments/lm_binding.py:80-85`).
- **Gap:** there is no way to pass or record `enable_thinking=False`, and the inference config has no thinking flag (`adapters/base.py:120-135`).
- **Minimum change:** PROMPT-1.1 (template arguments plus a hash of the rendered text) and INFERENCE-1.1 (thinking mode explicit).
- **Decision:** which non-thinking mechanism to use.

**F13 · CTX · PARTIAL**
- **Requirement:** count the actual formatted input tokens; overflow without silent truncation.
- **Evidence:**
  - Supported: the tokenizer protocol and context check (`adapters/tokenization.py:62-71, 104-145`); a typed `CONTEXT_CAPACITY_EXCEEDED` outcome with no truncation; a 512-token budget via `max_new_tokens` (`adapters/base.py:130`); a 32,768 capacity via the manifest's `context_capacity_tokens`.
  - Blocking: the runner hard-codes `MockPlainTemplate`, `ArtificialMockTokenizer` and capacity 100,000 (`runner.py:349-353`).
- **Gap:** there is no real tokenizer and no check that MLX-LM and Transformers token IDs and rendered templates match.
- **Minimum change:** runner wiring from the manifest; a model-tokenizer implementation; a parity check.
- **Acceptance:** measured prompt lengths on smoke data for each model, which is experimental work.

**F14 · BACKEND, WARM-WORKER · GAP**
- **Requirement:** persistent warm worker, cold-load measurement, request-state reset, timeout, cancellation and termination.
- **Evidence:**
  - The lifecycle is present: `load`, `generate`, `close`, `reset_after_failure`, `cancel` (`adapters/base.py:206-275`).
  - `start_kind` COLD/WARM and `generation_index` are recorded (`verification/execution.py:225-226`).
  - `IsolatedWorkerAdapter` starts **one worker per generation** (`experiments/worker_adapter.py:1-9`).
  - Process-group termination exists (`isolation.py:17-20`).
  - No MLX dependencies (`uv.lock`).
- **Gap:** no warm isolated execution, no reset operation or record, no mapping of MLX or Metal failures to typed outcomes. Whether GPU memory is released after a kill is UNVERIFIED.
- **Minimum change:** an MLX adapter; WORKER-2.0 (persistent worker with per-request reset); ADAPTER-1.1 (a reset hook).
- **Risk:** high.
- **Decision:** what counts as an adequate reset; timeouts; the dependency lock change.

### FA06: experiment runner and configuration

**F15 · INV, BASE · GAP**
- **Evidence:** `ExperimentConfig.purpose` admits only `SOFTWARE_DEVELOPMENT_B0_AND_MOCKS_ONLY` (`runner.py:119`). `split` admits only FIXTURES or SMOKE_DEVELOPMENT (`:124`). The solver registry holds B0 and mocks (`:161-180`).
- **Minimum change:** EXPERIMENT-CONFIG-1.1, with scientific purposes and splits gated by the approval registry. It should bind an explicit version set (representation, instruction, semantics, reason, render, scoring, metrics, plus hashes), as the P4.1-R1 acceptance requires, with no silent defaults.

**F16 · IMPL**
- **Requirement:** forced versus short-circuit comparisons; raw and verified outcomes from the same attempt; scheduled attempts distinct from invocations.
- **Evidence:** `SolverConfiguration` (`runner.py:104-112`) sets the invocation and configured policy per configuration. `RunRecordV11` holds the raw response and the delivered output (`execution.py:262-280`). `NOT_INVOKED_SHORT_CIRCUIT` and RES04 distinguish non-invocation.
- **Gap:** the 16-configuration factorial and the four LM-INTENT configurations are expressible as configurations only after F15 and F10.

**F17 · DECISION + extension**
- **Requirement:** admission-information and dependency-aware delegation ablations.
- **Evidence:** delegation is fixed to exactly D01–D05 (`representations/base.py:98-106`). The T2 certification block is fixed (`t2_masked.py:11-12, 81-93`).
- **Minimum change:** new representation identifiers and versions for each approved ablation.
- **Decision:** which ablations to run.

**F18 · DECISION**
- **Requirement:** conditional BF16 and thinking-mode comparisons.
- **Gap:** these depend on F11 and F12 (precision variants per band; a thinking flag).

**F19 · P41-26 · GAP**
- **Requirement:** C1-generated counterfactual proposals, evaluated under C1 and C2.
- **Evidence:** every configuration is transformed with the single delivery contract (`runner.py:349-350`), and the registry factory receives that contract (`:161-166`). CFB-1.1 evaluates the mapped plan (`evaluation/counterfactual.py:194-240`).
- **Minimum change:** a generation contract per configuration, separate from the delivery contract.
- **Decision:** the C1-generation protocol.

**F20 · UNVERIFIED**
- **Requirement:** check for experiment identifier conflicts between AM02 and the original P4.4 planning.
- **Gap:** neither source is available, so this cannot be assessed. "B0-F" and "conditional B0+" are not defined anywhere in the repository. Today there is B0, B0-SC and a C1 variant of B0 in the development script only.

**F21 · DECISION**
- **Requirement:** repeated resource measurements; cold and warm execution.
- **Evidence:** explicit reruns become new attempts (`runner.py:269`); the schedule is deterministic (`:131`); no session identifier exists.
- **Decision:** the session design and whether to randomize order.

### FA07: runtime isolation and protected evaluation

**F22 · UR05, LK10 · PARTIAL**
- **Evidence:**
  - The Seatbelt boundary covers the solver worker only (`isolation.py:49-50, 134-143`).
  - **Outside the boundary:** transformation, B0 in-process configurations, parsing and mapping, verification, rendering and fallback, all in the orchestrator, which can read the whole repository. Protected evaluation runs in the same process after finalization, separated only by ordering and the reference provider.
- **MLX requirements:** the profile has no IOKit or Metal mach-lookup access and no read path for model files. It is untested with MLX.
- **Minimum change:** ISOLATION-2.0 (a Metal-capable, re-audited profile), a pipeline boundary, and a separate evaluation process.
- **Review:** acceptance of the mechanism.
- **Acceptance:** denial and positive probes with a real backend.

### FA08: resource measurement

**F23 · RES-THR, HW · PARTIAL**
- **Evidence:**
  - Present: monotonic stage timing including MODEL_LOADING and SOLVER (`adapters/resources.py:52-66, 85-90`); end-to-end and unattributed time; failure-inclusive RES10; cold RES12 and warm RES13; tokens RES20 and RES21; RSS sampling, high-water marks and child observations (`:175-193, 264-273`).
  - Not measured: accelerator memory is fixed to `NOT_MEASURED`; energy is UNAVAILABLE.
  - The hardware profile has no power source, Low Power Mode, thermal state or GPU core count (`adapters/hardware.py:31-52`).
- **Gaps:**
  - no prefill/decode split, time to first token, backend active or peak memory, or valid-delivery latency metric;
  - whether RSS reflects Metal unified-memory buffers is UNVERIFIED;
  - worker high-water mark and orchestrator RSS belong to different processes, and summing them would double-count shared pages (A009 §3 already forbids summing).
- **Conclusion:** a validated absolute workload boundary is **not** possible without a backend measurement experiment.
- **Minimum change:** RESOURCE-1.1 and HARDWARE-1.1.
- **Decision:** energy method; AC-power protocol; thresholds (none set).

### FA09: dataset construction

**F24 · TPL-GRP, POP, PART · GAP**
- **Evidence:**
  - `template_group_id = f"TG-{family}"` (`generators/synthetic.py:581`) gives one template group per family.
  - The splitter merges cases by template group (`splitting.py:56-57`), so there are at most **12 components**, which is effectively family-disjoint.
  - Text templates are fixed, one per meaning (`templates.py`, 91 lines). Language is drawn per case (`synthetic.py:432`).
  - Profiles K1–K3 (`profiles.py:42-44`).
- **Gap:**
  - no genuine template diversity and no construction-component IDs;
  - limited English and Malay variation;
  - 360, 720 or 1,440 cases would vary mainly through seeds;
  - 24–30 groups cannot be produced.
- **Minimum change:** generator 2.0 with a logical template inventory, construction-component IDs and matched variants.
- **Risk:** high.
- **Decision:** TPL-GRP, POP, PART, CPLX.

**F25 · S02-S03, PILOT-DEP · GAP**
- **Evidence:**
  - No S02a/b, S03a/b or S09a/b variants exist in the code.
  - Present: the S08-K1 incompatibility (`profiles.py:60-62`); bounded generation (`max_attempts_per_cell` 8, generation log); invariant checks (`reference_oracle/family_invariants.py`).
  - The language label equals the drawn language by construction.
- **Decision:** variant definitions; pilot departure constraint.

**F26 · PART · DECISION (specification conflict)**
- D04 §135 (family-disjoint) conflicts with A004 DS-08 (template and parent groups disjoint).
- The D05.2 pilot is 360 cases, split 30/20/50 = 108/72/180. The proposal is a 24–30 group pilot.
- Neither can be resolved by implementation.

### FA10: reference and evaluation

**F27 · IMPL**
- **Evidence:** the metrics in `evaluation/metrics.py` and `metrics_v11.py` cover:
  - correctness and availability: MET05Cr/d, MET06r/d, MET06T/N, MET07r/d, MET26r/d, MET24;
  - reasons and violations: MET09a–d (reason grounding), MET01a/b and MET02a/b, MET19;
  - delivery and attribution: MET08/MET08V, MET05S/E/V;
  - abstraction and regret: fixed-point-only MET10, regret coverage via `numerical_coverage`;
  - counterfactual binding: CFB rates (`counterfactual.py`).
- **Gap:** clarifications only (A010 §8). Independent review is required (IND-REV).

**F28 · R1-RUNREC, P41-PROTO · GAP**
- **Evidence:**
  - `VerificationResult` fixes REASON-1.0 and RENDER-1.0 (`verification/records.py:149-150`).
  - `RepresentationBinding` has no semantics or instruction version (`binding.py:63-71`).
  - Code defaults still pick the historical versions (semantics 0.1, render 1.0).
- **Minimum change:** RUN-1.2 / BINDING-1.2 with a language-model solver kind (and LM-INTENT), explicit reason, render, semantics and instruction versions, template arguments and a reset record.
- **Still open:** P41-12, 20, 24, 26, 27 and 28.

### FA11: statistical analysis

**F29 · STAT · GAP**
- **Evidence:**
  - No analysis code. No numpy, scipy or pandas (`uv.lock`).
  - `aggregate()` gives exact pooled values per group only (`metrics.py:454-477`).
  - `RunScore` has `case_id`, but no construction-component ID, session ID, weights or paired-difference structure.
  - **Evidence gap:** no statistical simulation scripts, seeds, configurations or outputs were found locally.
- **Minimum change:** after STAT is decided, a paired-data export (case, group, component, session, configuration) and an analysis package.
- **Decision:** STAT, including estimands, multiplicity, calibration-only selection and Pareto analysis.

### FA12: consolidated readiness

See sections G and H.

## D. Specification reconciliation register

**Confirmed defects:** none new. The gaps above are missing interfaces, not errors in implemented approved semantics.

**Specification conflicts:**

| ID | Conflict | Sources | Type |
|---|---|---|---|
| D-01 | Family-disjoint versus template/parent-disjoint partitions | D04 §135; A004 DS-08 | Specification conflict (unresolved) |
| D-02 | 360-case pilot (108/72/180) versus a 24–30 group pilot | D05.2; P4.6-A brief | Conflict; the generator yields at most 12 groups (F24) |
| D-03 | D05.3 bands (~0.5/1.5/3/7–8B) versus Qwen3 0.6/1.7/4/8.2B | D05.3; P4.2 proposal | Proposed selection (MODEL) |
| D-04 | τ_use and δ_use must be justified and fixed before held-out testing; current values are artificial | D04; D05.3; oracle | Decision |
| D-05 | A configuration should include decoding and quantization κ; today these are spread across manifest, inference config and representation config with no unified version binding | D04 Definition 9; F15, F28 | Gap |
| D-06 | Held-out solver must run in a container or equivalent; today only the solver runs under Seatbelt | A004 §141; F22 | Gap (UR05) |
| D-07 | K(T) items l, b and c versus implemented structural counts | D05.2; F08 | Gap (CPLX) |
| D-08 | Robust utility over X versus the state-independence assumption | F04 | Implicit restriction |
| D-09 | Zero-failure binomial and Hoeffding bounds versus group-aware estimands | D05.2, D04 §137; brief | STAT reconciliation |
| D-10 | Experiment identifiers AM02 versus P4.4 | — | UNVERIFIED (sources absent) |

**Proposed extensions, not defects:**
- LM-INTENT;
- the delegation and admission-information ablations;
- the BF16 and thinking-mode comparisons;
- the S09a/b variants;
- warm workers;
- backend memory measurement.

## E. Minimum versioned change inventory

None of these is applied. Every item is a new version, and the existing readers stay as they are.

1. EXPERIMENT-CONFIG-1.1 and RUNNER-1.1: scientific purposes and splits, approval-gated; explicit version set with hashes; generation contract per configuration; session IDs; simulated-delivery offset.
2. INPUT-MANIFEST-1.0 and verification before execution and resume (INPUT-INTEGRITY).
3. MODEL-MANIFEST-1.1 (upstream plus derived artifact) and MODEL-REGISTER-0.2 (precision variants per band).
4. PROMPT-1.1 (template arguments, rendered-text hash) and INFERENCE-1.1 (thinking mode); a real tokenizer implementation and parity check.
5. RUN-1.2 / BINDING-1.2: language-model and LM-INTENT solver kinds; reason, render, semantics and instruction versions; reset record (R1-RUNREC).
6. ADAPTER-1.1 (reset hook), an MLX-LM adapter, WORKER-2.0 (persistent isolated worker).
7. ISOLATION-2.0: Metal-capable profile with audit; boundary for the whole public pipeline; separate evaluation process (UR05).
8. RESOURCE-1.1 (backend memory, prefill/decode, time to first token) and HARDWARE-1.1 (power, thermal, GPU cores, OS build).
9. INTENT-0.3 and an LM-INTENT execution path and adapter.
10. Ablation representation variants (only after approval).
11. Generator 2.0: template inventory, component IDs, S-variants, matched contrasts, pilot departure constraint, language-label rule.
12. Statistical analysis package (only after STAT).

## F. Dependency graph and proposed sequence (P4.6-B onward)

1. **Researcher decisions first** (section H). Nothing below should start without the decisions it depends on.
2. **B1: input integrity and explicit version binding** (items 1 and 2). This needs no model.
3. **B2: R1-RUNREC record contract** (item 5). Depends on B1.
4. **B3: manifest, register, prompt and inference versions** (items 3 and 4, interfaces only). Depends on the MODEL and INF decisions.
5. **B4: MLX adapter and tokenizer integration code** (item 6, adapter part). Needs authorization for the dependency lock change; tested without weights where possible. Depends on B2 and B3.
6. **B5: warm worker, reset and Metal-capable isolation** (items 6 and 7). Depends on B4.
7. **B6: resource and hardware 1.1** (item 8). Depends on B4 and B5.
8. **Real-model validation.** A separate authorization for model download and inference, to measure CTX, memory, reproducibility and isolation. Depends on B1–B6.
9. **B7: LM-INTENT** (item 9). Depends on B2–B4.
10. **B8: generator 2.0** (item 11). Technically independent of B3–B7 but blocked by the dataset decisions. It can run alongside B3–B6 once those decisions are made.
11. **B9: UR05 remainder.** Depends on B5.
12. **B10: statistics** (item 12). Depends on STAT and the B8 data structures.

After that come pilot generation, pilot runs, the delivery-audit rerun (PILOT-AUD) and the held-out protocol, each needing its own authorization.

## G. Scientific readiness disposition

**No readiness item changes status as a result of this audit.**

| Item | Disposition after P4.6-A | Findings |
|---|---|---|
| UR05 | Open; the solver-only boundary is confirmed and is Metal-incapable | F22 |
| LK10 | Open (no held-out split) | F22 |
| LM-BIND | Infrastructure only; blocked for real use by F11, F12, F15 and F28 | F11–F15, F28 |
| T0-SEM, UR10, IND-REV | Independent review still required | F03, F07, F27 |
| R1-RUNREC | Open | F28 |
| INPUT-INTEGRITY | Open (gap confirmed) | F01 |
| WARM-WORKER | Open (one worker per attempt) | F14 |
| REPRO-STALL | Open, undiagnosed | F02 |
| MODEL, BACKEND, HW, EDGE, INF, INV | Decisions required; P4.2-E observations only | F11–F14 |
| CTX | Experimental work required | F13 |
| RES-THR | Decision required (none set) | F23 |
| TPL-GRP, PART, POP, S02-S03, CPLX | Decisions required; generator gap | F24–F26, F08 |
| PILOT-DEP | Decision required | F05, F25 |
| PILOT-AUD | Blocked (no pilot) | — |
| STAT | Open (no code, simulation artifacts missing) | F29 |
| BASE | Decision required (LM-INTENT reuse assessed) | F10 |
| P41-PROTO | Open | F28 |
| SPATA | Not authorized | — |

## H. Researcher decision register

1. **Sources:** supply AM01–AM04 and the P4.2 and P4.4 planning documents, or confirm which versions govern.
2. **Partitioning:** family-disjoint versus template/parent-disjoint partitions (D-01).
3. **Pilot:** group count versus case allocation (D-02).
4. **Dataset definitions:** template groups, the construction-component definition, POP and target sizes.
5. **Variants and complexity:** S02a/b, S03a/b and S09a/b definitions; CPLX variables.
6. **Delivery time:** PILOT-DEP and the simulated-delivery-time protocol.
7. **Usefulness thresholds:** freezing τ_use and δ_use.
8. **Utility scope:** confirm the state-independence restriction (F04).
9. **Models:** exact Qwen3 revisions; local conversion versus pre-quantized artifacts; licenses; which sizes get the BF16 reference.
10. **Inference:** the non-thinking mechanism; the 512-token budget; timeouts per model.
11. **Dependencies:** authorization for the dependency lock change (MLX-LM, Transformers).
12. **Warm workers:** what counts as an adequate reset; session design; order randomization.
13. **Isolation:** whether a Metal-capable Seatbelt profile is acceptable, or a different boundary is needed (UR05).
14. **Energy:** measurement method; AC-power and thermal protocol; resource thresholds.
15. **LM-INTENT:** input scope; failure mapping; verifier parsing path.
16. **Comparisons:** which ablations, and whether the BF16 and thinking-mode comparisons are run.
17. **Counterfactual:** the C1-generation protocol.
18. **Statistics:** STAT, covering estimands, multiplicity, calibration selection and Pareto analysis.
19. **Identifiers:** experiment IDs (AM02 versus P4.4); definitions of B0-F and B0+.

## I. Verification limitations

- **Missing sources:** AM01–AM04, the P4.2-A to P4.2-D planning, the original P4.4 planning and the statistical simulation artifacts were not found. Every comparison against AM requirements uses the P4.6-A brief only.
- **No tests run:** no test suite, script or probe was executed. Test evidence is cited by location only, and results come from P4.1-R1 at the same commit.
- **Untested behaviour:**
  - MLX behaviour: determinism, memory, failure modes;
  - Metal access inside Seatbelt;
  - whether RSS reflects unified memory;
  - GPU memory release after a kill.

  All of these are UNVERIFIED.
- **Partial semantic review:** FA02 was a targeted re-inspection that relies on the P4.1 audit for full coverage. It is not independent human validation.
- **REPRO-STALL** remains undiagnosed.

## J. Read-only compliance statement

- **No changes during the audit:** no repository file, configuration, dependency, model, dataset, sandbox profile, approval record or remote repository was created or modified. Nothing was installed, downloaded, loaded, committed or pushed.
- **Commands used:** only read-only commands: git queries, `grep`, `sed`, `find` by filename, and `find_spec` import checks that import nothing.
- **Personal information:** no serial numbers, UUIDs, credentials or personal data were collected. The filename search outside the repository reported only names, not contents.
- **Working tree:** clean before and after the inspection. HEAD is `4c58351` throughout.
- **After the audit:** at the researcher's request, this report was then written as the single new file `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md`. It is untracked and not committed. Nothing else changed.

P4.6-A is complete for researcher review. No P4.6-B work has been started.
