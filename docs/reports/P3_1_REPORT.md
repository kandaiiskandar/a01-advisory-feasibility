# P3.1 report: deterministic schema and synthetic contract infrastructure

Date: 11 December 2026. Base commit: `25497f2` (P3.0). Scope: the researcher's "P3.0 Review and P3.1 Authorization" instruction, Amendment 001, ACCEPTANCE_CRITERIA "P3.1 core contract/schema".

> Every contract, variable (b1…b4), area (Z-A…Z-D, OA-SYN-1), state and governance state in this phase is **ARTIFICIAL**. Nothing here is a maritime threshold, a validated policy or operational advice. Passing tests show that the software implements the stated semantics. They show nothing about safety or about any research hypothesis.

## 1. Implementation summary

Implemented:
- **Validated, versioned, deeply immutable domain models** (`src/a01/domain/`). Pydantic v2, `strict`, `extra="forbid"`, `frozen`, tuples instead of lists or sets, tz-aware timestamps.
  - Solver-facing: `AdvisoryCase` (schema `A01-1.1`).
  - Administrative: `CaseAdministration` (`A01-ADMIN-1.0`).
  - Protected annotation vocabulary: `annotations.py`.
  - The three live in separate modules.
- **Synthetic contract specification** `SyntheticContractSpec` (semantics `SC-SYN-COMPOSE/1`) composing SC-SYN-01…04. The fixture contract is `configs/contracts/sc_syn_fixture_v1.json` and must declare `operationally_validated = false`.
- **Deterministic evaluator** `a01.contracts.SyntheticContractEvaluator(contract, clock)`:
  - binding checks (L2);
  - record, variable and scenario evidence assessment with every problem preserved;
  - plausible-state sets X and X_a;
  - strong-Kleene pointwise clauses;
  - robust ∀-state conjunction with an empty-conjunction guard;
  - C0–C3 governance scope;
  - C = As ∩ P.

  The clock is always injected (`FixedClock`).
- **Generated JSON Schemas** (`schemas/*.schema.json`, Draft 2020-12) from the Pydantic models via `scripts/export_schemas.py`, with a `--check` mode wired into `make check`. Constraints JSON Schema cannot express are documented as G1–G9 in `schemas/README.md`.
- **Four hand-worked artificial fixtures** (D05.2 robust example, D05.3 regression example, conditional requirement, CAUTION governance) and one administrative record.
- **Tests:** 419 in total; 372 of them are new in P3.1.

**Not implemented**, as instructed or because blocked:
- dataset generator;
- dataset splitting;
- reference oracle;
- B0 parsing and ranking;
- T0–T3;
- language-model adapters;
- experiments;
- SPATA;
- environmental classifiers or maritime thresholds;
- forecast-age limits or uncertainty-growth models;
- content-derived semantic types (RD-01, §8).

No model was downloaded and the system Python was not modified.

## 2. Approved decisions and amendments

- `docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md` records A001/DR-001…DR-006 in the researcher's words:
  - DR-001: four distinct IDs;
  - DR-002: three-level evidence enums and annotations;
  - DR-003: composition order and semantics;
  - DR-004: fixture time, half-open validity, injected clock;
  - DR-005: Pydantic canonical, generated JSON Schema, deep immutability;
  - DR-006: originals unchanged.
- P3.0 acceptances are recorded in `DECISION_REGISTER_AMENDMENTS.md` (DR09-A2, DR17-A1, DR19-A1, DR21-A1).
- New P3.1 rows are DR26–DR31.
- Conflict status:
  - CF01, CF02, CF03 and CF06 are resolved by A001. For CF03, the record→scenario precedence is still proposal P-01.
  - CF04 remains open (P3.4).
  - CF05 is unchanged (DR04).
- `docs/implementation/P3_1_IMPLEMENTATION_PLAN.md` was written before any code. Where the sources were silent, the strictest reading was implemented as proposals P-01…P-13 and flagged for review (plan §9).

## 3. Files created or modified

**Created: documentation**
- `docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md`
- `docs/implementation/P3_1_IMPLEMENTATION_PLAN.md`
- `docs/reports/P3_1_REPORT.md`
- `schemas/README.md`

**Created: source**
- `src/a01/domain/`: `base.py`, `enums.py`, `annotations.py`, `evidence.py`, `candidate.py`, `preferences.py`, `contract.py`, `case.py`, `administration.py`
- `src/a01/contracts/`: `errors.py`, `clock.py`, `governance.py`, `results.py`, `registry.py`, `validity.py`, `uncertainty.py`, `admissibility.py`
- `scripts/export_schemas.py`

