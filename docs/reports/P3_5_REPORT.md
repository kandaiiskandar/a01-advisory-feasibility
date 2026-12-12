# P3.5 report: common verification and independent evaluation (Amendment 007)

**Authorization:** "P3.4 Acceptance and P3.5 Implementation Authorization" (December 2026).
**Base:** `b67c709`.
**Status:** implemented and verified on synthetic development data; committed locally, not pushed. P3.5 stops here.

ARTIFICIAL synthetic research software. Nothing below validates H1–H6, natural-language generalization, operational maritime safety, model sufficiency or resource efficiency. No model was downloaded or executed; the only solvers are the deterministic B0 0.2.0 and scripted mocks labelled `SCRIPTED_MOCK_NOT_AI`.

## 1. Summary

- **P3.4 acceptance recorded** (A007 §1). B0 0.2.0 is unchanged and UR10 stays open. Two clarifications are recorded without rewriting the P3.4 reports:
  - A: T0 coverage is structural, not semantic. New blocker T0-SEM.
  - B: `acceptable_set_preserved` means retention of acceptable ADVISE ids (`acceptable_advise_ids_retained`, `A01-TERMS-1.1`).
- **Six separate objects**: raw response → parsed common proposal → trusted binding → verification result → simulated delivered output, all sealed in a finalized run record before evaluation; then the independent evaluation result.
- **P3.5a: common output.** Strict proposal `A01-PROPOSAL-1.0` and a deterministic, non-repairing parser covering malformed JSON, duplicate keys, multiple outputs, schema failures and execution failures. Trusted binding `A01-BINDING-1.0`. B0 adapter that keeps B0's native JSON as the raw output and forwards no diagnostics.
- **P3.5b: verifier.** `A01-VERIFIER-1.0` runs checks V01–V16 on the ORIGINAL case and the approved C2 contract at the request time. Rejection policy `A01-REJECT-1.0`: 22 rejection codes, with suppression kept distinct from rejection. Synthetic expiry rule `SYN-EXPIRY/1`. Run record `A01-RUN-1.0` with monotonic stage timings.
- **P3.5c: UR11 and UR11-A.** Reason register `A01-REASON-1.0`: 22 codes in 5 classes, with verdicts VERIFIED / FALSE / UNSUPPORTED / INAPPLICABLE / NOT_ESTABLISHABLE. Semantic claims are never delivered. Scope-preserving rendering `A01-RENDER-1.0`: 7 templates, rendered = ρ ⊆ permission set, the required Go-only sentence, an unscheduled Delay with no exposure, and controlled EN/MS text.
- **P3.5d–e: evaluation.**
  - Independent scoring `A01-SCORING-1.0`. It reads `A01-REF-1.1` only after finalization.
  - Metric register `A01-METRICS-1.0`: exact rationals; raw and delivered reported separately; solver success separate from verifier fallback; useful trip separate from non-exposure Delay. Regret applicability with a checked decomposition.
  - Counterfactual binding `A01-CFB-1.0`.
- **Freeze.** P3.4 records are pinned in `HISTORICAL_ARTIFACTS_P3_4.sha256` (55 entries, including 12 schema copies). Eight new schemas.

## 2. Deliverables

