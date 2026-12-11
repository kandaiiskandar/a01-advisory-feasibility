# P3.1-R1 report: semantic scope resolution and contract freeze

**Date:** 11 December 2026.
**Phase:** P3.1-R1 only, authorized by "P3.1-R1 — Research Decisions and Final Implementation Authorization".
**Base commit:** `852e795` (P3.1).
**Decisions:** Amendment 002 (A002) and Amendment 003 (A003).

All values are ARTIFICIAL synthetic values. Nothing here is a maritime rule, threshold or operational advice. "Delivery" means simulated offline delivery only.

**Not done, as instructed:**
- no P3.2 work (dataset generation, partitioning);
- no independent oracle, B0 or T0–T3;
- no language-model download or use;
- no experiments and no SPATA;
- the semantic scope was not derived by an LLM;
- CAUTION permissions were not expanded;
- no regression fixture was preserved by weakening enforcement;
- nothing was pushed.

## 1. Implementation summary

| Area | What changed |
|---|---|
| Reference trip | New required `ReferenceTrip` (`A01-REFTRIP-1.0`) in case schema `A01-1.2`. Fields: departure/return, integer `duration_seconds` equal to the actual elapsed time, operating area, vessel, and an immutable abstract `route_signature`. It must depart at or after the request, lie inside the horizon, and match the operational context. |
| Structured advice | `CandidatePlan` = declared types + `advice` (`GoAdvice` / `DelayAdvice`, discriminated on `directive`) + `trip` (`CandidateTrip`, or none for an unscheduled Delay). Internal contradictions are schema errors (OD-5). |
| Semantic scope | `SCOPE-DERIVE/1` (`src/a01/contracts/semantic_scope.py`) derives ρ from advice and trip only, never from the declaration, then requires declared = derived. An area, vessel or route change, or a non-postponing scheduled Delay, leaves ρ undefined. |
| Route (R-B) | The candidate route signature is derived from its exposure segments (time order, consecutive repeats collapsed). Any change yields `ROUTE_CHANGE_OUT_OF_SCOPE`, and the candidate is never admitted under any policy, C0 included. |
| Unscheduled Delay (U-a, E-a) | As = As_trip ∪ As_noexp. The Delay is admitted only with V = VALID and an explicitly supporting contract (`non_exposure_advice`). Its exposure assessment is `NOT_APPLICABLE_NO_EXPOSURE`, with `contract_result = null`, never PASS. |
| Contract `SC-SYN-COMPOSE/2` 2.0.0 | New named fields: `scope_derivation_rule`, `evidence_consistency_policy` (`STRICT_ALL_EVIDENCE_CONSISTENCY`), `non_exposure_advice`, and disjoint `condition_attribute_ids` / `selector_attribute_ids`. New bounded `CANDIDATE_ATTRIBUTE` selector. The registry supports only `/2`. |
| Results | Each assessment records advice kind, exposure assessment, declared and derived ρ, missing and extra types, route signature and declaration consistency. Each evaluation reports As_trip, As_noexp and As, and echoes every policy and version. |
| Fixtures | Five versioned v2 fixtures plus admin in `tests/fixtures/p3_1_r1/`. Expectations are re-derived by hand. P3.1 fixtures are unchanged. |
| Historical records | `schemas/history/p3_1/` (byte-identical to `852e795`). `HISTORICAL_ARTIFACTS.sha256` pins 17 frozen records, checked by a test. |
| DR20 | `ARTIFACT_POLICY.md` and `.gitignore` rules only; ignore rules are explicitly not isolation. |

## 2. Decisions applied

The full text is in `docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md`.

| Decision | Applied as |
|---|---|
| OD-1 U-a | `_in_as_noexp`. P-05 guard only in `_exposure_contract`, which handles exposure-authorizing candidates. |
| OD-2 E-a | `_decide`: BLOCKED_BY_EVIDENCE first; As_noexp is `null` if V ≠ VALID. |
| OD-3 | Design record only. `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` is reserved and **not** added to the internal vocabulary. |
| OD-4 R-B | `ReferenceTrip.route_signature`, `route_signature_of`, `ROUTE_CHANGE_OUT_OF_SCOPE`, `CANDIDATE_ATTRIBUTE` selector. A self-declared route is rejected as an extra input. |
| OD-5 | Mismatch → EXCLUDED with explicit missing and extra types, under every policy. Contradictory advice → `ValidationError`. |
| OD-6 / OD-7 / OD-8 | Strict postponement; Delay only from the directive; reference-trip validators. |
| OD-9 | Not expanded. Under C2 CAUTION only R01-type GO and unscheduled Delay are permitted (verified in fixtures). |
| P-02, P-06, P-07, P-08, P-12, P-13 | Register updated. The P-06 claim is corrected to soundness only, with the `p ∨ ¬p` counterexample as a test. |
| §8 six requirements | `test_rule1_*`…`test_rule6_*` (positive and negative), property P10, revised P6. |

