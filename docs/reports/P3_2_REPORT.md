# P3.2 report: synthetic dataset, independent reference oracle, leakage control

**Date:** 11 December 2026.
**Base commit:** `21e61a2` (P3.1-R1, accepted within its declared synthetic contract scope).
**Authorization:** "P3.1-R1 Acceptance and P3.2 Implementation Authorization". Research decisions are recorded in `docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md`.
**Scope:** P3.2a–e only. Not done:
- no B0, T0–T3, model adapters, routing, SPATA, LLM inference or experiments;
- no 360-case pilot;
- no HIST or DOM data;
- no maritime thresholds.

All values are ARTIFICIAL. Every reference is contract-relative and rubric-relative, and `independent_operational_reference` is `NOT_APPLICABLE`.

## 1. Recommendation: **CONDITIONAL GO**

All five milestones are implemented and verified in a fresh environment:
- 966 tests pass and 2 are explicit not-applicable skips;
- ruff, format and mypy strict are clean;
- schemas are current;
- 28/28 originals and all frozen R1 and P3.1 records are unchanged.

The independent oracle reproduces every hand-worked fixture. It agrees with the production contract evaluator on 41 cases, with 0 discrepancies. A deliberately wrong oracle is detected, and all 16 oracle and export-validator mutants are killed by the oracle's own validation tests.

**Conditions before the next dataset phase** (none blocks the acceptance of P3.2 as software infrastructure):
1. **NQ-6, review.** Under the rubric, S02 and S03 have a useful alternative only in K3 (§5).
2. **NQ-3 and NQ-4, decisions needed** before any case with unspecified postponement and an admitted Delay, or with V = OUT_OF_DOMAIN, is generated.
3. **NQ-5, acknowledge.** K3 reaches 5 clauses, not 7–10, with the frozen contract.
4. **UR05 runtime isolation** must be built and must pass runtime access-denial tests **before any held-out evaluation** (`REFERENCE_ISOLATION_DESIGN.md` §3). P3.2 provides static foundations only and does not claim runtime isolation.

## 2. What was implemented

| Milestone | Deliverable | Files |
|---|---|---|
| P3.2a | Case `A01-1.3` (ARTIFICIAL `estimated_fuel_burden`; `A01-1.2` still accepted, R1 schemas frozen in `schemas/history/p3_1_r1/`); admin `A01-ADMIN-1.1` (partition, leakage component, measured complexity); protected `A01-INTENT-1.0` and `A01-REF-1.0`; manifest `A01-ARTIFACT-1.0`; 7 generated JSON Schemas; compatibility register | `src/a01/domain/{case,candidate,enums,administration,reference,artifacts}.py`, `schemas/`, `SCENARIO_COMPATIBILITY_MATRIX.md`, `ARTIFACT_MANIFEST_SPECIFICATION.md` |
| P3.2b | Independent exhaustive oracle (no `a01` import at all): evidence validity, X, X_a, applicable clauses, Strong Kleene, robust trip admission, non-exposure admission, SCOPE-DERIVE/1, declaration consistency, Table I governance, C, hard filter, exact utilities, fixed-point and ordinal useful sets, acceptable patterns, population class, S01–S12 invariants; every intermediate is kept | `reference_oracle/*.py`, `SYNTHETIC_UTILITY_RUBRIC.md`, `tests/fixtures/p3_2/` |
| P3.2c | Deterministic constructive generator (per-cell seed = SHA-256 of generator version, master seed, family, profile, attempt), preference templates (en, ms, mixed), K1–K3 measurement, bounded regeneration (at most 8 attempts, all logged) | `src/a01/generators/{synthetic,templates,profiles}.py`, `configs/generation/smoke_v1.json` |
| P3.2d | Export validator (strict schema, key allowlist, protected-vocabulary scan, canary, opaque ids, single segment, no future evidence); union-find grouped partitioning; static boundaries; leakage fixtures | `src/a01/generators/{export,splitting}.py`, `tests/leakage/`, `REFERENCE_ISOLATION_DESIGN.md` |
| P3.2e | 35 smoke cases with public, administrative and protected artifacts and three committed manifests; production–oracle audit | `scripts/build_smoke_dataset.py`, `scripts/compare_production_oracle.py`, `data/*/smoke_v1/*.manifest.json` |

**Routine choices** are recorded in `P3_2_IMPLEMENTATION_PLAN.md`, including the file-layout deviations from the IMPLEMENTATION_PLAN tree in §8, and in A004 "Implementation notes".

