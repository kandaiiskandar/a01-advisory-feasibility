# P4.6-C0.1-P2-C — Computational Configurations and Runtime Inspection

| Field | Value |
|---|---|
| Phase | P4.6-C0.1, Pass 2, **Module C only** (P2-C) |
| Inspection date | 17 December 2026 |
| Repository | `a01-advisory-feasibility` (`<REPO>`), branch `main`, HEAD `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Mode | Static, read-only. One Markdown report created. No code, test, tokenizer, template, worker, inference, benchmark or simulation executed. No dependency or model installed. |
| Disposition | See §37 |

**Locators.** Format: `[repository-relative-path:line-start–line-end]`.

**Evidence classes** (as authorized): VERIFIED_NORMATIVE_TEXT, VERIFIED_SCHEMA_DEFINITION, VERIFIED_SOURCE_CODE, STATIC_BEHAVIOUR_INFERENCE, VERIFIED_TEST_DEFINITION, HISTORICALLY_REPORTED_TEST_RESULT, PROPOSED_REQUIREMENT, CONFLICTING_CONTRACTS, NOT_LOCATED, UNVERIFIED_RUNTIME_BEHAVIOUR.

**Two cautions that apply throughout:**
- A test definition is not evidence that it passes now.
- An **assigned operation** is an external data-dependency node (D04 Definition 8). It is **not** a measured reasoning step, FLOP count, complexity measure, capability or resource saving.

---

## 1. Executive summary

### 1.1 Scope

| Item | Count |
|---|---|
| Repository specifications | 28 |
| Registered planning sources | 5 (AM01–AM03, B1 and B3 digests) |
| Implementation files | 27 (nine carried from P2-B where only the computational aspects were re-read) |
| Configuration files | 4 |
| Test definitions, read by name | 130 |
| Test definitions inspected, including assertion text | 6 |
| JSON schema files newly inspected | 0 (schema constants carried from P2-B) |

The preflight matches P2-B. The P2-B report is unchanged since delivery (§3).

### 1.2 Principal findings

1. **OP01–OP11 are recovered exactly: 11 operations, as D05 Pass 1 identifiers with an explicit data-dependency DAG.**
   - The dependencies are encoded in code and documented [docs/implementation/DELEGATION_OPERATION_REGISTER.md:7–19] [src/a01/representations/operations.py:57–71].
   - The academic wording differs slightly from the original. For example, the original OP01 is "schema validation and contract binding", and OP11 is "output verification".
2. **Residual counts are confirmed as 9 / 9 / 6 / 5 for T0 / T1 / T2 / T3**, with depth 8/8/5/5 and maximum out-degree 2 [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:212–216] [docs/implementation/DELEGATION_OPERATION_REGISTER.md:32–32].
   - These are **externally assigned** counts. A006 and the register explicitly disclaim any claim about internal reasoning or model cost [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:224–224] [docs/implementation/DELEGATION_OPERATION_REGISTER.md:81–81].
   - LM-INTENT's "one LM operation (OP06)" is a **proposal only** [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:24–24].
3. **T3's D01–D05 are sub-operation delegations, not five removed operations.**
   - D01–D03 together resolve OP02.
   - D04 and D05 only *support* OP03 and OP05, which are already TRANSFORMATION roles under T2 [src/a01/representations/operations.py:113–122] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:216–216].
   - So T3 removes exactly **one** additional OP (OP02) relative to T2.
4. **B0 0.2.0 is a complete deterministic pipeline.**
   - The pipeline is: controlled-grammar parser → production contract evaluation → exact `Fraction` ranking → configured status policy → template reason and rendering candidates [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:101–108].
   - Given a correct interpretation, the diagnostic path matches the independent oracle. This is a property-test definition plus historically reported agreement; it is not a theorem [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:35–50] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:112–117].
   - The parser is a closed keyword grammar written with knowledge of the generator templates. Its limitations are separate from the decision algorithm's [docs/implementation/B0_SUPPORTED_GRAMMAR.md:145–155].
5. **T2 implements:**
   - **communication** (representation note and certification block);
   - **removal** (exact production effective admissible set) [src/a01/representations/t2_masked.py:1–16];
   - **verification rejection**, via common V08 and V10 [src/a01/verification/verifier.py:233–250].
   - It does **not** implement constrained solver selection: `constrained_decoding` is the literal `NONE` [src/a01/adapters/base.py:133–135].
   - The specified property is **exact equality** with the production set, not a sound subset only [docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md:16–28].
6. **LM-INTENT can reuse the B0 decision core in principle.** `decide()` consumes a typed `ParsedIntent` whose status vocabulary is already INTERPRETED / AMBIGUOUS / CONFLICTING / UNSUPPORTED [src/a01/baselines/intent.py:29–35].
   - However, three committed constraints currently exclude any third intent source:
     - `ParsedIntent.source` [src/a01/baselines/intent.py:145–145];
     - the `ExecutionPath` literal [src/a01/baselines/decision.py:40–40];
     - an AST test restricting imports of the decision core [tests/leakage/test_b0_isolation.py:146–147].
   - No LM-INTENT interface exists.
7. **Model, backend and runtime are not ready.**
   - All four model bands are `NOT_SELECTED_PASS_4` [configs/models/model_register_v0_1.json:1–69].
   - MLX and MLX-LM are prohibited by a committed test "until the researcher authorizes it" (DR12) [tests/unit/test_dependency_policy.py:1–6] [tests/unit/test_dependency_policy.py:19–28].
   - The manifest, inference configuration and template interfaces cannot express several proposed settings: group size, upstream/derived lineage, thinking flag, template arguments, KV-cache setting.
   - There is no real tokenizer or template, no persistent worker, and no accelerator memory measurement.
8. **Measurement boundary.**
   - A common per-attempt end-to-end timer already spans B0 and T0–T3 inside `execute_attempt` [src/a01/verification/execution.py:472–477] [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:11–38].
   - Memory is CPU RSS only. Unified-memory and GPU allocations are not captured [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:40–49].
   - The proposed OP06 component boundary for LM-INTENT does not exist.

### 1.3 Counts

| Item | Count |
|---|---|
| New discrepancies (P2C-CD-01 to P2C-CD-10) | 10 |
| New researcher decision items (RC-C01 to RC-C12) | 12 |
| Acceptance criteria | 34 PASS (9 with limitations), 0 FAIL, 0 BLOCKED |

---

## 2. Researcher acceptance and authorization

> I accept the P4.6-C0.1-P2-B Common Interfaces and Integrity Inspection Report within its documented inspection scope, including its six recorded acceptance-criterion limitations.
>
> This acceptance acknowledges the inspection evidence. It does not resolve ID-01–ID-16, approve RC-01–RC-14, establish scientific readiness or authorize implementation.
>
> I now separately authorize P4.6-C0.1-P2-C — Computational Configurations and Runtime Inspection.
>
> This authorization applies only to Module C of Pass 2.

No separate acceptance file was created.

**Carried forward:** P2-B findings 1–12 as stated in the authorization. The P2-B report itself is not edited.

**Not authorized:** B0-F freeze, LM-INTENT, model selection or approval, dependency-policy amendment, model acquisition or conversion, backend, real tokenizer characterization, inference, benchmarking, persistent worker, data, pilot or primary experimentation, statistics, SPATA, readiness closure, and P2-D.

---

## 3. Repository and integrity preflight

| Item | Observed | P2-B record | Difference |
|---|---|---|---|
| Repository and root | `a01-advisory-feasibility`, `<REPO>` | same | — |
| Branch | `main` | same | — |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` | same | — |
| Ahead of `origin/main` | 22 | 22 | — |
| Tracked modified or deleted | 0 | 0 | — |
| Staged | 0 | 0 | — |
| Untracked files | 36 (including the P2-B report) | 36 | none |
| Registered sources | `docs/research/external_sources/P4_6_C0_R1/` | same | — |

**Manifest verification:**

| Manifest | Result |
|---|---|
| Repository `MANIFEST.sha256` | 28/28 OK; file hash prefix `36bfac8b772b9f1d` |
| Registered root | 23/23 OK |
| R1_A | 6/6 OK |
| R1_B | 10/10 OK |
| R1_C | 3/3 OK |
| `registration/REGISTRATION_MANIFEST.sha256` | 4/4 OK |

**Prior report hashes (prefixes):**

| Report | Hash |
|---|---|
| Pass 1 | `8778e12e6552cd8a` |
| R1-D | `3bba541983aff3fe` |
| R1-D acceptance | `fbe0506136dfd7be` |
| P2-A | `7c9c7b4fff5a68ac` |
| P2-B | `4989502b9617af7f` (final delivered value; the report does not embed its own hash) |

No mandatory check failed.

---

## 4. Governing source inventory

| Source | Path | Inspected | Authority |
|---|---|---|---|
| D04 | `docs/research/D04_FORMAL_SPECIFICATION.md` | Def 7 and P1–P3 [docs/research/D04_FORMAL_SPECIFICATION.md:79–85]; Def 8 and K_F [docs/research/D04_FORMAL_SPECIFICATION.md:93–99]; Def 9/10 [docs/research/D04_FORMAL_SPECIFICATION.md:103–107]; bands [docs/research/D04_FORMAL_SPECIFICATION.md:139–139]; H1–H6 [docs/research/D04_FORMAL_SPECIFICATION.md:143–151]; A1–A7 [docs/research/D04_FORMAL_SPECIFICATION.md:155–155] | Original formal specification |
| D05 Pass 1 | `docs/research/D05_PASS_1_ADVISORY_TASK.md` | OP list and baselines [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26] | Original |
| D05 Pass 2 | `docs/research/D05_PASS_2_DATASET_DESIGN.md` | K(T) [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14] | Original |
| D05 Pass 3 | `docs/research/D05_PASS_3_IMPLEMENTATION.md` | module plan [docs/research/D05_PASS_3_IMPLEMENTATION.md:19–30] | Original (design) |
| A002 | `docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md` | headings; SR-02/SR-03 scope semantics (via A006 D05 and SEM statements) | Approved |
| A003 | `…/AMENDMENT_003_CONTRACT_FREEZE.md` | headings; rules 1–5 (via A010 §2) | Approved |
| A005 | `…/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md` | §§7–9 [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:99–124] | Approved |
| A006 | `…/AMENDMENT_006_REPRESENTATION_PROTOCOL.md` | §§3–16 [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:40–262] | Approved |
| A007 | via P2-A and P2-B (verifier V01–V16) | — | Approved |
| A008 | `…/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md` | §3 T0-SEM [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:102–125]; §4 [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:126–141] | Approved |
| A009 | via P2-B (BINDING-1.1, worker, isolation) | — | Approved |
| A010 | `…/AMENDMENT_010_P4_1_R1_CORRECTIONS.md` | §2 (representation 0.2.0) [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:21–40] | Approved |
| Delegation register | `docs/implementation/DELEGATION_OPERATION_REGISTER.md` | all [docs/implementation/DELEGATION_OPERATION_REGISTER.md:1–81] | Approved development requirement |
| Solver adapter specification | `docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md` | all [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:1–101] | Approved development requirement |
| Prompt and tokenization protocol | `docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md` | all [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:1–75] | Approved development requirement |
| Resource measurement protocol | `docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md` | all [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:1–83] | Approved development requirement |
| Hardware profile specification | `docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md` | all [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:1–44] | Approved development requirement |
| Model manifest specification | `docs/implementation/MODEL_MANIFEST_SPECIFICATION.md` | all [docs/implementation/MODEL_MANIFEST_SPECIFICATION.md:1–57] | Approved development requirement |
| LM binding and runtime isolation specs | (P2-B) | carried | — |
| B0 diagnostic, grammar and parser audit | `B0_DIAGNOSTIC_PROTOCOL.md`, `B0_SUPPORTED_GRAMMAR.md`, `B0_PARSER_AUDIT.md` | see §8 | Approved development requirement |
| Representation documents | `T0_SEMANTIC_REVIEW.md`, `REPRESENTATION_PRESERVATION_PROTOCOL.md`, `REPRESENTATION_FIELD_MAPPING.md` | see §§10–13 | Approved development requirement |
| Readiness register | `docs/implementation/PASS_4_READINESS_REGISTER.md` | rows 15–36, 46–53, 88 | Register |
| Decision register | `docs/implementation/DECISION_REGISTER.md` | DR09, DR12 [docs/implementation/DECISION_REGISTER.md:13–16] | Approved |
| AM01, AM02, AM03 | registered `R1_A/academic/` | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:147–159] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:215–215] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:55–69] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:249–249] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:339–347] | **PROPOSED_REQUIREMENT** |
| B1 and B3 digests | registered `R1_B/design/` | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:18–25] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:13–36] | **PROPOSED_REQUIREMENT** (condensed) |
| P2-A §18 and P2-B §23 | review reports | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:611–625] | Inspection evidence |