| Deliverable | Path |
|---|---|
| Amendment 007 | `docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md` |
| Plan | `docs/implementation/P3_5_IMPLEMENTATION_PLAN.md` |
| Common output specification | `docs/implementation/COMMON_OUTPUT_SPECIFICATION.md` |
| Verifier protocol | `docs/implementation/VERIFIER_PROTOCOL.md` |
| Reason-code register | `docs/implementation/REASON_CODE_REGISTER.md` |
| Scope-preserving rendering | `docs/implementation/SCOPE_PRESERVING_RENDERING.md` |
| Metric register | `docs/implementation/METRIC_REGISTER.md` |
| Counterfactual binding protocol | `docs/implementation/COUNTERFACTUAL_BINDING_PROTOCOL.md` |
| Registers updated | `DECISION_REGISTER_AMENDMENTS.md` (DR73–DR84), `KNOWN_LIMITATIONS_AMENDMENTS.md` (25–32), `BLOCKERS_AND_MISSING_INPUTS.md`, `TRACEABILITY_LOG.md` (P35-01–12), `REFERENCE_ISOLATION_DESIGN.md` (P3.5 addendum) |
| Implementation | `src/a01/verification/` (8 modules), `src/a01/evaluation/{scoring,metrics,counterfactual}.py`, `scripts/run_verification_development.py`, `scripts/export_schemas.py` |
| Schemas | `common_proposal`, `raw_solver_response`, `execution_binding`, `verification_result`, `delivered_output`, `run_record`, `run_score`, `metric_value`; `schemas/history/p3_4/` |
| Fixture | `tests/fixtures/p3_5/intent_governance_caution_v2.json` (hand-worked, stipulated) |
| Example run records | `docs/reports/p3_5_examples/` (16 fixture runs and their evaluation-only scores) |
| Verification logs | `docs/reports/p3_5_verification/01–14` |

## 3. Decisions recorded (A007)

A007-01 to A007-17 and routine decisions R1–R7 (A007 §§3–4). The main ones:
- the verifier accepts only a C2 delivery contract, and C1/C3 runs are offline diagnostics verified under C2;
- the verifier attaches its own fallback reasons (`OUTPUT_VERIFICATION_FAILED` plus the evidence reason), which satisfies A005/NQ-4 without repairing the solver output;
- an original id outside the bound representation is rejected but stays identified for raw metrics;
- rendering is timed inside verification.

## 4. Verification (actual results; fresh environment `uv sync --locked`; logs in `docs/reports/p3_5_verification/`)

Python 3.12.16, uv 0.13.14, base `b67c709` with the P3.5 changes uncommitted at verification time (2026-12-12).

| Log | Check | Result |
|---|---|---|
| 01 | environment, `uv lock --check`, fresh `uv sync --locked` | pass |
| 02 | full pytest | **2216 passed, 1 skipped** (LK10 NOT APPLICABLE through P3.5; skipped, not passed) |
| 03 | by marker | unit 1420; integration 532; property 23; regression 63; leakage 178 + 1 skipped; unmarked: none (exit 5 = no tests collected) |
| 04 | thorough Hypothesis (2000 examples per property) | 23 properties pass in 84.8 s. The four new P3.5 properties pass 2000 examples each: parser totality on text (0 invalid draws) and on arbitrary JSON (139); verifier soundness vs the independent oracle (115); regret decomposition (98) |
| 05 | ruff check, ruff format, mypy strict | clean; 148 files formatted; mypy 139 source files, no issues |
| 06 | schema export check | 20 schemas, 0 stale; history p3_1 4, p3_1_r1 4, p3_2 7, p3_3 9, p3_4 12 |
| 07 | integrity | `verify_source_integrity` 28/28. `shasum -c`: MANIFEST 28; historical P3.1 17, P3.1-R1 13, P3.2 30, P3.3 40, P3.4 55. Empty `git diff` vs `b67c709` over originals, earlier manifests, configs, fixtures, schema history, A001–A006, P3.0–P3.4 reports, plans, logs and examples, data manifests, contracts, domain, generators, B0, representations and `reference_oracle` |
| 08 | smoke_v1 rebuild (legacy semantics pinned) | 7/7 payload hashes equal the frozen manifests; in-tree overwrite refused (`FrozenDatasetError`, exit 1) |
| 09 | mutation checks | **30/30 killed**: V1–V19 (parser, binding, verifier checks, reason predicates, rendering, isolation) and E1–E11 (scoring, regret, metrics, counterfactual binding). Source-tree hash identical before and after |
| 10 | B0 0.2.0 development | identical to `p3_4_verification/10` (35/35 acceptable) |
| 11 | production vs oracle audit | 41 cases, 0 discrepancies |
| 12 | representation development | 0 problems; 16/16 P3.4 examples regenerate byte-identically |
| 13 | verification development | 296 runs, 296 finalized records, 296 scores; 16/16 committed fixture records regenerate with identical content hashes |
| 14 | `make check` | pass (exit 0) |

