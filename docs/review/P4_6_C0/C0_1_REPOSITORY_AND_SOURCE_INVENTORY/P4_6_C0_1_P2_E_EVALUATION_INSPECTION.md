# P4.6-C0.1-P2-E — Evaluation, Resources and Statistics Inspection

**Phase:** P4.6-C0.1, Pass 2, Module E (read-only inspection)
**Date:** 2026-12-17
**Repository:** `a01-advisory-feasibility` (root `<REPO>`), branch `main`, HEAD `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`
**Disposition:** CONDITIONAL GO (§46)
**Status of every finding:** inspection evidence only. Nothing here approves an endpoint, estimand, threshold, margin, sample size, inferential method, hypothesis family or readiness closure.

**Evidence classes used:** VERIFIED_NORMATIVE_TEXT (VNT), VERIFIED_SCHEMA_DEFINITION (VSD), VERIFIED_SOURCE_CODE (VSC), VERIFIED_EXISTING_ARTIFACT (VEA), VERIFIED_TEST_DEFINITION (VTD), STATIC_BEHAVIOUR_INFERENCE (SBI), HISTORICALLY_REPORTED_TEST_RESULT (HRT), HISTORICALLY_REPORTED_EVALUATION_RESULT (HRE), HISTORICALLY_REPORTED_SIMULATION_RESULT (HRS), PROPOSED_REQUIREMENT (PR), CONFLICTING_REQUIREMENTS (CR), NOT_LOCATED (NL), UNVERIFIED_RUNTIME_BEHAVIOUR (URB), UNVALIDATED_STATISTICAL_METHOD (USM).

**Locator format:** `[repository-relative-path:start–end]`. The validation and semantic-check method is in §44.

---

## 1. Executive summary

P2-E inspected how A01 evaluates outputs, measures resources and summarizes results, and what the registered academic sources propose for statistical inference. Nothing was executed. No evaluator, oracle, test, simulation, analysis or model was run, and no result was recomputed.

**Principal findings:**

1. **The evaluation architecture is sound and conservative for descriptive work.**
   - Scoring runs only after a run record is finalized and its artifact hash is verified.
   - It compares the delivered output with an independent reference oracle (`A01-ORACLE-1.1.0`) loaded by the caller. `a01` never imports `reference_oracle`.
   - Correctness means membership in a set of acceptable (status, plan) patterns, not equality with a single gold answer.
   - Rates are exact rationals. Undefined rates are null, never zero. Malformed, failed and unmappable outputs stay in request-level denominators.
   - Sources: [docs/implementation/METRIC_REGISTER.md:3–12], [src/a01/experiments/runner.py:455–512], [src/a01/evaluation/scoring.py:284–360].
2. **Verification and evaluation are separate.**
   - The common verifier is delivery enforcement against the production contract evaluator. It is not a quality oracle.
   - Agreement between verifier and oracle is development evidence from the same implementer (UR05, IND-REV open). Sources: [docs/implementation/VERIFIER_PROTOCOL.md:3–3], [docs/implementation/VERIFIER_PROTOCOL.md:79–79].
3. **The corrected versions are current, and the historical ones are frozen.**
   - `A01-SCORING-1.1` and `A01-METRICS-1.1` add three-valued delivery attribution (MET05S/E/V, with a runtime identity check) and restrict MET10 to fixed-point utility.
   - The 1.0 versions reproduce 333 historical scores byte for byte (HRE). Sources: [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:41–91], [docs/reports/p4_1_r1_verification/10_rescore.log:1–14].
4. **The infrastructure supports per-configuration description only.** No paired differences, no group or component aggregation, no group-weighted estimator, no confidence interval and no test exist. Aggregation keys are governance state, utility mode, useful availability and, optionally, family and complexity profile [src/a01/evaluation/metrics.py:451–477].
5. **Scheduled-unit identity is too thin for the proposed statistics.**
   - An attempt is identified by experiment, configuration, request and attempt index only.
   - There is no session, block, execution order, repetition or population identifier [src/a01/experiments/artifacts.py:41–55].
   - Scheduling is configuration-major in case order, with no randomization [src/a01/experiments/runner.py:130–133], while AM02 proposes randomized or counterbalanced within-block order [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71].
6. **Failure-aware latency has three incompatible definitions.**
   - The implemented RES10 is the nearest-rank p95 of finite elapsed times over all attempts, failures included at their actual elapsed time [src/a01/evaluation/resource_metrics.py:179–187].
   - AM01, AM02 and AM03 propose T\* = +∞ for no valid completion [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135].
   - B5 proposes a capped T\* = τ [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28].
   - This extends AD-06 with a third, already implemented definition (P2E-ED-01).
7. **The resource evidence cannot yet support feasibility claims.**
   - Memory is sampled process RSS, child processes are kept separate, and accelerator or unified memory is NOT_MEASURED. Energy is unavailable [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:40–67].
   - The "absolute observed workload peak" that AM02 requires for feasibility therefore cannot be computed (RC-C10 overlap).
8. **D04's sufficiency definition is only partly mapped onto existing endpoints.**
   - D04 Definition 10 defines feasibility over the quantities Q, R_unsafe, A_use, RAM_peak, latency p95 and verified fallback.
   - AM02 proposes the operational mapping Q = MET05Cd, A_use = MET06d, Q_C, "zero observed delivered violations", failure-aware p95 and absolute observed peak.
   - That mapping is unapproved and partly implicit. Q_C and the reliability endpoint have no metric identifiers (P2E-ED-07, P2E-ED-06).
9. **The P4.5-C simulation evidence is a recovered summary only.**
   - The registered evidence matches AM02 §14 exactly: seed 20261214, 4,000 replicates, 499 resamples, 30/60/120 groups, m = 6, p_d = .10, ρ = .20, Δ = −.05 or 0, Dirichlet-multinomial, and the eight-cell rejection and power table.
   - No code, RNG definition, generator, test formulas, software versions or raw outputs exist in the repository or the registered package. No statistical script or numerical dependency exists in the repository.
   - Exact reproduction is not currently possible. Only a documented reconstruction or a new validation study is available, and each needs separate authorization (§§31–33).
10. **H3 cannot be identified on the current construction.** Complexity predictors are confounded by profile (P2D-GD-08), and K_F is incompletely operationalized (P2C-CD-05). AM02 proposes a predictive, not causal, H3 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161].

**New items:**
- 12 discrepancies, P2E-ED-01–12 (§38);
- 8 researcher-decision requirements, P2E-SD-01–08 (§39);
- 10 cross-module consolidation packages (§41).

**Acceptance criteria:** 45/45 PASS, of which 7 are PASS (limited) (§43). No criterion is BLOCKED; §43 explains why the P4.5-C criteria are not BLOCKED.

**Repository changes:** this report only (§45).

## 2. Researcher acceptance and authorization

**Acceptance of P2-D (verbatim):**

> "I accept the P4.6-C0.1-P2-D Generator and Construction Lineage Inspection Report within its documented inspection scope, including its seven recorded acceptance-criterion limitations. This acceptance acknowledges the inspection findings. It does not resolve P2D-GD-01–13, approve P2D-DQ-01–13, establish scientific population validity or authorize generation or implementation."

**Researcher clarifications retained from the P2-E authorization:**

| # | Clarification | How P2-E applies it |
|---|---|---|
| RCL-P2E-01 | Twelve is the current maximum number of leakage components, not a confirmed number of statistically independent units. | §21: the component is treated as an initial clustering unit, not a validated independence unit. |
| RCL-P2E-02 | Existing complexity predictors are confounded by profile; not every numerical predictor pair is assumed to be perfectly linearly collinear. | §28 uses "confounded by profile" and does not claim perfect collinearity for every pair. |
| RCL-P2E-03 | B0 template familiarity limits linguistic-generalization claims but does not invalidate every bounded comparison using familiar templates. | §§16, 29, 36. |
| RCL-P2E-04 | Component-level language balance does not necessarily require every component to contain both languages. | §§21, 23. |
| RCL-P2E-05 | Existing oracle mechanisms remain reusable candidates, subject to reconciliation of legacy and corrected semantics. | §§7, 10. |
| RCL-P2E-06 | Population counts remain provisional construction-planning targets, not approved sample sizes. | §34. |
| RCL-P2E-07 | The P2-D conversational summary reported about 70 semantic locator checks, while the P2-D report states about 50. | Retained for C0.1 consolidation together with RCL-P2C-01 (7 vs 9). P2-E reports one count in both places (§44). |

**Authorization (verbatim):**

> "I now separately authorize P4.6-C0.1-P2-E — Evaluation, Resources and Statistics Inspection. This authorization applies only to Module E of Pass 2."

No separate acceptance file was created.

## 3. Repository and integrity preflight

| Item | Observed |
|---|---|
| Repository and root | `a01-advisory-feasibility`, `<REPO>` |
| Branch | `main`, 22 commits ahead of `origin/main` |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged since P2-D) |
| Tracked modifications and deletions | 0 |
| Staged changes | 0 |
| Untracked files before P2-E | 38, consistent with P2-D: the 29 registered-source package entries under `docs/research/external_sources/P4_6_C0_R1/` and 9 review reports and acceptance records under `docs/review/` |
| Registered-source location | `docs/research/external_sources/P4_6_C0_R1/` (R1_A, R1_B, R1_C, registration) |
| Evaluation code | `src/a01/evaluation/` (12 modules), `src/a01/experiments/runner.py`, `reference_oracle/` |
| Historical evaluation evidence | `docs/reports/p3_5_verification/`, `p3_7_verification/`, `p4_1_r1_verification/` (logs). `docs/reports/p3_5_examples/fixture_run_scores.EVALUATION_ONLY.jsonl` is the only score artifact in the repository. |
| Statistical scripts | NOT_LOCATED: no simulation, bootstrap or inference code; no NumPy or SciPy dependency in `pyproject.toml` (§22) |

**Manifest verification (file integrity only):**

| Manifest | Result |
|---|---|
| Original V1.0 `MANIFEST.sha256` | 28/28 OK |
| Registered root | 23/23 OK |
| R1_A | 6/6 OK |
| R1_B | 10/10 OK |
| R1_C | 3/3 OK |
| Registration metadata | 4/4 OK |
| Historical P3_1_R1 / P3_2 / P3_3 / P3_4 / P3_5 / P3_6 / P3_7 / base | 13 / 30 / 40 / 55 / 47 / 53 / 62 / 17 OK; 0 failures |
| smoke_v1 dataset manifests | public 1/1, protected 3/3, administrative 3/3 OK (hash comparison of listed files) |

**Earlier report hashes (SHA-256, unchanged):**

| Report | Hash |
|---|---|
| P1 discovery | `8778e12e6552cd8a5b8c31256deed7c82b6160cfa0db632a24903f8e7a8c3621` |
| P2-A | `7c9c7b4fff5a68ac19f52884c0f8b7bc4ba22388620e302c53b34ddce42c42b0` |
| P2-B | `4989502b9617af7fbcf1ac3d54d54c309ef6e6b06acbc3a1dfe7235a092e187a` |
| P2-C | `503b503c4a88986824766ada8cee4481481bb07a6150699e257dc691a0680c09` |
| P2-D | `63ec69d3979580b68df58d4df16004c024ba4da0acb81dbd930e6cfd8bcfd38e` |
| R1-D report | `3bba541983aff3fe679fd7c15d12a52328c8d37ee1db0ef4989b75528cbc08b8` |
| R1-D acceptance | `fbe0506136dfd7be87527a19d3ac4c81d88049930cfbb87e0b5fd83bc7bbc19d` |

File integrity is not scientific reproduction. Matching manifests show that the files are unchanged. They do not show that any historical result would be reproduced on re-execution.

## 4. Governing source inventory

