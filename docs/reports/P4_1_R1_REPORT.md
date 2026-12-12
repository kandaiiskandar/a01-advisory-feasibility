# P4.1-R1 report: versioned corrections and researcher clarifications (Amendment 010)

**Authority:** "D05 Pass 4.1 Acceptance and P4.1-R1 Correction Authorization" (December 2026).

**Commits (local, not pushed):**
- `ca78988`: code, tests, documents and freeze;
- `bea5249`: a mypy fix in the rescore script;
- the commit that adds this report and the verification logs.

**Recommendation: CONDITIONAL GO** (accept P4.1-R1 as correction evidence; see §7).

This is development evidence only. No model was invoked. No pilot, held-out or new dataset was generated. No human approval is claimed: every review item is NOT_REVIEWED.

## 1. What changed

All changes are new versioned paths. The earlier versions remain the defaults wherever they were defaults, and reproduce historical outputs.

| Finding | Correction | Version identifiers | Main sources |
|---|---|---|---|
| P41-10, P41-03 | Public clause semantics state A003 rules 1–6 (UNKNOWN literal for an unsupported variable; three-valued evaluation; false antecedent gives PASS; definite FAIL gives FAIL) | `A01-REPR-SEMANTICS-0.2`; representation 0.2.0 (`t{0..3}_v0_2.json`) | `representations/semantics.py`, `base.py`, T0/T1/T2 builders; `evaluation/preservation.py`, `representation_leakage.py` read versions from metadata |
| P41-04 | Researcher clarification (D = advisable unscheduled Delays; D empty means ordinary trip usefulness); ordered response rules with explicit precedence | `A01-SOLVER-INSTR-0.2` | `representations/instructions.py` |
| P41-11, P41-13, P41-14 | Reason guide (meaning, statuses, class) for every solver-available code; INPUT_INVALID not offered to the solver; fuel reason explained as a factual comparison | `A01-OUTPUT-INSTR-1.1` | `adapters/prompting.py` |
| P41-19 | MET05S/MET05E/MET05V by three-valued delivery attribution over the MET05d denominator; identity checked; runner evaluation uses 1.1 | `A01-SCORING-1.1`, `A01-METRICS-1.1`; schema `run_score_v1_1` | `evaluation/scoring_v11.py`, `metrics_v11.py`, `experiments/runner.py` |
| P41-21 | MET10 only over FIXED_POINT_UTILITY requests (option A); per-status numerical coverage | `A01-METRICS-1.1` | `evaluation/metrics_v11.py` |
| P41-06 | EVIDENCE_STALE refers only to STALE (EN authorized; MS pending review) | `A01-REASON-1.1`, `A01-RENDER-1.1` (rendering path; not in RUN-1.0 records) | `verification/reason_codes.py`, `rendering.py` |
| P41-05, §8 items | Language-label rule; documentation clarifications for P41-01/02/03/04/08/09/13/14/15/16/17/23/25 | — | Amendment 010 §6, §8 |

**New files:**
- the four v0.2 representation configurations;
- `scoring_v11.py` and `metrics_v11.py`;
- `scripts/run_p4_1_r1_rescore.py`;
- `tests/regression/test_p4_1_r1_corrections.py` (26 tests);
- `schemas/run_score_v1_1.schema.json`;
- the freeze: `HISTORICAL_ARTIFACTS_P3_7.sha256` (62 entries) and `schemas/history/p3_7/` (30 schemas);
- Amendment 010;
- `docs/review/P4_1_R1_FINDINGS_DISPOSITION.md`;
- `docs/review/P4_1_R1_REVIEW_SUPPLEMENT.md`;
- this report and `docs/reports/p4_1_r1_verification/` (11 logs).

**Updated files:**
- schemas, regenerated for the widened config, output-format and run-record enums;
- `schemas/README.md`;
- `scripts/export_schemas.py`;
- `run_representations_development.py` (`--repr-version`, default 0.1);
- `run_experiment_development.py` (reads `score.base`);
- the adapter-import allowlist (`a01.representations.instructions`);
- `test_historical_artifacts.py`;
- the living registers: readiness, decision amendments, traceability log, metric register §8.

**Unchanged:**
- the production evaluator, the oracle and B0;
- the frozen contracts BINDING-1.0, RUN-1.0, DELIVERED-1.0, METRICS-1.0 and SCORING-1.0;
- the V1.0 originals and all historical manifests;
- smoke_v1, the P3.7 outputs and the P4.1 documents.