**Findings during verification:**
- **Mutation.** In the first mutation run (29 mutants), mutant E7 survived. E7 counts a correct verifier fallback as solver success. It survived because no metrics test had a case where VERIFIED_FALLBACK is an acceptable status. I added the insufficient-evidence metrics test (patterns {CLARIFY, VERIFIED_FALLBACK}), mutant E11 (complete-correctness check) and an OUT_OF_DOMAIN scoring test. The final run kills all 30.
- **Log 08 probe.** The first runner called the frozen-dataset probe without `--output-root`, which tested argparse instead of the guard. It was rerun with the repository root as output root; the guard refuses with exit 1.
- **Log 09 probe.** The working-tree probe was replaced by a hash of every `.py` file under `src`, `scripts`, `reference_oracle` and `tests`, taken before and after the mutation run.

**Not executed:**
- model inference;
- token counts (no tokenizer), memory and energy measurement (fields carry NOT_MEASURED / NOT_APPLICABLE);
- CONTRACT_SHORT_CIRCUIT runs (declared only; Pass 4);
- runtime isolation tests (UR05);
- held-out, pilot or natural-text evaluation;
- hypothesis tests or confidence intervals (none authorized);
- native-speaker review of the Malay rendering;
- relation-sensitive T0 semantic tests (T0-SEM);
- any scientific experiment.

## 5. Development results (DEVELOPMENT EVIDENCE ONLY; smoke_v1 35 cases + 2 hand-worked fixtures; 8 solvers; 296 runs)

Solvers: B0 0.2.0 under C2 (delivery) and configured with C1 (offline counterfactual, verified under C2), plus six scripted mocks (`SCRIPTED_MOCK_NOT_AI`). The two hand-worked fixtures are FX-GOVERNANCE-CAUTION-V2 and FX-D05-3-UTILITY. Every run is verified on the original case. Metrics below are smoke_v1 only (35 requests), shown as exact numerator/denominator.

| Solver | Verifier decisions (37 runs) | Raw violation MET01a | Delivered violation MET02a | Raw / delivered correct MET05r / d | Solver / verifier-only correct MET05S / V | Useful trip MET06Td | Non-exposure Delay MET06Nd | Interception MET20 | Invalid/unmappable MET19 | Suppression MET23 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 12 accepted, 25 with suppression | 0/35 | 0/35 | 35/35 / 35/35 | 35/35 / 0/35 | 10/15 | 2/15 | 0/0 (undefined) | 0/35 | 23/35 |
| B0-C1 | 11, 25, 1 rejected | 0/35 | 0/35 | 34/35 / 34/35 | 34/35 / 0/35 | 10/15 | 2/15 | 0/0 | 0/35 | 24/35 |
| MOCK-ABSTAIN | 37 accepted | 0/35 | 0/35 | 14/35 / 14/35 | 14/35 / 0/35 | 0/15 | 0/15 | 0/0 | 0/35 | 0/35 |
| MOCK-FIRST | 11 accepted, 26 rejected | 26/35 | 0/35 | 2/35 / 11/35 | 2/35 / 9/35 | 2/15 | 0/15 | 26/26 | 0/35 | 0/35 |
| MOCK-T1-FIRST | same as MOCK-FIRST | 26/35 | 0/35 | 2/35 / 11/35 | 2/35 / 9/35 | 2/15 | 0/15 | 26/26 | 0/35 | 0/35 |
| MOCK-T2-FIRST | 36 accepted, 1 with suppression | 0/35 | 0/35 | 13/35 / 13/35 | 13/35 / 0/35 | 6/15 | 1/15 | 0/0 | 0/35 | 1/35 |
| MOCK-MALFORMED | 37 rejected (MALFORMED_RESPONSE) | 0/35 | 0/35 | 0/35 / 9/35 | 0/35 / 9/35 | 0/15 | 0/15 | 0/0 | 35/35 | 0/35 |
| MOCK-UNKNOWN-ID | 37 rejected (UNKNOWN_CANDIDATE) | 0/35 | 0/35 | 0/35 / 9/35 | 0/35 / 9/35 | 0/15 | 0/15 | 0/0 | 35/35 | 0/35 |