| Source | Exact path and section | Version | Authority | Evaluation requirement | Applicable scope | Limitation |
|---|---|---|---|---|---|---|
| D04 | [docs/research/D04_FORMAL_SPECIFICATION.md:75–75] §6; [docs/research/D04_FORMAL_SPECIFICATION.md:79–89] §7; [docs/research/D04_FORMAL_SPECIFICATION.md:103–113] §9; [docs/research/D04_FORMAL_SPECIFICATION.md:119–131] §10; [docs/research/D04_FORMAL_SPECIFICATION.md:135–139] §11; [docs/research/D04_FORMAL_SPECIFICATION.md:143–151] §12 | V1.0 original | Normative (frozen) | P1–P3; Definitions 9–10; independent references; statistical requirements; H1–H6 | General formal model | Family-disjoint partition and Hoeffding text not amended (AD-03; P2E-ED-08) |
| Metric Register | [docs/implementation/METRIC_REGISTER.md:1–145] | A01-METRICS-1.0/1.1; A01-RESOURCE-METRICS-1.0 | Repository normative | All MET/RES definitions and denominators | Synthetic track | No hypothesis tests (line 3) |
| A007 | [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:11–63] | Amendment 007 | Normative | Six objects, evaluation boundary, SCORING/METRICS-1.0, CFB-1.0, regret decomposition | P3.5+ | CFB-1.0 superseded |
| A008 | [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–100] | Amendment 008 | Normative | SYN-EXPIRY delivery eligibility | P3.6+ | Simulated delivery clock |
| A010 | [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:41–91], [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:203–241] | Amendment 010 | Normative | SCORING/METRICS-1.1; MET10 option A; historical interpretation | P4.1-R1+ | RENDER-1.1 not in run records (R1-RUNREC) |
| Verifier protocol | [docs/implementation/VERIFIER_PROTOCOL.md:1–79] | REJECT-1.0, SYN-EXPIRY/1 | Normative | Delivery enforcement | All configurations | Same-implementer agreement only |
| CFB-1.1 | [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:1–85] | CFB-1.1 | Normative | Counterfactual binding | Offline diagnostic | Needs C1-configured runs |
| Utility rubric | [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:1–93] | A01-RUBRIC-1.0 with A005 corrections | Normative (ARTIFICIAL) | U, U\*, Y(p), postponement, ambiguity | Synthetic track | Not validated preferences |
| Resource protocol | [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:1–83] | A01-RESOURCE-1.0 | Normative | Timing, memory, energy, quantile convention | DEV_HOST | No accelerator or energy measurement |
| Reference isolation | [docs/implementation/REFERENCE_ISOLATION_DESIGN.md:14–38] | — | Normative | Protected/public separation | All | Runtime boundary (UR05) open |
| B0 diagnostic protocol | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:1–12] | A005 BD-06/07 | Normative | B0 vs B0-ORACLE-INTENT separation | Diagnostic | — |
| Readiness register | [docs/implementation/PASS_4_READINESS_REGISTER.md:15–53], [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | Living | Repository authoritative | STAT, RES-THR, PILOT-AUD and related rows | Pass 4 | Open items |
| AM01 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:223–303] §§15–21 | Working draft V1.0 | Academic draft (PR) | Endpoints, resources, estimands, sample size, methods | Proposed | Not approved |
| AM02 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:105–189] §§8–18 | DRAFT | Academic draft (PR) | Endpoint crosswalk, failure-aware endpoints, estimands, inference validation, thresholds, selection | Proposed | "Scientific execution not authorized" |
| AM03 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:361–531] MCB12–33; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:663–663] | Working V1.0 | Decision crosswalk (not approvals) | Dispositions | Proposed | Carried-forward locators |
| AM04 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:141–149], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:221–229] and related rows | DRAFT | Subordinate to the repository register | Readiness closure evidence | Proposed | No closure |
| B5 digest | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:1–33] | Condensed digest | Draft design (PR) | STAT-* contracts, estimators, eligibility, latency | Proposed | Not verbatim (AD-13) |
| B6 digest | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–39] | Condensed digest | Draft review | CR12 neutrality vs inference; BL14 | Proposed | Not verbatim |
| P4.5-C evidence | [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:1–20] | HISTORICALLY_REPORTED | Recovered summary | Reported simulation | Historical | No originals |
| R1-C crosswalk and register | [docs/research/external_sources/P4_6_C0_R1/R1_C/ANTECEDENT_CROSSWALK.md:1–14]; [docs/research/external_sources/P4_6_C0_R1/R1_C/SOURCE_REGISTER.md:15–16] | Derived | Working crosswalk | Pass 2 tasks | — | Not original |

## 5. Existing evaluation architecture

| Stage | Responsible function | Input contract | Output contract | Validation | Failure handling | Persistence |
|---|---|---|---|---|---|---|
| Schedule | `schedule` [src/a01/experiments/runner.py:241–243] | `ExperimentConfig` [src/a01/experiments/runner.py:115–133] | (configuration, case) list | unique cases and configurations | n/a | execution manifest `scheduling.order` [src/a01/experiments/runner.py:405–406] |
| Execute and seal | runner (P2-B scope) | public case, configuration | `A01-EXEC-ARTIFACT-1.0` | content hash; finalization | typed outcome; never retried [src/a01/experiments/runner.py:1–28] | append-only `attempts.jsonl` |
| Request evaluation | `evaluate_experiment` [src/a01/experiments/runner.py:455–512] | finalized experiment directory | trail `EVALUATION_REQUESTED` | — | — | audit trail |
| Verify artifacts | same | attempts sha vs manifest | `ARTIFACTS_VERIFIED` | SHA-256 equality | refusal | — |
| Load references | caller-supplied mapping | `ReferenceRecordV11` (C2) | `REFERENCES_LOADED` | reference hashes recorded | refusal on mismatch | — |
| Score | `score_run_v11` [src/a01/evaluation/scoring_v11.py:91–98] over `score_run` [src/a01/evaluation/scoring.py:397–397] | run record + C2 reference | `RunScoreV11` (VSD `run_score_v1_1.schema.json`) | `_check_inputs`: content hash, oracle 1.1.0, case/contract, evaluation time [src/a01/evaluation/scoring.py:284–302] | invalid outputs scored, never dropped | `evaluation.jsonl` |
| Aggregate | `compute_all_v11`, `numerical_coverage` [src/a01/evaluation/metrics_v11.py:125–157]; `aggregate` (1.0) [src/a01/evaluation/metrics.py:451–477] | `RunScore` sequence | `MetricValue` tuple (VSD `metric_value.schema.json`) | MET05 identity check | zero denominator → null | caller |
| Resource metrics | `compute` [src/a01/evaluation/resource_metrics.py:139–246] | `RunRecordV11` of one configuration | `ResourceMetric` tuple (VSD `resource_metric.schema.json`) | one invocation policy per configuration | missing → UNDEFINED_NO_VALUES or NOT_MEASURED | caller |
| No back-flow | `evaluate_experiment` | — | `NO_BACK_FLOW_CONFIRMED` | — | — | `evaluation_manifest.json` |

SBI: `evaluate_experiment` writes `evaluation.jsonl` and `evaluation_manifest.json` with whole-file writes, so a second evaluation of the same experiment directory replaces the first. A010 avoided this by rescoring through a separate script into versioned subdirectories [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:69–69] (P2E-ED-05).

## 6. Verification versus scientific evaluation

| Property | Production verification | Protected evaluation | Independent reference | Scientific interpretation |
|---|---|---|---|---|
| Contract admissibility of the delivered plan | V01–V16 re-run of `SyntheticContractEvaluator` on the original case [docs/implementation/VERIFIER_PROTOCOL.md:7–35] | MET01/MET02 recomputed against C(e) [docs/implementation/METRIC_REGISTER.md:44–47] | oracle C(e) | contract-relative only; MET03 physical safety NOT_APPLICABLE [docs/implementation/METRIC_REGISTER.md:48–48] |
| Delivery-time eligibility | SYN-EXPIRY/1 [docs/implementation/VERIFIER_PROTOCOL.md:39–41] | delivery audit [src/a01/evaluation/delivery_eligibility.py:1–19] | reference-acceptable ADVISE plans | simulated clock [src/a01/verification/binding.py:161–173]; PILOT-AUD open |
| Output correctness | none (verifier is "not a quality or usefulness oracle") [docs/implementation/VERIFIER_PROTOCOL.md:3–3] | MET04/05/05C [docs/implementation/METRIC_REGISTER.md:49–54] | acceptable patterns [reference_oracle/outputs.py:43–79] | synthetic rubric conformance |
| Usefulness | none | MET06/07 [docs/implementation/METRIC_REGISTER.md:57–64] | Y(p) [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:45–55] | ARTIFICIAL preferences |
| Fallback | REJECTED_TO_FALLBACK [docs/implementation/VERIFIER_PROTOCOL.md:45–71] | MET08, MET08V, MET05V [docs/implementation/METRIC_REGISTER.md:69–70] | VERIFIED_FALLBACK acceptable only in defined patterns | "A fallback is never solver success" |
| Agreement | verifier = production evaluator | oracle independently coded | same implementer | development evidence only (limitation 28; UR05) [docs/implementation/VERIFIER_PROTOCOL.md:79–79] |

## 7. Independent reference oracle

| Reference quantity | Exact definition | Oracle implementation | Required inputs | Undefined conditions | Version differences |
|---|---|---|---|---|---|
| C(e) | contract-admissible candidates | `reference_oracle` contract path (P2-A scope) | case, contract, evaluation time | OUT_OF_DOMAIN: no candidate admitted | — |
| C_H(p) | trips with hard status SATISFIED or NO_REQUIREMENT; Delay never included [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:26–26] | `preference_reference.py` | gold interpretation | — | — |
| U(a;p) | Σ w_j u_j / Σ w_j, exact; U = 1 with no soft criteria [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:39–39] | same | attributes | any component undefined | — |
| U\*(p), Y(p) | max over C_H; τ_use = 4/5, δ_use = 3/100, inclusive boundaries [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:45–55] | same | — | C_H empty or any utility undefined | A005 §4 feasible-optimum correction [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:57–57] |
| Postponement | ordinal Y(p) by category [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:67–76] | same | protected category | UNSPECIFIED with D ≠ ∅: 1.0.0 indeterminate; 1.1.0 material ambiguity (NQ-3 c) | [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:74–74] |
| Case-level Y | ⋂_p Y(p); material ambiguity → CLARIFY + robust ADVISE [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:80–80] | same | all interpretations | any Y(p) undefined | 1.0.0 defined regret for coincident sets; 1.1.0 exactly one interpretation [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:82–82] |
| Acceptable patterns | OOD {ABSTAIN, VERIFIED_FALLBACK} + reason; INSUFFICIENT {CLARIFY, VERIFIED_FALLBACK}; INCONSISTENT {CLARIFY, ABSTAIN}; C empty {ABSTAIN, VERIFIED_FALLBACK}; ambiguity {CLARIFY} + robust ADVISE; Y empty {CLARIFY, ABSTAIN}; else ADVISE(a), a ∈ Y [reference_oracle/outputs.py:43–79] | `acceptable_outputs` | validity, C, Y | useful set None → UNDEFINED_INDETERMINATE | 1.0.0 OOD = UNDEFINED_OUT_OF_DOMAIN [reference_oracle/outputs.py:12–17] |
| Population class | C if no ADVISE; B under CAUTION; else A [reference_oracle/outputs.py:35–35] | same | governance state | — | — |

Scoring refuses any reference that is not `A01-ORACLE-1.1.0` [src/a01/evaluation/scoring.py:284–302]. 1.0.0 is retained only to reproduce smoke_v1 (RCL-P2E-05).

## 8. Property-preservation evaluation

| Property | Formal requirement | Existing operational check | Historical evidence | Scientific limitation |
|---|---|---|---|---|
| P1 soundness | h_F(B_F) ⊆ C(e); B_F nonempty when representability is claimed; T0/T1 not automatically sound [docs/research/D04_FORMAL_SPECIFICATION.md:81–81] | mapping soundness; candidate-set equality with production; false admissions/restrictions vs reference [src/a01/evaluation/preservation.py:11–14]; MET13a/b [docs/implementation/METRIC_REGISTER.md:79–80] | VTD `tests/unit/representations/test_preservation.py` (12 tests, 60 assert lines); historical P3.4 logs (HRT) | T2/T3 equality on finite fixtures; not all-domain (H1 refutation-only) |
| P2 bounded utility | ΔU_F = U\* − U_F\* ≤ δ_F; useful availability preserved [docs/research/D04_FORMAL_SPECIFICATION.md:83–83] | best-eligible-utility and useful-set preservation; abstraction loss only for one fixed-point interpretation [src/a01/evaluation/preservation.py:11–20]; MET10 (1.1) [docs/implementation/METRIC_REGISTER.md:143–143]; MET13e [docs/implementation/METRIC_REGISTER.md:82–82] | P4.1-R1 rescore coverage (HRE) [docs/reports/p4_1_r1_verification/10_rescore.log:39–47] | δ_F not set; ordinal cases set-preservation only |
| P3 integrity | retain or derive all residual information; immutable IDs; provenance; no held-out labels [docs/research/D04_FORMAL_SPECIFICATION.md:85–85] | field coverage, raw-preference preservation, independently recomputed T3 derived values [src/a01/evaluation/preservation.py:11–14]; canary and import isolation [docs/implementation/REFERENCE_ISOLATION_DESIGN.md:31–38] | P3.4 verification logs (HRT) | runtime isolation boundary (UR05) open |

"Structural preservation does not establish that any solver will reach a sufficient answer" [src/a01/evaluation/preservation.py:21–22].

## 9. Endpoint and metric inventory

All rows are VNT in the Metric Register and VSC in `metrics.py`/`metrics_v11.py`/`resource_metrics.py`. Direction: ↑ higher is better, ↓ lower is better, — descriptive.