## 2. Defects reproduced, then shown corrected

### P41-10: public clause semantics

**Reproduced.** The 0.1 statement in SEM-PLAUSIBLE-STATES is unchanged and still contains the sentence "A clause that reads an unsupported variable is UNKNOWN for that candidate." (asserted). Read literally, that sentence predicts UNKNOWN for an SC-SYN-02 clause whose antecedent is false and whose consequent is unsupported.

**Corrected.** The 0.2 text no longer contains that sentence and states the full rules (asserted phrase by phrase). Only SEM-PLAUSIBLE-STATES and SEM-CLAUSES differ from 0.1.

**Boundary table.** These are the 10 cases of `test_a003_clause_boundary_cases_in_production_and_oracle`. Each was hand-derived, then checked through production `evaluate_clause` and through the independent oracle `_clause`. Both agree with every row.

| Clause | Antecedent c1 | Support | Expected | A003 rule |
|---|---|---|---|---|
| b2 ∧ b3 | — | b3 = 0 supported, b2 unsupported | FAIL | 3 (definite FAIL beside an unsupported operand) |
| b2 ∧ b3 | — | b3 = 1 supported, b2 unsupported | UNKNOWN | 3 |
| b2 ∧ b3 | — | none (latent state favourable) | UNKNOWN | 1 (state value never substituted) |
| c1 → b3 | false | b3 unsupported | **PASS** | 4 (false antecedent) |
| c1 → b3 | false | b3 = 0 | PASS | 4 |
| c1 → b3 | true | b3 unsupported | UNKNOWN | 4, negative case |
| c1 → b3 | true | b3 = 0 | FAIL | — |
| c1 → b3 | null | b3 = 1 | PASS | 5 |
| c1 → b3 | null | b3 = 0 | UNKNOWN | 5 |
| c1 → b3 | null | b3 unsupported | UNKNOWN | 5 |

**T0–T3 under v0.2.** Preservation, leakage and determinism hold: 35 smoke cases plus 1 fixture, 0 problems, case hash stable 36/36, T3 retains T2 36/36. The v0.1 rerun is also 0 problems (log 09).

**Payload size.** The v0.2 payloads are longer by the common-block and semantics deltas. Median T0 payload: 15683 → 17333 characters.

### P41-19: MET05S attribution

**Reproduced on a fresh short-circuit attempt.** The attempt is CONTRACT_SHORT_CIRCUIT with SC-EVIDENCE-INSUFFICIENT (test `test_short_circuit_misattribution_is_reproduced_and_corrected`):
- the frozen `delivered_origin` is `SOLVER_PROPOSAL_VERIFIED`;
- 1.0 MET05S = 1/1.

**Corrected.** Under 1.1, MET05S = 0/1, MET05E = 1/1, MET05V = 0/1, and MET05d = 1/1.

**Historical records** (log 10). The 333 finalized P3.7 run1 attempts (attempts SHA-256 `2da144c0…7b31a`, equal to the P3.7 log value) were rescored into separate versioned outputs:
- The 1.0 rescoring reproduces all 333 stored scores exactly (0 mismatches).
- The **12** short-circuit records are all `B0-SC` smoke requests: 6 SC-EVIDENCE-INSUFFICIENT, 3 SC-EVIDENCE-INCONSISTENT and 3 SC-NO-ADMISSIBLE-PLAN. All have frozen origin `SOLVER_PROPOSAL_VERIFIED`, attribution `EXTERNAL_SHORT_CIRCUIT_VERIFIED`, and a correct delivery.
- B0-SC: MET05S 37/37 under 1.0, versus 25/37 under 1.1 with MET05E = 12/37 (MET05d 37/37).
- Every other configuration is unchanged.
- Attribution counts: 232 solver, 12 external, 89 verifier fallback.
- The historical `attempts.jsonl` and `evaluation.jsonl` hashes are unchanged after rescoring.

**Attribution rules** (tests):
- A solver-generated `VERIFIED_FALLBACK` status is `SOLVER_PROPOSAL_VERIFIED`. A verifier fallback after an unparseable or prohibited proposal is `VERIFIER_FALLBACK`.
- On the 4-run population, MET05d 3/4 = MET05S 2/4 + MET05E 0/4 + MET05V 1/4.
- `extend()` refuses a contradictory attribution.
- An empty population leaves every rate undefined.