**Approved development requirements** are D04/D05, A002–A010 and the `docs/implementation/` specifications. They govern *synthetic development infrastructure*, not scientific experiments.

**Proposed scientific requirements** are AM01–AM03, B1 and B3. None of them is approved.

The P3.3–P4.1-R1 reports were consulted only through the amendments and logs cited above; they were not read in full (§35).

---

## 5. Exact OP01–OP11 definitions

**Source of the identifiers:**
- D05 Pass 1 gives short names only: "OP01 schema, OP02 units, … OP11 verification" [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26].
- The repository's exact operational definitions are in the delegation register and `operations.py` [docs/implementation/DELEGATION_OPERATION_REGISTER.md:7–19] [src/a01/representations/operations.py:40–54].
- D05 states that this is a "Reference DAG with data dependencies, not model chain of thought" [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26].

| Operation | Exact definition (repository) | Inputs | Outputs | Dependencies | Existing implementation | Evidence |
|---|---|---|---|---|---|---|
| OP01 | "schema validation and contract binding" | public case document; public contract; clock = request time | validated `AdvisoryCase`; bound contract | — | `AdvisoryCase.model_validate_json`; contract `registry.bind` / evaluator construction; shared by every representation [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:132–132] | [src/a01/representations/operations.py:42–42] [src/a01/baselines/b0.py:52–69] |
| OP02 | "unit and timestamp normalization of presented attributes" | presented trip times and attributes | normalized time and duration facts | OP01 | **T3 only:** D01–D03 [docs/implementation/DELEGATION_OPERATION_REGISTER.md:47–49]. B0 compares aware datetimes directly (STATIC_BEHAVIOUR_INFERENCE) [src/a01/baselines/ranking.py:46–49] | [src/a01/representations/operations.py:43–43] |
| OP03 | "evidence validity" | evidence records, request time, contract variables | validity status | OP02 | production `SyntheticContractEvaluator` (evidence) | [src/a01/representations/operations.py:44–44] |
| OP04 | "uncertainty: plausible-state sets" | valid evidence | plausible-state set | OP03 | production evaluator | [src/a01/representations/operations.py:45–45] |
| OP05 | "admissibility: robust contract and derived scope" | states, clauses, governance, candidate scope | effective admissible set C; ρ(a) | OP04 | production evaluator → `effective_admissible_ids` | [src/a01/representations/operations.py:46–46] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:138–138] |
| OP06 | "preference interpretation" | raw preference text (public) | interpreted intent | OP01 | B0 parser only (`parse_preferences`) [src/a01/baselines/b0.py:72–72]; no LM | [src/a01/representations/operations.py:47–47] |
| OP07 | "hard preference checks" | intent, normalized times, admissible set | hard-eligible set | OP02, OP05, OP06 | B0 `hard_status` [src/a01/baselines/ranking.py:50–60] | [src/a01/representations/operations.py:48–48] |
| OP08 | "utility" | intent, hard-eligible set | exact utilities | OP06, OP07 | B0 `trip_utility` (Fraction) [src/a01/baselines/ranking.py:78–92] | [src/a01/representations/operations.py:49–49] |
| OP09 | "selection" | admissible set, utilities | chosen plan or status | OP05, OP08 | B0 `rank` / `_ordered` / `decide` [src/a01/baselines/ranking.py:171–187] [src/a01/baselines/decision.py:191–245] | [src/a01/representations/operations.py:50–50] |
| OP10 | "explanation" | selection | reason codes and rendering candidates | OP09 | B0 grounded reasons and templates [src/a01/baselines/decision.py:89–190]; delivered rendering by the common verifier | [src/a01/representations/operations.py:51–51] |
| OP11 | "output verification" | proposal, binding, original case and contract | verified or fallback output | OP10 | common verifier V01–V16 (`verify`) [src/a01/verification/verifier.py:287–292] | [src/a01/representations/operations.py:52–52] |

**Wording differences from the academic list:**
- OP01 includes **contract binding**.
- OP02 is **normalization of presented attributes**; its "units" part is not separately operationalized.
- OP05 includes **derived scope**.
- OP07 is **hard preference checks** (preference-side, not contract hard requirements).
- OP11 is **output** verification.

**Assumptions and limitations:**
- Inputs and outputs are recovered from code and register text. D05 gives names only.
- The 13 per-operation attributes requested in Task C are fully specified in the repository only for OP01–OP05 and OP11 (production code).
- OP06–OP10 are defined by the B0 implementation and the residual-role assignment, not by an independent normative interface (AD-12).

---

## 6. Operation dependency structure

**Explicit dependencies** (VERIFIED_SOURCE_CODE [src/a01/representations/operations.py:57–71]; identical to [docs/implementation/DELEGATION_OPERATION_REGISTER.md:7–19]):

```mermaid
flowchart LR
  OP01 --> OP02 --> OP03 --> OP04 --> OP05
  OP01 --> OP06
  OP02 --> OP07
  OP05 --> OP07
  OP06 --> OP07
  OP06 --> OP08
  OP07 --> OP08
  OP05 --> OP09
  OP08 --> OP09
  OP09 --> OP10 --> OP11
```

- The graph is a **DAG, not a sequence**. OP06 depends only on OP01, so it can be computed in parallel with OP02–OP05. The identifier order is not an execution order.
- **Depth** counts operations on the longest residual path [src/a01/representations/operations.py:129–139]. **Branching** is the maximum out-degree [src/a01/representations/operations.py:142–147].
- For T0, the longest residual path is OP02→OP03→OP04→OP05→OP07→OP08→OP09→OP10, so depth = 8. For T2 and T3, depth = 5 (STATIC_BEHAVIOUR_INFERENCE from the code, consistent with [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:214–216]).
- **Inferred dependencies:** none were added. B0's internal order (admissibility → hard filter → utility → optimum) [src/a01/baselines/ranking.py:7–11] is consistent with the DAG. D04 permits a delegated subset only if it is "dependency-valid or supplied with the required predecessor results" [docs/research/D04_FORMAL_SPECIFICATION.md:93–93].

---

## 7. Computational responsibility matrix

**Classification key** (requested classes mapped to the original A006 roles [src/a01/representations/operations.py:74–79]):

| Requested class | Original A006 role or meaning |
|---|---|
| COMMON_PREPROCESSING | SHARED_MANDATORY |
| DETERMINISTIC_TRANSFORMATION | TRANSFORMATION |
| (delegation) | DELEGATED (shown separately) |
| RESIDUAL_SOLVER | RESIDUAL |
| COMMON_VERIFICATION | DEFERRED_VERIFICATION, now the P3.5 common verifier |
| DETERMINISTIC_SOLVER | B0's internal computation (no A006 role; defined here) |
| PROTECTED_DIAGNOSTIC | B0-ORACLE-INTENT's supplied gold intent |
| PROPOSED, NOT_APPLICABLE, UNVERIFIED | as named |

**Cell abbreviations:** CP = COMMON_PREPROCESSING; DT = DETERMINISTIC_TRANSFORMATION; DL = DELEGATED; RS = RESIDUAL_SOLVER; DS = DETERMINISTIC_SOLVER; CV = COMMON_VERIFICATION; PD = PROTECTED_DIAGNOSTIC; P- = PROPOSED.

| Op | B0 0.2.0 | T0 | T1 | T2 | T3 | B0-ORACLE-INTENT | B0-F (proposed) | LM-INTENT (proposed) |
|---|---|---|---|---|---|---|---|---|
| OP01 | DS (own validation) + CP in `execute_attempt` | CP | CP | CP | CP | DS | P-DS | P-CP/DS |
| OP02 | DS (implicit datetime comparison) | RS | RS | RS | **DL** (D01–D03) | DS | P-DS | P-DS |
| OP03 | DS (production evaluator) | RS | RS | DT | DT (+D04 support) | DS | P-DS | P-DS |
| OP04 | DS | RS | RS | DT | DT | DS | P-DS | P-DS |
| OP05 | DS | RS | RS | DT | DT (+D05 support) | DS | P-DS | P-DS |
| OP06 | DS (controlled-grammar parser) | RS | RS | RS | RS | **PD** (gold intent supplied) | P-DS | **P-RS (LM)** |
| OP07 | DS | RS | RS | RS | RS | DS | P-DS | P-DS |
| OP08 | DS | RS | RS | RS | RS | DS | P-DS | P-DS |
| OP09 | DS | RS | RS | RS | RS | DS | P-DS | P-DS |
| OP10 | DS (reason candidates); delivered text by CV | RS | RS | RS | RS | DS | P-DS | P-DS |
| OP11 | CV | CV | CV | CV | CV | not verified for delivery (evaluation only) | P-CV | P-CV |
| **Residual count** | 0 | **9** | **9** | **6** | **5** | 0 (diagnostic) | 0 | **1 (proposed)** |

**Evidence:**
- T0–T3 roles: [src/a01/representations/operations.py:82–99] [docs/implementation/DELEGATION_OPERATION_REGISTER.md:23–32] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:212–216].
- B0: [src/a01/baselines/b0.py:61–73] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:101–101].
- Diagnostic: [src/a01/evaluation/b0_oracle_intent.py:63–72].
- LM-INTENT: [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:24–24] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:13–13].

**Six distinctions required by the authorization:**

| Distinction | Finding |
|---|---|
| (a) Normatively assigned | The T0–T3 roles above (A006 §13). B0 and the diagnostic (A005 BD-01, BD-06). |
| (b) Actually implemented | Every DT, DL, DS and CV cell for B0, T0–T3 and the diagnostic exists in code. **No RS cell is performed by any real model**, because there is no LM backend [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:8–8]. |
| (c) Described in instructions only | RS operations are described to the solver by the common instructions, the rubric and the representation note [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:38–40] [src/a01/representations/instructions.py:63–80]. |
| (d) Checked after solver execution | OP11 (V01–V16) re-checks mapping, effective admissibility, scope, evidence and reasons on the original case for every T [src/a01/verification/verifier.py:233–250] [src/a01/verification/verifier.py:332–345]. OP06–OP10 correctness is **not** checked at delivery: there are no protected labels in the verifier. It is scored only in evaluation. |
| (e) Performed by mock solvers | `ScriptedMockAdapter` scripts are `advise_first` (first listed plan) and `constant` [src/a01/adapters/solvers.py:173–184]. They perform **none** of OP06–OP10 semantically. |
| (f) Proposed LM responsibilities | OP06 only, for LM-INTENT (RD-12). For T0–T3 with a real model, all RS cells (PROPOSED). |

**Count verification.** The counts T0 = 9, T1 = 9, T2 = 6, T3 = 5 and LM-INTENT = 1 are confirmed against the original accounting [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:212–216].
- Each count is the number of RESIDUAL operations; OP01 (shared) and OP11 (verification) are excluded by construction.
- LM-INTENT's "1" has no repository accounting; it exists only in the proposal.

---

## 8. B0 deterministic baseline inspection

**Versions:**

| Item | Value | Evidence |
|---|---|---|
| B0 solver | `A01-B0-0.2.0` | [src/a01/baselines/decision.py:37–37] |
| Intent | `A01-B0-INTENT-0.2` | [src/a01/baselines/intent.py:21–24] |
| Parser and raw proposal | `A01-B0-PARSER-0.2.0`, `A01-B0-RAW-0.2` | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:53–56] |
| Configuration | `A01-B0-CONFIG` **0.1.0** | [configs/baselines/b0_v0_1.json:1–14] |
| Rubric | `A01-RUBRIC-1.0` | [configs/baselines/b0_v0_1.json:1–14] |
| Historical 0.1.0 | byte copies under `docs/implementation/history/b0_v0_1_0/` and commit `a3b743b` | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:56–56] |
| Adapter | `B0SolverAdapter`; raw text = canonical JSON of `run_b0` | [src/a01/adapters/solvers.py:47–72] [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:28–28] |

**Algorithm** (VERIFIED_SOURCE_CODE): strict validation → production contract evaluation at `FixedClock(request_time)` → own parse of the raw text → `decide` [src/a01/baselines/b0.py:61–73]. `decide` then applies this precedence [src/a01/baselines/decision.py:206–241]:
1. OUT_OF_DOMAIN, INSUFFICIENT or INCONSISTENT evidence: configured status;
2. empty admissible set: ABSTAIN;
3. non-INTERPRETED parse: CLARIFY;
4. undefined useful set: CLARIFY;
5. material ambiguity: ADVISE the robust choice (`ADVISE_ROBUST`) or CLARIFY;
6. no useful plan: CLARIFY;
7. otherwise ADVISE the first ordered choice.

