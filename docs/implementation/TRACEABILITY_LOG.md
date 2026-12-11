# Traceability log — actual implementation trace (append-only)

Companion to `TRACEABILITY_MATRIX.md` V1.0 (planned mappings R01–R19; unchanged, DR17). As that matrix instructs, each completed phase appends the actual path, test ID, command, commit and result here. Software tests never verify a research hypothesis.

## P3.0 — repository initialization (11 December 2026)

Commit: **none**. The git repository is initialized but has no commit; the initial commit awaits the researcher (DR21). Environment: CPython 3.12.16 (uv-managed), uv 0.13.14, `uv.lock` sha256 `8f573564942104873e5dbca65983b8e8da101f80d33b0f246dc17bf92fb41c7c`.

| Trace ID | Requirement | Actual path(s) | Test ID / command | Result |
|---|---|---|---|---|
| P30-01 | AC00.1 originals preserved (AGENTS.md immutability; DR13; DR17) | `scripts/verify_source_integrity.py`, `tests/integration/test_source_integrity.py` | `shasum -a 256 -c MANIFEST.sha256`; `uv run --locked python scripts/verify_source_integrity.py`; 10 integration tests, including 7 negative controls (silent repair, in-place append, missing file, 3 malformed manifest lines, duplicate path) | exit 0; 28/28 OK. Pre/post inventory of 29 original files: 0 changed |
| P30-02 | AC00.2 reproducible environment (DR09, DR18) | `pyproject.toml`, `uv.lock`, `.python-version` | `rm -rf .venv && uv sync --locked`; `uv lock --check`; `tests/unit/test_dependency_policy.py::test_python_pinned_to_3_12`, `test_declared_dependencies_are_dr09_stack`, `tests/unit/test_package_scaffold.py::test_interpreter_is_python_3_12` | exit 0; 22 packages resolved from the lock |
| P30-03 | AC00.3 docs, policy and traceability readable | `docs/implementation/DEVELOPMENT.md`, this file, `DECISION_REGISTER_AMENDMENTS.md` | manual review (no automated check claimed) | Readable; 6 source conflicts recorded (CF01–CF06) |
| P30-04 | AC00.4 missing originals, raw data and domain blockers documented | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md`, `data/raw/aai2026/README.md` | documentation review | MI01–MI04, DV01–DV11, UR01–UR14, EF01–EF02 recorded |
| P30-05 | AC00.5 test/lint/type commands exercised | `Makefile`, `[tool.*]` sections in `pyproject.toml` | `uv run --locked pytest`; `ruff check .`; `ruff format --check .`; `mypy` (strict); `make check` | 47 passed (37 unit, 10 integration; 0 property/regression/leakage: none in P3.0 scope); ruff 0 findings; 23 files formatted; mypy 0 issues in 15 files; all exit 0 |
| P30-06 | AC00.6 no unauthorized implementation or model integration (DR12, DR16) | `src/a01/**/__init__.py` (docstring-only), `tests/unit/test_dependency_policy.py` | `test_no_model_or_inference_library_declared`, `test_no_model_or_inference_library_locked`; `grep -rnE '^\s*(def\|class) ' src/` | 0 function/class definitions in `src/`; no model library declared or locked; no model downloaded |
| P30-07 | R06/R07 boundary (documentation only) | `reference_oracle/README.md`, `data/protected_references/README.md` | none: boundary **stated, not verified**; LK02 is P3.2 | NOT RUN (out of P3.0 scope) |
| P30-08 | R17 HIST provenance | `data/raw/aai2026/README.md` | none; source data absent | NOT APPLICABLE until MI04 supplied; not passed |

Planned mappings R01–R19: all remain **not implemented** (unchanged from V1.0).

## P3.1: deterministic schema and synthetic contract infrastructure (11 December 2026)

Base commit: `25497f2` (P3.0). P3.1 is committed as one commit on top of it; `git log -1 -- docs/reports/P3_1_REPORT.md` gives the hash, which cannot be written into its own commit. Environment: CPython 3.12.16, uv 0.13.14, 28 locked packages, `uv.lock` sha256 `8f4d41111018646d9c0d68ec4f4d71fa17b9f8d575a36bff37080781b3352a6b`. Every command below was run on a freshly created `.venv` (`rm -rf .venv && uv sync --locked`). All values are ARTIFICIAL; no test establishes operational safety.

| Trace ID | Requirement | Actual path(s) | Test ID / command | Result |
|---|---|---|---|---|
| P31-01 | R01: nonempty uncertainty, evidence applicability (CT03, CT06, CT07; A001/DR-002, DR-004) | `src/a01/contracts/validity.py`, `uncertainty.py` | `tests/unit/contracts/test_validity.py` (25), `test_uncertainty.py` (6); `test_admissibility.py::test_ct03_*`; `tests/property/…::test_p4_*`, `test_p5_*` | pass |
| P31-02 | R02: relative soundness, robust admission (CT01–CT05) | `src/a01/contracts/admissibility.py` | `test_admissibility.py::test_ct01_*`…`test_ct05_*`, Kleene tables, `test_empty_conjunction_is_never_pass`; property P1, P6, P8 (monotonicity, soundness re-check, intersection over singletons) | pass; mutation checks below |
| P31-03 | R03: governance scope C0–C3 (CT08, CT09, CT10) | `src/a01/contracts/governance.py`, `domain/candidate.py` | `tests/unit/contracts/test_governance.py` (47); `test_case_schema.py::test_empty_or_unknown_recommendation_types_rejected` (CT10); property P2 | pass. **Partial:** declared types only (RD-01) |
| P31-04 | R04: immutable original case (CT11, hash equality) | `src/a01/domain/*.py` | `tests/unit/domain/test_immutability.py` (41, including `test_evaluation_never_mutates_the_case` and a negative control for the walker); `test_case_schema.py::test_duplicate_identifiers_rejected` (CT11) | pass |
| P31-05 | CT12: unsupported contract version / mismatch | `src/a01/contracts/registry.py`, `domain/contract.py` | `tests/unit/contracts/test_binding.py` (9); `test_contract_schema.py::test_invalid_contract_configuration_rejected` | pass |
| P31-06 | A001/DR-005: generated JSON Schema consistency | `scripts/export_schemas.py`, `schemas/*.schema.json`, `schemas/README.md` | `tests/integration/test_json_schemas.py` (27); `python scripts/export_schemas.py --check` | pass; 4 schemas, 0 stale |
| P31-07 | A001/DR-001, CF02, LK03 (partial): administrative fields separated from solver input | `src/a01/domain/administration.py`, `annotations.py` | `tests/unit/domain/test_administration_schema.py` (10); `tests/integration/test_module_boundaries.py` (53, including a negative control); solver schema vocabulary test | pass. LK01–LK10 proper are P3.2 |
| P31-08 | A001/DR-004: injected clock, half-open expiry boundaries | `src/a01/contracts/clock.py`, `validity.py` | `test_validity.py::test_record_expiry_boundaries`, `test_expiry_end_to_end_with_injected_clock`; `test_module_boundaries.py::test_contract_code_never_reads_system_clock` | pass |
| P31-09 | D05 hand-worked examples (regression) | `tests/fixtures/p3_1/*.json` | `tests/regression/test_hand_worked_fixtures.py` (5) | pass |
| P31-10 | AC00.1 originals preserved (A001/DR-006) | — | `verify_source_integrity.py`; `shasum -a 256 -c MANIFEST.sha256`; `git diff --stat 25497f2 -- <28 manifest paths> MANIFEST.sha256` | 28/28 OK; empty diff |

Aggregate: `uv run --locked pytest`: **419 passed** (unit 316, integration 90, property 8, regression 5, leakage 0, i.e. not run; no leakage tests are in P3.1 scope). `ruff check .`: 0 findings. `ruff format --check .`: 57 files formatted. `mypy` (strict): 0 issues in 48 files. `make check`: exit 0. Property tests with `--hypothesis-profile=a01-thorough` (2000 examples each): 8 passed.

Mutation checks (manual, temporary edits restored and verified by sha256): (a) replacing robust ∀-state conjunction with "PASS if any state passes" fails 29 of 419 tests (including property tests P1, P6 and P8, three regression fixtures, CT02/CT03/CT05 and 12 Kleene parametrizations); (b) making an empty conjunction PASS while skipping the SC-SYN-01 presence check fails `test_empty_conjunction_is_never_pass` and `test_candidate_without_applicable_sc_syn_01_is_unsupported`.

Planned mappings R05–R19: **not implemented** (later phases).

## P3.1-R1: semantic scope resolution and contract freeze (11 December 2026)

Base commit `852e795`. Decisions: A002, A003. Results were run in a fresh uv environment (`UV_PROJECT_ENVIRONMENT` outside the repository) after `uv lock --check` and `uv sync --locked`. Logs are in the source-review bundle (`verification/`).

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| R1-01 | A002/SR-01, A003/OD-4…OD-8: complete derived semantic scope; declared = derived | `src/a01/contracts/semantic_scope.py`; `domain/candidate.py` (`GoAdvice`, `DelayAdvice`, `CandidateTrip`, `route_signature_of`); `domain/case.py` (`ReferenceTrip`) | `tests/unit/contracts/test_semantic_scope.py` (76); `tests/unit/domain/test_reference_trip_and_advice_schema.py` (39); property P9; regression `case_semantic_scope_v2.json` | pass |
| R1-02 | A003/OD-1, OD-2: unscheduled Delay As_noexp; never exposure PASS; V = VALID required | `contracts/admissibility.py` (`_in_as_noexp`, `_decide`); contract `non_exposure_advice` | `test_semantic_scope.py::test_unscheduled_delay_*`; `test_governance.py::test_ct09_*`; properties P4, P5, P6 | pass |
| R1-03 | A003/OD-4: route signature; area, vessel or route change never admitted; `CANDIDATE_ATTRIBUTE` selector | `semantic_scope.py`, `domain/contract.py`, `contracts/registry.py` | `test_semantic_scope.py::test_route_*`; `test_admissibility.py::test_candidate_attribute_selector_*`; `test_binding.py::test_selector_attributes_must_be_definite`; `test_contract_schema.py` | pass |
| R1-04 | A003 §8: six precise unsupported-evidence requirements; P-06 soundness, not completeness | `admissibility.py` (`_literal`, Kleene) | `test_admissibility.py::test_rule1_*`…`test_rule6_*`, `test_strong_kleene_is_sound_but_not_complete`; property P10; regression latent-state tests | pass |
| R1-05 | Governance on the derived scope; C1 ≡ C3; C0 diagnostic; scope nesting | `contracts/governance.py`, `admissibility.py` | `test_governance.py` (54); `test_semantic_scope.py::test_governance_*`, `test_scope_permission_*`, `test_c1_and_c3_*`; property P2 | pass |
| R1-06 | Hand-worked expectations recomputed by hand | `tests/fixtures/p3_1_r1/*.json` | `tests/regression/test_hand_worked_fixtures.py` (8; derivations in the docstring) | pass |
| R1-07 | Historical records preserved | `docs/implementation/HISTORICAL_ARTIFACTS.sha256`; `schemas/history/p3_1/` | `tests/integration/test_historical_artifacts.py` (19); `shasum -c`; `test_binding.py::test_historical_p3_1_artifacts_are_preserved_but_not_accepted` | 17/17 OK |
| R1-08 | Versioned schemas, `A01-1.2` and `/2` | `scripts/export_schemas.py`; `schemas/README.md` G10–G12 | `tests/integration/test_json_schemas.py` (36); `export_schemas.py --check` | 4 checked, 0 stale |
| R1-09 | DR20 documentation and ignore rules only | `docs/implementation/ARTIFACT_POLICY.md`, `.gitignore` | `git check-ignore` probe (report §6) | as intended |
| R1-10 | AC00.1 originals preserved | — | `verify_source_integrity.py`; `shasum -a 256 -c MANIFEST.sha256`; `git diff 852e795 -- MANIFEST.sha256 <manifest paths>` | 28/28 OK; empty diff |

**Aggregate:**
- `uv run --locked pytest`: **621 passed**.
  - unit 480; integration 121; property 12; regression 8.
  - leakage 0: none in scope.
- Thorough property profile (`--hypothesis-profile=a01-thorough`, 2000 examples each): 12 passed.
- Static checks:
  - `ruff check .`: 0 findings;
  - `ruff format --check .`: 61 files formatted;
  - `mypy` (strict): 0 issues in 52 files.
- `make check`: exit 0.

**Mutation checks:** 16 mutants; 14 killed and 2 equivalent survivors (M7, M8). M7 and M8 mutate a redundant per-candidate guard that `_decide` masks. The authoritative paths for both, M7b/M7c and M8b/M8c, are killed. M12 initially survived; it exposed a test gap that was then closed (P-membership assertions). See `P3_1_R1_REPORT.md` §5.