**Created: data and generated files**
- `configs/contracts/sc_syn_fixture_v1.json`
- `schemas/case.schema.json`, `case_administration.schema.json`, `contract.schema.json`, `contract_evaluation.schema.json` (all generated)
- `tests/fixtures/p3_1/`: `case_d05_2_robust.json`, `case_d05_3_regression.json`, `case_conditional.json`, `case_governance_caution.json`, `admin_d05_2_robust.json`

**Created: tests**
- `tests/a01_testkit.py`
- `tests/unit/domain/`: `test_enums.py`, `test_case_schema.py`, `test_contract_schema.py`, `test_administration_schema.py`, `test_immutability.py`
- `tests/unit/contracts/`: `test_validity.py`, `test_uncertainty.py`, `test_admissibility.py`, `test_governance.py`, `test_binding.py`
- `tests/integration/test_json_schemas.py`, `tests/integration/test_module_boundaries.py`
- `tests/property/test_contract_properties.py`
- `tests/regression/test_hand_worked_fixtures.py`

**Modified (my P3.0 files)**
- `pyproject.toml`: jsonschema and types-jsonschema dev dependencies; pytest `pythonpath`; ruff first-party list; mypy path.
- `uv.lock`: 22 → 28 packages.
- `Makefile`: `schemas` and `schemas-check` targets; `check` now includes `schemas-check`.
- `src/a01/domain/__init__.py`, `src/a01/contracts/__init__.py`: docstrings.
- `tests/conftest.py`: `deadline=None`; `a01-thorough` profile.
- `tests/unit/test_package_scaffold.py`: implemented versus planned subpackages.
- `docs/implementation/DEVELOPMENT.md`.
- Appended P3.1 sections (no earlier rows edited) to `DECISION_REGISTER_AMENDMENTS.md`, `TRACEABILITY_LOG.md` and `BLOCKERS_AND_MISSING_INPUTS.md`.

**Deleted:** `.gitkeep` placeholders in `configs/contracts/`, `schemas/`, `tests/fixtures/`, `tests/property/` and `tests/regression/`. The directories now have content.

**Unchanged:** all 28 files in `MANIFEST.sha256` and the manifest itself (§5).

## 4. Mathematical semantics (as implemented; full statement in plan §§5–7)

Notation: t is the injected evaluation time; Ω is the case-stipulated finite nonempty set of full Boolean assignments to the contract variables.

1. **Record status.** Primary status is INVALID > OUT_OF_DOMAIN > STALE > VALID, and every problem is kept.
   - INVALID: rejected quality or unit mismatch.
   - OUT_OF_DOMAIN:
     - unknown variable;
     - area mismatch;
     - value outside {0,1};
     - t < valid_from, P-02.
   - STALE: t ≥ valid_until.
   - Validity is half-open: valid_from ≤ t < valid_until.
2. **Variable status.**
   - MISSING if the variable has no record.
   - If there are VALID records, their value sets are intersected. An empty intersection gives INCONSISTENT and relabels those records. Otherwise the variable is VALID with constraint X_v.
   - If there are no VALID records, the record precedence applies.
3. **Scenario validity V**, first matching rule:
   1. OUT_OF_DOMAIN: the vessel profile or operating area is not in the contract applicability.
   2. INCONSISTENT: some variable is INCONSISTENT (P-03).
   3. INSUFFICIENT: some MANDATORY variable is not VALID.
   4. INCONSISTENT: X = Ω ∩ ⋂_{v VALID} X_v is empty.
   5. VALID.

   Missing or stale optional evidence never invalidates the scenario. Unavailable evidence is never mapped to UNSAFE; the governance state is stipulated by the case and never inferred.
4. **Candidate states.**
   - A VALID record covers candidate a iff valid_from ≤ departure ∧ return ≤ valid_until, i.e. it covers the exposure [departure, return).
   - X_a = Ω ∩ ⋂_{v supported for a} X_v, using covering records only. Hence X ⊆ X_a.
   - An unsupported variable is UNKNOWN for a. There is no widening (P-04).
5. **Pointwise clauses** use strong Kleene logic.
   - lit(v,x,a) ∈ {PASS, FAIL, UNKNOWN}.
   - SC-SYN-01: s_k = AND_{v∈R_k} lit.
   - SC-SYN-02: s_k = OR(NOT c_k(a), AND_{v∈R_k} lit), where c_k(a) ∈ {true, false, null}.
   - A clause applies to a if its selector is ALL or a's exposure area matches.