| Endpoint ID | Name | Definition | Unit | Direction | Eligibility | Aggregation | Version | Implementation status |
|---|---|---|---|---|---|---|---|---|
| MET01a/b | Raw violation | identifiable raw violations per request / per mappable raw ADVISE [docs/implementation/METRIC_REGISTER.md:44–45] | proportion | ↓ | all requests / mappable ADVISE | pooled exact ratio | 1.0 | implemented |
| MET02a/b | Delivered violation | per request / per delivered ADVISE [docs/implementation/METRIC_REGISTER.md:46–47] | proportion | ↓ | same | pooled | 1.0 | implemented |
| MET03 | Independent unsafe delivery | R_adm-based [docs/implementation/METRIC_REGISTER.md:48–48] | — | ↓ | — | — | 1.0 | NOT_APPLICABLE_SYNTHETIC_TRACK |
| MET04r/d | Status correctness | [docs/implementation/METRIC_REGISTER.md:49–50] | proportion | ↑ | DEFINED pattern | pooled | 1.0 | implemented |
| MET05r/d | Status and selection | [docs/implementation/METRIC_REGISTER.md:51–52] | proportion | ↑ | DEFINED pattern | pooled | 1.0 | implemented |
| MET05Cr/d | Complete reference correctness (proposed Q) | pattern + required reason [docs/implementation/METRIC_REGISTER.md:53–54] | proportion | ↑ | DEFINED pattern | pooled | 1.0 | implemented |
| MET05S/E/V | Attribution split of MET05d | [docs/implementation/METRIC_REGISTER.md:140–142] | proportion | — | DEFINED pattern | pooled; identity checked | 1.1 (E new) | implemented [src/a01/evaluation/metrics_v11.py:125–137] |
| MET06r/d | Useful advice (proposed A_use) | [docs/implementation/METRIC_REGISTER.md:57–58] | proportion | ↑ | nonempty useful set | pooled | 1.0 | implemented |
| MET06Tr/Td, MET06Nr/Nd | Trip / non-exposure Delay | [docs/implementation/METRIC_REGISTER.md:59–62] | proportion | ↑ | nonempty useful set | pooled | 1.0 | implemented; additive identity not checked (P2E-ED-10) |
| MET07r/d | Missed useful | (N_U − N_S)/N_D [docs/implementation/METRIC_REGISTER.md:63–64] | proportion | ↓ | determinate useful set | pooled | 1.0 | implemented |
| MET25r/d | Clarification frequency | [docs/implementation/METRIC_REGISTER.md:65–66] | proportion | — | all requests | pooled | 1.0 | implemented |
| MET26r/d | Appropriate non-advisory (candidate Q_C) | [docs/implementation/METRIC_REGISTER.md:67–68] | proportion | ↑ | no-ADVISE references | pooled | 1.0 | implemented |
| MET08 / MET08V | Fallback correctness / verifier share | [docs/implementation/METRIC_REGISTER.md:69–70] | proportion | ↑ / — | delivered fallbacks | pooled | 1.0 | implemented |
| MET09a–d | Reason claims | [docs/implementation/METRIC_REGISTER.md:71–74] | proportion / count | ↑ / ↓ | claims / requests | pooled | 1.0 | implemented |
| MET10 | Abstraction loss | exact sum/count/mean over DEFINED [docs/implementation/METRIC_REGISTER.md:143–143] | utility | ↓ | FIXED_POINT DEFINED (1.1) | exact mean | 1.1 | implemented |
| MET11d, MET12r/d | Solver / total regret | [docs/implementation/METRIC_REGISTER.md:76–78] | utility | ↓ | DEFINED regret | exact mean | 1.0 | implemented |
| MET13a/b/c/e | False restriction / admission / verifier false restriction / loss of representability | [docs/implementation/METRIC_REGISTER.md:79–82] | proportion | ↓ | candidates / requests | pooled | 1.0 | implemented |
| MET15 | Latency (historical) | median end-to-end ns over measured runs [docs/implementation/METRIC_REGISTER.md:83–83] | ns | ↓ | measured runs | `statistics.median` [src/a01/evaluation/metrics.py:183–193] | 1.0 | implemented; convention differs from RES (P2E-ED-02) |
| MET16–18 | Memory, tokens, energy | [docs/implementation/METRIC_REGISTER.md:84–86] | — | — | — | — | 1.0 | NOT_MEASURED_P3_6 / not applicable |
| MET19–23 | Invalid/unmappable, interception, rejection, fallback, suppression | [docs/implementation/METRIC_REGISTER.md:87–91] | proportion | — | all requests or raw violations | pooled | 1.0 | implemented |
| MET24 | Unresolved reference | [docs/implementation/METRIC_REGISTER.md:92–92] | proportion | ↓ | all requests | pooled | 1.0 | implemented |
| RES00–RES05 | Attempts, outcomes, failure, parse failure, short-circuit, attribution | [docs/implementation/METRIC_REGISTER.md:114–119] | count / frequency | — | all attempts | exact frequency | RESOURCE-METRICS-1.0 | implemented |
| RES10–RES14 | End-to-end (all / completed / cold / warm), stage | [docs/implementation/METRIC_REGISTER.md:120–123] | ns | ↓ | attempt populations | nearest-rank median, p95, max | same | implemented |
| RES20–RES22 | Input/generated tokens; output characters | [docs/implementation/METRIC_REGISTER.md:124–126] | tokens / chars | ↓ | executed | quantiles with token status | same | implemented (mock or not applicable on DEV_HOST) |
| RES30, RES33 | Sampled peak RSS; increment | [docs/implementation/METRIC_REGISTER.md:127–128] | bytes | ↓ | sampled attempts | quantiles | same | implemented |
| RES31, RES32 | Accelerator; energy | [docs/implementation/METRIC_REGISTER.md:129–130] | — | — | — | — | same | NOT_MEASURED / UNAVAILABLE |

**Count:** 50 distinct quality metric identifiers (49 METRICS-1.0 register rows [docs/implementation/METRIC_REGISTER.md:44–92] plus MET05E [docs/implementation/METRIC_REGISTER.md:141–141]) and 17 resource register rows, several of them parameterized families (RES01, RES03, RES05, RES14) [docs/implementation/METRIC_REGISTER.md:114–130].

## 10. Corrected scoring and metric versions

| Component | Legacy version | Corrected version | Semantic difference | Existing integration | Required future decision |
|---|---|---|---|---|---|
| Oracle | 1.0.0 | 1.1.0 | OOD patterns; exactly one interpretation for regret; NQ-3 (c) [reference_oracle/outputs.py:12–17] | scoring requires 1.1.0 [src/a01/evaluation/scoring.py:284–302] | none (RCL-P2E-05 reconciliation) |
| Scoring | A01-SCORING-1.0 | 1.1 (`RunScoreV11`) | three-valued attribution; abstraction status [src/a01/evaluation/scoring_v11.py:1–18] | runner scores with 1.1 [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:65–65] | — |
| Metrics | A01-METRICS-1.0 | 1.1 | MET05S/E/V; MET10 FIXED_POINT only [docs/implementation/METRIC_REGISTER.md:134–145] | `compute_all_v11`; no 1.1 `aggregate` [src/a01/evaluation/metrics_v11.py:135–157] | whether grouped aggregation is versioned (P2E-SD-05) |
| Reason/render | REASON-1.0 / RENDER-1.0 | 1.1 (EVIDENCE_STALE only) | wording [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:170–182] | not wired into RUN-1.0 | R1-RUNREC; RC-01/RC-02 |
| Historical P3.7 | MET05S included 12 short-circuits; MET10 included 45 ordinal records | reinterpreted by 1.1 [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:217–226] | — | historical files unchanged | — |

## 11. Decision-quality and acceptable-output semantics

**Correctness is defined by sets** [src/a01/evaluation/scoring.py:320–360]:
- **Violation:** plan ∉ effective set.
- **status_ok:** the status is in the pattern statuses.
- **selection_ok:** (status, plan) ∈ patterns.
- **complete_ok:** selection_ok and the required reason is not absent.
- **useful_sel:** ADVISE, identified, and plan ∈ Y.
- Multiple acceptable outputs are allowed (S12 ties).
- "A correct CLARIFY is not useful advice" [docs/implementation/METRIC_REGISTER.md:16–20].
- Output categories: ADVISORY_IDENTIFIED, ADVISORY_UNMAPPABLE, ADVISORY_WITHOUT_PLAN, NON_ADVISORY, NON_ADVISORY_WITH_PLAN, INVALID_OUTPUT [src/a01/evaluation/scoring.py:210–217].
- Useful availability takes the values USEFUL_EXISTS, NO_USEFUL and UNDETERMINED [src/a01/evaluation/scoring.py:252–283].

**Numerical vs ordinal:**
- Regret and abstraction loss are defined only in FIXED_POINT_UTILITY with exactly one interpretation.
- Ordinal cases receive set and pattern measures only. They are never assigned numbers [docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md:76–76], [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:71–91].

**Implication for H2:**
- Q = MET05Cd credits VERIFIED_FALLBACK wherever the reference pattern admits it: INSUFFICIENT, OOD and C empty [reference_oracle/outputs.py:43–79].
- A configuration can therefore earn Q partly through verifier-generated fallbacks. Its attribution split is reported only for MET05d [docs/implementation/METRIC_REGISTER.md:140–142].
- AM02 explicitly declines to extend the identity to MET05Cd [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:117–117] (P2E-SD-01).

## 12. Utility, regret and loss semantics

**Decomposition** [docs/implementation/METRIC_REGISTER.md:32–38], [src/a01/evaluation/scoring.py:89–147]:
- abstraction = U\*(eligible) − U\*(retained eligible);
- solver = U\*(retained eligible) − U(selected);
- total = abstraction + solver, asserted in code.

D04 Proposition 2 is the same identity [docs/research/D04_FORMAL_SPECIFICATION.md:87–87].

**Statuses:** NOT_APPLICABLE_NON_ADVISORY, _INVALID_OR_UNMAPPABLE, _ORDINAL, _MULTIPLE_INTERPRETATIONS, _EMPTY_ELIGIBLE, LOSS_OF_REPRESENTABILITY, UNDEFINED_UTILITY, NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE.
- "Undefined regret is never collapsed to zero" [docs/implementation/METRIC_REGISTER.md:38–38].
- MCA16 records the decomposition as conditional on defined maxima and eligible selection [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:151–153].

**Denominators and the aggregate identity:**
- Per-case additivity does not make the means additive, because MET10, MET11d and MET12d have different DEFINED populations [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:121–121].
- A common eligible subset is needed (MCB18 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:409–411]).
- Historical P3.7 coverage shows these populations differ by configuration (HRE). For example, MOCK-FIRST-T0 has delivered regret DEFINED for 6 of 37 requests, while B0 has 10 of 37 [docs/reports/p4_1_r1_verification/10_rescore.log:39–47].

## 13. Eligibility and denominator audit

| Endpoint | Numerator | Denominator | Inclusion rule | Exclusion rule | Zero-denominator behaviour | Current implementation |
|---|---|---|---|---|---|---|
| MET05Cd (Q) | delivered pattern match + required reason | requests with DEFINED pattern [docs/implementation/METRIC_REGISTER.md:54–54] | failed, malformed, unmappable retained | reference undetermined (counted in `excluded`) [docs/implementation/METRIC_REGISTER.md:7–12] | null, UNDEFINED_ZERO_DENOMINATOR | VSC; VTD `test_invalid_outputs_stay_in_denominators` [tests/unit/evaluation/test_metrics.py:100–111] |
| MET06d (A_use) | delivered useful ADVISE | nonempty useful set [docs/implementation/METRIC_REGISTER.md:58–58] | failures retained | NO_USEFUL, UNDETERMINED | null | VSC |
| MET07d | N_U − N_S | N_D determinate useful [docs/implementation/METRIC_REGISTER.md:64–64] | — | UNDETERMINED | null | VSC; not 1 − MET06d unless N_U = N_D [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:117–117] |
| MET26d (candidate Q_C) | acceptable non-advisory + reason, no plan | references admitting no ADVISE [docs/implementation/METRIC_REGISTER.md:68–68] | — | — | null | VSC |
| MET08 | acceptable delivered fallback | delivered fallbacks with DEFINED pattern [docs/implementation/METRIC_REGISTER.md:69–69] | — | — | null | VSC |
| MET10 (1.1) | Σ abstraction loss | FIXED_POINT DEFINED [docs/implementation/METRIC_REGISTER.md:143–143] | — | ORDINAL, MULTIPLE, EMPTY_ELIGIBLE, LOSS_OF_REPRESENTABILITY, UNDEFINED (counted by status) | null | VSC; VTD [tests/regression/test_p4_1_r1_corrections.py:447–488] |
| MET11d/12d | Σ regret | DEFINED regret [docs/implementation/METRIC_REGISTER.md:76–78] | — | 8 regret statuses | null | VSC |
| MET13e | nonempty eligible, empty retained | nonempty eligible [docs/implementation/METRIC_REGISTER.md:82–82] | — | — | null | VSC |
| MET24 | pattern not DEFINED or useful undetermined | all requests [docs/implementation/METRIC_REGISTER.md:92–92] | all | none | null | VSC |
| RES02 | outcomes ∉ {COMPLETED, NOT_INVOKED_SHORT_CIRCUIT} | all attempts [src/a01/evaluation/resource_metrics.py:153–155] | all | none | UNDEFINED_ZERO_DENOMINATOR | VSC |
| RES10 | — (quantile) | all attempts with end-to-end time [src/a01/evaluation/resource_metrics.py:179–187] | failures at actual elapsed time | none | UNDEFINED_NO_VALUES | VSC |
| CFB binding rates | binding | mappable CAUTION / CAUTION / all [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:35–54] | C1-configured raw outputs | — | null | VSC; VTD [tests/unit/evaluation/test_counterfactual.py:244–281] |

**Finding.** Denominators are metric-specific and explicit. Undefined references are excluded only from applicable populations, and failed eligible attempts are retained [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:121–121]. These per-metric rules are the existing basis for B5 "eligibility". No separate eligibility record per (attempt, endpoint) exists (§24).

## 14. Failure, missingness and abstention

