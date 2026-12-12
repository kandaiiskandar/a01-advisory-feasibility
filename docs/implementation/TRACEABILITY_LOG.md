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

## P3.2: synthetic dataset, independent reference oracle, leakage control (11 December 2026)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P32-01 | A004/DS-01 single continuous segment | `generators/synthetic.py::_trip`; `generators/export.py::dataset_rule_problems` | `test_generator.py::test_structural_dataset_rules` (35); leakage negative `DS-01 two segments` | pass |
| P32-02 | A004/DS-02 fixed request-time clock | oracle `when(case.request_time)`; `export.validate_reference_clock`; audit `FixedClock(case.request_time)` | `test_smoke_dataset.py::test_protected_and_admin_records_validate_and_use_request_time`; agreement test (`evaluation_time` compared); property test | pass |
| P32-03 | A004/DS-03 S01–S12, compatibility, governance, population classes | `generators/profiles.py`, `synthetic.py`; `reference_oracle/family_invariants.py`, `outputs.py`; `SCENARIO_COMPATIBILITY_MATRIX.md` | `test_generator.py::test_family_invariant_verified_by_the_independent_oracle` (35), `test_compatibility_register_*`, `test_incompatible_cell_is_refused_not_forced`; `test_smoke_dataset.py::test_population_classes_and_modes_are_all_represented` | pass; S08-K1 incompatible |
| P32-04 | A004/DS-04 rubric (UR06): Go versus Delay, ordinal and fixed-point modes, exact arithmetic, empty and multiple useful sets, undefined regret | `reference_oracle/preference_reference.py`; `SYNTHETIC_UTILITY_RUBRIC.md` | `test_oracle_hand_worked.py` (38): D05.3 utility fixture, ordinal rubric, NQ-3 indeterminate, empty Y, weighted rationals, multiple Y, boundaries; `test_oracle_semantics.py::test_fixed_point_and_ordinal_modes_are_distinguished`; property test (no Delay utility) | pass |
| P32-05 | A004/DS-05 independent oracle, validated before comparison | `reference_oracle/*` | hand-worked fixtures (above), `test_oracle_semantics.py` (29: Kleene tables, conditionals, robust intersection, no latent leakage, scope independent of declarations, CAUTION classes, permutation invariance); `test_module_boundaries.py::test_oracle_imports_no_a01_module`; `test_production_oracle_agreement.py` (2, including a sensitivity check) | pass; 0 discrepancies on 41 cases |
| P32-06 | A004/DS-06 manifests | `domain/artifacts.py`, `generators/manifests.py`, `ARTIFACT_MANIFEST_SPECIFICATION.md` | `test_p3_2_schemas.py::test_manifest_rules` and `test_public_manifest_cannot_reference_protected_paths`; `test_smoke_dataset.py::test_rebuild_is_byte_identical`, `test_committed_manifests_match_the_rebuild`, `test_public_manifest_exposes_no_seed_config_or_protected_location` | pass |
| P32-07 | A004/DS-07 isolation foundations (UR05), LK01–LK07 and LK09 | `generators/export.py`; `REFERENCE_ISOLATION_DESIGN.md` | `tests/leakage/` (61; LK08 and LK10 are explicit skips, NOT APPLICABLE); `test_module_boundaries.py` (114) | pass (static foundations). Runtime isolation **not implemented** |
| P32-08 | A004/DS-08 grouped partitioning | `generators/splitting.py` | `test_splitting.py` (5); `test_smoke_dataset.py::test_counts_cells_and_partition` | pass |
| P32-09 | Deterministic generation and bounded regeneration | `generators/synthetic.py::cell_seed`; `scripts/build_smoke_dataset.py` | `test_generator.py::test_generation_is_deterministic` (35), `test_bounded_regeneration_logs_rejections`; `tests/property/test_dataset_properties.py` (2) | pass; 0 natural rejections in the smoke build |
| P32-10 | Originals and historical artifacts unchanged | `HISTORICAL_ARTIFACTS_P3_1_R1.sha256` (new) | `verify_source_integrity.py` 28/28; `shasum -c MANIFEST.sha256`; `test_historical_artifacts.py` (33) | pass |