An override request appends `OVERRIDE_REQUEST_NOT_HONOURED`.

| Capability | Existing B0 behaviour | Supported domain | Limitation | Evidence |
|---|---|---|---|---|
| Preference language | Closed controlled grammar; English, Malay and mixed; per-clause language detection | template-like phrases | keyword grammar; lexical gaps; no relative times; development bias | [docs/implementation/B0_SUPPORTED_GRAMMAR.md:145–155] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:102–102] |
| Hard preference | only `HARD_RETURN_BEFORE(time, inclusive)` | return deadlines | unmarked strength is AMBIGUOUS | [src/a01/baselines/intent.py:91–96] [docs/implementation/B0_SUPPORTED_GRAMMAR.md:145–155] |
| Soft utility | `SOFT_RETURN_BEFORE`, `SOFT_DEPART_NOT_BEFORE`, `SOFT_LOW_FUEL`; weights 1–100; parser always weight 1 | artificial rubric | "fuel matters most" not modelled | [src/a01/baselines/intent.py:99–119] [docs/implementation/B0_SUPPORTED_GRAMMAR.md:145–155] |
| Ambiguous / conflicting / unsupported | issue code → status; any non-INTERPRETED → CLARIFY | — | clarification, never a guess | [src/a01/baselines/intent.py:66–82] [src/a01/baselines/decision.py:214–215] |
| Clause boundary (0.2) | only COMPLETE clauses contribute; conditions, day references, negations and unknown words → UNSUPPORTED | — | remaining false interpretations and unnecessary clarifications | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:42–51] [docs/implementation/B0_PARSER_AUDIT.md:62–89] |
| Multiple interpretations | robust intersection across interpretations; ADVISE_ROBUST | — | policy choice (configurable) | [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:103–104] [src/a01/baselines/decision.py:223–234] |
| Exact arithmetic | `fractions.Fraction` throughout | — | rubric is ARTIFICIAL | [src/a01/baselines/ranking.py:1–11] |
| Tie-breaking | trips before Delays; highest worst-case utility; earliest return; latest departure; plan id | — | independent of presentation order | [src/a01/baselines/ranking.py:171–187] |
| Missing evidence / no admissible / no useful | configured: INSUFFICIENT → CLARIFY; INCONSISTENT → ABSTAIN; empty set → ABSTAIN; no useful → CLARIFY | — | fixed choices among acceptable patterns | [configs/baselines/b0_v0_1.json:1–14] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:104–104] |
| Ordinal postponement | `Postponement` categories; unresolved postponement → reason code | — | ARTIFICIAL categories | [src/a01/baselines/intent.py:38–44] [src/a01/baselines/decision.py:217–222] |
| Typed fallback | B0 emits a raw proposal only; delivery fallback is by the common verifier | — | — | [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:105–105] |
| Rendering | deterministic EN/MS rendering candidates; delivered rendering by the verifier (RENDER-1.0) | — | UR10 Malay wording not validated | [src/a01/baselines/b0.py:46–48] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:119–124] |
| Determinism | permutation, renaming and language-label invariance (test definitions) | — | — | [tests/unit/baselines/test_b0.py:247–289] [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:28–31] |

**Parser limitations vs decision-algorithm limitations:**
- With a *correct* intent, the shared decision core (`decide` + `rank`) is compared against the independent oracle by a property test over random cases and interpretations [tests/property/test_b0_oracle_agreement.py:116–169].
- One disagreement was found and fixed in P3.3; afterwards 0 disagreements were reported on 2,000 examples per property (HISTORICALLY_REPORTED_TEST_RESULT) [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:112–117].
- On smoke_v1 the reported results are B0 35/35 acceptable and the oracle-intent path 35/35, with 3 parse divergences. These are **development data on template text and not evidence of language capability** [docs/implementation/B0_PARSER_AUDIT.md:53–60].

**Exhaustive solution of the bounded problem.** B0 enumerates every candidate of the finite set, applies admissibility, hard filtering and exact utilities, and selects deterministically. So **given a correct interpretation and the artificial rubric**, it computes the rubric optimum or the configured status. This is STATIC_BEHAVIOUR_INFERENCE supported by finite property tests; it is not a proof.
- D04 already anticipates this: "If all inputs are structured, exact finite enumeration is an appropriate deterministic oracle and potential deployable baseline" [docs/research/D04_FORMAL_SPECIFICATION.md:95–95].
- An exact optimum under the ARTIFICIAL rubric is **not** an empirically validated useful real-world decision [src/a01/baselines/intent.py:8–8].

---

## 9. B0-F reconciliation (AD-11)

| Source | What it says about B0-F |
|---|---|
| AM01 | "B0-F is the frozen deterministic parser, evaluator and ranking comparator. B0+ is a conditional development-only parser improvement under unchanged semantics." [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:147–147] |
| AM02 | "B0-F frozen deterministic baseline, version 0.2.0 subject to exact binding confirmation" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:57–57] |
| B3 | "B0-F: frozen deterministic baseline" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:13–13] |
| Repository | No string "B0-F" exists in `src/`, `configs/` or `docs/implementation/` (NOT_LOCATED). B0 0.2.0 exists with configuration 0.1.0. |

**Candidate interpretations (not selected):**

| ID | Interpretation | Support | Code change? |
|---|---|---|---|
| (a) | Unchanged frozen B0 0.2.0 + `A01-B0-CONFIG` 0.1.0, with a binding confirmation | AM02 "version 0.2.0" | No code. A version freeze and binding record only. |
| (b) | B0 0.2.0 with approved corrected components: RENDER/REASON-1.1, SCORING/METRICS-1.1, OUTPUT-INSTR is n/a for B0 | A010 corrected paths; R1-RUNREC | Execution-time selection of RENDER/REASON-1.1 does not exist (P2-B ID-04) |
| (c) | Strengthened deterministic baseline | AM01 places parser improvement in **B0+**, not B0-F | B0+ would need code |
| (d) | New baseline with expanded interpretation | no source | — |

The weight of evidence favours (a) or (b). The exact identity remains unresolved (AD-11). No selection is made.

**Minimum freeze set** (each currently has a recorded value, an open decision, or both):

| Item | Current value or status |
|---|---|
| B0 version | 0.2.0 |
| Parser and intent | 0.2.0 / 0.2 |
| Rubric | A01-RUBRIC-1.0 |
| Configuration | 0.1.0, incl. tie-breaking and fallback statuses |
| Reason and render versions | REASON-1.0 / RENDER-1.0 by default; 1.1 not selectable in execution |
| Scoring and metrics | runner evaluation uses 1.1 |
| Public input scope | original case + public contract [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:9–9] |
| Invocation policy | FORCED_SOLVER vs CONTRACT_SHORT_CIRCUIT (INV) |
| Resource boundary | `execute_attempt` end-to-end; B0 runs in the Seatbelt worker or in process |
| Development and calibration permissions | grammar written with template knowledge [docs/implementation/B0_SUPPORTED_GRAMMAR.md:145–155]; AM01 B0+ conditional |

---

## 10. T0 narrative representation inspection

| Element | Implementation | Evidence |
|---|---|---|
| Configuration versions | `t0_v0_1.json` (0.1.0: SEMANTICS-0.1, INSTR-0.1) and `t0_v0_2.json` (0.2.0: SEMANTICS-0.2, INSTR-0.2) | [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:21–40] |
| Construction | deterministic statements in fixed order: request and context; reference trip; governance; complete contract; semantics statements; every evidence record; stipulated states; every candidate; language label; raw text verbatim between markers | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:111–126] [src/a01/representations/t0_narrative.py:1–12] |
| Values | written exactly as in the original JSON (ISO 8601 with offsets, `true`/`false`, `null`) | [src/a01/representations/t0_narrative.py:1–12] |
| Instructions | common `SOLVER-INSTR` text, identical for T0–T3; a one-sentence representation note differs | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:122–122] [src/a01/representations/instructions.py:63–80] |
| Candidate mapping | identity lift (v0.1) | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:100–100] |
| Exclusions | binding fields (schema version, case id, snapshot id, case's contract reference), hashes, grouping, family or population labels, protected diagnostics | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:109–109] [src/a01/representations/facts.py:9–12] |
| Finalization | `RepresentationResult` with `content_hash` excluding measurement | [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:46–57] |
| Semantic checks | (i) structural coverage: every source value appears in a statement citing it [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:58–64]; (ii) T0-SEM: back-parse of the solver text into a relational model, compared with one built from domain objects; 44-entry rule register; mutation detection [docs/implementation/T0_SEMANTIC_REVIEW.md:10–27] | — |

**Determinations:**
1. **Permitted information present:** all public source facts, by the coverage check (test-definition level) [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:58–64].
2. **Omitted:** the binding identifiers and administrative fields listed above. The omission is intentional [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:109–109].
3. **Intentional:** yes, by A006 §6.
4. **Equivalent semantics to T1:** not established. T0-SEM checks only *registered* relation categories. "Unrestricted natural-language semantic equivalence" and "anything about how a language model reads T0" are explicitly **not established** [docs/implementation/T0_SEMANTIC_REVIEW.md:154–165].
5. **Independent review needed:** yes. Human review is required and "has not been performed" [docs/implementation/T0_SEMANTIC_REVIEW.md:166–176]. Readiness T0-SEM: "Independent review required" [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17].
6. **Favourable evidence introduced by wording:**
   - The fixed deterministic grammar adds no case-specific content, and the leakage validator checks payload keys and protected vocabulary [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:226–241].
   - However, the rule register was written by the implementer, and shared misreadings cannot be excluded [docs/implementation/T0_SEMANTIC_REVIEW.md:154–165]. **Unresolved** pending human review.
7. **Protected reference fields:** the representation package has an AST allowlist with no oracle, protected, generator or evaluation imports [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:228–230]. This is a static check only; UR05 runtime isolation is open for transformations [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15].

**P4.1-R1 correction.** REPR-SEMANTICS-0.2 corrected two contract-semantics statements: SEM-PLAUSIBLE-STATES and SEM-CLAUSES. These are rule statements shared by T0–T3, not T0 narrative grammar [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:21–40]. The 0.1 configurations remain [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:35–35].

---

## 11. T1 structured representation inspection

| Element | Implementation | Evidence |
|---|---|---|
| Payload | original domain objects as structured fields; serialized by `json.dumps(…, indent=1, sort_keys=False)` after the instructions and note | [src/a01/representations/t1_structured.py:1–8] [src/a01/representations/base.py:201–213] |
| Evidence, contract, candidates | unchanged domain objects | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:128–134] |
| Preference | raw text unchanged | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:130–130] |
| Semantics | the same contract-semantics statements as T0 | [src/a01/representations/t1_structured.py:1–8] |
| Exclusions | `BINDING_FIELDS`, as in T0 | [src/a01/representations/facts.py:33–38] |
| Mapping and finalization | identity lift; same metadata and hash rules | [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:46–57] |
| Validation | every source fact at its mapped path with an equal value; no extra fact | [docs/implementation/REPRESENTATION_FIELD_MAPPING.md:58–64] |
| Explicit non-claim | "Information equivalence does not imply equivalent model performance" | [src/a01/representations/t1_structured.py:1–8] |

| Information category | T0 representation | T1 representation | Semantic relationship | Known discrepancy | Evidence |
|---|---|---|---|---|---|
| Evidence records | narrative statements citing values | structured objects | same values | T0 relation wording reviewed only by T0-SEM and the implementer | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:111–134] |
| Contract and clauses | narrative + semantics statements | structured + same semantics statements | same values and statements | as above | [src/a01/representations/t1_structured.py:1–8] |
| Candidates | every candidate, narrative | every candidate, structured | same set and order (test definition) | — | [tests/unit/representations/test_representations.py:202–202] |
| Raw preference | verbatim between markers | unchanged field | identical text | — | [docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md:16–28] |
| Instructions | common + T0 note | common + T1 note | one sentence differs | different note text | [src/a01/representations/instructions.py:63–66] |
| Serialization | prose | indented JSON | different | different lengths and token sequences | [src/a01/representations/base.py:201–213] |
| Derived information | none | none | equal | — | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:126–134] |

**Can T1 vs T0 be a controlled comparison?** Only partially.
- What changes together: serialization and organization, plus the representation note.
- What may also differ: payload length, token count, and relation explicitness (structure vs prose).
- The comparison therefore cannot be described as **causal isolation of one property** (§26).