**Routine software choices** (A003, "Routine software choices"):
- route canonical form;
- unscheduled Delay still declares contract attributes;
- As stays contract-only (C = As ∩ P);
- P3.1 decision precedence kept;
- integer-second durations;
- historical schema copies.

**New research questions** (not decided, not blocking):
- **NQ-1:** time reallocation along an unchanged route signature is currently *not* a route change.
- **NQ-2:** P3.2 CAUTION family composition when Delay is supported.

## 3. Files

**New:**
- `src/a01/contracts/semantic_scope.py`;
- `configs/contracts/sc_syn_fixture_v2.json`;
- `tests/fixtures/p3_1_r1/` (6 files);
- `schemas/history/p3_1/` (4);
- tests:
  - `tests/unit/contracts/test_semantic_scope.py`;
  - `tests/unit/domain/test_reference_trip_and_advice_schema.py`;
  - `tests/integration/test_historical_artifacts.py`;
- implementation docs:
  - `docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md`;
  - `amendments/AMENDMENT_003_CONTRACT_FREEZE.md`;
  - `P3_1_PROPOSAL_REGISTER.md`;
  - `P3_1_R1_IMPLEMENTATION_PLAN.md`;
  - `history/*.reviewed.md` (the two planning documents as reviewed);
  - `ARTIFACT_POLICY.md`;
  - `HISTORICAL_ARTIFACTS.sha256`;
- reports:
  - `docs/reports/P3_1_R1_REPORT.md`;
  - `docs/reports/p3_1_r1_verification/` (logs and the mutation script).

**Modified:**
- `src/a01/domain/{enums,candidate,case,contract,__init__}.py`;
- `src/a01/contracts/{admissibility,registry,results,uncertainty,__init__}.py`;
- `schemas/{case,contract,contract_evaluation}.schema.json` (regenerated) and `schemas/README.md`;
- `tests/a01_testkit.py`;
- all P3.1 contract and domain unit tests, `test_json_schemas.py`, the regression and property tests (migrated; see §5);
- `.gitignore`;
- `docs/implementation/{DECISION_REGISTER_AMENDMENTS,TRACEABILITY_LOG,BLOCKERS_AND_MISSING_INPUTS}.md` (append-only).

**Unchanged (verified):**
- the 28 V1.0 originals and `MANIFEST.sha256`;
- the P3.1 fixtures, the v1 contract, the P3.0/P3.1 reports, Amendment 001 and the P3.1 plan.

## 4. Semantics as implemented

- **Scope:** ρ = {directive type}.
  - It gains DepartureTime iff there is an explicit departure operation or a different departure instant.
  - It gains Duration iff there is an explicit duration or a different elapsed time.
  - It is undefined on an area, vessel or route change, or a non-postponing scheduled Delay.
  - declaration_consistent ⇔ ρ defined ∧ ρ_declared = ρ (set equality).
- **P(G, e)** = {a : declaration_consistent(a) ∧ ρ(a) ⊆ scope(policy, G)}.
- **As_trip** = exposure candidates whose robust contract PASSes (every applicable clause in every state of X_a, at least one SC-SYN-01, full coverage) and that lie inside the horizon.
- **As_noexp** = unscheduled Delays when V = VALID and the contract supports them.
- **As** = As_trip ∪ As_noexp; **C** = As ∩ P.
- **Decision precedence** (unchanged):
  1. BLOCKED_BY_EVIDENCE;
  2. EXCLUDED (definite exclusions);
  3. UNSUPPORTED (UNKNOWN, area out of domain, area/vessel/route change);
  4. ADMISSIBLE.

  All reasons are always listed.
- **Strong Kleene:** a definite PASS is sound under compatible completions. It is not complete: `p ∨ ¬p` is UNKNOWN for p UNKNOWN.

## 5. Actual commands and results

Run in a **fresh** uv environment (`UV_PROJECT_ENVIRONMENT` in a scratch directory; uv 0.13.14; CPython 3.12.16). Logs are in `docs/reports/p3_1_r1_verification/`.

| Command | Result |
|---|---|
| `uv lock --check` | OK, 28 packages |
| `uv sync --locked` (fresh env) | exit 0 |
| `uv run --locked pytest` | **621 passed**, 0 failed |
| by marker | unit 480, integration 121, property 12, regression 8, leakage 0 (none in scope; unchanged from P3.1) |
| `pytest -m property --hypothesis-profile=a01-thorough` | 12 passed, 2000 examples each |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 61 files already formatted |
| `mypy` (strict) | Success: no issues in 52 source files |
| `scripts/export_schemas.py --check` | 4 schemas checked, 0 stale |
| `scripts/verify_source_integrity.py` | 28 entries, 28 passed |
| `shasum -a 256 -c MANIFEST.sha256` | 28 OK; `git diff 852e795` on the manifest and its paths is empty |
| `shasum -a 256 -c docs/implementation/HISTORICAL_ARTIFACTS.sha256` | 17 OK |
| `make check` | exit 0 |