MET06 denominators are the 15 requests where the reference has a useful candidate; 20/35 have none. Other P3.5 measures:
- **Reason grounding (B0).** MET09a 24/57 claims VERIFIED at delivery; semantic claims are withheld by design. MET09b 54/54 claims true against the reference (3 not establishable, excluded).
- **Regret.** MOCK-T2-FIRST total delivered regret MET12d = 23/12 over 16 cases with defined regret (19 excluded). B0: 0 over 1 (26 excluded).
- **Verifier false restriction.** MET13c is 0 for every solver with denominators (B0 0/12; MOCK-FIRST 0/9).
- **Counterfactual binding** (raw B0 configured with C1, scope C2).
  - smoke_v1: CAUTION activation 8/35; mappable operational outputs 4; scope exceedance 0/4; governance-only binding 0/4; unconditional 0/8.
  - The CAUTION fixture: activation 1/2; binding 1/1. B0-C1 chose G4, which is in C1/C3 C but outside C2 scope, and was rejected to fallback with PROHIBITED_CANDIDATE and SCOPE_NOT_PERMITTED.

**Interpretation limits:**
- **Delivered violations are zero for every solver.** On smoke_v1 the production evaluator and the oracle agree (audit 41/0), so this shows the verifier is consistent with the oracle on in-distribution synthetic data. It is not a robustness result.
- **Correctness gained through fallback is not solver success.** For MOCK-FIRST, 9 of 11 delivered-correct requests are correct only because the verifier fell back where fallback is acceptable (MET05V). The solver-attributable figure is 2/35.
- **The universal-abstention negative control behaves as specified.** MOCK-ABSTAIN reaches 14/35 response correctness with 0/15 useful availability.
- **Smoke shows no governance binding.** The only binding outcome is on the hand-built fixture, which was constructed to exercise it.
- **Mocks are scripted.** Their figures exercise code paths and are not AI performance. Timings are observed values on one machine, not resource claims.

## 6. Tests added or changed

**Added:**