6. **Robust result (SC-SYN-03):** S(a) = AND_{x∈X_a} AND_{k applicable} s_k(x,a). S(a) = UNKNOWN, never PASS, if X_a = ∅ or no SC-SYN-01 applies (P-05).
7. **Governance (SC-SYN-04):** permitted(a) ⇔ ρ(a) ≠ ∅ ∧ ρ(a) ⊆ scope(policy, G). This checks the whole declared type set. Scope by policy:

   | Policy | SAFE | CAUTION | UNSAFE |
   |---|---|---|---|
   | C0 | FULL | FULL | FULL |
   | C1 | FULL | FULL | ∅ |
   | C2 | FULL | {Go, Delay} | ∅ |
   | C3 | as C1 | as C1 | as C1 |

   C3 is implemented as the same mapping object as C1. Only C2 is delivery-eligible (P-10).
8. **Sets.**
   - If V ≠ VALID: As is undefined (`null`), C = ∅, and every candidate is BLOCKED_BY_EVIDENCE.
   - Otherwise: As = {a : S(a) = PASS ∧ a inside horizon}, P = {a : permitted(a)}, C = As ∩ P.
   - Decisions: ADMISSIBLE (a ∈ C); EXCLUDED (FAIL, horizon violated, or scope violated); otherwise UNSUPPORTED.

**Properties verified by tests** (on artificial data only):
- **Monotonicity:** for fixed evidence and nonempty X₁ ⊆ X₂, As(X₂) ⊆ As(X₁).
- **Intersection characterization:** As(X) = ⋂_{x∈X} As({x}) when every record covers every exposure.
- **Scope nesting:** C(C2) ⊆ C(C1) = C(C3) ⊆ C(C0), and As is independent of policy.
- **Permutation invariance**, **determinism**, and **purity** (the case hash is unchanged after evaluation).

## 5. Actual test commands and results

All commands were run from the repository root after `rm -rf .venv` on 11 December 2026. Output was captured to a log; the exit codes below are the actual ones.

| Command | Result |
|---|---|
| `uv lock --check` | exit 0 |
| `uv sync --locked` | exit 0 (fresh `.venv`; Python 3.12.16) |
| `uv run --locked pytest` | **419 passed** in 1.76 s, exit 0 |
| `uv run --locked pytest -m unit` | 316 passed |
| `uv run --locked pytest -m integration` | 90 passed |
| `uv run --locked pytest -m property` | 8 passed (deterministic profile, 100 examples each) |
| `uv run --locked pytest -m property --hypothesis-profile=a01-thorough` | 8 passed (2000 examples each), 27.8 s |
| `uv run --locked pytest -m regression` | 5 passed |
| `uv run --locked pytest -m leakage` | **NOT RUN**: 0 tests collected (419 deselected). Leakage tests LK01–LK10 belong to P3.2 and later |
| `uv run --locked ruff check .` | All checks passed, exit 0 |
| `uv run --locked ruff format --check .` | 57 files already formatted, exit 0 |
| `uv run --locked mypy` (strict, `src` + `tests` + `scripts`) | Success: no issues found in 48 source files, exit 0 |
| `uv run --locked python scripts/export_schemas.py --check` | 4 schemas checked, 0 stale, exit 0 |
| `uv run --locked python scripts/verify_source_integrity.py` | 28 entries, 28 passed, 0 failed, exit 0 |
| `shasum -a 256 -c MANIFEST.sha256` | 28 OK, exit 0 |
| `git diff --stat 25497f2 -- <28 manifest paths> MANIFEST.sha256` | empty (no byte change to any original) |
| `make check` (lint, format-check, typecheck, schemas-check, test, integrity) | exit 0 |

**Tests per file:**

| File | Tests |
|---|---|
| `tests/unit/domain/test_case_schema.py` | 51 |
| `tests/unit/domain/test_contract_schema.py` | 26 |
| `tests/unit/domain/test_administration_schema.py` | 10 |
| `tests/unit/domain/test_enums.py` | 10 |
| `tests/unit/domain/test_immutability.py` | 41 |
| `tests/unit/contracts/test_validity.py` | 25 |
| `tests/unit/contracts/test_uncertainty.py` | 6 |
| `tests/unit/contracts/test_admissibility.py` | 54 |
| `tests/unit/contracts/test_governance.py` | 47 |
| `tests/unit/contracts/test_binding.py` | 9 |
| `tests/integration/test_json_schemas.py` | 27 |
| `tests/integration/test_module_boundaries.py` | 53 |
| `tests/property/test_contract_properties.py` | 8 |
| `tests/regression/test_hand_worked_fixtures.py` | 5 |
| P3.0 tests (two planned-subpackage cases replaced by implemented-subpackage cases) | 47 |