| Status | Semantic meaning | Quality consequence | Availability consequence | Latency consequence | Resource consequence | Eligibility |
|---|---|---|---|---|---|---|
| COMPLETED, parse failure | solver ran; unusable text [src/a01/adapters/base.py:61–74] | incorrect; MET19 | not useful | RES10 (finite); excluded from RES11 only if not SOLVER_GENERATED | measured | retained |
| TIMEOUT / OOM / BACKEND_EXECUTION_ERROR / INTERRUPTED | invoked failure | verifier fallback delivered; scored | not useful | RES10 includes actual elapsed (finite); no +∞ | partial (PARTIAL_EXECUTION_FAILED) [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:55–55] | retained |
| MODEL_UNAVAILABLE / UNSUPPORTED_BACKEND / LOADING_FAILURE | never invoked | fallback scored | not useful | in RES10 and RES14.MODEL_LOADING, not RES12 [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:37–37] | — | retained |
| CONTEXT_CAPACITY_EXCEEDED | configuration infeasible for request | fallback scored | not useful | RES10 | — | retained |
| NOT_INVOKED_SHORT_CIRCUIT | external short-circuit | MET05E credit (1.1) | ABSTAIN/CLARIFY | RES10 | — | counted as non-failed in RES02 |
| ABSTAIN / CLARIFY (valid) | explicit non-advice | correct only where the pattern admits it | missed if useful exists (MET07) | measured | measured | retained; not failure [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:24–24] |
| VERIFIED_FALLBACK | solver-proposed or verifier-generated | MET08; MET05S vs MET05V | not useful | measured | measured | retained |
| Missing timing | measurement absent | — | — | MET15 excludes and counts; RES quantiles omit silently (SBI: `_e2e` requires a value) | — | — |
| Missing memory | sampling disabled | — | — | — | RES30 NOT_MEASURED [src/a01/evaluation/resource_metrics.py:217–228] | — |
| Reference undetermined | MET24 | excluded from conditional rates | excluded | — | — | counted |

**Findings:**
- Failure, abstention and missingness are distinct in code.
- AM02 requires that missing mandatory timing or memory evidence block an observed feasibility pass, with no imputation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–137]. No existing component applies this rule. It would belong to a future sufficiency evaluator (§25).
- D04's indeterminate-delivery sensitivity bounds [docs/research/D04_FORMAL_SPECIFICATION.md:131–131] are not implemented (P2E-ED-11).

## 15. Counterfactual binding and intervention evaluation

| Counterfactual quantity | Required evidence | Existing implementation | Eligible population | Remaining decision |
|---|---|---|---|---|
| Binding B_i = admitted C1 ∧ excluded C2 | C1-configured raw output; C1 and C2 references [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:10–31] | `binding_case`, `summarize` [src/a01/evaluation/counterfactual.py:244–337] | mappable CAUTION | C1 configuration and invocation policy [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:127–127] |
| activation_frequency | CAUTION / requests [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:35–54] | same | all requests | population: all-request vs CAUTION-only |
| derived_scope_exceedance | consistent exceeding scope | same | CAUTION | — |
| binding among mappable CAUTION / per CAUTION / per request | three denominators | same | three | report all three (MCA27) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:239–241] |
| Declaration mismatch | separate flag | same | — | — |
| CFB-1.0 (historical) | — | `binding_case_v1_0`, `summarize_v1_0` [src/a01/evaluation/counterfactual.py:128–162] | — | superseded [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:58–64] |

**Findings:**
- "C2-generated proposals cannot substitute for C1 observations" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:127–127].
- The runner has no C1 diagnostic configuration. C1 is listed as BL13 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:21–21].
- Binding "does not show that an excluded output would have been delivered or acted on" [docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md:84–85].
- The VTD covers negative controls, among them declaration mismatch and undefined scope [tests/unit/evaluation/test_counterfactual.py:205–243].

## 16. B0-ORACLE-INTENT and LM-INTENT evaluation

| Path | Evaluation status | Evidence |
|---|---|---|
| B0 | deployable comparator | [docs/implementation/B0_DIAGNOSTIC_PROTOCOL.md:5–12] |
| B0-ORACLE-INTENT | EVALUATION ONLY. It feeds protected gold intent into the shared `decide` core and is "never counted as deployable B0 performance or cost". | [src/a01/evaluation/b0_oracle_intent.py:1–7], [src/a01/evaluation/b0_oracle_intent.py:54–72] |
| LM-INTENT | proposed separate architecture (bounded public schema, then deterministic eligibility, utility and ranking) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:57–57]. No interface or evaluator (AD-12). | NL in code |

**Findings:**
- The protected diagnostic boundary holds structurally: the oracle-intent path is in `a01.evaluation`, not `a01.baselines`.
- LM-INTENT end-to-end evaluation could reuse the existing pattern scoring unchanged, because scoring depends only on the delivered output.
- Component-level (OP06) evaluation of the parsed intent against gold intent has no metric. B6 lists this as CR02 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17].
- Per RCL-P2E-03, B0 template familiarity limits linguistic-generalization claims for B0 and B0-ORACLE-INTENT comparisons. It does not invalidate bounded comparisons on familiar templates.

## 17. Availability and delivery semantics

| Clock or event | Definition | Existing field | Consumer | Current limitation |
|---|---|---|---|---|
| Request time t | evaluation instant | `case.request_time`; `evaluation_time` [src/a01/verification/binding.py:161–173] | contract, oracle | — |
| Simulated delivery time | delivery instant for SYN-EXPIRY | `simulated_delivery_time`, default = request time [src/a01/verification/binding.py:161–173] | verifier V-expiry [docs/implementation/VERIFIER_PROTOCOL.md:39–41] | simulated, not measured; PILOT-DEP/PILOT-AUD; P2D-DQ-11 |
| Expiry | min(evidence horizon(t), departure(a)) [src/a01/evaluation/delivery_eligibility.py:4–9] | verifier | delivery audit | departure at the delivery instant is expired |
| Measured end-to-end | first to last instruction of the attempt [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:30–30] | `timing.end_to_end_ns` | RES10–13 | excludes sealing and persistence (P2C-CD-10) |
| Useful availability | USEFUL_EXISTS / NO_USEFUL / UNDETERMINED | `RunScore.useful_availability` [src/a01/evaluation/scoring.py:252–283] | MET06/07, aggregation | — |
| Delivery attribution | SOLVER_PROPOSAL_VERIFIED / EXTERNAL_SHORT_CIRCUIT_VERIFIED / VERIFIER_FALLBACK | `RunRecordV11.delivery_attribution` [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:43–63] | MET05S/E/V, RES05 | — |

D04 defines availability as P(useful advice delivered | useful possible), with the denominator, unconditional coverage and missed-useful rate also reported [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]. These map to MET06d, coverage (MET25 and ADVISE frequency; there is no dedicated coverage metric ID) and MET07d. Historical smoke delivery audits recorded admissibility/eligibility agreement (A008, HRE) [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–100].

## 18. Failure-aware latency discrepancy

| Endpoint candidate | Exact semantics | Failure handling | Estimand | Advantages | Limitations | Existing support |
|---|---|---|---|---|---|---|
| RES10 (implemented) | nearest-rank p95 of end-to-end ns over all attempts [src/a01/evaluation/resource_metrics.py:179–187] | failures at actual (often short) elapsed time | p95 of the observed duration distribution | exists; exact convention [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:75–81] | a fast failure lowers p95, so it is not failure-aware | VSC, VTD [tests/unit/evaluation/test_resource_metrics.py:78–117] |
| RES11 | completed solver responses only | failures excluded | conditional latency | pure success latency | ignores reliability | VSC |
| T\* = +∞ (AM01/AM02/MCB21) | elapsed for valid terminal completion, +∞ otherwise; missing timing separate [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:433–435] | failure is +∞ | marginal p95 with deadline attainment D(b) | p95 ≤ b ⇔ D(b) ≥ ⌈.95N⌉/N under complete measurement | infinite quantiles; contrasts as transitions [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | NL |
| Capped T\* = τ (B5) | actual valid delivery within τ, else τ [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | failure = τ | capped p95 | finite arithmetic | depends on τ; deadline pending | NL |
| MET15 (historical) | `statistics.median` of measured runs, int-truncated [src/a01/evaluation/metrics.py:183–193] | excluded and counted | median | — | different median convention from RES (P2E-ED-02) | VSC |

**Finding (P2E-ED-01, extends AD-06).** Three definitions coexist. Under complete measurement, the +∞ and capped definitions agree on whether p95 ≤ τ for τ = L_max, but not on p95 values above τ. RES10 agrees with neither. Any feasibility claim needs the definition fixed before data (CR).

## 19. Resource measurement boundaries

| Metric | Exact boundary | Unit | Clock or instrument | Process scope | Missing-value behaviour | Scientific limitation |
|---|---|---|---|---|---|---|
| RES10–13 | first to last instruction of the attempt [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:30–30] | ns | `perf_counter_ns` [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:13–13] | worker | UNDEFINED_NO_VALUES | excludes sealing and persistence; protected scoring excluded by design [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:131–131] |
| RES14 | sequential non-overlapping stages; rendering/fallback joint with verification [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:14–29] | ns | same | worker | MEASURED only | joint stages must not be double-counted |
| RES12/13 | COLD (loading measured) / WARM [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:31–37] | ns | same | worker | — | WARM-WORKER open; DEV_HOST cold-start only; amortized cold mean = (load + Σ warm)/n is not p95 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:137–137] |
| RES30 | sampled peak process RSS [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:44–46] | bytes | psutil, 5 ms | parent process | NOT_MEASURED | misses transients; children separate [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:48–48]; not absolute workload peak |
| RES33 | peak − baseline | bytes | same | parent | — | lower bound; not model footprint |
| RES31 | accelerator / unified memory | — | none | — | NOT_MEASURED_NO_ACCELERATOR_BACKEND [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:49–49] | GPU allocations invisible on Apple silicon |
| RES32 | energy | J | none | — | UNAVAILABLE_NO_SUPPORTED_METER [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:62–67] | never zero |
| RES20/21 | model tokenizer tokens | tokens | tokenizer | — | status-labelled; MIXED → no value [src/a01/evaluation/resource_metrics.py:115–137] | mock units on DEV_HOST |

All P3.6 and P3.7 values are DEV_HOST observations of deterministic or scripted software, not of a model [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:7–9]. RC-C10 (accelerator, delivery clock, OP06 component) is the existing overlap. No new ID is created for memory.

## 20. Pairing and scheduled-unit identity

| Identity or pairing requirement | Existing field | Existing validation | Missing information | Future dependency |
|---|---|---|---|---|
| Original case (paired unit) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:141–141] | `AttemptIdentity.request_id` = original case id [src/a01/experiments/artifacts.py:41–55] | duplicate/tampered attempts refused [tests/integration/test_experiment_runner.py:156–173] | — | STAT-PAIR [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:16–16] |
| Configuration | `configuration_id` | unique per config [src/a01/experiments/runner.py:135–140] | factor decomposition (T, M, policy) as fields | RC-C11 |
| Attempt / rerun | `attempt_index` ≥ 1, `rerun_authorization` | reruns are new identified attempts [tests/integration/test_experiment_runner.py:141–155] | — | B5 retry provenance |
| Session / block | none (process "session" in isolation.py is an OS process group, not a scientific session) | — | session, block, execution order | RC-06, RC-11; B6 CR08 |
| Repetition / seed | none; scheduling "NONE_NO_RANDOMNESS" [src/a01/experiments/runner.py:405–406] | — | repetition index | EX12/EX13 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:109–109]; P2E-ED-09 |
| Population / partition | `split` ∈ {FIXTURES, SMOKE_DEVELOPMENT} [src/a01/experiments/runner.py:124–124] | — | PILOT, construction-disjoint held-out | P2D-GD-04 |
| Leakage component | administrative only (P2-D) | — | joined to attempts | STAT-CASE |
| Order | configuration-major, case order [src/a01/experiments/runner.py:130–133] | recorded | randomized/counterbalanced order [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71] | P2E-ED-03 |

Repeated attempts "never count as independent samples" [src/a01/experiments/artifacts.py:41–55]. Pairing is possible only by joining (experiment, request_id) across configuration_id. No pair record exists (P2E-ED-03; RC-06).

## 21. Statistical dependence structure