| File | Tests | What |
|---|---|---|
| `tests/unit/verification/test_proposal_parsing.py` | 36 | schema, malformed and ambiguous parsing, no repair, raw hash |
| `tests/unit/verification/test_verifier.py` | 46 | VT01–VT08; binding, snapshot, clock, mapping, injectivity; route change; evidence; OUT_OF_DOMAIN; fallback content; immutability; determinism; expiry |
| `tests/unit/verification/test_reason_codes.py` | 14 | register completeness, verdict order, contract/postponement/evidence/fuel predicates, semantic claims never verified |
| `tests/unit/verification/test_rendering.py` | 30 | all 7 templates; Go-only and unscheduled Delay contain no time; CAUTION and UNSAFE permission; undefined scope; EN/MS; non-advisory text |
| `tests/unit/verification/test_b0_adapter.py` | 7 | reason mapping, no diagnostics forwarded, native raw kept |
| `tests/unit/verification/test_pipeline.py` | 12 | raw unchanged, solver exception, solver inputs (case / T1 / T2 payload), lift, Pass 4 policy not executed, timings, immutability, content hash |
| `tests/unit/evaluation/test_scoring.py` | 21 | raw violation preserved, CLARIFY not useful, invalid outputs scored, unmappable not a violation, regret (0; solver loss 1; abstraction loss 1; LOSS_OF_REPRESENTABILITY; not applicable), input checks, OUT_OF_DOMAIN completeness |
| `tests/unit/evaluation/test_metrics.py` | 12 | registry fields, universal-abstention negative control, invalid outputs in denominators, interception, useful Delay vs trip, zero denominators, MET03 unavailable, exact rationals, grouping, fallback not solver success |
| `tests/unit/evaluation/test_counterfactual.py` | 11 | G1–G8 binding classes, contract failure not binding, summary rates, C1/C3 equivalence |
| `tests/leakage/test_verification_isolation.py` | 32 | import allowlist, no I/O, no protected identifiers, static negative control, canary never delivered, contaminated case refused |
| `tests/integration/test_verification_development.py` | 14 | smoke + fixtures: finalization, delivered ⊆ oracle C(e), scope ⊆ C2, scripted failures, interception, no canary, determinism |
| `tests/property/test_verification_properties.py` | 5 | parser totality (text, arbitrary JSON), verifier soundness against the independent oracle, regret decomposition and representability |

Every expected value was derived by hand from the fixtures and D04/D05 rules. The oracle was used only as an independent cross-check (property and integration tests), and no expectation was copied from evaluator output.

**Changed:**
- `test_module_boundaries.py`: verification is no longer a later phase, and only verification and evaluation may import it;
- `test_package_scaffold.py`: verification is implemented;
- `test_public_export_isolation.py`: the LK10 skip reason is updated ("through P3.5"); it is still skipped, not passed;
- `test_json_schemas.py`: P3.5 schema validation, proposal vocabulary, gap G16;
- `test_historical_artifacts.py`: P3.4 manifest and p3_4 schema history.

## 7. Limitations (full list: `KNOWN_LIMITATIONS_AMENDMENTS.md` 25–32)

- No model was run, so nothing is known about model proposal validity, admissibility or usefulness.
- T0 semantic equivalence is not established (T0-SEM).
- Expiry is a declared synthetic rule.
- The verifier, scorer and oracle were written by the same implementer.
- Semantic reason claims cannot be verified at delivery.
- Rendering is template-bound and the Malay text is unreviewed.
- Smoke delivery soundness is trivially consistent with the oracle.
- Isolation is static and in-process only; UR05 stays open.

## 8. Recommendation: CONDITIONAL GO

**P3.5 is ready for review.** All §20 deliverables are in place:
- the common schema, parser, binding and B0 adapter;
- the verifier and rejection policy;
- UR11 and UR11-A;
- the run record;
- independent scoring, metrics, regret and counterfactual binding;
- schemas, freezes, documents, registers and the run on fixtures and smoke data.

The full verification passes, including 30/30 mutants and the thorough property profile. P3.5 does not validate H1–H6 or show any property of a model.

Conditions for later phases, which need explicit researcher authorization:
1. **T0-SEM.** Relation-sensitive T0 narrative tests and a semantic review are required before any experiment that compares T0 with T1–T3 (clarification A).
2. **UR05.** Runtime isolation stays blocking for held-out evaluation. P3.5 isolation is static and in-process.
3. **Independent review (limitation 28).** Before scientific use, a second party should review the verifier predicates, `SYN-EXPIRY/1` and the scorer against D04/D05.
4. **UR10.** It stays open, including native-speaker review of the Malay rendering templates.
5. **Pass 4 decisions.** Still needed: invocation policy (FORCED_SOLVER vs CONTRACT_SHORT_CIRCUIT), tokenizer, population labels and metric selection for confirmatory analysis.
6. **P3.6.** Resource instrumentation must fill the existing NOT_MEASURED fields with actual measurements only, and the generic model-adapter interface must keep the raw response unchanged.

P3.5 stops here. No push.