**Registers.** Updated by appending: `DECISION_REGISTER_AMENDMENTS.md` (DR36-A1, DR37–DR46), `TRACEABILITY_LOG.md` (P32-01…10), `BLOCKERS_AND_MISSING_INPUTS.md` and `ARTIFACT_POLICY.md`. New: `KNOWN_LIMITATIONS_AMENDMENTS.md` (the original `KNOWN_LIMITATIONS.md` is manifest-protected) and `HISTORICAL_ARTIFACTS_P3_1_R1.sha256`.

## 3. Smoke dataset (`smoke_v1`, master seed 20261211, disposable)

**Totals:**
- 36 cells: **35 generated, 1 incompatible** (S08-K1: |X| = 1 cannot show state-dependent permission; D05.2).
- No cell failed after the maximum number of attempts.
- **Rejected attempts: 0.** Every cell was accepted at attempt 0. The retry path is exercised only by a forced-rejection test. A probe over 40 master seeds accepted 1400 of 1400 draws (`11_generator_probe.log`). The construction is therefore narrow; see §7.

**Groups:** 12 template groups (one per family), 35 parent groups and 12 leakage components, all in partition `SMOKE`. No development, calibration or held-out data was generated.

**Composition:**

| Dimension | Breakdown |
|---|---|
| Governance | SAFE 24, CAUTION 8, UNSAFE 3 |
| Population class | A (decision-bearing) 11; B (restricted choice) 4; C (mandatory fallback) 20 |
| Mode | fixed-point 31; ordinal (Go versus Delay) 4: S08-K3, S10-K3, S11-K3, S12-K3 |
| Language | en, ms and mixed, drawn per case |

**Measured complexity:**
- 23 of 35 cases (all 11 K1 and all 12 K2) meet every measured K target.
- All 12 K3 cases deviate only in clauses: measured 5 against a target of 7–10 (NQ-5).
- n_e, n_o, d, b and l are reported as unmeasured.

**Behaviour per cell:** see `SCENARIO_COMPATIBILITY_MATRIX.md` §5. That table carries no case identifiers.

**Determinism:**
- Two rebuilds are byte-identical.
- A rebuild in a fresh environment reproduces every payload hash in the committed manifests (`08_smoke_rebuild.log`).
- The public manifest carries no seed, configuration hash or protected path.
- No canary appears in the public file.

## 4. Production versus oracle

The oracle was validated on hand-worked fixtures first: `tests/regression/test_oracle_hand_worked.py`, 40 tests. These cover:
- the 5 R1 fixtures, with hand-derived As, C, failing states and 13 scope rows;
- the D05 Pass 3 utility example (C = {A, B, D}, C_H = {A, B}, Y = {A});
- the ordinal rubric (PREFERRED, ACCEPTABLE, NOT_PREFERRED);
- NQ-3 INDETERMINATE;
- Delay not automatically useful;
- no Delay utility and no automatic hard satisfaction;
- material ambiguity with a robust alternative;
- empty Y;
- exact weighted rationals;
- τ and δ inclusive boundaries;
- multiple useful candidates;
- fallback patterns.

**Comparison.** `scripts/compare_production_oracle.py` then compared the evaluation time, V, X, As_trip, As_noexp, As, P, C and, per candidate, advice kind, exposure assessment, contract result, horizon, ρ_derived, declaration consistency, scope permission, applicable components and effective admissibility. Both sides used `FixedClock(case.request_time)`.

**Result:** 41 cases (5 R1 fixtures, 1 P3.2 fixture, 35 smoke) and **0 discrepancies** (`10_production_oracle_audit.log`). The sensitivity test changes the oracle's C2 CAUTION scope, and the audit reports discrepancies.

**What the comparison does not cover.** Only the contract layer is compared, because production has no preference, utility or pattern component yet. Agreement between two implementations written by the same implementer from the same rules cannot exclude a shared misreading (§7).

## 5. Research-design findings (reported, not silently resolved)

| ID | Finding | Handling |
|---|---|---|
| NQ-3 | Unspecified postponement with an admitted Delay | Oracle reports INDETERMINATE with no patterns; never generated; tested. **Decision needed** |
| NQ-4 | No source-defined patterns for V OUT_OF_DOMAIN | Oracle reports `UNDEFINED_OUT_OF_DOMAIN`; never generated. **Decision needed** |
| NQ-5 | K3 clause target unattainable with the frozen contract (maximum 5) | Measured and reported; contract unchanged |
| NQ-6 | Under τ = 4/5 with binary and three-level components, a useful trip scoring below the best trip exists only with 3 soft criteria. S02 and S03 therefore have Y = ∅ in K1 and K2 (patterns CLARIFY/ABSTAIN) and a useful alternative only in K3 | Alternative (a), accept and report; alternatives (b)–(d) are in A004. **Review requested** |

No new mathematical conflict with D04 or D05 was found. NQ-6 is a consequence of the artificial rubric granularity, not of the contract semantics.