### P41-21: MET10 population

**Reproduced.** The test population has 4 runs: CAUTION (ORDINAL, loss 0), D05.3 direct (loss 0), restricted to {B} (loss 1) and restricted to {D} (loss of representability).
- Under 1.0, MET10 has sum 1, n = 3, mean 1/3, with 1 excluded. The ORDINAL request contributes 0.

**Corrected.** Under 1.1, MET10 has sum 1, n = 2, mean 1/2, with 2 excluded (ORDINAL and LOSS).
- Coverage by status: DEFINED 2, NOT_APPLICABLE_ORDINAL 1, LOSS_OF_REPRESENTABILITY 1.
- The status order is tested for multiple interpretations, an empty eligible set and undefined utility; no value is invented.

**Historical records** (log 10):
- 5 ORDINAL requests per configuration contributed loss 0 to 1.0 MET10: the 4 single-interpretation smoke cases identified in P4.1 (`A01S-82d64a5ca284`, `A01S-922138473ac4`, `A01S-a973410370e8`, `A01S-cbff2015ae46`) plus `FX-GOVERNANCE-CAUTION-V2`. That is 45 records over 9 configurations.
- Under 1.1 they are `NOT_APPLICABLE_ORDINAL`. The MET10 denominator changes from 22 to 17 per configuration, and the mean stays 0.
- 1.1 coverage per configuration (37 requests): DEFINED 17, NOT_APPLICABLE_EMPTY_ELIGIBLE 12, NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS 3, NOT_APPLICABLE_ORDINAL 5.

## 3. Clarifications verified

**P41-04: PREFERRED with no advisable Delay.**
- **Fixture.** Go trip A is useful. The unscheduled Delay U declares {Delay, DepartureTime} but derives {Delay}, so U is not in C and D = ∅.
- **Oracle.** C = {A}, ORDINAL mode, useful = {A}, not material, acceptable = {ADVISE:A}.
- **B0-oracle-intent** selects ADVISE A.
- **Contrast.** With an admissible U, useful = {U}.
- **Public text.** The 0.2 instructions state the D-empty rule and the precedence sentence. The ambiguity rule (6) precedes the no-useful-plan rule (7). Only the postponement paragraph and the rules differ from 0.1.

**P41-11/13/14: the reason guide.**
- **Codes.** The offered codes are exactly the 1.0 solver list minus INPUT_INVALID. INPUT_INVALID remains in the register. No verifier-reserved code is offered.
- **Register agreement.** Every guide entry's class and statuses equal the register's.
- **Prompts.** The common block (3569 characters, SHA-256 `dc67af03…8678`) is an identical prefix of T0–T3 v0.2. `A01-OUTPUT-INSTR-1.1` (3627 characters, `47ed21d0…eb18`) is the identical suffix. Historical v0.1 prompts still end with the 1.0 output block.
- **Counts and hashes** for all eight prompts are in supplement §A.

**P41-06: EVIDENCE_STALE.**
- **Scope.** Only EVIDENCE_STALE differs between REASON 1.0 and 1.1. The predicate and statuses are unchanged.
- **Rendering.** Render 1.1 gives the authorized EN text and the proposed MS text (pending review). Render 1.0, the default, reproduces the historical text.

**Supplement** (all NOT_REVIEWED):
- Examples 21–22: verifier fallback after a prohibited route-change proposal (EN, MS). The origin, execution-layer attribution and scoring-1.1 attribution are all `VERIFIER_FALLBACK`.
- Examples 23–24: PREFERRED_FUEL_BURDEN VERIFIED (EN, MS).
- `mixed` renders MS then EN for an advisory output and for a fallback.

## 4. Verification (logs in `docs/reports/p4_1_r1_verification/`)