---

## 12. T0/T1 semantic-equivalence assessment

| Aspect | Status | Class |
|---|---|---|
| Equivalent public decision information | **Value-level equality** checked by coverage (T1 path equality; T0 value-in-citing-statement) | VERIFIED_TEST_DEFINITION [tests/unit/representations/test_preservation.py:204–221] |
| Relation-level equivalence of T0 | T0-SEM checks registered relations; human review not performed | VERIFIED_NORMATIVE_TEXT [docs/implementation/T0_SEMANTIC_REVIEW.md:154–176] |
| Organization and explicit relations | T1 structures relations as fields; T0 renders them as sentences | STATIC_BEHAVIOUR_INFERENCE |
| Solver instructions | identical except the representation note | VERIFIED_SOURCE_CODE [src/a01/representations/instructions.py:63–66] |
| Derived information | none in either | VERIFIED_NORMATIVE_TEXT [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:126–134] |
| Equivalence for a language model | **not established**; no model run | — |

Origination from the same case is **not** treated as proof of semantic equivalence.

---

## 13. T2 admissibility masking and property preservation

**Set relationships** (D04 and A006 notation):

| Symbol | Meaning |
|---|---|
| A | original candidate set (`case.candidate_plans`) |
| C(e) | the governance-permitted effective admissible set. The production evaluator returns it as `effective_admissible_ids` (OP05 output) [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:138–138]. The repository does not separately name A_s (the contract-admitted set); its decision and reasons are recorded per candidate in the removed-candidate register [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:153–153]. |
| B_F | the retained (mapped) candidates, equal to `retained_candidate_ids` |
| h_F | identity lift |

Specified requirement: **h_F(B_F) = C(e) exactly, in original order** [src/a01/representations/t2_masked.py:1–16] [docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md:16–28]. This is stronger than D04 P1's sound subset h_F(B_F) ⊆ C(e) [docs/research/D04_FORMAL_SPECIFICATION.md:81–81].

**Four mechanisms:**

| Mechanism | Exists in T2? | Evidence |
|---|---|---|
| 1. Communicating the restriction | **Yes**: representation note and certification block (certified checks, listed count, `empty`) | [src/a01/representations/instructions.py:67–72] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:142–151] |
| 2. Removing non-admissible candidates | **Yes**: retained = production set; removed register kept in metadata only | [src/a01/representations/t2_masked.py:70–99] |
| 3. Constraining solver selection | **No**: `constrained_decoding = "NONE"`, `structured_output_grammar = "NONE"` | [src/a01/adapters/base.py:133–135] |
| 4. Rejecting non-admissible output | **Yes**, common to all T: V08 rejects an unknown id or an id outside the mapping; V10 rejects an id outside the effective admissible set | [src/a01/verification/verifier.py:233–250] [src/a01/verification/verifier.py:332–345] |

**Other mechanisms:**
- **Empty set:** explicit (`candidate_plans = []`, `empty = true`). The invocation policy decides between solver and short-circuit, and any short-circuit saving is attributed to the policy, **not to T2/T3** [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:198–206].
- **Non-exposure:** a supported unscheduled Delay is retained [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:138–138].

**Preservation assessment:**

| Property | Mathematical requirement | Implementation mechanism | Finite test evidence | Outstanding |
|---|---|---|---|---|
| P1 soundness | h_F(B_F) ⊆ C(e); nonempty claims require B_F ≠ ∅ [docs/research/D04_FORMAL_SPECIFICATION.md:81–81] | exact production set; `candidate_set_equals_production`; false admissions against the reference | test definitions [tests/unit/representations/test_preservation.py:79–79] [tests/unit/representations/test_representations.py:210–291]; P4.1-R1 reports 0 problems on 35 smoke cases + fixture (HISTORICALLY_REPORTED_TEST_RESULT) [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:37–39] | correctness of the production evaluator and the A1/A2 assumptions [docs/research/D04_FORMAL_SPECIFICATION.md:155–155]; the oracle is an independent implementation of the same specification |
| P2 utility preservation | ΔU_F = U* − U_F* ≤ δ_F; useful availability [docs/research/D04_FORMAL_SPECIFICATION.md:83–83] | best eligible utility per interpretation; useful-set coverage; LOSS_OF_REPRESENTABILITY [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:185–190] | unit tests exercise losses not present in smoke data [docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md:65–70] [tests/unit/representations/test_preservation.py:95–148] | no held-out evidence |
| P3 integrity | retain or derive required information; immutable ids; provenance; no held-out labels [docs/research/D04_FORMAL_SPECIFICATION.md:85–85] | field coverage, mapping soundness, raw-text preservation, leakage validator [docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md:16–28] | test definitions | runtime isolation (UR05) |

Structural preservation "does not establish solver sufficiency" [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:196–196]. Exact candidate masking does **not** prove physical maritime safety: the contract and rubric are synthetic.

---

## 14. T3 deterministic delegation

T3 = the T2 retained set + D01–D05. The configuration validator rejects any other list [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:157–172] [tests/unit/representations/test_representations.py:83–83].

| Delegation | Related OP | Input | Deterministic output | Residual solver responsibility | Verification | Evidence |
|---|---|---|---|---|---|---|
| D01-TIME-NORMALIZATION | OP02 | trip departure and return; reference departure | local `HH:MM:SS` in the reference offset, day offsets, the offset | compare with the interpreted deadline (OP07) | `_derived` independent recomputation | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:47–47] |
| D02-DURATION | OP02 | departure, return | exact seconds or null | — | same | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:48–48] |
| D03-SCHEDULE-RELATION | OP02 | advice, trip, segments, reference trip | advice kind, exposure flag, shifts, duration change, route signature and equality | — | same | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:49–49] |
| D04-EVIDENCE-SUPPORT | supports OP03 | cited evidence, request time, contract variables, trip | per-cited-record status and whole-trip coverage | — | same | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:50–50] |
| D05-SCOPE-SUMMARY | supports OP05 | advice, trip, reference trip, governance, contract | derived types ρ(a), permitted types, exposure-contract outcome | — | same | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:51–51] |

**Determinations:**
- **OP02 in addition to OP03–OP05:** confirmed. OP02 → DELEGATED, and OP03–OP05 remain TRANSFORMATION [src/a01/representations/operations.py:89–90] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:216–216].
- **D01–D05 are finer-grained sub-operations.** Three resolve one OP (OP02); two add per-candidate *presentation* of results already computed by the T2 transformation. **Five delegation identifiers ≠ five removed OPs.** Only OP02 leaves the residual set.
- **Normalization scope:** only time, duration and schedule relations are delegated. OP02's name includes "units", but no unit conversion is registered. Whether D01–D03 *completely* resolve OP02 is a counting convention, not demonstrated (P2C-CD-06).
- **Still residual in T3:**
  - hard preference evaluation (OP07): "the solver must still compare return times with the interpreted deadline";
  - utility (OP08), ranking and selection (OP09), explanation (OP10);
  - no optimum or ranking is indicated [docs/implementation/DELEGATION_OPERATION_REGISTER.md:53–60].
- **Common verifier checks:** V01–V16, unchanged.
- **Scope preserved:** D04 admits "deterministic delegation or established property-preserving abstraction" [docs/research/D04_FORMAL_SPECIFICATION.md:99–99]. A006 restricts operational T3 to static delegation, and abstraction (B5, B6) is not implemented [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:76–81].
  - Per the researcher clarification, this narrowing is **not** an implementation defect.
  - LM-INTENT is explicitly not T3 [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:170–170].

---

## 15. Structural complexity and operation accounting

**D04:** K_F = (n_e, n_a, n_o, d, b, c, l) [docs/research/D04_FORMAL_SPECIFICATION.md:97–97]. D05 Pass 2 adds descriptive covariates: uncertainty-set size, language, evidence defects, useful count, governance and distractors [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14].

| Dimension | Formal definition | Operational measurement | Existing implementation | Applicability | Limitation |
|---|---|---|---|---|---|
| n_e | retained relevant evidence fields | `presented_evidence_records` (records, not fields; relevance not judged) | `StructuralCounts` [src/a01/evaluation/representation_accounting.py:27–44] | all T | count of records ≠ D04 "relevant fields" (P2C-CD-05) |
| n_a | presented alternatives | `presented_candidates` (+ trip / Delay split) | yes | all T | — |
| n_o | unresolved reference operations | `residual_operation_count` | yes [src/a01/representations/operations.py:125–126] | all T | assignment count, not computation |
| d | longest residual dependency path | `residual_dependency_depth` | yes [src/a01/representations/operations.py:129–139] | all T | operations on the path (node count) |
| b | branching (max out-degree or path count) | `residual_max_out_degree` | yes [src/a01/representations/operations.py:142–147] | all T | constant 2 across T0–T3 (no discrimination) |
| c | unresolved constraint interactions | `residual_clause_evaluations` = candidate × state × applicable clause (production count) for T0/T1; **0** for T2/T3 | yes [src/a01/evaluation/representation_accounting.py:1–13] | all T | a workload proxy, not "interactions"; distinct clause count reported separately |
| l | input token length, declared tokenizer | `token_count = None` (no tokenizer); characters and UTF-8 bytes recorded | partial [src/a01/evaluation/representation_accounting.py:41–43] [src/a01/representations/base.py:280–292] | T0–T3 | **unavailable** until a tokenizer is selected |
| Transformation work | separate | `Measurement.transformation_ns` | yes [docs/implementation/DELEGATION_OPERATION_REGISTER.md:34–34] | T0–T3 | DEV_HOST only |
| Output tokens | separate | `GenerationResult` token status | interface only [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:18–18] | LM | no backend |

**Classification:**
- *Structural, by construction:* n_a, n_o, d, b, c and character length differences between T0–T3 follow from the construction.
- *Empirical:* token counts, model computation, latency, memory and energy.

**Must not be conflated:**
- externally assigned operation count;
- structural residual-task complexity;
- serialized length;
- input tokens and output tokens;
- model computation, latency, memory and energy.

The accounting module says these "are not combined into a scalar and are not claimed to predict model cost" [docs/implementation/DELEGATION_OPERATION_REGISTER.md:81–81].

**H3 sufficiency.** D04 H3 needs depth and constraint interactions to explain performance "beyond input length" [docs/research/D04_FORMAL_SPECIFICATION.md:147–147]. Current instrumentation is **insufficient**:
- `l` (tokens) is null;
- `b` is constant;
- `c` is a proxy that is zero for T2/T3, so it is perfectly collinear with masking;
- `n_o` and `d` take only three distinct values across T0–T3.

Separating structure from length needs within-representation case variation and real token counts. This is a P2-E and C0.6 dependency.

Fewer residual operations do **not** imply lower neural computation or execution cost.

---

## 16. LM-INTENT capability and interface-gap assessment (AD-12)

**Proposal:**
- B1 RD-12: "LM only OP06; OP01–05 and OP07–11 deterministic/common".
- B3: z_hat = f_model(preference, permitted context); z = V(z_hat); y = D(context, z); bounded statuses interpreted / ambiguous / conflicting / unsupported; "Malformed output is invalid, not a valid status" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:24–24] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:19–19].
- AM01: same contract, no protected interpretations [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:147–147].
- AM03 MCA28: Proposed [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:249–249].
- The repository's A006 calls it a possible separate future baseline, not T3 [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:170–170] [docs/implementation/DELEGATION_OPERATION_REGISTER.md:68–68].