## P3.3 (December 2026)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P33-01 | A005 §1 NQ-3 (c) | `reference_oracle/preference_reference.py` (1.1.0); `baselines/ranking.py` | `test_oracle_a005_semantics.py` (NQ-3: 5); `test_ranking.py::test_ordinal_postponement`; `test_b0.py` Go/Delay tests | pass |
| P33-02 | A005 §2 NQ-4 | `reference_oracle/outputs.py`; `ReferenceRecordV11`; `baselines/decision.py` | `test_oracle_a005_semantics.py` (NQ-4: 3 + validator); `test_b0.py` OUT_OF_DOMAIN tests (3) | pass |
| P33-03 | A005 §5 regret, versioned semantics, smoke_v1 preserved | `reference_oracle/__init__.py`; `A01-REF-1.1`; `build_smoke_dataset.REFERENCE_SEMANTICS` | `test_oracle_a005_semantics.py` (regret: 4); `test_smoke_dataset.py` (rebuild payload hashes equal, pinned semantics, overwrite refused) | pass |
| P33-04 | BD-02 parser (English, Malay, mixed; strict/inclusive; negation; postponement; ambiguity; conflict; unsupported) | `baselines/parser.py`, `intent.py`; `B0_SUPPORTED_GRAMMAR.md` | `tests/unit/baselines/test_parser.py` (104, including expected-failure cases and the template round trip over 15 hours × 2 languages) | pass |
| P33-05 | BD-03 independent exact ranking | `baselines/ranking.py`; `B0_RANKING_SPECIFICATION.md` | `test_ranking.py` (19, hand-worked); `tests/property/test_b0_oracle_agreement.py` (2 properties; every intermediate equals the oracle's) | pass (1 B0 defect found and fixed, A005 §8) |
| P33-06 | BD-01/04/05 B0 orchestration, configuration, raw proposal, templates | `baselines/b0.py`, `decision.py`, `config.py`, `proposal.py`, `templates.py`; `schemas/b0_raw_proposal.schema.json` | `tests/unit/baselines/test_b0.py` (29) | pass |
| P33-07 | BD-06 diagnostic separation, no protected access, no shortcuts | `evaluation/b0_oracle_intent.py`; `B0_DIAGNOSTIC_PROTOCOL.md` | `tests/leakage/test_b0_isolation.py` (30); `test_module_boundaries.py` (132); `test_b0.py` interface, renaming, permutation and label tests | pass (static and interface level; runtime isolation **not** established) |
| P33-08 | BD-07 development execution | `scripts/run_b0_development.py` | `tests/integration/test_b0_development.py` (5); `p3_3_verification/10_b0_development.log` | 0 implementation disagreements; B0 results reported, not asserted |
| P33-09 | Originals and historical artifacts unchanged | `HISTORICAL_ARTIFACTS_P3_2.sha256` (new) | `verify_source_integrity.py`; `shasum -c` on all four manifests; `test_historical_artifacts.py` (64) | pass |

## P3.4 (December 2026; Amendment 006)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P34-01 | A006 §3 bounded parser correction, versioning | `baselines/parser.py` (0.2.0), `intent.py` (0.2), `proposal.py` (RAW-0.2), `decision.py` (B0 0.2.0); `history/b0_v0_1_0/`; `B0_PARSER_AUDIT.md`; `B0_SUPPORTED_GRAMMAR.md` §7 | `tests/unit/baselines/test_parser_audit.py` (380); `test_parser.py` (1 row updated); B0 development figures unchanged | pass |
| P34-02 | A006 §6 common interface, configs, schemas | `representations/base.py`, `facts.py`, `semantics.py`, `instructions.py`, `__init__.py`; `configs/representations/`; 3 new schemas | `tests/unit/representations/test_representations.py` (51); `test_json_schemas.py` | pass |
| P34-03 | A006 §§7–8 T0, T1 | `t0_narrative.py`, `t1_structured.py` | unit tests (traceability, raw text, equivalence); preservation coverage on smoke | pass |
| P34-04 | A006 §9 T2 | `t2_masked.py` | unit (robust states, CAUTION, UNSAFE/empty, INSUFFICIENT, OOD, permutation); `tests/property/test_representation_properties.py`; smoke 35/35 = production, 0 false admissions/restrictions vs oracle | pass |
| P34-05 | A006 §10 T3 | `t3_delegated.py`; `operations.py`; `DELEGATION_OPERATION_REGISTER.md` | unit (scheduled/unscheduled Delay, exact duration, cross-midnight, evidence support, provenance, no ranking); independent recomputation | pass |
| P34-06 | A006 §§11–12 preservation and empty sets | `evaluation/preservation.py`; `scripts/run_representations_development.py` | `tests/unit/representations/test_preservation.py` (13, hand-written reference views); `tests/integration/test_representations_development.py` (7) | pass (structural only) |
| P34-07 | A006 §13 accounting | `operations.py`, `evaluation/representation_accounting.py`, `Measurement` | unit accounting-role test; smoke summary | pass |
| P34-08 | A006 §14 leakage, LK08 | `evaluation/representation_leakage.py` | `tests/leakage/test_representation_isolation.py` (56: allowlist, no I/O, identifiers, 17 + 3 contaminations); LK08 activated in `test_public_export_isolation.py`; `test_module_boundaries.py` | pass (static; UR05 open) |
| P34-09 | Freeze P3.3, preserve history | `HISTORICAL_ARTIFACTS_P3_3.sha256` (40); `schemas/history/p3_3/` | `test_historical_artifacts.py` (105); `shasum -c` on all five manifests; `verify_source_integrity.py` | pass |

## P3.5 (December 2026; Amendment 007)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P35-01 | A007 §§2–3 common schema, parser, binding, B0 adapter | `verification/proposal.py`, `binding.py`, `b0_adapter.py`; 3 schemas | `tests/unit/verification/test_proposal_parsing.py`, `test_b0_adapter.py`; schema tests; parser property; mutants V18–V19 | see P3.5 report |
| P35-02 | A007 §4 verifier V01–V16, expiry | `verification/verifier.py` | `test_verifier.py` (VT01–VT08 and binding, mapping, evidence, OOD, expiry); verifier soundness property vs oracle; mutants V1–V13 | see P3.5 report |
| P35-03 | A007 §5 raw output and interventions | `records.py`, `pipeline.py` | `test_pipeline.py` (raw unchanged, immutability, hash); integration interception | see P3.5 report |
| P35-04 | A007 §6 UR11 reason register | `reason_codes.py`; `REASON_CODE_REGISTER.md` | `test_reason_codes.py`; mutants V14–V15 | see P3.5 report |
| P35-05 | A007 §7 UR11-A rendering | `rendering.py`; `SCOPE_PRESERVING_RENDERING.md` | `test_rendering.py` (7 templates, CAUTION, EN/MS); mutants V16–V17 | see P3.5 report |
| P35-06 | A007 §8 rejection policy | `verifier.py`, `records.py`; `VERIFIER_PROTOCOL.md` §5 | `test_verifier.py`; integration scripted failures | see P3.5 report |
| P35-07 | A007 §9 evaluation boundary | `evaluation/scoring.py`; `tests/leakage/test_verification_isolation.py`; `test_module_boundaries.py` | allowlist, no I/O, identifiers, negative controls, canary scan; mutant V13 | see P3.5 report |
| P35-08 | A007 §§10–11, 14 metrics | `evaluation/metrics.py`; `METRIC_REGISTER.md` | `test_metrics.py`; mutants E6, E7, E10 | see P3.5 report |
| P35-09 | A007 §12 counterfactual binding | `evaluation/counterfactual.py`; protocol doc | `test_counterfactual.py` (hand-derived G1–G8, C1/C3); mutant E8 | see P3.5 report |
| P35-10 | A007 §13 utility and regret | `evaluation/scoring.py` | `test_scoring.py` (D05.3: regret 1, abstraction 1, LOSS_OF_REPRESENTABILITY); decomposition property; mutants E3, E4 | see P3.5 report |
| P35-11 | A007 §§15–16 run record, policies | `records.py`, `pipeline.py` | `test_pipeline.py` | see P3.5 report |
| P35-12 | A007 §§18, 20 development run, freeze | `scripts/run_verification_development.py`; `HISTORICAL_ARTIFACTS_P3_4.sha256` | `tests/integration/test_verification_development.py`; `test_historical_artifacts.py` | see P3.5 report |

## P3.6 (December 2026; Amendment 008)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P36-01 | A008 §1 CF-C1/C2 counterfactual binding 1.1 | `evaluation/counterfactual.py`; `COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md` | `test_counterfactual.py` (negative control, nonzero binding, three rates); mutants C1–C5 | see P3.6 report |
| P36-02 | A008 §2 SYN-EXPIRY/1 boundary, delivery-eligibility audit | `evaluation/delivery_eligibility.py`; verification dev driver | `test_delivery_eligibility.py`; `test_verification_development.py`; mutants D1–D2 | see P3.6 report |
| P36-03 | A008 §3 T0-SEM | `evaluation/t0_semantics.py`; `T0_SEMANTIC_REVIEW.md` | `test_t0_semantics.py`, `test_t0_semantics_population.py`; mutants S1–S3 | see P3.6 report |
| P36-04 | A008 §5 adapter interface, §15 B0 | `adapters/base.py`, `solvers.py`; `SOLVER_ADAPTER_SPECIFICATION.md` | `test_adapter_base.py`; B0 regression in `test_execution_attempts.py`; mutants X1, X7, X20 | see P3.6 report |
| P36-05 | A008 §6 model register | `adapters/models.py`; `configs/models/model_register_v0_1.json` | `test_resources_hardware_models.py`; mutant X18 | see P3.6 report |
| P36-06 | A008 §§7–8 prompts, tokens, context | `adapters/prompting.py`, `tokenization.py` | `test_prompting_and_tokens.py`; context tests; mutants X2, X13–X17 | see P3.6 report |
| P36-07 | A008 §§9–11 timing, memory, energy | `adapters/resources.py`; `RESOURCE_MEASUREMENT_PROTOCOL.md` | `test_resources_hardware_models.py`; mutants X9, X11, X12 | see P3.6 report |
| P36-08 | A008 §12 hardware profiles | `adapters/hardware.py` | identifying-data test; mutant X19 | see P3.6 report |
| P36-09 | A008 §§13–14 policies and failures | `verification/execution.py`; `EXECUTION_POLICY_REGISTER.md` | `test_execution_attempts.py`; mutants X3–X6, X8, X10 | see P3.6 report |
| P36-10 | A008 §17 resource metrics | `evaluation/resource_metrics.py`; `METRIC_REGISTER.md` §7 | `test_resource_metrics.py`; mutants R1–R3 | see P3.6 report |
| P36-11 | A008 §18 development run and freeze | `scripts/run_execution_development.py`; `HISTORICAL_ARTIFACTS_P3_5.sha256` | `test_execution_development.py`; `test_historical_artifacts.py` | see P3.6 report |

## P3.7 (Amendment 009)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| P37-01 | A009 §2 R8-05 artifact integrity | `experiments/artifacts.py` | tamper tests (memory, timing, worker report, identity, content) | see P3.7 report |
| P37-02 | A009 §3 R8-07 memory | `adapters/resources.py` (unchanged), `worker_report.worker_hwm_bytes` | isolated B0 test; A009 §3 table | see P3.7 report |
| P37-03 | A009 §5–6 UR05 solver isolation | `experiments/isolation.py`, `worker_main.py` | `test_isolated_execution.py` (denial, positive, negative control) | see P3.7 report |
| P37-04 | A009 §7 process execution | `WorkerProcess`, `IsolatedWorkerAdapter` | non-cooperative, partial, OOM, flood, cleanup, cold-reload tests | see P3.7 report |
| P37-05 | A009 §8 LM binding 1.1 | `experiments/lm_binding.py` | `test_artifacts_and_lm_binding.py` | see P3.7 report |
| P37-06 | A009 §9–12 runner, manifests, evaluation boundary, scenarios | `experiments/runner.py` | `test_experiment_runner.py` | see P3.7 report |
| P37-07 | A009 §13 review packet | `scripts/build_human_review_packet.py` | `test_human_review_packet.py` | see P3.7 report |
| P37-08 | A009 §15 LK10 text; P3.6 freeze | leakage test; `HISTORICAL_ARTIFACTS_P3_6.sha256` | `test_historical_artifacts.py` | see P3.7 report |

## P4.1-R1 (Amendment 010)

| ID | Requirement | Implementation | Verification | Result |
|---|---|---|---|---|
| R1-01 | A010 §2 P41-10/03 semantics 0.2 | `representations/semantics.py`; `t{0..3}_v0_2.json`; builders, preservation, leakage | `test_p4_1_r1_corrections.py` (boundary table, text); representations development v0.2 | see P4.1-R1 report |
| R1-02 | A010 §3 P41-19 attribution | `evaluation/scoring_v11.py`, `metrics_v11.py`; runner | `test_p4_1_r1_corrections.py`; `run_p4_1_r1_rescore.py` | see P4.1-R1 report |
| R1-03 | A010 §4 P41-21 MET10 | `metrics_v11.py` (`_MET10`, `numerical_coverage`) | `test_p4_1_r1_corrections.py`; rescoring | see P4.1-R1 report |
| R1-04 | A010 §5 P41-04 | `representations/instructions.py` (0.2) | PREFERRED/no-Delay fixture test | see P4.1-R1 report |
| R1-05 | A010 §7 P41-11/13/14 | `adapters/prompting.py` (`A01-OUTPUT-INSTR-1.1`) | guide/register consistency test | see P4.1-R1 report |
| R1-06 | A010 §9 P41-06 | `verification/reason_codes.py`, `rendering.py` (1.1 path) | STALE wording test; supplement §C | see P4.1-R1 report |
| R1-07 | A010 §13 freeze | `HISTORICAL_ARTIFACTS_P3_7.sha256`, `schemas/history/p3_7/` | `test_historical_artifacts.py` | see P4.1-R1 report |