**Per-file counts:**

| Test file | Tests |
|---|---|
| `test_semantic_scope` | 76 |
| `test_governance` | 54 |
| `test_binding` | 15 |
| `test_admissibility` | 71 |
| `test_validity` | 25 |
| `test_uncertainty` | 6 |
| `test_reference_trip_and_advice_schema` | 39 |
| `test_case_schema` | 53 |
| `test_contract_schema` | 38 |
| `test_immutability` | 46 |
| `test_administration_schema` | 10 |
| `test_json_schemas` | 36 |
| `test_historical_artifacts` | 19 |
| `test_module_boundaries` | 56 |
| regression | 8 |

**Property tests (Hypothesis event statistics, thorough profile):**
- **P6 (adversarial generator)** admits a GO in only 0.63% of examples; 20.4% admit an unscheduled Delay. P6b was therefore added on admissible-leaning cases, where 15.0% of examples admit a GO and 7.0% a scheduled Delay.
- **P9:** 81.8% of examples contain a mismatched relabelling, and 51.1% an undefined scope.
- **P10:** unsupported SC-SYN-01 → UNKNOWN in 45.0%; unsupported SC-SYN-02 → UNKNOWN in 27.3% and PASS (false antecedent) in 27.1%.
- **Discards:** `assume()` rejection reaches 21–28% in P1, P5 and P8, where it restricts to V = VALID. That is acceptable, but it is reported here.

**Property revisions:**

| Property | Status |
|---|---|
| P1 monotonicity | Retained; also checks As_noexp is constant in X |
| P2 nesting | Revised: derived scope; every admitted candidate is consistent under every policy |
| P3, P4 (now also As_noexp = null), P7, P8 | Retained |
| P5 (X ⊆ X_a) | Revised: exposure candidates only |
| P6 soundness | Revised: separate branches for exposure and non-exposure |
| P9, P10 | New |
| P6b | New (non-vacuity) |

**Mutation checks** (`09_mutation_checks.py`). Each mutation was run against the full suite, then the file was restored and SHA-256-verified (all restored):

| # | Mutation | Result |
|---|---|---|
| M1 | Derive ρ from the declared types (bypass) | killed (25 failures) |
| M2 / M3 | Drop the implicit duration / departure rule | killed (30 / 27) |
| M4 | Ignore route changes | killed (44) |
| M5 | Postponement `>` → `>=` | killed (10) |
| M6 | Non-exposure branch records exposure PASS | killed (19) |
| M7 | Per-candidate `in_as` ignores the support flag | **survived: equivalent mutant** |
| M8 | Per-candidate `in_as` ignores evidence validity | **survived: equivalent mutant** |
| M7b / M7c | As_noexp ignores the support flag / no `NON_EXPOSURE_ADVICE_NOT_SUPPORTED` reason | killed (1 / 1) |
| M8b / M8c | As_noexp computed under invalid evidence / Delay not BLOCKED | killed (3 / 24) |
| M9 | Unsupported literal reads the latent state | killed (11) |
| M10 | Weak-Kleene OR | killed (5) |
| M11 | Remove the P-05 guard | killed (1) |
| M12 | Scope ignores declaration consistency | killed (4), after closing a gap (below) |

- **M7/M8 are equivalent:** that `in_as` term is a redundant guard. `_decide` returns BLOCKED or EXCLUDED before it reads it, and As_noexp is computed by `_in_as_noexp`. M7b, M7c, M8b and M8c mutate the authoritative paths, and all are killed.
- **M12** initially survived. No test asserted P (`scope_permitted_ids`) for mismatched candidates. `test_scope_permission_requires_a_consistent_declaration` now closes that gap.
- M7b, M7c and M11 are each detected by a single test. That is adequate, but thin.

## 6. Acceptance assessment (researcher §9)