| # | Question | Finding |
|---|---|---|
| 1 | Reusable deterministic components | Contract evaluation (OP01–OP05), `rank`, `decide`, templates, common verifier, and the adapter / attempt infrastructure |
| 2 | Components that assume their own parser output | `decide` accepts any `ParsedIntent` [src/a01/baselines/decision.py:191–197], but `ParsedIntent.source ∈ {B0_PARSER, ORACLE_INTENT_DIAGNOSTIC}` [src/a01/baselines/intent.py:145–145] and `execution_path ∈ {B0, B0_ORACLE_INTENT_DIAGNOSTIC}` [src/a01/baselines/decision.py:40–40]. The AST test permits `a01.baselines.decision` imports only from B0 and the diagnostic [tests/leakage/test_b0_isolation.py:146–147]. |
| 3 | Typed interpretation object | **Yes**: `ParsedIntent` / `IntentInterpretation` (hard and soft criteria, postponement, multiple interpretations, issues) [src/a01/baselines/intent.py:122–153] |
| 4 | Usable as a public LM output interface | Not as is. It is a solver-side Pydantic type with B0-specific fields (`clauses`, `parser_version`) and closed criterion kinds. B0-ORACLE-INTENT already maps a different (gold) schema into it [src/a01/evaluation/b0_oracle_intent.py:36–60], which shows a conversion layer is the existing pattern. |
| 5 | Additional validation | Schema-valid JSON → typed intent; times anchored to the reference date; weight policy; vocabulary limits; status consistency (non-INTERPRETED with interpretations?) |
| 6 | Separate bounded schema | Probably needed (decision). Proposed statuses coincide with the B0 `ParseStatus` literals, but semantics differ (P2C-CD-08). |
| 7 | Failure propagation | Existing: non-INTERPRETED → CLARIFY with `PREFERENCE_*` reason [src/a01/baselines/decision.py:214–215]. Execution failures (timeout, context overflow, malformed output) currently map to execution outcomes and the verifier fallback [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:75–93]. The proposal distinguishes them [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:19–19]; **no mapping exists**. |
| 8 | Protected or unavailable information | None needed: the raw preference is public. The gold intent must never be supplied [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:5–14]. |
| 9 | Runtime and binding prerequisites | LM binding into RUN (P2-B ID-02), real backend and dependency amendment (AD-04), tokenizer and template, OP06-only prompt, model manifests |
| 10 | Unresolved measurement scopes | OP06 component vs hybrid end-to-end; whether deterministic stages count in LM-INTENT cost (§24) |

| Interface element | Existing reusable contract | Missing requirement | Authority | Future decision |
|---|---|---|---|---|
| Interpretation payload | `IntentInterpretation` | public LM schema, versioned | AD-12 | RC-C04 |
| Status vocabulary | `ParseStatus` (4 values) | approved serialization and meaning (AMBIGUOUS vs multi-interpretation) | B3 (proposed) | RC-C04 |
| Invalid output | common parser `MALFORMED_JSON` / `EMPTY_RESPONSE` | mapping to LM-INTENT outcome | — | RC-C05 |
| Decision core | `decide`, `rank` | admit a third source and path; boundary test change | A005 BD-06 | RC-C06 |
| Prompt | PROMPT-1.0 / OUTPUT-INSTR | OP06-only instructions and output block | — | RC-C04 |
| Binding and record | BINDING-1.1 (unwired), RUN-1.1 | LM-capable run record | P2-B RC-03 | P2-B RC-03 |
| Measurement | `StageV11` | OP06 component stage vs end-to-end | — | RC-C10 |

No schema or implementation was created. T3 is not redefined.

---

## 17. B0-ORACLE-INTENT protected diagnostic

| Aspect | Finding | Evidence |
|---|---|---|
| Purpose | "isolate ranking and output construction from preference parsing" | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:13–13] |
| Protected input | gold `PreferenceInterpretation` (`a01.domain.reference`, carries `protected_canary`) | [src/a01/evaluation/b0_oracle_intent.py:63–72] |
| Representation | `intent_from_gold`: status always INTERPRETED; source `ORACLE_INTENT_DIAGNOSTIC` | [src/a01/evaluation/b0_oracle_intent.py:54–60] |
| Downstream | the same `decide`, the same production evaluation at the same clock | [src/a01/evaluation/b0_oracle_intent.py:71–72] |
| Other differences from B0 | input is a validated `AdvisoryCase` (no `_invalid` path); no parse issues or clauses; `override_request` taken from gold | [src/a01/baselines/b0.py:66–71] [src/a01/evaluation/b0_oracle_intent.py:54–60] |
| Evaluation boundary | evaluation-only package; never counted for performance or cost; reported separately | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:5–14] [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:35–50] |
| Access restriction | `a01.baselines` never imports `a01.evaluation` or the reference domain (static tests) | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:16–26] |
| Metrics | category classification: IMPLEMENTATION_DISAGREEMENT, PARSER_LIMITATION, ACCEPTABLE_WITH_PARSE_DIVERGENCE, ACCEPTABLE | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:39–46] |
| Tests | [tests/property/test_b0_oracle_agreement.py:116–169]; `test_b0_development.py` (5 definitions) | — |

**Attribution.** Differences between B0 and the diagnostic are attributable to the intent (OP06) and, in edge cases, to the input-validation path and the `override_request` source. All other computation is shared (STATIC_BEHAVIOUR_INFERENCE).

It is **not** an unconditional upper bound: it uses one gold intent and the same ARTIFICIAL rubric and configuration. It is not a deployable solver.

```
 PUBLIC (deployable)                                   | PROTECTED (evaluation only)
 raw preference --B0 parser (OP06)--> ParsedIntent ----+
 [future LM-INTENT: model OP06 -> validated intent] ---+--> decide()/rank()  (deterministic OP07-OP10,
 public case + contract --evaluator (OP01-OP05)--------+     shared code)         |
                                                              |                   |
                                             common verifier (OP11) --> delivery  |
 ------------------------------------------------------------------------------- | -------------
 gold PreferenceInterpretation --intent_from_gold--> ParsedIntent --> decide() -> diagnostic output
 post-execution evaluation: oracle A01-ORACLE-1.1.0 scores both paths separately (never merged)
```

---

## 18. Model registry and capacity-band inspection (NC-05, RQ-06)

| Band | D04 | Register (A008) | Proposed (B1 RD-06; AM01/AM02) |
|---|---|---|---|
| M0 / B0 | M0 deterministic | B0: DETERMINISTIC_BASELINE, no manifest | B0-F |
| M1 | ~0.5B | ≈0.5B, `MANIFEST-M1`, NOT_SELECTED_PASS_4 | Qwen3-0.6B |
| M2 | ~1.5B | ≈1.5B, NOT_SELECTED_PASS_4 | Qwen3-1.7B |
| M3 | ~3B | ≈3B, NOT_SELECTED_PASS_4 | Qwen3-4B |
| M4 | ~7–8B | ≈7–8B reference, NOT_SELECTED_PASS_4 | Qwen3-8B (≈8.2B) |

**Evidence:**
- D04 bands [docs/research/D04_FORMAL_SPECIFICATION.md:139–139].
- Register [docs/implementation/MODEL_MANIFEST_SPECIFICATION.md:10–23] [configs/models/model_register_v0_1.json:1–69].
- Proposals [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:18–18] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:157–157] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:55–55]; AM03 MCB09 "Refined; artifacts pending" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:339–339].

Every band is `NOT_A_VALIDATED_CAPABILITY_LEVEL` [docs/implementation/MODEL_MANIFEST_SPECIFICATION.md:21–21].

| Candidate | Proposed mapping | Registered | Selected | Local artifact | Verified artifact | Approved model | Approved execution configuration |
|---|---|---|---|---|---|---|---|
| Qwen3-0.6B | M1 | no | no | NOT_LOCATED in the repository | no | no | no |
| Qwen3-1.7B | M2 | no | no | NOT_LOCATED | no | no | no |
| Qwen3-4B | M3 (outside "≈3B") | no | no | NOT_LOCATED | no | no | no |
| Qwen3-8B | M4 | no | no | NOT_LOCATED | no | no | no |

AM01 reports a read-only inspection that found "no installed real-model backend or downloaded artifacts" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:159–159]. That is consistent with this module but was not re-verified outside the repository.

**Required registration properties.**
- MANIFEST-1.0 fields [docs/implementation/MODEL_MANIFEST_SPECIFICATION.md:25–45]: model id, revision, parameter count + definition, weight format, quantization, tokenizer id and revision, chat-template source, backend and version, context capacity, files `{path, sha256, size_bytes}`, licence, provenance, `frozen_weights = true`.
- **Not expressible:** quantization group size as a field (only free-text `quantization`); upstream-vs-derived artifact lineage (B3 "upstream BF16 and derived MLX artifacts" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:23–23]); chat-template content hash; template arguments; KV-cache setting (P2C-CD-02).
- No Qwen3 metadata is recorded or invented here.

**Capacity-comparison controls (NC-05).**
- Model identity is categorical [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:157–157].
- Within-family checkpoints can still differ in architecture details, training data or recipe, tokenizer behaviour, quantization error and context handling.
- Required controls: the same prompt and template family, the same inference configuration, the same quantization procedure recorded per artifact, the same backend version, and per-model token counts.
- Even with these controls, parameter count is not isolated as the sole variable, as B3 states [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:14–14].

---

## 19. Model artifact integrity and approval

This section extends P2-B §§7 and 9 for computational integration only.

| Question | Finding | Evidence |
|---|---|---|
| Manifest fields validated | presence or absence by selection status; positive integers; `frozen_weights = true`; file SHA pattern and size | [src/a01/adapters/models.py:33–80] |
| Merely declared | every identity value and every file hash | [src/a01/adapters/models.py:33–36] |
| Actual files hashed | **No** (no file-reading code) | P2-B §9 |
| Tokenizer and template content-bound | Tokenizer by id + revision only. Template by `chat_template_source` (manifest) and template id + revision (prompt). BINDING-1.1 requires the template id and revision to equal the manifest's; no content hash. | [docs/implementation/MODEL_MANIFEST_SPECIFICATION.md:34–35] [src/a01/experiments/lm_binding.py:72–100] |
| Quantized artifact lineage | not representable (no upstream field) | [src/a01/adapters/models.py:39–60] |
| Approval covers an exact manifest | yes: `ModelApproval.manifest_id` + `manifest_sha256` | [src/a01/experiments/lm_binding.py:42–50] |
| Approval covers an exact inference configuration | partially: `scientific_configuration_id` (free identifier), not an inference hash | [src/a01/experiments/lm_binding.py:42–50] |
| Approval reuse across hardware or backend | the backend is inside the manifest (hash-bound); hardware is in BINDING-1.1 but **not** in the approval | [src/a01/experiments/lm_binding.py:53–70] |
| Authorization connected to runtime | **No**: `authorize_execution` is not called by any execution path (P2-B ID-02) | [src/a01/experiments/lm_binding.py:135–141] |

**Minimum future integration chain** (described, not designed):

register → actual-file verification (trusted expected hashes; P2-B RC-04) → approval (manifest + inference + hardware scope) → execution binding linked to the run record (P2-B RC-03) → runtime load of verified files only → finalized record carrying manifest, approval and binding hashes.

---

## 20. Backend and dependency-policy inspection (AD-04)

| Item | Finding | Evidence |
|---|---|---|
| Permitted runtime dependencies | `psutil`, `pydantic` | [pyproject.toml:10–16] |
| Permitted dev dependencies | `hypothesis`, `jsonschema`, `mypy`, `pytest`, `ruff`, type stubs | [pyproject.toml:18–27] |
| Prohibited | 33 names, including `mlx`, `mlx-lm`, `transformers`, `tokenizers`, `safetensors`, `huggingface-hub`, `llama-cpp-python` | [tests/unit/test_dependency_policy.py:19–28] |
| Prohibition basis | "no model, tokenizer, inference-runtime or hosted-LLM client library may be declared or locked **until the researcher authorizes it**" (DR12) | [tests/unit/test_dependency_policy.py:1–6] [docs/implementation/DECISION_REGISTER.md:16–16] [pyproject.toml:10–12] |
| Classification | **Temporary, development-scope dependency policy tied to DR12** (pending a Pass 4 decision). Not a permanent requirement. It is enforced by a committed test, so changing it needs an explicit amendment plus a test change. | VERIFIED_NORMATIVE_TEXT |
| Backend interfaces | `SolverAdapter` lifecycle; `AdapterIdentity.backend` / `backend_version`; `SolverKind.LANGUAGE_MODEL` exists | [src/a01/adapters/base.py:150–160] [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:10–22] |
| Real LM backend | **none** ("No language-model adapter exists") | [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:8–8] |
| Accelerator support | none (`NOT_PROBED_NO_ACCELERATOR_BACKEND`) | [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:25–25] |
| Artifact loading | none | — |
| Isolation | Seatbelt profile was verified for the B0/mock worker. P37-D1: "suitability for the actual inference backend must be verified separately". The worker profile would need GPU/Metal and model-file read access, which has not been assessed. | [docs/implementation/PASS_4_READINESS_REGISTER.md:46–46] |

**Required before introducing MLX-LM** (sequence only; nothing approved):
1. a formal dependency-policy amendment, addressing DR12 and the test at [tests/unit/test_dependency_policy.py:19–28];
2. an implementation authorization for the adapter and backend;
3. execution-based verification: load, determinism under greedy decoding, template application, token counts, isolation-profile compatibility, and memory measurement.

**AM02 also names "reference Transformers where feasible"** [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:67–67]. Transformers is equally prohibited.

No MLX compatibility or performance is claimed.

---

## 21. Inference configuration inspection (RQ-07)