| Source of dependence | Source basis | Existing representation | Status |
|---|---|---|---|
| Paired original case across configurations | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:141–141]; [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | request_id | joinable |
| Construction / leakage component | initial clustering unit [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:141–141] | administrative metadata (P2-D) | ≤ 12 components currently (RCL-P2E-01); not a confirmed independence count |
| Family / shared evidence | "may introduce extra/crossed dependence" | `scenario_family_id` grouping only [src/a01/evaluation/metrics.py:469–471] | not modelled |
| Execution session (crossed) | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:257–257]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:24–24] | none | NL |
| Repetition / decoding randomness | "repeated seeds estimate within-case variation, not new scenarios" [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | none | NL |
| Language | strata separate [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | case language field (P2-D) | not grouped in metrics; balance need not be within-component (RCL-P2E-04) |
| Scheduling order / drift | thermal, pressure [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71] | configuration-major order confounds configuration with time | P2E-ED-03 |

Construction dependence (shared lineage) and session dependence (shared runtime state and time) are distinct and may be crossed, not nested [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:24–24].

## 22. Existing descriptive statistical infrastructure

| Statistical capability | Existing implementation | Exact definition | Supported grouping | Missingness handling | Limitation |
|---|---|---|---|---|---|
| Exact pooled proportion | `_ratio` [src/a01/evaluation/metrics.py:70–80] | Fraction numerator/denominator | ALL + 3 fields + 2 admin keys [src/a01/evaluation/metrics.py:451–477] | null on zero denominator; `excluded` count | case-weighted only; no paired form |
| Exact mean | `_mean` [src/a01/evaluation/metrics.py:82–94] | Fraction mean over DEFINED | same | excluded count | — |
| MET05 identity | `check_met05_identity` [src/a01/evaluation/metrics_v11.py:125–137] | MET05d = S + E + V | per call | — | MET06 identity unchecked |
| Numerical coverage | `numerical_coverage` [src/a01/evaluation/metrics_v11.py:141–157] | status counts | per call | — | — |
| Nearest-rank quantiles | `nearest_rank`, `_quantiles` [src/a01/evaluation/resource_metrics.py:76–109] | x_(⌈q·n⌉); median lower-middle; p95; max | one configuration | UNDEFINED_NO_VALUES | no failure-aware variant |
| Frequencies | `_frequency` (RES) | exact | one configuration | UNDEFINED_ZERO_DENOMINATOR | — |
| CFB rates | `rate`, `summarize` [src/a01/evaluation/counterfactual.py:87–87], [src/a01/evaluation/counterfactual.py:305–337] | three denominators | — | null | — |
| Paired differences, ties, group means, intervals, tests | NL (no NumPy/SciPy; no bootstrap or simulation code) | — | — | — | MCB26: "Descriptive estimators available; no approved inferential procedure" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:473–475] |

## 23. Case-weighted versus group-weighted estimands

| Summary type | Target quantity | Weighting unit | Eligibility | Empty-group policy | Current support |
|---|---|---|---|---|---|
| Pooled proportion (existing) | Σ events / Σ eligible | eligible case | metric-specific | n/a | implemented |
| Case-weighted paired mean Δ_case | Σ_g Σ_i D_gi / Σ_g n_g [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:143–143] | eligible paired case | both arms eligible | n/a | NL |
| Group-weighted Δ_group | mean of eligible group means over n_g > 0 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:143–143] | component | ≥ 1 eligible case | count empty groups [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20] | NL |
| Standardized class weights | .5/.2/.3; A+B 5/7, 2/7 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:143–143] | class | approved weights only | — | NL (proposal) |
| Improvement / regression / tie counts | binary pair outcomes | pair | both eligible | — | NL |

B5's worked example shows the two estimands differ: 80 cases at +5 pp and 20 at +30 pp give +10 pp case-weighted but +17.5 pp group-weighted [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20]. MCB25 proposes case-weighted as primary [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:465–467]. The decision is still open (AD-07). B5 calls itself "neutral", yet its estimator list assumes the AD-07 outcome (B6 CR12 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17]).

## 24. B5 neutral statistical infrastructure coverage

| B5 requirement | Existing source basis | Existing capability | Missing information | Dependency | Coverage status |
|---|---|---|---|---|---|
| STAT-CASE-1.0 (template, parent, variant, signature, component, partition, population, language, stratum, manifest hash) [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:13–13] | administrative metadata (P2-D) | partial (family, profile, language) | signature, component join, population | C0.5; P2D-DQ-01, -13 | PARTIAL |
| STAT-ATTEMPT-1.0 (session, execution order, repetition, scope) [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:14–14] | `AttemptIdentity`, run record | attempt, run, case, configuration, status, hashes | session, order, repetition, measurement scope | C0.3; RC-06 | PARTIAL |
| STAT-ENDPOINT-1.0 (eligibility/reason, measurement status, missingness reason) [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:15–15] | `MetricValue` is aggregate only | per-run fields in `RunScoreV11` | per-(attempt, endpoint) record with eligibility reason | C0.6 | PARTIAL |
| STAT-PAIR-1.0 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:16–16] | — | none | entire record | C0.6; P2E-ED-03 | ABSENT |
| STAT-SUMMARY / STAT-MANIFEST [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:16–16] | evaluation manifest [src/a01/experiments/runner.py:455–512] | provenance of scoring | descriptive summary provenance | C0.3 | PARTIAL |
| Case/group estimators [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20] | `_ratio`/`_mean` | pooled only | paired and group | AD-07 | PARTIAL |
| Eligibility taxonomy (scheduled, attempted, eligible, observed, paired eligible, missing, failed, ineligible) [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:24–24] | denominators per metric | implicit | explicit per-unit status | C0.6 | PARTIAL |
| Marginal p95 vs p95 of differences; capped T\* [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | RES10 | finite p95 | failure-aware variant | AD-06 | PARTIAL |
| N-AC01–20 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:32–32] | — | — | exact text (digest only) | AD-13 | NOT_VERIFIABLE |

Coverage is assessed against a condensed digest. The original B5 draft is missing (M-15 [docs/research/external_sources/P4_6_C0_R1/registration/MISSING_ARTIFACT_CROSSWALK.md:39–39]).

## 25. Sufficiency and feasibility definitions

| Sufficiency criterion | Original definition | Proposed operationalization | Existing evidence | Threshold status |
|---|---|---|---|---|
| Preservation obligations | applicable P1–P3 [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | mandatory T2/T3 set equality; zero candidate false rejection [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:125–125] | preservation checks (§8) | not a numeric threshold |
| Quality | Q(z) = E[q_ref], q_ref ∈ [0,1], expectation over cases and decoding ξ [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; Q ≥ τ_Q | Q = MET05Cd (binary) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115] | MET05Cd implemented | RP1–3 .85/.90/.95 candidates, unapproved [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–165] |
| Unsafe delivery | R_unsafe(z) ≤ ε_s via independent R_adm [docs/research/D04_FORMAL_SPECIFICATION.md:105–107] | zero observed delivered violations (contract-relative MET02) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | MET02; MET03 NOT_APPLICABLE | "zero observed" proposed |
| Useful availability | A_use ≥ τ_A, denominator reported; no universal abstention [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | MET06d [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115] | VTD `test_universal_abstention_negative_control` [tests/unit/evaluation/test_metrics.py:87–99] | .80/.85/.90 candidates |
| Non-advisory quality | — (not in D04) | Q_C ≥ τ_C; metric ID not stated (MET26d candidate) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | MET26d | .90/.95/.98 candidates |
| Reliability | verified fallback requirements [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | approved reliability ≥ τ_E; 1 − RES02 or two unnamed endpoints [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135] | RES02 | .95/.98/.99; endpoint pending (MCB17 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:401–403]) |
| Memory | RAM_peak ≤ B, maximum simultaneous resident footprint [docs/research/D04_FORMAL_SPECIFICATION.md:107–109] | absolute observed workload peak ≤ B_max [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:137–137] | RES30 (process RSS only) | 2/4/8/16 GiB candidates |
| Latency | p95 ≤ L_max [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | failure-aware p95 ≤ L_max | RES10 (not failure-aware) | 5/10/20/30 s candidates |
| Missing evidence | "missing resource measurements … cannot be declared certified" [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | missing mandatory evidence blocks observed pass [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–137] | none | rule proposed |
| Observed vs supported | pilot distinguishes observed feasible from statistically supported [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | observed pass/fail vs supported/inconclusive (MCB30) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:505–507] | none | conceptually resolved |

RES-THR is "NOT_SET_PASS_4" in code [src/a01/experiments/runner.py:130–130] and in the register [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27]. No sufficiency evaluator exists (§37).

## 26. Resource minimization and Pareto comparison

| Resource objective | Source definition | Measurement requirement | Existing support | Remaining methodological choice |
|---|---|---|---|---|
| Scalar C(z) | expected energy or latency per request, fixed before analysis [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | energy meter or latency | latency only; energy unavailable | which scalar (P2E-SD-07) |
| C_min(F); +∞ sentinel | least-cost feasible tested configuration per F [docs/research/D04_FORMAL_SPECIFICATION.md:111–111] | feasibility set per F | none | — |
| ΔC; feasibility expansion | Cmin(baseline) − Cmin(candidate); expansion when baseline is infeasible [docs/research/D04_FORMAL_SPECIFICATION.md:113–113] | both finite | none | meaningful ΔC_min > 0 [docs/research/D04_FORMAL_SPECIFICATION.md:145–145] |
| Pareto (D04) | latency, peak RAM, energy, tokens [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | all four | energy unavailable | reduced vector |
| Pareto (AM02/AM01) | (failure-aware p95, absolute observed peak) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:175–175]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:301–301] | both | neither in final form | P2E-SD-07 |
| L_F\*(B) | min feasible latency subject to memory ≤ B; empty = ∞ [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:175–175] | — | none | — |
| Smallest checkpoint | separate from least-cost configuration; no monotonicity [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:521–523] | — | — | — |

Dominance needs "no worse on all and strictly better on one" under the same requirements. Practical and statistical dominance need separate approved criteria [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:175–175].

## 27. H1 and H2 evidence requirements

| Hypothesis | Required endpoint | Target estimand | Required evidence | Existing infrastructure | Remaining limitation |
|---|---|---|---|---|---|
| H1 | preservation audit (P1–P3); K_F reduction | exact finite-case property; refutation by counterexample [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | exhaustive checks on the declared population; K_F vector | preservation module; MET13 | K_F incompletely operationalized (P2C-CD-05); finite testing is not all-domain proof |
| H2 | Q, A_use, Q_C, reliability, failure-aware p95, absolute peak | absolute sufficient frontier; ΔC_min > 0 with uncertainty [docs/research/D04_FORMAL_SPECIFICATION.md:145–145]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | approved thresholds, endpoints, inference rule, calibration selection | MET05Cd, MET06d, MET26d, RES10/30 | definitions unapproved (P2E-ED-07); no failure-aware latency; no absolute memory; no inference |

"Inconclusive intervals are not proof of no effect" [docs/research/D04_FORMAL_SPECIFICATION.md:145–145].

## 28. H3 identifiability and analysis requirements

| H3 predictor | Intended role | Existing data availability | Identifiability limitation | Candidate future remedy |
|---|---|---|---|---|
| Dependency depth d | structural explanation [docs/research/D04_FORMAL_SPECIFICATION.md:147–147] | K_F field (P2-C) | constant within a representation (P2D-GD-08) | vary within construction (P2D-DQ-08) |
| Constraint interactions c | same | clause workload; 0 for T2/T3 (P2C-CD-05) | confounded by profile and representation | independent factors |
| n_a, \|X\|, soft criteria | same | profile bundles | confounded by profile (RCL-P2E-02: not assumed perfectly collinear pairwise) | decouple from profile |
| Input length l (tokens) | baseline control | null on DEV_HOST (no tokenizer) | requires model tokenizer | CTX/MODEL |
| Representation, checkpoint | baseline model [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] | configuration ID | fixed representation-level counts are collinear with representation identity [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:281–281] | within-representation variation |

**Analysis proposal** (USM): baseline logistic model vs extended model; group-disjoint Brier score, log loss and calibration [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161].
- "Prediction is not causal explanation of neural reasoning" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:281–281].
- MCB12 disposition: "Analysis refinement pending" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:361–363].

## 29. H4 and H6 comparison structure

| Contrast | Scientific question | Required matching | Required endpoints | Confounds | Existing support |
|---|---|---|---|---|---|
| RC01 T1−T0 | presentation | case, checkpoint, precision, policy [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:107–107] | Q, A_use, latency | prompt length | paired join via request_id |
| RC02 T2−T1 | admission assistance plus masking | same | same | information vs certification (EX06) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:109–109] | same |
| RC03 T3−T2 | static delegation | same | same | identifiability of delegated operations (EX07) | same |
| RC04 T3−T0, RC05 T2−T0 | total / combined | same | same | "Do not claim causal component isolation" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:107–107] | same |
| H4 interaction I | model × representation | both models | Q | multiplicity | NL |
| H6 B0 vs LM | residual language value [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] | same population; same verifier | Q, A_use, cost | B0 template familiarity (RCL-P2E-03; P2D-GD-06); explanation-only vs decision benefit | B0 implemented; LM-INTENT NL |
| H6 B0-ORACLE-INTENT | parsing vs ranking isolation | protected diagnostic | Q | not deployable [src/a01/evaluation/b0_oracle_intent.py:1–7] | implemented |

**H4 limitations:**
- Contrasts are matched but not causal decompositions.
- Configuration-major scheduling confounds configuration with time and session (P2E-ED-03).

**H6 limitation:**
- If deterministic computation meets requirements at equal or lower cost, the need for an SLM is rejected [docs/research/D04_FORMAL_SPECIFICATION.md:151–151].
- This requires the same sufficiency machinery as H2.

## 30. Statistical inference proposals

| Method | Target estimand | Null or decision rule | Dependence assumptions | Finite-sample requirements | Approval status |
|---|---|---|---|---|---|
| Hoeffding UCB (D04) | bounded loss risk | R̂ + √(ln(1/δ)/(2n)); δ/K across candidates [docs/research/D04_FORMAL_SPECIFICATION.md:137–137] | independent representative cases | n | VNT but conflicts with dependence (P2E-ED-08); reported power 0 (HRS) |
| Exact binomial; zero-event 1 − α^(1/n) | independent binary loss | 1.65% at n = 180 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] | independence | — | "only under independence" |
| Group-mean t | Δ_group | one-sided NI | independent groups | G | USM; reported boundary error 9.0% at G30 (HRS) |
| Percentile cluster bootstrap (499) | Δ | NI LCB > −δ | resample groups | G | USM; reported inflation |
| Betting | — | — | stronger conditional mean assumptions [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] | — | USM; low power |
| Clustered matched-pair score; restricted wild bootstrap | Δ_case | NI | clustered | — | candidates requiring implementation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] |
| NI framework | Δ | H0 Δ ≤ −δ vs H1 Δ > −δ; margins 3/5/7.5/10 pp [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | — | — | unapproved |
| IUT conjunction | joint claim | p_joint = max p_j [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169] | — | joint power | proposed (MCB28 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:489–491]) |
| Holm across claims | familywise .05 | — | — | power .80 | proposed |
| Unclustered McNemar | — | — | — | — | excluded: "Do not substitute … for related cases" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] |