| Check | Evidence | Status |
|---|---|---|
| Unscheduled Delay has no exposure | `test_unscheduled_delay_authorizes_no_exposure_and_is_not_an_exposure_pass` | pass |
| Non-exposure admission is not recorded as exposure PASS | same test (`contract_result is None`); P6; M6 | pass |
| Unscheduled Delay blocked when evidence is invalid | `test_unscheduled_delay_is_blocked_when_scenario_evidence_is_not_valid` (INSUFFICIENT, INCONSISTENT); P4; M8b/M8c | pass |
| Excluded when the contract disables support | `test_unscheduled_delay_excluded_when_contract_disables_support`; M7b/M7c | pass |
| C2 SAFE and CAUTION admit a supported unscheduled Delay; C2 UNSAFE excludes it | `test_unscheduled_delay_under_c2`; CAUTION fixture G5; `test_ct09_*` | pass |
| Route changes cannot be concealed as GO | `test_route_change_cannot_be_bypassed_by_any_declaration` (5 declarations × C0–C3); fixtures G8, R16; M4 | pass |
| Route signature cannot be bypassed via inconsistent declarations | candidate-declared `route_signature` rejected (`test_reference_trip_and_advice_schema`); signature derived from segments; `test_route_signature_comparison` | pass |
| Explicit departure or duration equal to the reference still derives the type | R02, R06, G2 | pass |
| Complete semantic mismatch excluded even under unrestricted scope | `test_governance_applies_to_complete_derived_scope[C0-*]`; R13–R15; M1, M12 | pass |
| Strong Kleene truth tables hold for conditionals | `test_strong_kleene_tables`, `test_conditional_requirement`, rules 4–5; M10 | pass |
| Revised mandatory-evidence properties | rules 1–6 (positive and negative); P10; regression latent-state tests; M9 | pass |
| Scope nesting; governance-independence of As | P2; `test_policy_change_only_affects_scope_not_contract_result` | pass |
| Existing property tests retained or explicitly revised | §5 table | pass |
| Original hashes unchanged | `MANIFEST.sha256` 28/28; historical 17/17 | pass |
| Migrated expectations recomputed by hand | regression docstring derivations; literal tables in `test_semantic_scope.py`, `test_governance.py`. No value was copied from evaluator output. | pass (process statement) |

How the hand derivations were checked:
- The P3.1 expectations As = {B} and As = {A, B, D} were re-derived under the selector re-encoding, and they agree with P3.1.
- The CAUTION and semantic-scope expectations were written into the tests before those tests were first run against the evaluator.
- All of them passed on the first run, so no expected value needed revision.

## 7. Traceability

- `TRACEABILITY_LOG.md`, rows R1-01…R1-10;
- `DECISION_REGISTER_AMENDMENTS.md`, rows DR27-A1, DR28-A1, DR29-A1, DR32–DR36 and DR20-A1;
- `BLOCKERS_AND_MISSING_INPUTS.md`, the R1 update;
- the proposal register and the R1 plan are revised, and the reviewed versions are preserved in `docs/implementation/history/`.

## 8. Known limitations

1. **Synthetic only:**
   - selector attributes j2–j4 are case stipulations, and the protected-name guard is a heuristic, not a proof;
   - route signatures are abstract IDs;
   - none of it implies maritime safety.
2. **Reference isolation is not implemented.** DR20 is documentation plus ignore rules, and the static AST boundary tests do not restrict runtime file access. This is P3.2+ (UR05).
3. **No leakage-marked tests.** They are LK01–LK10, in P3.2.
4. **NQ-1:** time reallocation within the same route signature is admitted as "same route".
5. **NQ-2:** unscheduled Delay utility (UR06) and output reason predicate (UR11) are undefined.
6. **Mutation testing is a manual sanity check** (16 hand-chosen mutants), not a mutation-testing tool run.
7. **The P6 adversarial generator rarely admits trips.** Non-vacuity relies on P6b.
8. **P-01 remains provisional.**

## 9. Source-review bundle

`review_bundles/A01_P3_1_R1_source_review_<commit>.zip`, built from the committed tree after the commit. It is kept outside Git (DR20: a derived copy). It contains:
- Amendments 001–003;
- the proposal register (current and reviewed);
- the P3.1 plan, and the R1 plan (reviewed and revised);
- domain and contract sources;
- contract configs v1 and v2;
- generated schemas (current and historical);
- hand-worked fixtures (P3.1 and R1);
- unit, integration, property and regression tests, plus the testkit and conftest;
- verification logs and the mutation script;
- the artifact policy, the traceability, decision and blocker records, and `HISTORICAL_ARTIFACTS.sha256`;
- this report;
- `BUNDLE_MANIFEST.sha256`, which covers every file.

The bundle's own SHA-256 is given in the handoff message, not here, because this report is inside the bundle.

## 10. Git

There is one commit on `main` above `852e795`, made after reviewing the staged files. **It is not pushed.** Its hash is given in the handoff message.

## 11. Assessment: **GO** for the P3.1-R1 deliverable

- Every researcher §9 acceptance check passes with actual evidence.
- The contract and schemas are frozen under new versions, and historical records are byte-identical.
- No research decision was changed silently. The two new questions (NQ-1, NQ-2) are recorded, and neither blocks R1.

The GO covers P3.1-R1 only. Before P3.2 starts, the researcher should decide:
- NQ-2 (CAUTION family composition) and UR06 (Delay utility);
- the external-artifact manifest format;
- how reference isolation (UR05) will be enforced at run time.