| Log | Check | Result |
|---|---|---|
| 01 | environment (`ca78988`), `uv lock --check`, Python 3.12.16 | OK |
| 02 | **full locked suite, once** (at `ca78988`) | **2882 passed, 1 skipped** (LK10 UNTESTED, as before) in 38.1 s |
| 03 | P4.1-R1 regression module | 26 passed |
| 04 | ruff check, ruff format --check, mypy strict (178 files) | all pass (rerun at `bea5249` after the script-only mypy fix; the first run had found the `attr-defined` error in the new rescore script) |
| 05 | schemas | 31 checked, 0 stale; history p3_1 … p3_7 = 4/4/7/9/12/20/26/30 |
| 06 | integrity | `verify_source_integrity` 28/28; MANIFEST OK; historical manifests 17/13/30/40/55/47/53/62 entries OK; **empty diff vs `2846309`** over the V1.0 originals, earlier manifests, v0.1 configs and every other config, fixtures, schema history p3_1–p3_6, Amendments 001–009, P3 reports/plans/logs, data, reference_oracle, contracts, domain, baselines and the frozen scoring/metrics/run-record modules; **empty diff vs `de47efd`** over the P4.1 audit documents; RUN-1.0, METRICS-1.0 and SCORING-1.0 literals present |
| 07 | smoke_v1 rebuild into a fresh root; in-tree overwrite refused (`--output-root` = repository) | payload hashes match the frozen manifests; refusal exit 1 as expected |
| 08 | production versus oracle contract-layer comparison | 41 cases, 0 discrepancies |
| 09 | representations development v0.1 and v0.2 | 0 problems each |
| 10 | rescoring of P3.7 run1 under 1.0 and 1.1 (rerun at `bea5249`) | 0 reproduction mismatches; outputs in separate `scoring_1_0/` and `scoring_1_1/` (scratch, not committed) |
| 11 | review packet currency; decision values | up to date; 148 NOT_REVIEWED and no other value; supplement 6 NOT_REVIEWED |

The targeted pre-commit set (regression, representations, evaluation, verification, adapters, leakage, runner, schemas, boundaries, history, scaffold) also passed before the commit: 1577 passed, 1 skipped.

## 5. Checks not performed

- **Human review.** None was performed: T0-SEM, UR10, IND-REV, the 0.2 texts, the reason guide and the Malay EVIDENCE_STALE wording.
- **Full suite timing.** The full suite was not rerun after `bea5249`. That commit changes only `scripts/run_p4_1_r1_rescore.py`, which no test imports. Static checks and the rescoring were rerun.
- **Skipped profiles and drivers.** These were not run:
  - the thorough property profile;
  - the mutation harness;
  - `make check-full`;
  - the B0, verification, execution and experiment development drivers.

  The runner's switch to scoring 1.1 is covered by the integration tests `test_experiment_runner.py` and `test_experiment_development.py` in the full suite, and by the rescoring. The Seatbelt-isolated experiment was not re-executed.
- **Rescoring scope.** Only P3.7 run1 was rescored. run2 (a replay of the same schedule) was not.
- **Render 1.1.** It is not wired into run records, because RUN-1.0 fixes the render/reason literals. A versioned run record is needed first (readiness R1-RUNREC).
- **Language labels.** No population-wide language-label audit (P4.3) and no language detection.
- **REPRO-STALL.** The stall was not observed in this phase, and it remains an unresolved, undiagnosed observation.

## 6. Limitations

- **Boundary table.** It exercises single clauses on fixture-style candidates. Whole-population equivalence of production and oracle rests on the existing comparison (41 cases) and property tests, which are unchanged.
- **Clarification text.** The P41-04 public text is a statement of the clarified rule. Whether it is understood as intended is a human-review question (T0-SEM).
- **Historical fields.** They keep their historical meaning: `RunScore.delivered_origin`, 1.0 MET05S and MET10, and `abstraction_loss` for ORDINAL requests (Amendment 010 §12). Interpretations must use the 1.1 outputs.

## 7. Acceptance recommendation

**CONDITIONAL GO.** Accept P4.1-R1 as the correction milestone for P41-10, P41-19 and P41-21, together with the authorized clarifications. The defects are reproduced and then shown corrected, historical artifacts are byte-identical, and the full locked suite passes.

**Conditions** (all remain open in `PASS_4_READINESS_REGISTER.md`):
1. human review of the 0.2 semantics and instructions, the reason guide and the Malay EVIDENCE_STALE wording (T0-SEM, UR10);
2. independent scoring and verifier review of `A01-SCORING-1.1`/`A01-METRICS-1.1` (IND-REV);
3. a versioned run record before experiments rely on render/reason 1.1 (R1-RUNREC).

UR05, INPUT-INTEGRITY, WARM-WORKER, REPRO-STALL, MODEL/BACKEND, the dataset design, the statistical protocol and PILOT-DEP are unchanged.

This is **not** readiness for pilot, held-out or model experiments. No H1–H6 claim is made.

**Stop:** P4.1-R1 ends here. No further phase was started.