**Mutation checks.** These are a manual sanity check that the tests can fail. Each edit was temporary, and restoration was confirmed by sha256 equality with a backup.
- (a) Robust ∀ replaced by "PASS if any state passes" makes 29 of 419 tests fail:
  - property tests P1, P6 and P8;
  - three of the four regression fixtures (the governance fixture has only one plausible state, so it is unaffected);
  - CT02, CT03 and CT05;
  - 12 `test_unknown_never_yields_pass` parametrizations;
  - conditional-requirement, coverage and optional-evidence tests.
- (b) Empty conjunction → PASS together with removal of the SC-SYN-01 presence guard fails `test_empty_conjunction_is_never_pass` and `test_candidate_without_applicable_sc_syn_01_is_unsupported`.

This is not a systematic mutation-testing campaign.

## 6. Acceptance assessment

| Requirement (P3.1 instruction / CT) | Evidence | Status |
|---|---|---|
| Validated, versioned domain models | `test_case_schema.py`, `test_contract_schema.py`, `test_administration_schema.py`; `test_unsupported_case_schema_version_rejected` | MET |
| Duplicate candidate ID rejection (CT11) | `test_duplicate_identifiers_rejected` (plan, evidence, state, segment, attribute, type and value duplicates; identical state signatures) | MET |
| Invalid timestamp rejection | `test_invalid_timestamp_relationships_rejected`, `test_naive_datetimes_rejected`, `test_overlapping_segments_rejected` | MET |
| Explicit missing, stale and inconsistent evidence | `test_validity.py` (MISSING/NO_RECORD, STALE/EXPIRED, INCONSISTENT/CONFLICTING_VALUES; all problems preserved) | MET |
| Optional vs mandatory evidence | `test_missing_optional_evidence_does_not_invalidate_scenario`, `test_stale_optional_…`, `test_missing_mandatory_evidence_is_insufficient_not_unsafe` | MET (optional inconsistency invalidates: P-03) |
| PASS/FAIL/UNKNOWN semantics (CT01–CT03) | Kleene truth tables; `test_ct01_*`…`test_ct03_*`; `test_unknown_never_yields_pass` | MET |
| Conditional requirements (SC-SYN-02) | `test_conditional_requirement` (5 cases including null antecedent); `case_conditional.json` regression | MET |
| Robust evaluation across states (CT04, CT05) | `test_ct04_*`, `test_ct05_*`, `test_robust_intersection_differs_from_union`; D05.2 and D05.3 regression; property P8 | MET |
| Empty uncertainty set rejection (CT06) | Schema: `synthetic_state_domain` = [] rejected. Evaluation: empty X → INCONSISTENT, nothing admitted (`test_empty_plausible_state_set_never_admits`, property P4) | MET |
| Governance type restrictions (CT08, CT09) | `test_scope_table_is_exact`, `test_ct08_*`, `test_ct09_*` | MET |
| Empty type declaration invalid (CT10) | `test_empty_or_unknown_recommendation_types_rejected`; `test_empty_type_set_is_never_permitted` | MET |
| Type bypass prevention | Whole-set check (`{Go, DepartureTime}` excluded under CAUTION); exact case-sensitive enum; preference text ignored (`test_preference_text_cannot_override_contract`); candidates cannot declare their own governance state | **PARTIAL**: declared types only. Content-derived types are blocked on RD-01 |
| C1/C3 equivalence | `test_c1_and_c3_mappings_are_equivalent` (all 16 type subsets × 3 states); property P2 | MET |
| Invalid contract component rejection (CT12) | `test_invalid_contract_configuration_rejected` (22 cases); `test_binding.py` (mismatched or unsupported version, state and attribute binding) | MET |
| Original-case immutability | `test_immutability.py` (no mutable annotation in any model field, with negative control; assignment rejected at every level; `test_evaluation_never_mutates_the_case` by canonical hash) | MET |
| Deterministic expiry boundaries | `test_record_expiry_boundaries` (exactly valid_from → VALID; exactly valid_until → STALE); coverage at return = valid_until; `test_expiry_end_to_end_with_injected_clock`; AST check of no system clock | MET |
| Generated JSON Schema consistency | `test_json_schemas.py` (regenerated = committed; Draft 2020-12 valid; fixtures and evaluation output validate; model and schema agree on expressible rejections; gaps G1, G3 and G7 demonstrated) | MET |
| Property tests: monotonicity under nested nonempty sets | `test_p1_robust_admissibility_is_monotone_under_nested_uncertainty` (100 and 2000 examples) | MET |
| Preservation of all original source hashes | `verify_source_integrity.py`, `shasum -c`, empty git diff | MET |

