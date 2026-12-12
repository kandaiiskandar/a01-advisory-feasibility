# D05 Pass 4.1 — Source audit report

**Scope.** This audit covers the 28 consolidated findings (P41-01 to P41-28) from the AI-assisted technical pre-review, under work items C01–C05. It is **not** human or independent review: every human-review decision stays NOT_REVIEWED. No H1–H6 claim is made.

**Baseline.** Accepted commit `2846309`, documentation checkpoint `bebec6a`.

**Status: CONDITIONAL GO.** The audit and review evidence are complete. Three confirmed defects and several wording inconsistencies need researcher decisions before Pass 4 relies on the affected texts and metrics. **No correction was implemented.**

## 1. Deliverables

| File | Content |
|---|---|
| `docs/review/P4_1_CONSOLIDATED_FINDINGS.md` | All 28 findings, each with authoritative source, actual behaviour, classification, evidence, proposed correction, required approval and remaining limitation |
| `docs/review/P4_1_SOURCE_AUDIT_REPORT.md` | This report |
| `docs/review/P4_1_COMPLETE_PROMPT_EXAMPLES.md` | Complete pre-chat-template T0–T3 prompts for `FX-GOVERNANCE-CAUTION-V2`, plus a content review table |
| `docs/review/P4_1_BILINGUAL_DELIVERY_EXAMPLES.md` | 20 delivered outputs (7 advisory and 3 non-advisory templates, each in EN and MS) and the Malay wording table |
| `docs/implementation/PASS_4_READINESS_REGISTER.md` | P4.1 addendum appended (new open items; nothing closed) |

## 2. Confirmed defects (proposed corrections; none applied)

| Finding | Defect | Impact now | Proposed versioned correction | Approval |
|---|---|---|---|---|
| P41-10 (with P41-03) | Public SEM-PLAUSIBLE-STATES ("A clause that reads an unsupported variable is UNKNOWN") misstates approved A003 rules 4–5. A T0/T1 solver following it can under-admit, for example on an SC-SYN-02 clause with a false antecedent. | No development result is affected: 0 smoke_v1 clause evaluations read an unsupported variable. Production and oracle are correct. | `A01-REPR-SEMANTICS-0.2` wording (findings §P41-10), new T0–T3 versions and prompt hashes; frozen P3.4 outputs kept | Researcher; human review |
| P41-19 | MET05S counts external short-circuit deliveries as solver-attributable. The frozen `DeliveredOutput.origin` labels them `SOLVER_PROPOSAL_VERIFIED`, and scoring reads that field instead of `delivery_attribution`. | Latent: no MET05S aggregate has been computed. The P3.7 development per-attempt scores carry the mislabel for 12 short-circuit attempts. | `A01-SCORING-1.1`/`METRICS-1.1`: three exclusive categories MET05S/MET05E/MET05V over one denominator. Until then, do not compute MET05S on short-circuit configurations. | Researcher |
| P41-21 (MET10) | MET10's registered population is "fixed-point requests", but the scorer does not filter by utility mode, so ORDINAL-mode requests contribute. | 4 smoke_v1 ORDINAL cases meet the code condition (oracle quantities). For T0/T1 the value is 0. | `A01-METRICS-1.1`: restrict to FIXED_POINT_UTILITY, or amend the population and stratify by mode | Researcher |

## 3. Documentation inconsistencies and decisions needed

**Documentation inconsistencies (wording only; the implementation is consistent with the approved semantics unless noted):**
- P41-01 (R-QNT-01), P41-02 (R-QNT-05) and P41-03 (R-MIS-03) in the review register;
- P41-04: the public postponement text versus oracle 1.1.0 and B0 when no Delay is advisable. This one **also needs a semantic confirmation**: does A005's "no Delay admitted → ordinary usefulness" apply to PREFERRED?
- P41-06: the EVIDENCE_STALE meaning and wording;
- P41-08: the MET07 name;
- P41-25: the per-case CFB field name and the CFB-1.0 prose.