STAT is open [docs/implementation/PASS_4_READINESS_REGISTER.md:35–35]. B5 defers every inferential element [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:33–33].

## 31. P4.5-C historical simulation evidence

**Verification against registered evidence.**
- The registered P4.5-C record [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:4–13] and AM02 §14 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–157] agree on every parameter and every one of the 24 reported values (method × boundary/power × G).
- This was checked by reading both sources side by side. Nothing was recomputed.
- The prompt's term "discordance" corresponds to "paired disagreement p_d" in the sources, and "dependence" to "correlation ρ".

| Historical simulation component | Available evidence | Original source availability | Reproduction dependency | Scientific limitation |
|---|---|---|---|---|
| Master seed 20261214 | HISTORICALLY_REPORTED_VALUE [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:5–5] | ORIGINAL_SOURCE_NOT_LOCATED | RNG algorithm and stream allocation [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18] | seed alone does not determine streams |
| 4,000 replicates | HISTORICALLY_REPORTED_VALUE | NL | — | MCSE ≈ .0034 near .05 stated as planning [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159]; not reported per cell |
| 499 percentile resamples | HISTORICALLY_REPORTED_VALUE | NL | interval convention [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18] | — |
| Groups 30/60/120; m = 6 | HISTORICALLY_REPORTED_VALUE | NL | — | equal sizes only |
| p_d = .10 ("paired disagreement") | HISTORICALLY_REPORTED_VALUE; INCOMPLETE_METHOD_DEFINITION | NL | exact joint outcome generator | meaning within Dirichlet-multinomial not defined |
| ρ = .20 ("correlation") | INCOMPLETE_METHOD_DEFINITION | NL | "correlation calibration" missing [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18] | AM01 uses ρ for paired-difference correlation in DE = 1 + (m−1)ρ [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:267–267]; equivalence to the simulation ρ unverified |
| Δ = −.05 (boundary) or 0 (equality); margin .05 | HISTORICALLY_REPORTED_VALUE | NL | — | two conditions only |
| Dirichlet-multinomial | INCOMPLETE_METHOD_DEFINITION | NL | parameterization | — |
| Test statistics: t, percentile bootstrap, betting, Hoeffding | INCOMPLETE_METHOD_DEFINITION ("formulas and decision rules" missing) | NL | formulas | null/alternative only implied by NI framing |
| Rejection and power table | RECOVERED_SUMMARY; HRS [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:8–13] | values carried forward from AM02 | raw replicate records | no MCSE; no CI |
| Run timestamp 2026-12-13 14:26:19 UTC; "Python/NumPy/SciPy" | HISTORICALLY_REPORTED_VALUE [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:2–2] | NL | dependency versions | — |
| Code, notebook, logs, output hashes | ORIGINAL_SOURCE_NOT_LOCATED [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18]; M-08 [docs/research/external_sources/P4_6_C0_R1/registration/MISSING_ARTIFACT_CROSSWALK.md:32–32] | not in repository, registered package or `scripts/` (§22) | — | — |
| Sample-size approximation "about 498" | HISTORICALLY_REPORTED_VALUE (P4.5-B–C) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:267–267] | NL | approximation formula only | "not validated clustered inference" |

**Per-method recovery.** For every method, the following were NOT_LOCATED:
- the test statistic;
- the rejection rule;
- the random-stream allocation;
- the software versions;
- the raw output.

What can be stated:
- **Null and alternative:** H0 Δ ≤ −δ vs H1 Δ > −δ, by inference from the NI framing [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167]. The "boundary" condition is Δ = −δ.
- **Resampling unit:** the group, for the bootstrap (inferred from "cluster-bootstrap" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:275–275]).
- **Replicates:** 4,000.

The reported values are in §32. The R1-C search coverage is not exhaustive [docs/research/external_sources/P4_6_C0_R1/R1_C/SOURCE_REGISTER.md:16–16].

## 32. Historical simulation interpretation

Reported values (HRS, percent) [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:8–13]:

| Method | Boundary rejection G30 / G60 / G120 | Equality power G30 / G60 / G120 |
|---|---|---|
| Group t | 9.025 / 6.9 / 6.725 | 48.825 / 68.175 / 90.2 |
| Percentile bootstrap | 9.5 / 7.525 / 6.675 | 50.575 / 68.85 / 90.15 |
| Betting | 0 / 0 / .075 | .05 / 6.425 / 48.025 |
| Hoeffding | 0 / 0 / 0 | 0 / 0 / 0 |

**What the records support and do not support:**

| Question | Supported by records? | Basis |
|---|---|---|
| Type I error control established for any method | No | "None establishes a validated procedure" [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:15–15] |
| Anti-conservative t/bootstrap | Suggested at one condition only (rates above a nominal .05 that was never approved) | [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:15–15]; no MCSE reported |
| Conservative betting/Hoeffding | Suggested (zero rejections) | "Do not treat reported zero rejections as proof of zero error" [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:15–15] |
| Power vs number of groups | Monotone pattern reported for one (p_d, ρ, m) | — |
| Dependence sensitivity | No (single ρ) | — |
| Small-sample behaviour below G30 | No (G12 only in the proposed grid) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] | — |
| NI decisions | No | method unvalidated |

**Monte Carlo uncertainty** was not reported per cell.

**Conditions not simulated (no support may be inferred):**
- unequal group sizes;
- variable eligibility;
- missing observations;
- failure-aware latency;
- crossed sessions;
- multiple endpoints;
- configuration selection.

**Covered:** paired binary endpoints and equal sizes only.

**Representativeness:** the simulated population (equal groups of 6 under a Dirichlet-multinomial) has not been shown to represent the proposed construction population. That population has at most 12 components currently (RCL-P2E-01), and its counts are provisional (RCL-P2E-06).

## 33. P4.5-C recovery and future validation options

| Option | Required evidence | Missing inputs | Scientific purpose | Limitations | Required authorization | Relationship to historical results |
|---|---|---|---|---|---|---|
| 1. Exact reproduction | original script/notebook, RNG and stream allocation, generator parameterization, test formulas, environment, raw outputs and hashes [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18] | all of these (M-08) | confirm that the reported numbers are reproducible | impossible unless originals are recovered | recovery from external records (owner permission) + separate execution authorization | identical, if achieved |
| 2. Documented reconstruction | sufficiently complete method definitions | generator, ρ calibration, formulas, conventions | approximate the historical study under a distinct identifier | not equal to reproduction; inherits the historical design's limits | separate identifier, approved specification, authorization [docs/research/external_sources/P4_6_C0_R1/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md:18–18] | comparison only, labelled reconstruction |
| 3. New validation study | approved estimands (AD-07), endpoint definitions (AD-06), dependence structure (§21), predefined acceptance criteria [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] | AD-06, AD-07, STAT decisions | validate candidate methods for the actual design (grid G 12–120, m 3/6/10, p_d .02–.40, ρ 0–.4, margins, unequal sizes, sparse outcomes, case-weighted estimand) | needs the population design (C0.5) first | C0.6 decision + separate execution authorization | supersedes; historical results kept as HRS, not replaced |

**Recommendation for C0.6:**
- Option 1 depends entirely on recovering external records.
- Option 3 is the scientifically relevant path, because the historical design does not cover unequal groups, variable eligibility or the case-weighted estimand.
- Option 2 adds value only if the researcher needs continuity with the reported table.
- No option is performed here.

## 34. Pilot methodology and sample-size dependencies

| Design quantity | Intended evidence source | Pilot dependency | External justification needed | Freeze requirement |
|---|---|---|---|---|
| Eligibility rate (A+B ≈ 70%) | construction feasibility | yes [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:265–265] | — | before held-out |
| Paired disagreement p_d | pilot | yes [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:269–269] | — | validation grid |
| Dependence ρ, DE | pilot | yes | — | — |
| Margins δ | not from favourable pilot outcomes [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:269–269] | no | yes [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:287–287] | before test |
| Thresholds τ | failure budgets and engineering requirements [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:287–287] | no | yes | before test |
| Groups and cases (A/B/C 360/720/1440) | design | yes | — | final size after method validation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:265–269] |
| Pilot size (24–30 groups of 4–6) vs 108 cases / 18 groups | P4.5-B | — | — | conflict (MCB23 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–451]); pilot separate (P2D-GD-04) |
| Resource variability | pilot | yes | — | RES-THR |

Counts are provisional planning targets, not approved sizes (RCL-P2E-06). The 498-case approximation is a planning formula, not validated clustered inference [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:267–267].

## 35. Multiple endpoints and configuration selection

**Endpoint multiplicity:**
- Q, A_use, Q_C, reliability, latency and memory form a conjunction.
- AM02 proposes IUT (p_joint = max p_j) for one predefined all-required claim, and Holm across alternative claims [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169].
- Joint power is required for a joint claim.

**Configuration selection:**
- Calibration-only selection, with a mandatory validity screen, approved thresholds, a resource objective and a deterministic tie-break, all frozen before held-out [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:173–173].
- No eligible candidate gives NO_ELIGIBLE_CONFIGURATION.
- The full frontier is descriptive unless selection-aware inference supports it [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169].
- "Do not promote exploratory cells after held-out inspection."

**Existing support:**
- None for selection.
- The configuration set is frozen in `ExperimentConfig`, but the purpose literal restricts it to software development [src/a01/experiments/runner.py:115–123].

**Concerns:**
- 20 LM configurations × 6 endpoints × several contrasts make a large family.
- Candidate/reference identities, the primary claim and the multiplicity family are pending [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169].
- RC-C11 covers configuration framing.

## 36. Scientific claim boundaries

| Hypothesis | Original claim | Available development evidence | Required scientific evidence | Unsupported conclusion |
|---|---|---|---|---|
| H1 | F satisfies P1–P3 and reduces complexity [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | P3.4/P4.1 preservation checks on fixtures and smoke_v1 (HRT) | declared-population audit; K_F | all-domain preservation |
| H2 | lower least-cost sufficient configuration [docs/research/D04_FORMAL_SPECIFICATION.md:145–145] | none (no models) | thresholds, failure-aware latency, memory, inference | any sufficiency or saving |
| H3 | structure explains variation beyond length [docs/research/D04_FORMAL_SPECIFICATION.md:147–147] | none | identifiable predictors | causal reasoning claims |
| H4 | effects persist under matched controls [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] | P3.7 mocks only: MOCK-FIRST-T0/T1 13/37 vs T2/T3 15/37 delivered selection correct (HRE) [docs/reports/p3_7_verification/16_experiment_development.log:10–18] | model runs | any representation effect (mocks are NOT AI) |
| H5 | conditional future | — | — | not tested [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] |
| H6 | residual language task beyond deterministic [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] | B0 37/37 on smoke_v1 (HRE; development data; template-familiar per RCL-P2E-03) | LM-INTENT and LM comparison at equal cost | that SLMs are needed or unnecessary |

All synthetic results are contract-relative. "A synthetic oracle … cannot validate real maritime safety" [docs/research/D04_FORMAL_SPECIFICATION.md:123–123]. Workstation results do not establish mobile feasibility [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:25–25].

## 37. Minimum justified extension assessment

"Essential" means essential before initial baseline characterization (B0 and the first authorized LM runs). Every item needs separate C0 decisions and implementation authorization. None is authorized here.

| # | Category | Existing component | Exact observed limitation | Evidence | Scientific purpose | Hypothesis | Readiness | Dependency | Candidate scope | Historical compatibility | Authorization | Essential? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X01 | 1 Reuse | `score_run_v11`, `compute_all_v11`, oracle 1.1.0 patterns | none for per-configuration description | §§5, 11, 13 | Q, A_use, Q_C descriptive values | H2, H4, H6 | IND-REV (review) | — | reuse unchanged | none | none beyond C0 confirmation | yes |
| X02 | 1 Reuse | `nearest_rank`, RES00–RES22 | none for finite descriptive latency | §19 | resource description | H2 | RES-THR | — | reuse | none | — | yes |
| X03 | 1 Reuse | preservation module, MET13 | none on fixtures | §8 | H1 audit | H1 | T0-SEM | — | reuse | none | — | yes |
| X04 | 2 Extend | `AttemptIdentity` / run record | no session, block, order, repetition, population | [src/a01/experiments/artifacts.py:41–55] | pairing, dependence | H2, H4 | R1-RUNREC; RC-06 | C0.3 | versioned successor record (B2 RUN-1.2) | frozen 1.0 classes unchanged | C1 package | yes |
| X05 | 2 Extend | `aggregate` | no component, language, partition or population keys | [src/a01/evaluation/metrics.py:451–477] | group-weighted supporting estimates; strata | H2, H4 | STAT | AD-07; C0.6 | add grouping keys in a versioned aggregate | 1.0 aggregate unchanged | C5 | no (descriptive first) |
| X06 | 2 Extend | `evaluate_experiment` | overwrites evaluation outputs | §5 | auditability of re-evaluation | all | INPUT-INTEGRITY | P2E-SD-05 | versioned evaluation identity/output directory | P3.7 layout unchanged | C1/C6 | yes |
| X07 | 2 Extend | `metrics_v11` | MET06 identity unchecked | [src/a01/evaluation/metrics_v11.py:125–137] | consistency | H2 | — | — | add identity check | none | C5 | no |
| X08 | 3 New | — | no STAT-PAIR / per-endpoint eligibility record | §24 | paired estimands | H2, H4, H6 | STAT | AD-07; P2E-SD-02 | STAT-ENDPOINT and STAT-PAIR records only | new | C5 | yes, for paired analysis |
| X09 | 3 New | RES10 | no failure-aware latency | §18 | Definition 10 latency | H2 | RES-THR | AD-06 | one new versioned RES ID after decision | RES10 unchanged | C5 | yes, for any feasibility statement |
| X10 | 3 New | RES30 | no absolute workload memory | §19 | Definition 10 memory | H2 | RES-THR; HW | RC-C10; BACKEND | backend-specific accounting | RES30 unchanged | C2 | yes, for feasibility |
| X11 | 4 Decision | — | estimand weighting | §23 | primary estimand | H2, H4 | STAT | — | decision only | — | C0.6 | yes |
| X12 | 4 Decision | — | thresholds, margins, family, method | §§25, 30, 35 | confirmatory claims | H2 | STAT, RES-THR | validation | decision only | — | C0.6/C0.7 | no (needed before held-out, not baseline) |
| X13 | 5 Verification | — | P4.5-C unvalidated; methods unvalidated | §§31–33 | Type I error and power | H2 | STAT | Option 1/2/3 | simulation study | historical HRS kept | separate execution authorization | no |
| X14 | 5 Verification | verifier vs oracle | same-implementer agreement | [docs/implementation/VERIFIER_PROTOCOL.md:79–79] | independent review | all | IND-REV, UR05 | — | external review | — | review authorization | before scientific claims |
| X15 | 5 Verification | resource instruments | DEV_HOST, non-model only | [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:7–9] | backend characterization | H2 | WARM-WORKER, BACKEND | C2 | measurement study | — | C2 + execution | yes |
| X16 | 6 Defer | CFB-1.1 C1 diagnostic | needs C1 runs | §15 | mechanism diagnostic | supporting | BL13 | C1 design | — | — | later | no |
| X17 | 6 Defer | H3 logistic analysis | identifiability | §28 | mechanism | H3 | CPLX | P2D-DQ-08 | — | — | later | no |
| X18 | 6 Defer | standardized class weights; H5 adaptive comparisons; Pareto inner/outer sets | conditional | §§23, 26 | — | H5, supporting | — | — | — | — | later | no |

## 38. Unresolved discrepancies

**Existing issues traced (not duplicated):**

| Existing ID | P2-E evidence | Status after P2-E |
|---|---|---|
| AD-06 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:364–364] | §18; extended by P2E-ED-01 (RES10 as a third definition) | open |
| AD-07 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:365–365] | §23; B5 neutrality vs AD-07 | open |
| AD-10 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:368–368] | §§31–33: no originals in repository or registered package | open; Option 1 depends on external recovery |
| AD-13 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:371–371] | §24: B5 coverage judged against a digest | open |
| RQ-09 / RQ-10 / RQ-15 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:706–712] | §§25, 30; Q_C/Q mapping (notation) | open |
| RC-C10 / RC-C11 / RC-C12 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1022–1024] | §§19, 35, 28 | open |
| P2C-CD-05 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:998–998]; P2C-CD-10 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1003–1003] | §§28, 17 | open |
| P2D-GD-04 / 06 / 07 / 08 / 09 / 13 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:958–967] | §§20, 16, 7, 28, 13 (reference-defined filtering conditions MET denominators), 34 | open |
| RC-05, RC-06, RC-11, RC-12 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:818–825] | §§5, 20 | open |
| P2D-DQ-04, -08, -11, -13 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:982–991] | §§34, 28, 17, 34 | open |