## 6. Tests: actual results (fresh environment, `docs/reports/p3_2_verification/`)

| Check | Result |
|---|---|
| `uv lock --check`, `uv sync --locked` (fresh venv) | exit 0; 28 locked packages |
| `pytest` (full) | **966 passed, 2 skipped** (LK08, LK10 NOT APPLICABLE) |
| Per marker | unit 635; integration 210; property 14; regression 48; leakage 59 passed + 2 skipped. All tests carry a marker |
| Property, thorough profile | 14 passed |
| ruff check, ruff format --check, mypy strict | clean (87 files formatted; 78 source files type-checked) |
| `export_schemas --check` | 7 schemas, 0 stale |
| `verify_source_integrity`, `shasum -c MANIFEST.sha256` | 28/28 |
| `HISTORICAL_ARTIFACTS.sha256`, `HISTORICAL_ARTIFACTS_P3_1_R1.sha256` | 17/17, 13/13; `git diff 21e61a2` over the originals and frozen records is empty |
| Smoke rebuild versus committed manifests | all 7 payload hashes match |
| Production versus oracle | 41 cases, 0 discrepancies |
| Oracle and export mutation checks | 16/16 killed. The first run exposed a τ-boundary gap (mutant O9 survived), so inclusive τ and δ boundary fixtures were added |
| `make check` | exit 0 |

**Mapping of the required test list to tests:**

| Requirement | Tests |
|---|---|
| Public/protected separation | `tests/leakage/*`, `test_smoke_dataset.py::test_public_records_are_clean_and_separated` |
| Deterministic generation, stable hashes | `test_generator.py::test_generation_is_deterministic`, `test_smoke_dataset.py::test_rebuild_is_byte_identical` / `test_committed_manifests_match_the_rebuild` |
| Source and historical integrity | `test_source_integrity.py`, `test_historical_artifacts.py` |
| Single segment | `test_structural_dataset_rules`; negative leakage fixture |
| Fixed request-time evaluation | reference clock test; audit; property test |
| S01–S12 invariants, compatibility | `test_family_invariant_verified_by_the_independent_oracle`, compatibility tests |
| Oracle versus hand-worked fixtures | `test_oracle_hand_worked.py` |
| Production–oracle comparison with explicit discrepancies | `test_production_oracle_agreement.py` |
| Strong Kleene, conditionals | `test_oracle_semantics.py` |
| Robust intersection, no favourable latent leakage | same file |
| Scope independent of declarations | same file |
| Go/Delay distinctions, no-exposure never PASS, no trip utility for Delay | oracle unit and regression tests; property test |
| Multiple acceptable recommendations, empty useful set, undefined regret for ordinal | regression tests; smoke composition test |
| Permutation invariance | oracle unit test; property test |
| Group disjointness | `test_splitting.py` |
| Protected fields absent, deliberate contamination detected | `tests/leakage/` |
| No mutation of originals | integrity tests |

**Not executed or not applicable (reported separately, not passed):**
- **LK08:** no transformations exist (P3.4).
- **LK10:** no experiments exist.
- **Runtime isolation and access-denial tests:** not built (design only).
- **LK07:** template level only; no paraphrase model.
- **HIST and DOM checks:** blocked; no source data.
- **Comparison of the preference, utility and pattern layers with production:** no production component exists.

## 7. Limitations

See `KNOWN_LIMITATIONS_AMENDMENTS.md` (P3.2, items 1–11). The most important:
- **Static isolation only.** No runtime isolation exists.
- **Organizational oracle independence.** The oracle and production were written by the same implementer from the same rules.
- **Narrow constructive generator.** Single reference area, hour-granular times, one template per family; 0 natural rejections.
- **Provisional profiles.**
- **Unreviewed Malay templates** (UR10).
- **Population imbalance:** 20 of 35 cases are fallback.
- **Small, disposable smoke set.** It is not held-out and supports no statistical claim.

## 8. Review bundle and commit

**Commit.** The P3.2 work is committed on `main` after a staged-file review; it is not pushed. Payloads under `data/` are gitignored, and only the three manifests and the READMEs are committed.

**Review bundle.** Location: `review_bundles/` (gitignored). Contents:
- the committed source tree, including the generator, oracle, schema extensions, tests, protected synthetic fixture references (`tests/fixtures/p3_2/`), manifests and verification logs;
- the disposable smoke payloads (public, administrative and protected `smoke_v1` only), regenerated from the commit and checked against the manifests;
- `BUNDLE_MANIFEST.sha256`.

No future protected held-out reference dataset exists or is included. The commit hash and the bundle digest are reported in the hand-off message, because neither can be written inside the commit itself.