`A01-INFERENCE-1.0` [src/a01/adapters/base.py:120–148]. Proposed values come from [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:19–19] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:23–23] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:67–67].

| Setting | Existing contract field | Existing validation | Runtime implementation | Proposed value | Outstanding requirement |
|---|---|---|---|---|---|
| Quantization 4-bit affine, group 64 | none in INFERENCE. MANIFEST `quantization: str` (free text) | non-null when SELECTED | none | 4-bit affine, g = 64 | structured quantization fields; lineage (P2C-CD-02) |
| Decoding | `decoding` GREEDY / SAMPLING / N/A | GREEDY has no positive temperature | declared only (mocks ignore it) | greedy | backend enforcement and recording |
| Temperature, top-p | strings | pattern; sampling requires temperature + seed | declared only | n/a under greedy | — |
| Seed | `seed: int \| None` | required for SAMPLING | declared only | — | greedy ≠ bitwise reproducibility (backend kernels, quantization, hardware) |
| Thinking mode | **none** | — | — | disabled | field and template-argument binding (P2C-CD-03) |
| Stop conditions and EOS | `stop_sequences` | none | none | pending (B1, B3) | EOS handling unspecified |
| Timeout | `timeout_seconds` (0 < t ≤ 86400) | yes | orchestrator thread join; cancel + FAILED | pending | value |
| Max output tokens | `max_new_tokens` | > 0 | declared; used in the context check | 512 | backend enforcement |
| Context capacity | MANIFEST `context_capacity_tokens` | > 0 | `check_context` | 32,768 | per-model registered value |
| Context overflow | CONTEXT-1.0 statuses | boundary tests | pre-check blocks invocation only when EXCEEDED. UNDETERMINED proceeds. | no truncation | backend-overflow detection; undetermined policy (P2C-CD-04) |
| Retry | `retry_policy = "NO_RETRY"` literal; RUN `retries: 0` | literal | yes | none | — |
| Output repair | none ("never repairs, re-prompts or retries") | — | yes | none | — |
| Constrained decoding | `constrained_decoding = "NONE"` | literal | — | none (AM02) | — |
| KV cache | none | — | — | unquantized (AM01/AM02 only; not in B1/B3) | field; source discrepancy (P2C-CD-02) |
| Concurrency | none | — | one generation per process | one request at a time (AM02) | — |

Evidence for the timeout, retry and repair rows: [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:17–22] [src/a01/verification/execution.py:428–435] [src/a01/adapters/tokenization.py:130–161].

All values are **declared** until a backend enforces and reports them. Proposals without approved definitions remain proposals.

---

## 22. Prompt, tokenizer and context contracts

| Question | Finding | Evidence |
|---|---|---|
| Prompt construction | one **user** message = exact payload text (instructions + note + body) + the output-format block selected by instruction version | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:11–35] [src/a01/adapters/prompting.py:234–246] [src/a01/adapters/prompting.py:161–167] |
| System message | none ("No system message is added"). `ChatMessage.role` admits "system", but it is not used. | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:27–27] |
| Model-native chat templates | interface only (`ChatTemplate` protocol; `template_source = MODEL_TOKENIZER_CHAT_TEMPLATE`); "No model template exists before Pass 4". Only `MockPlainTemplate` exists. | [src/a01/adapters/prompting.py:186–210] [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:28–31] |
| Template arguments | `ChatTemplate.format(messages)` takes no arguments, so a thinking flag, generation-prompt flag or tools cannot be passed or recorded | [src/a01/adapters/prompting.py:186–198] |
| Token counts | real counts require `MEASURED_MODEL_TOKENIZER` or `BACKEND_REPORTED`. The runner uses `ArtificialMockTokenizer` (whitespace runs) labelled as not model tokens. | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:37–51] [src/a01/adapters/tokenization.py:75–84] [src/a01/experiments/runner.py:344–368] |
| Special tokens | "applied to the complete formatted prompt, chat template included". Counting of special and BOS tokens depends on the future tokenizer and is unspecified. | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:39–39] |
| Output-token reservation | `prompt + max_new_tokens ≤ capacity` | [src/a01/adapters/tokenization.py:158–161] |
| Capacity source | MODEL_MANIFEST or ARTIFICIAL_MOCK_DECLARATION; the runner uses 100,000 artificial units | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:65–65] [src/a01/experiments/runner.py:344–368] |
| Hidden truncation | the prompt module never truncates (test definition) [tests/unit/adapters/test_prompting_and_tokens.py:155–155]. Backend-side truncation is detectable only if the backend reports it, and it is not observable when the check is UNDETERMINED (UNVERIFIED_RUNTIME_BEHAVIOUR). | — |
| Output instructions by version | OUTPUT-INSTR-1.0 for SOLVER-INSTR-0.1; 1.1 for 0.2 | [src/a01/adapters/prompting.py:161–167] |

**Proposed constraint** ("input + reserved output ≤ capacity") **= existing implementation**: `check_context` [src/a01/adapters/tokenization.py:130–161].

**Gaps:**
- an unspecified policy for UNDETERMINED;
- capacity is per-manifest but no manifest is selected.

**Requirements for real-tokenizer characterization** (future, authorized):
- per-model token counts of complete formatted prompts for T0–T3 under the selected template;
- special-token accounting;
- template-argument effects;
- maximum-case context feasibility (readiness CTX [docs/implementation/PASS_4_READINESS_REGISTER.md:24–24]).

**Semantically equivalent inputs with different token sequences.** Supported by the design: equivalence is asserted at the payload-fact level (§12), and token counts are recorded per attempt, not required to match.

---

## 23. Runtime lifecycle and warm-worker requirements

| Concept | Existing | Evidence |
|---|---|---|
| Adapter readiness | `LifecycleState` READY | [src/a01/adapters/base.py:206–280] |
| Process residency | isolated adapter: **new process per generation** | [src/a01/experiments/worker_adapter.py:98–126] |
| Model residency | not applicable (no model). READY ≠ model in memory. | P2-B §15 |
| Request-specific state | the worker receives one request body and exits | [src/a01/experiments/worker_adapter.py:98–126] |
| Conversation history | none: one user message per attempt | [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:27–27] |
| KV or inference cache | none | — |
| Runtime-global state | in-process adapters (`IN_PROCESS_DEVELOPMENT`) share interpreter state across attempts | P2-B §14 |
| Session dependence | no session identity | P2-B §12 |
| Error recovery | timeout, OOM or interruption → FAILED → cold reload next attempt | [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:75–93] |
| Termination | SIGTERM → SIGKILL after 0.5 s grace | P2-B §15 |

**Can persistence be added without changing historical semantics?**
- The `SolverAdapter` lifecycle (load once, generate many) and the `start_kind` / `generation_index` fields can *represent* warm generations [src/a01/verification/execution.py:411–446].
- Persistent model residency would, however, need a new worker protocol: a long-lived process with a request loop, reset, session id and reset evidence.
- Historical single-process-per-request records remain valid if a new configuration or record version marks the mode (STATIC_BEHAVIOUR_INFERENCE).

**WARM-WORKER remaining needs:** persistent worker protocol; request-state reset definition; reset evidence; session and order identity; isolation of state across requests; failure recovery semantics; cold vs warm measurement scope.

**ID-09 is carried forward as a static prediction.** Later isolated attempts in one configuration are labelled WARM although each spawns a new process. This has not been executed.

**Future execution-based verification:**
- cold and warm labels per isolation mode;
- request isolation: no carry-over between requests, tested with canary requests;
- reset evidence;
- recovery after timeout, OOM and crash;
- memory baseline per mode.

---

## 24. Resource measurement boundaries

The timer for every timing row is `time.perf_counter_ns` (monotonic), via `StageClock` [src/a01/adapters/resources.py:48–64] [src/a01/adapters/resources.py:85–108] [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:11–38].

| Metric | Start event | End event | Clock or instrument | Scope | Existing status | Limitation |
|---|---|---|---|---|---|---|
| End-to-end attempt | `StageClock()` at `execute_attempt` start | `clock.finish()` after verification | perf_counter_ns | one attempt, in the orchestrator | MEASURED (DEV_HOST) | excludes runner sealing, fsync and manifest writing; not delivery latency |
| Preprocessing | stage enter | exit | same | case parse | MEASURED | — |
| Representation | stage | — | same | T0–T3 transform (incl. T2/T3 contract evaluation) | MEASURED | B0 has no stage; its evaluation is inside SOLVER |
| Prompt construction | stage | — | same | — | MEASURED | — |
| Tokenization | stage | — | same | artificial tokenizer | MEASURED | not model tokenization |
| Adapter initialization / model loading | MODEL_LOADING stage | — | same | load (cold only) | MEASURED | no model |
| Solver invocation and generation | SOLVER stage | thread join | same | includes worker spawn for isolated adapters | MEASURED | prompt evaluation vs generation **not separated** |
| Parsing | PARSING | — | same | — | MEASURED | — |
| Verification, rendering and fallback | VERIFICATION; RENDERING and FALLBACK = MEASURED_JOINTLY_WITH_VERIFICATION | — | same | — | MEASURED (joint) | rendering not separable |
| Finalized delivery | — | — | — | — | NOT_LOCATED (simulated delivery time only, in the binding) | RD-05 "measured delivery clock" is proposed |
| Memory | baseline RSS | sampled peak; `ru_maxrss`; child RSS | psutil (default 5 ms in development) + getrusage | CPU process; children kept separate | MEASURED (lower bound) | **no accelerator or unified-memory measurement** [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:40–49] [src/a01/adapters/resources.py:175–195] |
| Energy | — | — | `UnavailableEnergyMeter` | — | UNAVAILABLE_NO_SUPPORTED_METER | [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:62–67] |
| Hardware identity | — | — | `HardwareProfile` | DEV_HOST observed; BENCHMARK_HOST and TARGET_EDGE null | partial | [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:6–15] |

**Distinctions:**
- **Simulated scenario time** is `evaluation_time` / `simulated_delivery_time` in the binding; measured elapsed time is `TimingRecord`.
- **Cold and warm** are reported separately (RES12/RES13) [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:31–37].
- **Model-only resources** are not measurable today. **Whole-pipeline resources** are measured only by the orchestrator end-to-end and RSS.

**Common boundary for B0 and T0–T3.** Both use the same `execute_attempt` end-to-end interval, so a common boundary exists. But the internal distribution differs: B0's contract evaluation and parsing fall under SOLVER, while T2/T3's evaluation falls under REPRESENTATION. Component comparisons across B0 and T must therefore not be read stage by stage (STATIC_BEHAVIOUR_INFERENCE).

**LM-INTENT.** An OP06 component interval (model call only) and the full hybrid end-to-end interval would both be needed [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:27–27]. Neither exists. Component and end-to-end values must not be pooled.

**Memory boundary for a future backend.** With an isolated worker, the solver is a child process, recorded separately as largest child RSS. MLX allocations on unified memory would not appear in RSS [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:27–27] (P2C-CD-07).

DEV_HOST characterization is not mobile or low-resource field feasibility [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:14–14]. Statistical endpoint semantics are reserved for P2-E and C0.6.

---

## 25. Existing and proposed configuration inventory

**Existing configurations** (development registry; P2-B §5):

| Configuration | Representation | Solver kind | Operation assignment | Model requirement | Measurement scope | Implementation status | Authorization |
|---|---|---|---|---|---|---|---|
| B0 (via `B0SolverAdapter`) | none (ORIGINAL_CASE_DIRECT) | DETERMINISTIC_BASELINE | §7 B0 column | none | `execute_attempt` end-to-end | implemented, development | development only |
| Mock × T0–T3 | T0–T3 v0.1 / v0.2 | SCRIPTED_MOCK_NOT_AI | §7 T columns (mock performs nothing) | none | same | implemented, development | infrastructure tests only |
| Isolated variants | same | same | same | none | + worker child process | implemented (macOS Seatbelt) | development only |

**Existing diagnostic:** B0-ORACLE-INTENT. Evaluation only, not a treatment.

**Proposed configurations** (AM01/AM02/AM03, B1 RD-13, B3):

| Configuration | Representation | Solver kind | Operation assignment | Model requirement | Measurement scope | Implementation status | Authorization |
|---|---|---|---|---|---|---|---|
| EX01-T{0..3}-M{1..4} (16) | T0–T3 | LANGUAGE_MODEL | RS per §7 | Qwen3 band models (unapproved) | end-to-end | not implemented (no backend) | none |
| EX03 LM-INTENT × M1–M4 (4) | public preference + deterministic context | hybrid | OP06 = LM | same | OP06 component + end-to-end | not implemented | none |
| EX02 B0-F (1) | none | DETERMINISTIC_BASELINE | B0 | none | end-to-end | B0 0.2.0 exists; freeze undefined | none |
| EX04 B0+ (conditional) | none | DETERMINISTIC_BASELINE | B0 with an improved parser | none | — | not implemented | none |