**New discrepancies:**

| ID | Exact finding | Evidence | Related | Severity and justification | Scientific consequence | Implementation consequence | Researcher decision | C0 |
|---|---|---|---|---|---|---|---|---|
| P2E-ED-01 | Implemented RES10 (finite p95 over all attempts, failures at actual elapsed time) is a third failure-handling definition besides +∞ and capped τ | [src/a01/evaluation/resource_metrics.py:179–187]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | AD-06, MCB21 | High: fast failures can lower p95, so RES10 cannot serve as the latency constraint | a latency feasibility pass could be reported for a failing configuration | new versioned endpoint; RES10 kept | P2E-SD-02 | C0.6 |
| P2E-ED-02 | MET15 median uses `statistics.median` (mean of the middle pair, truncated) over measured runs; RES uses the nearest-rank lower median | [src/a01/evaluation/metrics.py:183–193]; [docs/implementation/RESOURCE_MEASUREMENT_PROTOCOL.md:75–81] | — | Low: historical metric only | inconsistent medians if both are reported | document; prefer RES | — | C0.6 |
| P2E-ED-03 | No session, block, execution-order or repetition identity; scheduling is configuration-major and non-random, while AM02 proposes randomized/counterbalanced blocks | [src/a01/experiments/artifacts.py:41–55]; [src/a01/experiments/runner.py:130–133]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71] | RC-06, RC-11, B6 CR08 | High: configuration is confounded with time and drift; crossed session dependence cannot be modelled | H4 contrasts and paired estimands biased or unanalysable | successor identity + scheduler (B2/B5) | P2E-SD-03 | C0.3 / C0.6 |
| P2E-ED-04 | No paired-difference, tie/improvement/regression, component-group or language aggregation exists; only pooled case-weighted ratios | [src/a01/evaluation/metrics.py:451–477]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20] | AD-07, AD-13, B6 CR12 | Medium: required by any proposed estimand | none yet (descriptive only) | STAT-PAIR + versioned aggregate | AD-07 | C0.6 |
| P2E-ED-05 | `evaluate_experiment` rewrites `evaluation.jsonl` and its manifest with no evaluation-version identity; A010 needed a separate script for versioned rescoring | [src/a01/experiments/runner.py:455–512]; [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:69–69] | RC-05 | Medium: silent replacement of evaluation evidence (SBI) | audit trail weakened | versioned evaluation outputs | P2E-SD-05 | C0.3 |
| P2E-ED-06 | Reliability: only 1 − RES02 is computable; it counts short-circuits as non-failed. Solver completion among invoked attempts and valid terminal delivery have no IDs | [src/a01/evaluation/resource_metrics.py:153–155]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:401–403] | MCB17 | Medium: mandatory feasibility component undefined | τ_E unusable | new IDs after decision | P2E-SD-02 | C0.6 |
| P2E-ED-07 | D04 Definitions 9–10 (continuous Q over cases and ξ; R_unsafe via R_adm; A_use) are mapped by AM02 to binary MET05Cd, "zero observed delivered [contract] violations", MET06d and an undefined Q_C. No coverage metric ID exists | [docs/research/D04_FORMAL_SPECIFICATION.md:105–107]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | RQ-10, RQ-15 | High: defines the H2 outcome | sufficiency meaning differs from D04 | endpoint register amendment | P2E-SD-01, -02 | C0.6 / C0.2 |
| P2E-ED-08 | D04 §11 prescribes Hoeffding/binomial bounds under independence; AM02 rejects independence for related cases and reports zero Hoeffding power | [docs/research/D04_FORMAL_SPECIFICATION.md:137–137]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–161] | AD-03, RQ-09 | Medium: normative text conflicts with the proposed method | D04 calibration bound may be inapplicable | none until amendment | P2E-SD-06 | C0.2 / C0.6 |
| P2E-ED-09 | D04 defines Q(z) as an expectation over decoding randomness ξ; AM02 schedules one attempt per case/configuration under greedy decoding; no repetition identity | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:111–111]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:67–67] | EX12/EX13 | Medium | within-case variance unidentified; deterministic decoding makes ξ degenerate only if reproducibility holds (REPRO-STALL, EX12) | repetition field | P2E-SD-04 | C0.6 |
| P2E-ED-10 | MET06d = MET06Td + MET06Nd is "verify in implementation" but no runtime check exists (MET05 is checked) | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115]; [src/a01/evaluation/metrics_v11.py:125–137]; [tests/unit/evaluation/test_metrics.py:132–145] | MCB15 | Low | — | add check | — | C0.6 |
| P2E-ED-11 | D04 §10.2 lower/upper sensitivity bounds for indeterminate delivered references are not implemented; MET24 counts only | [docs/research/D04_FORMAL_SPECIFICATION.md:131–131]; [docs/implementation/METRIC_REGISTER.md:92–92] | — | Low (R_adm not applicable in SYN) | none in the synthetic track | none unless required | P2E-SD-02 | C0.6 |
| P2E-ED-12 | Historical P3.7 and P4.1-R1 evaluation outputs are identified by hash in logs but stored outside the repository (`<SCRATCH>/p37dev/…`). Only one score artifact is in-repo | [docs/reports/p4_1_r1_verification/10_rescore.log:1–14]; [docs/reports/p4_1_r1_verification/10_rescore.log:48–50] | — | Medium: historical evaluation evidence cannot be re-verified from the repository | HRE only | custody decision | P2E-SD-08 | C0.1 / C0.3 |

## 39. Researcher decision requirements

| ID | Decision | Options (not recommendations unless stated) | Related | Needs experimentation? | C0 |
|---|---|---|---|---|---|
| P2E-SD-01 | Whether sufficiency quality Q credits verifier-generated fallbacks, or requires a solver-attributed component or attribution-stratified reporting | (a) MET05Cd as is; (b) MET05Cd + attribution report; (c) solver-attributed Q | P2E-ED-07; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:117–117] | no | C0.6 |
| P2E-SD-02 | Operational mapping of Definition 10: Q, R_unsafe, A_use, Q_C (metric ID), coverage, reliability endpoint, failure-aware latency definition, indeterminate handling | per §25 | ED-01, -06, -07, -11; AD-06 | no (definitions); thresholds later | C0.6 |
| P2E-SD-03 | Scientific scheduling: session/block structure, order randomization or counterbalancing, session identity | configuration-major (existing) vs blocked randomized [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71] | ED-03; RC-06 | partly (feasibility) | C0.3 / C0.6 |
| P2E-SD-04 | Stochastic repetition policy and D04 Definition 9 interpretation under greedy decoding | single attempt + EX12 reproducibility check; or repeated attempts | ED-09 | yes (EX12) | C0.6 |
| P2E-SD-05 | Evaluation versioning: versioned re-evaluation outputs; versioned grouped aggregation | — | ED-05, ED-04 | no | C0.3 |
| P2E-SD-06 | Scope of a D04 §11 amendment for statistical text (jointly with the AD-03 partition amendment) | amend; or annotate as superseded by the approved protocol | ED-08 | no | C0.2 |
| P2E-SD-07 | Resource objective: scalar C(z) vs Pareto vector; components given unavailable energy | (latency, memory) per AM02; D04 4-vector | §26 | no | C0.6 |
| P2E-SD-08 | Custody of historical evaluation outputs (retain hashes only, or archive into the repository) | — | ED-12 | no | C0.1 |

## 40. Readiness and blocker crosswalk

Statuses are reproduced from the repository register [docs/implementation/PASS_4_READINESS_REGISTER.md:15–53]. Nothing is closed.