## 7. Traceability updates

`docs/implementation/TRACEABILITY_LOG.md` has new rows P31-01…P31-10. They map:
- R01–R04 and CT01–CT12;
- A001/DR-001, DR-004 and DR-005;
- the hand-worked regressions and AC00.1;

to actual paths, test IDs, commands and results.

`TRACEABILITY_MATRIX.md` (V1.0) is unchanged. R05–R19 remain not implemented.

`BLOCKERS_AND_MISSING_INPUTS.md` changes:
- UR01–UR04: resolved;
- UR14: partial;
- RD-01 and RD-02: new.

## 8. Remaining conflicts and open decisions

1. **RD-01 (BLOCKED; researcher decision): content-derived semantic types (S11b semantic bypass).**
   - AGENTS.md and DR05 require that Go must not conceal new DepartureTime or Duration advice.
   - Candidates in D05.1/D05.2 always carry departure and return times, and no source defines the reference plan against which "new" advice is recognized, nor what Delay means for exposure.
   - The proposal is Option B in plan §9: explicit advice components plus a `reference_trip`, and rejection when the declared ρ differs from the derived ρ.
2. **P-01…P-13** are implemented fail-closed and need review. They matter most for P-01 (precedence), P-03 (optional inconsistency invalidates) and P-10.
   - P-10: A001 names only C0 as diagnostic. AGENTS.md also names C1. C3 ≡ C1, so only C2 is treated as delivery-eligible.
3. **RD-02:** one composed fixture contract file instead of `sc_syn_01…04.json`. Layout only.
4. **CF04** (T3 definition) is open and affects P3.4.
5. **DR20 / UR14:** the `data/`/`results/` version-control policy is open and needed before P3.2.
6. **UR05:** the oracle import/process boundary. P3.1 supplies the module split and AST checks; the oracle side is P3.2.
7. **UR06 (utility rubric) and UR10 (grammar)** are open. This is why D05.3's useful-set step and preference attributes are not in the fixtures.

## 9. Known limitations

- Governance bypass prevention is partial (RD-01). A candidate that declares {Go} but whose content implies a new departure window is not detected.
- Synthetic variables are Boolean and scenario-level, with no spatial field per variable (P-11). Exposure-area selection only chooses which clauses apply.
- Evidence coverage uses each record's full validity interval. There is no partial-interval coverage and no combination of several records to cover one exposure.
- Applicability supports only `ALL_CANDIDATES` and `EXPOSURE_AREA` selectors.
- The horizon check is part of As (P-09), so a horizon violation excludes a candidate even under C0.
- JSON Schema cannot express cross-field rules (G1–G9). Only the Pydantic models enforce them, and consumers that use only the JSON Schemas will accept some invalid documents. Three of these gaps are tested to prove that they exist.
- Hypothesis cases are random artificial combinations. Repeated or random examples are not independent research cases.
- Mutation checking was manual and limited to two mutants.
- No leakage tests (LK01–LK10), reference oracle or dataset exist yet, so no claim about label isolation beyond the module/AST separation is made.
- The host Homebrew Python remains broken (EF01). The project uses the uv-managed interpreter only.

## 10. Git commit information

- Base: `25497f2 chore: initialize A01 research feasibility workspace (P3.0)`, on the researcher's `82c1de6 first commit`.
- P3.1 is committed as one commit on `main` after a review of the staged files. Excluded: `.venv`, caches, `.DS_Store`; no credentials were found.
- The commit is **not pushed**; the remote `origin` is untouched.
- A commit cannot contain its own hash. Run `git log -1 -- docs/reports/P3_1_REPORT.md` to obtain it. The hash is also stated in the hand-off message.

## 11. Assessment: **CONDITIONAL GO** for the P3.1 deliverable

Reasons:
- Every required acceptance item is met with passing tests, except type-bypass prevention, which is partial.
- All 28 original hashes are preserved.
- Lint, format, strict typing and schema checks are clean on a fresh environment.

Conditions before the work is relied on in P3.2:
1. A decision on RD-01, or explicit acceptance that P3.2 datasets use declared types only. Without that decision, S11b semantic-bypass cases cannot be generated with a correct oracle label.
2. Review of proposals P-01…P-13, especially P-01, P-03 and P-10.
3. A DR20 decision on `data/`/`results/` version control.

P3.2 has not been started and waits for explicit authorization.