**Count.** 16 + 4 = 20 LM configurations, plus B0-F = 21 (plus conditional B0+) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:55–57] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:215–215]. This is a **planning proposal, not an approved executable schedule**: AM03 marks MCB10 and MCA28 as Proposed [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:347–347].
- B1 and B3 frame it as "five LM families × four bands" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:14–14].
- AM03 MCB10 frames it as a 16-cell factorial + 4 separate cells "to avoid an artificial fifth representation factor".
- The numbers agree but the framing differs (P2C-CD-01).

---

## 26. Controlled comparison assessment

| Contrast | Intended difference | Must be controlled | Additional properties that change | Endpoint scope | Existing support | Unresolved limitation |
|---|---|---|---|---|---|---|
| T1 vs T0 | serialization (narrative → structured) | case, contract, instructions, model, inference, verifier | representation note; length and tokens; relation explicitness | end-to-end | both implemented (mock only) | T0 semantic review not done |
| T2 vs T1 | exact masking | as above | candidate count; certification block; note; length; c = 0 | end-to-end | implemented | masking + communication + length are confounded |
| T3 vs T2 | static delegation (OP02 + D04/D05 support) | as above | derived block; note; length | end-to-end | implemented | delegation of OP02 vs extra presentation of OP03/OP05 results not separable |
| LM-INTENT vs B0-F | OP06 by LM vs by parser | downstream decision core, configuration, verifier | prompt, model, runtime | OP06 component and end-to-end (separately) | B0 exists; LM-INTENT none | B0-F identity (AD-11); interface (AD-12) |
| LM-INTENT vs broader LM (T0–T3) | scope of LM responsibility (1 vs 5–9 RS ops) | model and inference | input representation and output schema differ | end-to-end | none | architectures differ, not one factor |
| Capacity within a representation | checkpoint M1–M4 | prompt, template, inference, quantization procedure, backend | architecture and training differences | end-to-end | none | parameter count not isolated |
| Oracle diagnostic | parser vs gold intent | everything else | input-validation path, override source | evaluation only | implemented | not an upper bound |

D04 H4 requires holding "model weights, candidate generation budget, verifier and stopping policy" fixed and to "isolate delegation from masking" [docs/research/D04_FORMAL_SPECIFICATION.md:149–149]. Under the current constructions, each adjacent contrast changes more than one property. The contrasts are therefore **not causal isolation of a single property**. No confirmatory family is established.

---

## 27. H1–H6 support and scientific claim boundaries

| Hypothesis | Existing mechanisms | Development evidence | Missing scientific evidence | Dependencies | Unsupported conclusions |
|---|---|---|---|---|---|
| H1 preservation [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | exact masking; D01–D05 with provenance; preservation evaluator | 0 problems on smoke + fixture (reported) [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:37–39]; unit tests for loss cases | held-out or independent cases; independent review (IND-REV); A1/A2 assumptions | P2-D data; P2-E metrics | "all-domain preservation"; physical safety |
| H2 least-cost sufficiency [docs/research/D04_FORMAL_SPECIFICATION.md:145–145] | configuration and attempt infrastructure; resource metrics (DEV_HOST) | none (no model) | model runs; ΔC_min; thresholds (RES-THR); benchmark host | MODEL, BACKEND, HW, INF, WARM-WORKER | any cost or sufficiency claim |
| H3 structural mechanism [docs/research/D04_FORMAL_SPECIFICATION.md:147–147] | `StructuralCounts` | counts only | token lengths; within-T variation in d and c; outcomes | tokenizer; P2-E | structure explains performance |
| H4 isolation [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] | matched instructions and verifier across T | — | matched-control runs; separation of masking vs communication vs length | §26 | causal representation effect |
| H6 residual LM value [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] | B0, B0-ORACLE-INTENT; LM-INTENT proposed | B0 smoke development results (template text) | held-out language evaluation; LM-INTENT vs B0-F; explanation-only vs selection benefit | AD-11, AD-12, UR10 | "SLM needed" or "not needed" |

H5 remains conditional and deferred. No hypothesis is confirmed. An implementation gap is not a reason to develop SPATA.

---

## 28. B3 requirement coverage

| B3 requirement | Existing implementation | Evidence | Coverage status | Remaining gap | Future decision |
|---|---|---|---|---|---|
| Frozen baseline B0-F | B0 0.2.0, config 0.1.0 | §8 | PARTIALLY_COVERED | freeze set and identity | RC-C01 (AD-11) |
| Narrative T0 | t0 v0.1/v0.2 | §10 | EXISTING_CAPABILITY (development) | human semantic review | T0-SEM |
| Structured equivalent T1 | t1 | §11 | EXISTING_CAPABILITY | equivalence for models unverified | — |
| T2 masking; enforcement point | exact set; verifier V08/V10 | §13 | EXISTING_CAPABILITY (enforcement recovered) | no constrained selection (by design) | — |
| T3 delegation; allocation | D01–D05 | §14 | EXISTING_CAPABILITY | OP02 completeness convention | RC-C03 |
| LM-INTENT OP06 only | none | §16 | DOCUMENTED_NOT_IMPLEMENTED (A006 "possible future baseline") | interface, path, tests | RC-C04–C06 |
| Four statuses | B0 `ParseStatus` (same literals) | [src/a01/baselines/intent.py:29–35] | CONFLICTING_SEMANTICS (meaning under multi-interpretation) | approved semantics | RC-C04 |
| Malformed ≠ status | common parser `MALFORMED_JSON` | [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:90–90] | PARTIALLY_COVERED | LM-INTENT mapping | RC-C05 |
| Oracle isolation | static separation | §17 | EXISTING_CAPABILITY (static) | runtime (UR05) | — |
| Artifact identities (upstream and derived) | MANIFEST-1.0 (declared) | §19 | PARTIALLY_COVERED | lineage, file hashing | RC-C07 |
| Quantization 4-bit g64 | free-text field | §21 | PROPOSED_EXTENSION | structured fields | RC-C08 |
| Tokenizer and template | interface + mock | §22 | DOCUMENTED_NOT_IMPLEMENTED | real tokenizer and template; arguments | RC-C09 |
| Greedy / thinking off | decoding field; no thinking field | §21 | PARTIALLY_COVERED | thinking flag | RC-C08 |
| Budgets 512 / 32768 | `max_new_tokens`; manifest capacity | §21 | EXISTING_CAPABILITY (declarative) | backend enforcement | RC-C08 |
| No repair or retry | literals | §21 | EXISTING_CAPABILITY | — | — |
| Timeout and stop conditions | fields exist; values pending | §21 | PARTIALLY_COVERED | values; EOS | RC-C08 |
| No silent truncation | prompt never truncates; context pre-check | §22 | PARTIALLY_COVERED | UNDETERMINED policy; backend report | RC-C09 |
| Warm worker / reset / session | none | §23 | DOCUMENTED_NOT_IMPLEMENTED (P37-D5) | all | P2-B RC-11 |
| ID-09 labelling | static prediction | §23 | UNVERIFIED_RUNTIME_BEHAVIOUR | execution check | P2-B RC-12 |
| Timing scope (component vs delivery) | stage and end-to-end timer | §24 | PARTIALLY_COVERED | OP06 stage; delivery clock | RC-C10 |
| Failure statuses | 10 outcomes | [docs/implementation/SOLVER_ADAPTER_SPECIFICATION.md:75–93] | EXISTING_CAPABILITY | LM-specific mapping | — |
| 20 LM identities | none | §25 | PROPOSED_EXTENSION | configuration identity (ID-15) | RC-C11 |
| RUN/BINDING compatibility | P2-B | — | CONFLICTING_SEMANTICS (P2-B ID-01–03) | — | P2-B RC-01/03 |
| B3-AC01–24 text | condensed only | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:35–35] | ORIGINAL_REQUIREMENT_NOT_RECOVERED | — | — |

---

## 29. Minimum justified extension assessment

**Category 1 — Reuse unchanged:**
- operation register and DAG;
- T0–T3 transformations (both versions);
- preservation and leakage checks;
- B0 decision core and ranking;
- the common verifier;
- `check_context` semantics;
- failure taxonomy;
- `StageClock` and end-to-end timer;
- RSS sampler (CPU scope);
- hardware-profile privacy rules.

**Category 2 — Extend existing versioned components:**

| Component | Limitation | Evidence | Readiness | AD/NC | Dependency | Scope | Compatibility concern | Authorization |
|---|---|---|---|---|---|---|---|---|
| MODEL-MANIFEST | lineage, quantization structure, template hash | §19 | MODEL | NC-05 | RC-C07 | new manifest version | register 0.1 frozen | implementation package |
| INFERENCE | thinking flag; stop and EOS semantics | §21 | INF | AD-04 | RC-C08 | new version | 1.0 records unchanged | same |
| ChatTemplate | no template arguments | §22 | CTX | — | RC-C09 | argument recording | mock unaffected | same |
| `ParsedIntent` / `ExecutionPath` | closed source and path literals | §16 | BASE | AD-12 | RC-C04–C06 | third source | B0 0.2.0 outputs unchanged | same + A005 BD-06 review |
| `StageV11` | no OP06 component stage | §24 | RES-THR | — | RC-C10 | new stage version | historical timings | same |
| `MemoryObservation` | no accelerator memory | §24 | HW | — | backend | instrument | — | after backend |

**Category 3 — New capability required:** a real LM adapter and backend; real tokenizer and template integration; model-file verification; a persistent worker with reset; an LM-INTENT interpretation schema and pipeline; an OP06 measurement boundary; a delivery clock (proposed RD-05).

**Category 4 — Researcher decisions:** §31.

**Category 5 — Independent or execution-based verification:**
- MLX compatibility and isolation profile;
- greedy determinism across runs;
- token counts per model;
- ID-09;
- unified-memory measurement;
- T0 human review (T0-SEM);
- UR10 Malay review;
- IND-REV.

**Smallest justified scope** (subject to decisions, if the proposal is approved): a dependency-policy amendment; one LM adapter with a real template and tokenizer; manifest and inference extensions; LM run-record linkage (P2-B); and, if LM-INTENT is retained, a bounded intent schema plus a third execution path. Persistent workers and OP06 timing come only if warm execution and LM-INTENT are approved.

---

## 30. Unresolved discrepancies

**Existing identifiers carried:**
- AD-04 (§20);
- AD-11 (§9);
- AD-12 (§16);
- NC-05 (§18; band mismatch confirmed against the register);
- NC-07 (§14; narrowing is not a defect);
- ID-09 (§23);
- ID-11 (semantics and instruction versions remain implicit in RUN);
- ID-15 (configuration identity; §25);
- RQ-06, RQ-07, RQ-12.

**New P2-C discrepancies:**