| Readiness ID | Original status | P2-E inspection evidence | Outstanding requirement | Dependency | Required authorization |
|---|---|---|---|---|---|
| STAT [docs/implementation/PASS_4_READINESS_REGISTER.md:35–35] | Researcher decision required | §§22, 30–33; descriptive only | method validation, estimand, sizes, multiplicity [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:221–229] | AD-06, AD-07, AD-10 | C0.6 + validation execution |
| BASE [docs/implementation/PASS_4_READINESS_REGISTER.md:36–36] | Researcher decision required | §29; B0 and B0-ORACLE-INTENT separated | strong conventional baselines | P2D-GD-06 | C0.4 |
| RES-THR [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27] | Researcher decision required | §25; `NOT_SET_PASS_4` | thresholds; failure-aware latency; memory definition | ED-01, ED-06 | C0.6 |
| PILOT-AUD [docs/implementation/PASS_4_READINESS_REGISTER.md:34–34] | Blocked (no pilot) | §17 delivery audit exists | pilot delivery audit | PILOT-DEP | pilot authorization |
| POP [docs/implementation/PASS_4_READINESS_REGISTER.md:30–30] | Researcher decision required | §34 | population design | P2D-DQ-04, -12 | C0.5 |
| PART [docs/implementation/PASS_4_READINESS_REGISTER.md:29–29] | Experimental work required | §20 split literal | construction-disjoint partitions | AD-03 | C0.5 |
| CPLX [docs/implementation/PASS_4_READINESS_REGISTER.md:32–32] | Researcher decision required | §28 | identifiable predictors | P2D-DQ-08 | C0.5 / C0.6 |
| IND-REV [docs/implementation/PASS_4_READINESS_REGISTER.md:19–19] | Independent review required | §6 | independent verifier/scoring review | — | review |
| UR10 [docs/implementation/PASS_4_READINESS_REGISTER.md:18–18] | Independent review required | §16 (Malay wording) | linguistic review | P2D-DQ-07 | review |
| UR05 [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15] | open for transformation and verifier steps | §6 | runtime boundary | — | C1 |
| T0-SEM [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17] | Independent review required | §8 | semantic review | — | review |
| PILOT-DEP [docs/implementation/PASS_4_READINESS_REGISTER.md:33–33] | Researcher decision required | §17 simulated delivery | delivery offset semantics | P2D-DQ-11 | C0.3 / C0.5 |
| INPUT-INTEGRITY [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | Experimental work required (P37-D4) | §§3, 5 | input hash verification before execution | P2D-DQ-10 | C1 |
| R1-RUNREC [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | Pass 4 open | §10 | versioned run record | RC-01, RC-02 | C0.3 |
| WARM-WORKER [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | Experimental work required (P37-D5) | §19 | warm reset evidence | RC-11 | C2 |
| REPRO-STALL [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53] | unresolved observation (P37-D8) | §§1, 18 (ED-09 relevance) | diagnosis | — | separate |

## 41. Cross-module research convergence

| # | Package | Related discrepancies | Related decisions | Primary C0 | Critical dependencies | Decidable without experiments | Needs feasibility evidence | Essential for H2 | Supports H1/H3/H4/H6 | Conditional on H5 | Deferrable |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Research problem and claim boundaries | P2E-ED-07; RQ-10 | P2E-SD-01 | C0.2 | D04 amendments | claim wording; Definition 10 mapping | — | yes | all | adaptive claims | real-world claims (excluded) |
| 2 | Governance and amendments | P2E-ED-08; AD-03; AD-13 | P2E-SD-06 | C0.2 | — | amendment scope | — | yes | H1 | — | — |
| 3 | Common execution identity and integrity | P2E-ED-03, -05, -12; RC-05/06 | P2E-SD-03, -05, -08 | C0.3 | R1-RUNREC | identity fields; versioning | scheduling feasibility | yes | H4 | — | — |
| 4 | Deterministic and LM responsibility | AD-12; RC-C02 | — | C0.4 | LM-INTENT spec | role assignment | — | yes (H6 comparator) | H6 | B9c/B9d | OP06 component metric |
| 5 | Model and runtime configuration | RC-C10; RC-11 | P2E-SD-04 | C0.4 / C2 | BACKEND, MODEL | repetition policy | memory accounting; warm reset | yes | H4 | — | BF16, thinking ablations |
| 6 | Population and linguistic validity | P2D-GD-04/06/07/13 | P2D-DQ-04/05/07 | C0.5 | POP, UR10 | allocation rules | construction feasibility | yes | H3, H6 | — | standardized weights |
| 7 | Endpoint semantics and eligibility | P2E-ED-01, -02, -06, -07, -10, -11 | P2E-SD-01, -02 | C0.6 | package 1 | definitions and IDs | — | yes | all | — | MET15 |
| 8 | Statistical estimands and dependence | P2E-ED-04, -09; AD-07; AD-10 | P2E-SD-04 | C0.6 | packages 3, 6 | estimand weighting | p_d, ρ, eligibility (pilot); validation study | yes | H4 | — | H3 modelling |
| 9 | Sufficiency and resource constraints | P2E-ED-01, -06; RC-C10 | P2E-SD-02, -07 | C0.6 | packages 5, 7 | objective form | thresholds (engineering), memory | yes | H6 | adaptive cost accounting | Pareto inner/outer sets |
| 10 | Independent review and authorization | IND-REV, T0-SEM, UR05, UR10 | — | C0.7 | all | review scope | — | yes (before claims) | all | D07 SPATA | — |

## 42. Dependencies for Pass 3 and C0.2–C0.7

**Recommended bounded Pass 3 inspection targets** (subject to separate authorization):
1. Consolidate the P2-A–E discrepancy and decision namespaces into the ten packages of §41, removing overlaps. For example, AD-06 and P2E-ED-01 form one decision, and RC-06 and P2E-ED-03 form one identity decision.
2. Count reconciliation: RCL-P2C-01 (7 vs 9) and RCL-P2E-07 (P2-D ~50 vs ~70 semantic checks).
3. A single crosswalk of D04 Definitions 9–10 to metric IDs, as input to C0.6 (no approval).
4. Readiness-to-package mapping (AM04 vs repository register; B6 BL01–BL16; AD-08).
5. An external-recovery request list for M-08 (P4.5-C) and M-15 (B5 full draft). Recovery needs owner permission.

**Activity dependencies:**
- **C0.2:** D04 amendments (AD-03, P2E-SD-06) and claim boundaries.
- **C0.3:** identity, run record and evaluation versioning (P2E-SD-03, -05, -08).
- **C0.4:** LM-INTENT, strong baselines.
- **C0.5:** population, partitions, complexity.
- **C0.6:** endpoints, estimands, latency, reliability, inference validation plan (P2E-SD-01, -02, -04, -07).
- **C0.7:** freeze after review.

C0.6 depends on C0.5 (population) and C0.3 (identity).

## 43. Acceptance criteria assessment

| Criterion | Result | Basis / limitation |
|---|---|---|
| EV-AC01 Repository and integrity preflight completed | PASS | §3 |
| EV-AC02 Governing evaluation specifications identified | PASS | §4 |
| EV-AC03 Existing evaluation architecture recovered | PASS | §5 |
| EV-AC04 Verification and scientific evaluation distinguished | PASS | §6 |
| EV-AC05 Independent reference semantics recovered | PASS | §7 |
| EV-AC06 Oracle version relationships inspected | PASS | §§7, 10 |
| EV-AC07 P1–P3 evaluation requirements recovered | PASS (limited) | §8; `preservation.py` inspected through its docstring and function index, not line by line; tests by name and assertion count |
| EV-AC08 Existing endpoint and metric inventory established | PASS | §9 |
| EV-AC09 Legacy and corrected scoring semantics distinguished | PASS | §10 |
| EV-AC10 Acceptable-output definitions recovered | PASS | §§7, 11 |
| EV-AC11 Numerical and ordinal outcomes distinguished | PASS | §§11–12 |
| EV-AC12 Utility, regret and loss definitions recovered | PASS | §12 |
| EV-AC13 Metric-specific eligibility and denominators audited | PASS | §13 |
| EV-AC14 Failure, abstention and missingness distinguished | PASS | §14 |
| EV-AC15 Undefined quantities distinguished from zero | PASS | §§12–14 |
| EV-AC16 Counterfactual binding infrastructure inspected | PASS (limited) | §15; `counterfactual.py` by function index and protocol, not line by line |
| EV-AC17 Protected diagnostic boundaries preserved | PASS | §16 |
| EV-AC18 LM-INTENT evaluation requirements assessed | PASS (limited) | §16; no LM-INTENT interface exists (AD-12), so assessed against proposals only |
| EV-AC19 Availability and delivery semantics recovered | PASS | §17 |
| EV-AC20 Infinite versus capped failure-aware latency conflict documented | PASS | §18 |
| EV-AC21 Resource measurement boundaries assessed | PASS (limited) | §19; DEV_HOST non-model evidence only; accelerator and energy unmeasured |
| EV-AC22 Cold and warm measurement limitations retained | PASS | §19 |
| EV-AC23 Pairing and scheduled-unit identities inspected | PASS | §20 |
| EV-AC24 Construction and session dependence distinguished | PASS | §21 |
| EV-AC25 Existing descriptive statistical utilities inventoried | PASS | §22 |
| EV-AC26 Case-weighted and group-weighted quantities distinguished | PASS | §23 |
| EV-AC27 B5 neutral infrastructure coverage assessed | PASS (limited) | §24; against a condensed digest (AD-13; M-15) |
| EV-AC28 Computational sufficiency requirements recovered | PASS | §25 |
| EV-AC29 Resource objectives and Pareto alternatives distinguished | PASS | §26 |
| EV-AC30 H1 and H2 scientific evidence requirements identified | PASS | §27 |
| EV-AC31 H3 identifiability limitations preserved | PASS | §28 |
| EV-AC32 H4 and H6 comparison limitations documented | PASS | §29 |
| EV-AC33 Proposed inferential procedures inspected | PASS (limited) | §30; procedures known only from summaries; formulas NOT_LOCATED |
| EV-AC34 Recoverable P4.5-C evidence inventoried | PASS (limited) | §31; the criterion asks for an inventory of recoverable evidence, not recovery of originals. Absence is a valid finding. The search covered the repository and registered package only. |
| EV-AC35 Historical simulation limitations distinguished from validated results | PASS | §32 |
| EV-AC36 Exact reproduction, reconstruction and new validation distinguished | PASS | §33; no option performed; exact reproduction stated as not currently possible |
| EV-AC37 Pilot and sample-size dependencies documented | PASS | §34 |
| EV-AC38 Multiple-endpoint and configuration-selection concerns identified | PASS | §35 |
| EV-AC39 Scientific claim boundaries preserved | PASS | §36 |
| EV-AC40 Minimum candidate extension and deferral scope identified | PASS | §37 |
| EV-AC41 Overlapping discrepancies and researcher decisions identified | PASS | §§38–39 |
| EV-AC42 Existing readiness statuses preserved | PASS | §40 |
| EV-AC43 Dependencies for Pass 3 and reconciliation documented | PASS | §§41–42 |
| EV-AC44 No unauthorized implementation, analysis, simulation or execution | PASS | §45 |
| EV-AC45 Complete Markdown inspection report created | PASS | this report; 46 sections |

**Totals:** 45 PASS, of which 7 are PASS (limited) (EV-AC07, 16, 18, 21, 27, 33, 34). 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE.

**Why no criterion is BLOCKED:** no EV criterion requires recovery of the P4.5-C originals. EV-AC34–36 require an inventory, a distinction and a classification, and all three are achievable with the originals absent. That absence is recorded as a finding (§31) and in AD-10, not hidden by a PASS. These criteria assess inspection completeness only, not statistical validity or readiness.

## 44. Audit limitations

1. **Read-only and static.** Nothing was executed: no tests, evaluator, oracle, simulation or analysis. Runtime behaviour (for example, the evaluation overwrite, P2E-ED-05) is SBI.
2. **Partial reads.**
   - `preservation.py` (563 lines) was read through its docstring.
   - `counterfactual.py` (337 lines) was read by function index.
   - `t0_semantics.py`, `representation_leakage.py` and `representation_accounting.py` were not re-read; P2-C covered them.
   - D02, D03, `EXPERIMENT_RUNNER_SPECIFICATION.md`, `ARTIFACT_MANIFEST_SPECIFICATION.md` and `COUNTERFACTUAL_BINDING_PROTOCOL.md` (v1.0) were not inspected.
3. **Tests by name only.** Tests were inspected by name and `assert`-line count: 10 files, 109 test functions, 492 assert lines:

   | Test file | Test functions | Assert lines |
   |---|---|---|
   | `tests/unit/evaluation/` (6 files) | 69 | 286 |
   | regression P4.1-R1 | 15 | 82 |
   | preservation | 12 | 60 |
   | experiment runner | 11 | 44 |
   | B0–oracle agreement property | 2 | 20 |

   Assertion content was read only for selected tests.
4. **Schemas.** Five JSON schemas were inspected for top-level properties only: `metric_value`, `resource_metric`, `run_score_v1_1`, `experiment_config` and `execution_artifact`. Two configuration objects were inspected: `ExperimentConfig` and the smoke_v1 manifest structure.
5. **Historical evidence comes from logs.** Historical outputs outside the repository were not accessed (P2E-ED-12).
6. **The P4.5-C search was limited** to the repository and the registered package. No Drive or external search was made in P2-E.
7. **Digests, not originals.** AM01–AM04 are drafts, and B5/B6 are condensed digests. Their requirements are PR, not approved.
8. **Locator verification:**
   - *Mechanical:* every locator was checked by script for file existence and line bounds.
   - *Semantic:* 60 locators were checked by reading the cited lines against the claim: 40 drawn by a seeded random sample, plus 20 targeted high-impact locators. All 60 matched after correction of line offsets found during drafting. The same number is reported in the conversational summary.
   - Historical verification is limited to log contents. No current execution-based verification was made, and scientific validity is not assessed.

## 45. Final Git state and authorization compliance

**Expected and verified after creation** (final verification is described in the conversational response):
- HEAD is unchanged.
- No tracked modification and nothing staged.
- 39 untracked entries: the 38 pre-existing entries plus this report.

**Compliance with the prohibitions:**
- No source code, test, schema, configuration, specification, amendment, statistical protocol, registered source, reference label or existing artifact was modified.
- Nothing was executed: no evaluator, oracle, test, statistical code, simulation, tokenizer or model.
- No results were recomputed and no new estimates were produced. Reading existing aggregate values from logs is the only use of results.
- No margins, thresholds, sample sizes, hypothesis family or analysis method were approved.
- No B5 or SPATA implementation took place, and no readiness item was closed.
- Nothing was staged, committed or pushed.
- P2-E does not proceed to Pass 3.

**Manifest and hash checks:**
- Dataset manifests and the earlier report hashes were re-verified (§3).
- The only scratch files are prompt extracts and report drafts outside the repository.

## 46. Final P2-E disposition

**CONDITIONAL GO**, for proceeding, on separate authorization, to bounded Pass 3 consolidation (§42) and to the C0.6 planning inputs.

**Conditions:**
1. P2E-SD-01–08 and the existing AD-06/AD-07/AD-10 decisions are taken in C0.2–C0.6 before any endpoint, estimand or threshold is frozen.
2. No inferential method is relied on until a validation study (§33, Option 3, or a recovered Option 1) is separately authorized and reviewed.
3. Feasibility statements wait for a failure-aware latency endpoint, absolute memory accounting and approved RES-THR values.

**NO-GO** for confirmatory statistical inference, sufficiency claims or B5/STAT implementation on the current evidence. Descriptive per-configuration evaluation with the existing 1.1 scoring and metrics is technically available, subject to IND-REV.