**Researcher decisions:**
- P41-04 (above);
- P41-05: language-label mismatch in the governance fixture, and the labelling rule for future data;
- P41-11: whether to give reason-code meanings in the prompt;
- P41-13: whether to keep offering INPUT_INVALID to the solver;
- P41-15: accept the limitation that clarification usefulness is not measured;
- the corrections in §2.

**Human review:**
- P41-07: Malay wording (7 strings tabulated);
- P41-14: fuel code name;
- P41-16: RETURN_TIME attributed to Duration;
- P41-17: ABSTAIN "neither" parity;
- P41-18: all 20 examples;
- P41-11: prompts.

**Deferred to the experimental protocol:** P41-09 reporting, P41-12, P41-19 (new metric), P41-20, P41-21 coverage breakdown, P41-23 reporting, P41-24, P41-26, P41-27 and P41-28.

## 4. Checks performed

All checks were run on the development environment (Python 3.12.16, uv `--locked`) at `bebec6a`. Scratch scripts were kept outside the repository. One scratch test was copied into `tests/` for a single run and deleted immediately; `git status` was clean afterwards.

1. **Source inspection:**
   - production: `contracts/{admissibility,validity,uncertainty,governance}.py`, `representations/{semantics,instructions}.py`, `baselines/ranking.py`, `verification/{rendering,reason_codes,verifier,binding,pipeline,execution}.py`, `evaluation/{metrics,scoring,counterfactual,resource_metrics,delivery_eligibility}.py`, `experiments/runner.py`, `adapters/prompting.py`;
   - oracle: `reference_oracle/{contract_reference,preference_reference,outputs}.py`;
   - specifications: A003, A005, A008 R8-03, `METRIC_REGISTER.md`, CFB-1.0 and CFB-1.1.
2. **Existing targeted tests:**
   - C01 selection (`-k "rule1 … rule6 or strong_kleene or vacuous or empty_conjunction or a005 or postponement"`): **177 passed**;
   - evaluation selection (`tests/unit/evaluation -k "zero or undefined or regret or MET10 or abstraction or unmappable or met19"`): **13 passed**.
3. **smoke_v1 clause scan (production evaluator):** 0 clause evaluations read an unsupported variable. No smoke case has POSTPONEMENT_PREFERRED.
4. **smoke_v1 MET10 population (oracle):**
   - FIXED_POINT: 16 single-interpretation cases with eligible trips, 12 single without, 3 with multiple interpretations;
   - **ORDINAL: 4** single-interpretation cases with eligible trips and a defined optimum.
5. **Short-circuit origin (scratch test through `tests.integration.test_execution_attempts` helpers):** `delivery_attribution` is EXTERNAL_SHORT_CIRCUIT_VERIFIED, but the frozen and the projected `delivered.origin` are both SOLVER_PROPOSAL_VERIFIED.
6. **Bilingual delivery:** 20 scripted runs through `execute_run`. All delivered the intended template. The return-time identity holds in all 6 examples that carry a duration.
7. **Prompt export:** 4 prompts. Common and output blocks are byte-identical across them, and the leakage string scan was clean (one case).

## 5. Checks not performed

- The full regression suite, mutation testing and bundle verification were not run. Production code is unchanged, so the accepted P3.7 evidence still applies.
- The production–oracle audit was not rerun; I relied on the accepted P3.7 result of 41 cases and 0 discrepancies.
- The scorer was not executed end to end for MET10. That finding rests on code reading plus the oracle-derived population.
- No population-wide leakage or preservation audit was done (P41-12), and smoke_v1 language labels were not audited.
- No test exercises PREFERRED postponement without an advisable Delay; the divergence was established by reading the code.
- No language model, chat template or tokenizer was used. No pilot or held-out data was generated, and no experiment was run.
- No human, Malay-language or independent review took place.

## 6. Constraints honoured

The following are unchanged:
- production code;
- frozen schemas and representations;
- datasets and historical manifests;
- the 28 V1.0 originals;
- the A01-BINDING-1.0, RUN-1.0, DELIVERED-1.0 and METRICS-1.0 contracts;
- the renderer and its Malay wording.

No approved semantics were modified. Nothing was pushed.