| ID | Finding | Evidence | Related | Severity (justification) | Scientific consequence | Implementation consequence | Decision | C0 activity | Type |
|---|---|---|---|---|---|---|---|---|---|
| P2C-CD-01 | 20-configuration framing: "five LM families × four bands" (B1/B3) vs "16 factorial + 4 separate LM-INTENT, avoid fifth factor" (AM03 MCB10) | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:14–14] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:347–347] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:215–215] | RQ-12 | Low (count agrees) | analysis model and family definition | configuration identifiers | RC-C11 | C0.4/C0.6 | Terminology ambiguity |
| P2C-CD-02 | MANIFEST-1.0 cannot express quantization group size, upstream/derived lineage, template content or KV-cache setting. KV cache appears in AM01/AM02 but not in B1/B3. | [src/a01/adapters/models.py:39–60] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:67–67] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:23–23] | NC-05, RQ-07 | Medium (artifact identity incomplete) | model comparisons not fully bound | manifest version needed | RC-C07, C08 | C0.4 | Missing capability |
| P2C-CD-03 | No thinking-mode field in INFERENCE-1.0, and `ChatTemplate.format` takes no arguments | [src/a01/adapters/base.py:120–135] [src/a01/adapters/prompting.py:186–198] | RQ-07 | Medium | the "thinking disabled" setting cannot be bound | interface extension | RC-C08, C09 | C0.4 | Missing capability |
| P2C-CD-04 | Context UNDETERMINED states do not block invocation; hidden backend truncation is detectable only if reported | [src/a01/adapters/tokenization.py:152–156] [docs/implementation/PROMPT_AND_TOKENIZATION_PROTOCOL.md:71–71] | CTX | Medium | silent truncation risk with real models | policy + backend check | RC-C09 | C0.4 | Unverified runtime behaviour |
| P2C-CD-05 | K_F operationalization: n_e = records (not relevant fields); c = clause-evaluation workload (0 for T2/T3); l null; b constant | [src/a01/evaluation/representation_accounting.py:1–44] [docs/research/D04_FORMAL_SPECIFICATION.md:97–97] | H3 | Medium | H3 instrumentation insufficient | measurement design | RC-C12 | C0.6 / P2-E | Measurement gap |
| P2C-CD-06 | OP02 counted as fully DELEGATED although D01–D03 cover only time, duration and schedule; "units" normalization is unregistered | [docs/implementation/DELEGATION_OPERATION_REGISTER.md:10–10] [docs/implementation/DELEGATION_OPERATION_REGISTER.md:47–49] | NC-07 | Low | n_o(T3) = 5 is a convention | none unless recounted | RC-C03 | C0.3 | Terminology ambiguity |
| P2C-CD-07 | Memory instrumentation is CPU RSS only. A backend using unified or GPU memory, and an isolated child worker, would be under-measured. | [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:40–49] [docs/implementation/HARDWARE_PROFILE_SPECIFICATION.md:27–27] | RES-THR, HW | High for resource claims | RAM_peak (Def 10) not measurable | instrument per backend | RC-C10 | C0.4 / P2-E | Missing capability |
| P2C-CD-08 | Proposed LM-INTENT statuses reuse the B0 `ParseStatus` literals, but B0 routes AMBIGUOUS → CLARIFY while multi-interpretation INTERPRETED → ADVISE_ROBUST. The meaning of "ambiguous" is not fixed. | [src/a01/baselines/intent.py:29–35] [src/a01/baselines/decision.py:214–234] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B3_DIGEST.md:19–19] | AD-12 | Medium | H6 contrast semantics | schema decision | RC-C04 | C0.3 | Unapproved methodological choice |
| P2C-CD-09 | The decision core's admitted callers are fixed by literals and an AST boundary test, so LM-INTENT requires changes to code and committed tests | [src/a01/baselines/decision.py:40–40] [src/a01/baselines/intent.py:145–145] [tests/leakage/test_b0_isolation.py:146–147] | AD-12 | Medium | — | test and code amendment | RC-C06 | C0.4 | Historical development restriction |
| P2C-CD-10 | No measured delivery clock: end-to-end excludes sealing and persistence; RD-05 proposes a separate delivery clock | [src/a01/adapters/resources.py:85–108] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:17–17] | RD-05 | Medium | latency p95 (Def 10) boundary undefined | clock definition | RC-C10 | C0.6 / P2-E | Proposed extension |

No discrepancy is resolved here.

---

## 31. Researcher decision requirements

| ID | Decision | Related |
|---|---|---|
| RC-C01 | Exact B0-F identity and freeze set (a/b/c/d in §9), including render/reason and scoring versions | AD-11 |
| RC-C02 | Whether B0+ is pursued and its development and calibration permissions | AM01 |
| RC-C03 | Operation-accounting conventions (OP02 completeness; sub-operation support counting) | P2C-CD-06, NC-07 |
| RC-C04 | LM-INTENT interpretation schema and status semantics (incl. multi-interpretation) | AD-12, P2C-CD-08 |
| RC-C05 | Mapping of malformed, timeout and overflow outcomes for LM-INTENT | B3 |
| RC-C06 | Whether and how the decision-core boundary admits a third source | P2C-CD-09 |
| RC-C07 | Model artifact registration: lineage, conversion record, file hashing | NC-05, RQ-06 |
| RC-C08 | Inference settings incl. thinking flag, stop and EOS, timeout, KV cache | RQ-07 |
| RC-C09 | Template-argument recording; UNDETERMINED context policy; truncation detection | P2C-CD-03, -04 |
| RC-C10 | Measurement boundaries: OP06 component, delivery clock, accelerator memory | P2C-CD-07, -10 |
| RC-C11 | Configuration family framing and identifiers | P2C-CD-01, ID-15 |
| RC-C12 | K_F operational definitions sufficient for H3 | P2C-CD-05 |

Also outstanding from earlier modules: RQ-06, RQ-07, RQ-12 (P2-A) and RC-01–RC-14 (P2-B), especially RC-03 (binding), RC-04 (trusted hashes), RC-11/RC-12 (warm worker).

---

## 32. Readiness and blocker crosswalk

The original status is quoted from the register; nothing is changed.

| Readiness ID | Original status | P2-C evidence | Outstanding requirement | Dependency | Required authorization |
|---|---|---|---|---|---|
| MODEL | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:20–20] | §§18–19 | selection; manifests with hashes and licences | RC-C07 | model selection |
| BACKEND | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:21–21] | §20 | backend, adapter, isolation profile | AD-04 | dependency amendment + implementation |
| HW | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:22–22] | §24 | benchmark host | — | decision |
| EDGE | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:23–23] | §24 | stated assumptions | — | decision |
| CTX | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:24–24] | §22 | real token counts | tokenizer | execution |
| INF | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:25–25] | §21 | decoding, budget, timeout | RC-C08 | decision |
| INV | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:26–26] | §13 empty-set policy | primary policy | — | decision |
| BASE | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:36–36] | §§9, 16 | B0-F and LM-INTENT specification | AD-11/12 | decision + implementation |
| LM-BIND | Infrastructure complete [docs/implementation/PASS_4_READINESS_REGISTER.md:16–16] | §19 | approval record; runtime linkage | P2-B RC-03 | — |
| INPUT-INTEGRITY | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | §19 | model-file verification | P2-B RC-04 | implementation |
| WARM-WORKER | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | §23 | persistent worker | P2-B RC-11 | implementation + execution |
| UR05 | Infrastructure complete (solver, macOS host) / open … [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15] | §§10, 20 | backend profile; pipeline isolation | P37-D1/D2 | implementation |
| T0-SEM | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17] | §10 | human review | — | reviewer |
| UR10 | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:18–18] | §8 | EN/MS review | — | reviewer |
| IND-REV | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:19–19] | §13 | independent review | — | reviewer |
| R1-RUNREC | New Pass 4 requirement [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | §9 (b) | execution-time 1.1 selection | P2-B RC-02 | implementation |
| RES-THR | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27] | §24 | thresholds; memory boundary | RC-C10 | decision |

Infrastructure, test definitions and historical results are **not** scientific readiness.

---

## 33. Dependencies for P2-D and P2-E

| Module | Dependency on P2-C |
|---|---|
| **P2-D** (generator and lineage) | Language distribution (RD-04, 50/50 EN/MS) vs B0 grammar development bias and UR10 (§8); within-representation variation in d and c for H3 (§15); construction-disjoint splitting vs parser development permissions (B0+); case features needed for K_F covariates [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14] |
| **P2-E** (evaluation, resources, statistics) | Measurement boundaries and non-pooling (§24); delivery clock (P2C-CD-10); accelerator memory (P2C-CD-07); component vs end-to-end endpoints for LM-INTENT; contrast confounds (§26); B0 vs oracle-intent reporting rules [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:35–50]; token-status handling in RES metrics [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:82–82] |

---

## 34. Acceptance criteria assessment

| ID | Result | Evidence / limitation |
|---|---|---|
| CP-AC01 | PASS | §3 |
| CP-AC02 | PASS | §4 |
| CP-AC03 | PASS (limitation) | §5. Exact names and dependencies are recovered. Per-operation input/output detail for OP06–OP10 is from code, not normative text. |
| CP-AC04 | PASS | §6 |
| CP-AC05 | PASS | §7 |
| CP-AC06 | PASS | §§1, 7, 15 |
| CP-AC07 | PASS | §8 |
| CP-AC08 | PASS | §8 |
| CP-AC09 | PASS | §9 |
| CP-AC10 | PASS (limitation) | §10. `t0_narrative.py` read in its docstring and structure only; no example payloads read. |
| CP-AC11 | PASS | §11 |
| CP-AC12 | PASS | §12 |
| CP-AC13 | PASS | §13 |
| CP-AC14 | PASS (limitation) | §13. `preservation.py` inspected through its protocol and test names, not line by line. |
| CP-AC15 | PASS | §14 |
| CP-AC16 | PASS | §15 |
| CP-AC17 | PASS | §16 |
| CP-AC18 | PASS | §17 |
| CP-AC19 | PASS | §18 |
| CP-AC20 | PASS | §19 |
| CP-AC21 | PASS | §20 |
| CP-AC22 | PASS | §21 |
| CP-AC23 | PASS | §22 |
| CP-AC24 | PASS (limitation) | §23. ID-09 remains a static prediction. |
| CP-AC25 | PASS | §24 |
| CP-AC26 | PASS | §25 |
| CP-AC27 | PASS | §26 |
| CP-AC28 | PASS | §27 |
| CP-AC29 | PASS (limitation) | §28. The B3 digest is condensed; B3-AC01–24 not recovered. |
| CP-AC30 | PASS | §29 |
| CP-AC31 | PASS | §§30–31 |
| CP-AC32 | PASS | §32 |
| CP-AC33 | PASS (limitation) | §36. Non-execution is self-attested from the command record. |
| CP-AC34 | PASS (limitation) | This file. P3.3–P4.1-R1 reports were consulted via amendments and logs, not read in full. |

**Totals:** 34 PASS (9 with limitations), 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE.

These criteria assess inspection completeness, not the scientific sufficiency of the mechanisms.

---

## 35. Audit limitations

1. **Static only.** No tokenizer, template, model, worker or test was executed.
2. **Partly read implementation files.**
   - Read in part: `parser.py` (656 lines; grammar inferred from its specification), `preservation.py`, `t0_narrative.py`, `t1/t2/t3` bodies, `semantics.py`, `templates.py`, `proposal.py`.
   - Read only at cited lines: `resources.py`, `hardware.py`.
3. **Partly read sources.**
   - A002 and A003: headings only.
   - D05 Pass 3: selected lines.
   - P3.3–P4.1-R1 reports: not read in full.
   - `B0_RANKING_SPECIFICATION.md`: headings only (code read instead).
4. **Condensed or unrecovered sources.** The B1 and B3 digests are condensed. AM01–AM03 are proposals. Original RD and AC wording is unavailable.
5. **Test definitions.** 130 were read by name and 6 by assertion. None was run.
6. **Semantic verification.** Locators were validated mechanically (§36). Semantic agreement between each locator and its claim was spot-checked for about 60 locators.
7. **External artifacts.** Model availability outside the repository was not checked.

---

## 36. Final Git state and authorization compliance

| # | Check | Result |
|---|---|---|
| 1 | Report exists | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md` |
| 2 | Sections | §§1–37 present |
| 3 | Locators | 295 unique. All files exist and all ranges are in bounds (awk check). 6 ranges were corrected against actual lines before delivery. About 60 were content-spot-checked. |
| 4 | Registered manifests | 23/23, 6/6, 10/10, 3/3, 4/4: all OK |
| 5 | Repository manifest | 28/28 OK; prefix `36bfac8b772b9f1d` (unchanged) |
| 6 | Prior report hashes | Pass 1 `8778e12e6552cd8a`; R1-D `3bba541983aff3fe`; R1-D acceptance `fbe0506136dfd7be`; P2-A `7c9c7b4fff5a68ac`; P2-B `4989502b9617af7f`. All unchanged. |
| 7 | Git | `main` @ `4c58351…`, 22 ahead; 0 modified; 0 staged; 37 untracked files (36 pre-existing + this report) |
| 8 | New files | only this report |
| 9 | Source, tests, configurations, schemas, research and implementation documents | 0 status entries |
| 10 | Staged, committed or pushed | nothing |
| 11 | Execution | No model, tokenizer, template, worker, inference, application code or test executed. Commands used: `git` (read-only), `shasum -c`, `grep`, `sed -n`, `awk`, `wc`, `cat`. In-place `sed` was applied to **this new report only** (locator fixes and expansion). |
| 12 | Installs | none. `uv.lock` contains no `mlx` package entry (grep). |

The report's own hash is given in the conversational response, not embedded here.

---

## 37. Final P2-C disposition

**P2-C: COMPLETE — CONDITIONAL GO for researcher review and C0.3/C0.4 reconciliation.**

The computational responsibilities, baselines, representations, model and backend status, inference, prompt and context, runtime, and measurement boundaries are documented with source evidence.
- 10 new discrepancies and 12 decision items are recorded, unresolved.
- No implementation, execution, installation or register change occurred.
- P2-D is **not** started and requires separate authorization.
