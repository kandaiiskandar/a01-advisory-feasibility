# P4.6-C0.1-P2-D — Generator and Construction Lineage Inspection

**Phase:** P4.6-C0.1, Pass 2, Module D only.
**Date:** 17 December 2026.
**Mode:** static, read-only inspection. This Markdown report is the only file created.
**Disposition:** see §36.

Locator convention: `[repository-relative-path:start–end]`. Evidence classes follow the P2-D prompt §36 (VERIFIED_NORMATIVE_TEXT, VERIFIED_SOURCE_CODE, VERIFIED_EXISTING_ARTIFACT, VERIFIED_TEST_DEFINITION, STATIC_BEHAVIOUR_INFERENCE, HISTORICALLY_REPORTED_GENERATION_RESULT, HISTORICALLY_REPORTED_TEST_RESULT, PROPOSED_REQUIREMENT, CONFLICTING_REQUIREMENTS, NOT_LOCATED, UNVERIFIED_GENERATION_BEHAVIOUR). Path abbreviations used in prose only (locators always give full paths):
- `<R1A>` = `docs/research/external_sources/P4_6_C0_R1/R1_A/academic`
- `<R1B>` = `docs/research/external_sources/P4_6_C0_R1/R1_B`

Nothing in this report was produced by running the generator, the partitioner, the leakage checks, the oracle, the test suite or any application code. Every statement about runtime behaviour is either a historical report or a static inference, and is labelled as such.

---

## 1. Executive summary

1. **Generator 1.0 exists and is small.**
   - It is `a01-syn-generator` 1.0.0 [src/a01/generators/synthetic.py:35–36], driven by `scripts/build_smoke_dataset.py`.
   - Pipeline: one deterministic draw per (family, profile, attempt) cell → strict schema validation → static export check → independent oracle → oracle-only family invariant → `pattern_status` filter → bounded retry → union-find components → all-SMOKE assignment → three manifests [scripts/build_smoke_dataset.py:1–12].
2. **The only generated population is `smoke_v1`.** Its bytes were verified against all three of its manifests and the P3.2 historical manifest. The values recorded in its artifacts:
   - 35 cases from 36 cells (S08-K1 is incompatible);
   - 12 template groups, 35 parent groups and 12 leakage components;
   - partition SMOKE for every case; 0 rejected attempts; 35 distinct per-cell seeds;
   - languages: 12 `en`, 12 `ms`, 11 `mixed`;
   - governance: 24 SAFE, 8 CAUTION, 3 UNSAFE;
   - population classes: 11 A, 4 B, 20 C.

   No development, calibration, held-out, pilot or supplementary population exists.
3. **In Generator 1.0, construction grouping is the same as family grouping.**
   - `template_group_id = "TG-{family}"` [src/a01/generators/synthetic.py:581–581].
   - `parent_group_id = "PG-{case_hex}"`, one per case [src/a01/generators/synthetic.py:582–582].
   - The build script never populates the `related` lineage keys [scripts/build_smoke_dataset.py:331–339].

   As a result, every leakage component equals a whole S01–S12 family. A01-SYN therefore has at most 12 independent units under the current rules. Any non-smoke allocation produced by the existing allocator would be family-disjoint by construction (STATIC_BEHAVIOUR_INFERENCE). A005 §6B already records that "additional seeds do not create independent logical templates" [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:93–93].
4. **Lineage.**
   - The union-find mechanism is generic and transitive [src/a01/generators/splitting.py:51–68], with a test showing A–B–C chaining [tests/unit/generators/test_splitting.py:36–48].
   - No translation, paraphrase, permutation, matched-contrast, skeleton or duplicate relation is produced or recorded.
   - There is no directed provenance model; only undirected group keys exist.
5. **Scenario invariants are oracle-checked and do not depend on any solver.**
   - S01–S12 invariants are predicates over the independent oracle's result plus the protected interpretation [reference_oracle/family_invariants.py:1–22].
   - The oracle imports no `a01` module [reference_oracle/__init__.py:1–7].
   - S02a/b and S03a/b are documented requirements but are not implemented [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:60–66].
   - S09a/b, CPLX and PILOT-DEP exist only as proposals or as recorded constraints.
6. **Reference generation is independent of the production evaluator and of every solver.**
   - Gold preference interpretations, however, are *stipulated by the generator* (`GENERATOR_TEMPLATE_STIPULATED`) [src/a01/generators/synthetic.py:565–565].
   - The B0 grammar was written from the same templates [docs/implementation/B0_SUPPORTED_GRAMMAR.md:119–121].
   - So B0's reading of the text and the reference label share one author's interpretation.
7. **B0 linguistic contamination (H6) is structural, not incidental.**
   - Every generated sentence comes from four constant tables (ambiguous return, override, low fuel, three postponement sentences) and three time-parameterized functions (hard return, soft return, soft departure) [src/a01/generators/templates.py:16–91].
   - The parser lexicon includes "the generator's Malay forms" [docs/implementation/B0_SUPPORTED_GRAMMAR.md:192–192].
   - The six "future template variants" proposed in A006 are already pinned as B0 positive controls [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:29–36].
   - New seeds do not create unseen linguistic structure.
8. **H3 identifiability.**
   - In `smoke_v1`, candidate count, plausible-state count, soft-criteria count and dependency structure are perfectly aligned with the profile K (3/1/1/INDEPENDENT, 5/2/2/CONDITIONAL, 8/4/3/INTERACTING) [data/administrative/smoke_v1/case_administration.jsonl: `measured_complexity`].
   - Clause count saturates at 5. Evidence count varies only through family mechanics.
   - Together with P2-C's fixed DAG (d = 8/8/5/5 and b = 2), current generation provides no independently varied structural predictor.
9. **Rejection and selection.**
   - Acceptance requires the oracle invariant and `pattern_status == DEFINED` [scripts/build_smoke_dataset.py:295–311].
   - The bound of 8 comes from configuration, not from a normative source [configs/generation/smoke_v1.json:10–10].
   - Historical rejections: 0. No population was ever conditioned on a solver or on the production evaluator.
10. **Discrepancies and decisions.** There are 13 new discrepancies (P2D-GD-01–13) and 13 new decision requirements (P2D-DQ-01–13). The acceptance criteria are 36/36 PASS, 7 of them explicitly labelled PASS (limited). No readiness status was changed.

---

## 2. Researcher acceptance and authorization

Recorded verbatim from the researcher's P2-D message, §1:

> I accept the P4.6-C0.1-P2-C Computational Configurations and Runtime Inspection Report within its documented inspection scope and recorded limitations.
>
> This acceptance acknowledges the inspection findings. It does not resolve P2C-CD-01–10, approve RC-C01–12, establish scientific readiness or authorize implementation.
>
> The reported acceptance table contains seven explicitly labelled PASS-with-limitation entries, while its summary reports nine. Retain this as a reporting clarification for subsequent consolidation.
>
> I now separately authorize P4.6-C0.1-P2-D — Generator and Construction Lineage Inspection.
>
> This authorization applies only to Module D of Pass 2.

**Reporting clarification carried forward (RCL-P2C-01).**
- The P2-C summary reported nine PASS-with-limitation entries, but the P2-C table labels seven explicitly.
- The P2-C report is not modified here (an existing report).
- The discrepancy is retained for C0.1 consolidation.
- This report counts its own limited PASS entries directly from its table (§33).

No separate acceptance file was created.

---

## 3. Repository and integrity preflight

| Item | Observed value | Method |
|---|---|---|
| Repository | `a01-advisory-feasibility` at `<REPO>` | path |
| Branch | `main` | `git branch --show-current` |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` | `git rev-parse HEAD` |
| Ahead of `origin/main` | 22 | `git rev-list --count` |
| Tracked modifications / deletions | 0 | `git diff --name-only` |
| Staged changes | 0 | `git diff --cached --name-only` |
| Untracked files (before this report) | 37 | `git status --porcelain --untracked-files=all` |
| Registered-source root | `docs/research/external_sources/P4_6_C0_R1/` | listing |
| Dataset directories | `data/synthetic/smoke_v1`, `data/administrative/smoke_v1`, `data/protected_references/smoke_v1`; empty placeholders `data/{fixtures,historical,domain_reviewed,manifests}` (`.gitkeep` only); `data/raw/aai2026/README.md` only | `find data -type f` |

The state matches P2-C.

**Integrity verification (byte hashing of existing files only; no generator or validation code executed):**

| Manifest | Result |
|---|---|
| `MANIFEST.sha256` (28 V1.0 originals) | 28/28 OK; manifest file SHA-256 prefix `36bfac8b772b9f1d` |
| Registered root `MANIFEST.sha256` | 23/23 OK |
| R1-A / R1-B / R1-C manifests | 6/6, 10/10, 3/3 OK |
| `registration/REGISTRATION_MANIFEST.sha256` | 4/4 OK |
| `smoke_v1.public.manifest.json` file list | `cases.jsonl` OK |
| `smoke_v1.administrative.manifest.json` file list | 3/3 OK |
| `smoke_v1.protected.manifest.json` file list | 3/3 OK |
| `HISTORICAL_ARTIFACTS_P3_2.sha256` (includes the three smoke manifests and `configs/generation/smoke_v1.json`) | 30/30 OK |
| Other historical manifests (P3.1-R1, P3.3–P3.7, base) | 13, 40, 55, 47, 53, 62, 17: all OK |

**Integrity limitations.**
- **What was checked.** Verification confirms that the present bytes equal the hashes recorded in the manifests. P2-B's distinction applies: a manifest hash shows that the bytes have not changed since the manifest was written. It does not show that the generation inputs were the approved ones.
- **Source state at generation.** The administrative manifest records `git_tree_dirty: true` with base commit `21e61a2…` [data/administrative/smoke_v1/smoke_v1.administrative.manifest.json: `source_identity`]. The generator source was therefore identified by content hash (`source_sha256`), not by a clean commit.
- **Source hash not recomputed.** I did not recompute that source hash: doing so means reproducing the build's hashing procedure, which is code execution in spirit. It remains UNVERIFIED.
- **Determinism evidence.** Byte-identical rebuilds are HISTORICALLY_REPORTED [docs/reports/P3_2_REPORT.md:70–70; docs/reports/p3_7_verification/08_smoke_rebuild.log:1–5].

---

## 4. Governing source inventory

| Source | Exact path and section | Version | Authority | Applicable population | Relevant requirement | Limitation |
|---|---|---|---|---|---|---|
| D04 §11 | [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | V1.0 original | Normative original | All evaluation | Family-disjoint dev/cal/test; related variants together; seeds ≠ independent scenarios | Amended operationally by A001 (§12) |
| D04 K_F, H1–H6 | [docs/research/D04_FORMAL_SPECIFICATION.md:97–97], [docs/research/D04_FORMAL_SPECIFICATION.md:143–151] | V1.0 | Normative | Scientific | Structural vector; hypotheses | Operationalization open (P2C-CD-05) |
| D05 Pass 1 | [docs/research/D05_PASS_1_ADVISORY_TASK.md:23–23] | V1.0 | Normative | A01-SYN | S01–S12 illustrative behaviours | Illustrative numbers only |
| D05 Pass 2 | [docs/research/D05_PASS_2_DATASET_DESIGN.md:11–31] | V1.0 | Normative | Smoke, pilot (360), HIST, DOM | Family invariants (l.11), K(T) and profiles (l.14), generator pipeline (l.16), annotation (l.19), splits and sizes (l.25), JSONL fields (l.28), DT01–15 (l.31) | Pilot 360 not built; "independently constructed and reviewed" preferences not met by stipulation |
| D05 Pass 3 | [docs/research/D05_PASS_3_IMPLEMENTATION.md:10–10] | V1.0 | Normative | Smoke | Generator modules, provisional master seed 20261211 | Module names differ from implementation |
| A001/DR-001 | [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35] | Amendment | Researcher-accepted amendment of D04 §11 | Primary pilot | Four identifiers; grouped, stratified; families may cross; family-disjoint optional | Adequacy for construction-disjoint is RQ-01 |
| A002 | [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:104–106] | Amendment | Amendment | Held-out | References outside solver boundary | Applicability scan only |
| A003 | [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:156–156] | Amendment | Amendment | CAUTION families | NQ-2 (Delay with Go) | Scan only |
| A004 | [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:14–187] | Amendment | Governing for P3.2 dataset | Smoke, future pilot | DS-01–DS-09; NQ-3–NQ-6 | P3.2 scope: smoke only |
| A005 | [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:55–96] | Amendment | Governing | Pass 4 dataset | S02a/b, S03a/b; §6 A–D readiness findings | Requirements, not implemented |
| A006 | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:25–38] | Amendment | Governing | Template text | UR10 preliminary; future template variants (proposals) | Variants are B0-exposed |
| A007 | [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:67–67] | Amendment | Governing | — | No pilot generation | Scan only |
| A008 §2 | [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–100] | Amendment | Governing | Pilot, benchmark | SYN-EXPIRY/1; future dataset departure constraint | Not implemented in generator |
| A009 §1 | [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:17–19] | Amendment | Governing | Pilot | PILOT-DEP | Generator configuration absent |
| A010 | [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:9–12] | Amendment | Governing | — | No pilot or held-out data | Scan only |
| Scenario compatibility matrix | [docs/implementation/SCENARIO_COMPATIBILITY_MATRIX.md:37–130] | P3.2 + A005 corrections | Operational definitions | Smoke | Family constructions and invariants; compatibility; per-cell results; population classes | Operational, artificial |
| B0 grammar | [docs/implementation/B0_SUPPORTED_GRAMMAR.md:117–155] | B0 0.2.0 | Implementation doc | B0 | Phrase table; development bias | Template-derived |
| B0 parser audit | [docs/implementation/B0_PARSER_AUDIT.md:50–60] | P4.1-R1 | Report | Smoke | 35/35 template-level | Not capability evidence |
| Readiness register | [docs/implementation/PASS_4_READINESS_REGISTER.md:15–37] | Current | Repository register | Pass 4 | TPL-GRP … LK10 | Statuses unchanged here |
| Decision register amendments | [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:92–92] | DR50 | Decision | Pass 4 | S02a/b, S03a/b as readiness requirements | — |
| P3.2 report | [docs/reports/P3_2_REPORT.md:47–70] | Historical | Report | Smoke | Counts, determinism | Historical |
| P3.7 report | [docs/reports/P3_7_REPORT.md:61–67] | Historical | Report | Smoke | Rebuild matches; LK10 skipped | Historical |
| AM01 §§10–12 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:165–197] | V1.0 working | Registered planning source | Proposed | Families, variants, classes, language, reference, partition | Proposal |
| AM02 §§5–7, 13 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:79–103], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:147–153] | V1.0 working | Planning | Proposed | Invariants incl. variants; CX01–18; CC/LC; grouping; Designs A–C; pilot | Not approved |
| AM03 MCB02, MCB23 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:281–287], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455] | V1.0 | Planning | Proposed | Construction-disjoint pending; pilot conflict unresolved | Pending |
| AM04 rows | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:151–269] | V1.0 | Planning | Proposed | Closure evidence for TPL-GRP … INPUT-INTEGRITY | No closure |
| B1 digest | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–16] | Digest | Planning (RD-01–04) | Proposed | Construction-disjoint; separate pilot; diversity; language | Digest, not verbatim (AD-13) |
| B4 digest | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:1–38] | Digest | Proposed design | Proposed | Generator 2.0, lineage graph, GENERATION-MANIFEST-2.0, G-AC01–20 | Reconstructed; GI01–16 NOT_LOCATED |
| B5 digest | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:9–33] | Digest | Proposed design | Proposed | STAT-CASE-1.0 grouping fields | Proposed |
| P2-A | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:406–445] | Accepted report | Inspection evidence | — | AD-03 partition analysis | — |
| P2-C | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:998–1024] | Accepted report | Inspection evidence | — | P2C-CD-05/06/10; RC-C02/10/12 | — |

**Not located:**
- the original Generator 2.0 requirement identifiers GI01–GI16;
- the verbatim G-AC01–G-AC20 wording (the B4 digest calls them "Reconstructed criteria; untested" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:34–34]);
- any authoritative definitions of S09a/b, CPLX or the simulated-delivery offset beyond one-line proposals.

Status: NOT_LOCATED (AD-13).

**Not opened in this module:** `ARTIFACT_MANIFEST_SPECIFICATION.md`, `REFERENCE_ISOLATION_DESIGN.md` and `SYNTHETIC_UTILITY_RUBRIC.md`. The implemented schema code was inspected instead (§24).

---

## 5. Existing generator architecture

**Implementation (VERIFIED_SOURCE_CODE):**
- `src/a01/generators/` contains `synthetic.py` (584 lines), `templates.py` (91), `profiles.py` (138), `splitting.py` (116), `export.py` (192) and `manifests.py` (68).
- `scripts/build_smoke_dataset.py` (500) is the only driver.
- The D05 Pass 3 module names `scenario_families.py` and `complexity.py` [docs/research/D05_PASS_3_IMPLEMENTATION.md:10–10] do not exist. Their roles are merged into `synthetic.py` and `profiles.py`.

| Stage | Responsible implementation | Input | Output | Validation | Failure handling | Persistence |
|---|---|---|---|---|---|---|
| Config load | [scripts/build_smoke_dataset.py:239–250] | `configs/generation/smoke_v1.json` | families, profiles, seed, bound, output dirs | Frozen-tree guard [scripts/build_smoke_dataset.py:241–247] | `FrozenDatasetError` | config hash in manifest |
| Compatibility | [src/a01/generators/profiles.py:59–64] | (family, profile) | INCOMPATIBLE cell | test [tests/unit/generators/test_generator.py:29–33] | cell recorded, 0 attempts | `cells.json` |
| Governance assignment | [src/a01/generators/profiles.py:47–57] | (family, profile) | SAFE/CAUTION/UNSAFE | none beyond table | — | `cells.json`, protected refs |
| Seed derivation | [src/a01/generators/synthetic.py:59–61] | name/version, master, family, profile, attempt | 64-bit seed | determinism test [tests/unit/generators/test_generator.py:40–46] | — | admin `source_provenance.seed` |
| Preference construction | [src/a01/generators/synthetic.py:111–145] | family, profile, governance | `Prefs` (hard, ambiguous, soft, postponement, override) | — | — | protected intent |
| Role plan (construction logic) | [src/a01/generators/synthetic.py:182–271] | family, profile, prefs | shuffled role list | `GenerationInfeasibleError` | attempt REJECTED, logged | `invariant_checks.jsonl.role_plan` (protected) |
| Evidence construction | [src/a01/generators/synthetic.py:346–366] | family, variable roles | evidence records | dataset rules [src/a01/generators/export.py:153–171] | — | public case |
| Candidate construction | [src/a01/generators/synthetic.py:381–430] | roles, attributes | candidate plans | schema | infeasible → rejected | public case |
| Text rendering | [src/a01/generators/synthetic.py:431–452] | prefs | language, raw text | none (no linguistic check) | — | public case |
| Gold interpretation | [src/a01/generators/synthetic.py:461–490], [src/a01/generators/synthetic.py:561–569] | prefs | `A01-INTENT-1.0` record + canary | schema | — | protected |
| Schema validation | [src/a01/generators/synthetic.py:571–572] | JSON | validated models | strict Pydantic | exception | — |
| Export validation | [scripts/build_smoke_dataset.py:284–293] | canonical case + canary | problems list | allowlist, protected vocabulary, IDs, dataset rules [src/a01/generators/export.py:1–13] | REJECTED `EXPORT_INVALID` | log |
| Reference oracle | [scripts/build_smoke_dataset.py:295–295] | case, contract, gold intent | `OracleResult` | — | — | protected references |
| Family invariant | [scripts/build_smoke_dataset.py:296–301] | oracle result | PASS/FAIL | [reference_oracle/family_invariants.py:181–184] | REJECTED `INVARIANT_FAILED` | log, `invariant_checks` |
| Pattern filter | [scripts/build_smoke_dataset.py:302–310] | `pattern_status` | DEFINED only | — | REJECTED `PATTERNS_*` | log |
| Bounded retry | [scripts/build_smoke_dataset.py:273–327] | attempts 0…7 | GENERATED or FAILED_AFTER_MAX_ATTEMPTS | test [tests/unit/generators/test_generator.py:101–121] | cell failure recorded | `cells.json`, log |
| Maximum cases | [scripts/build_smoke_dataset.py:328–329] | accepted count | — | > 36 aborts | `SystemExit` | — |
| Grouping | [scripts/build_smoke_dataset.py:331–339] | TG, PG (no `related`) | component per case | [src/a01/generators/splitting.py:51–68] | — | admin records |
| Partitioning | [src/a01/generators/splitting.py:99–100] | components | all SMOKE | — | — | admin `partition` |
| Record assembly | [scripts/build_smoke_dataset.py:340–383] | accepted cases | public, admin, intent, reference, invariant records | Pydantic | — | — |
| Export | [scripts/build_smoke_dataset.py:385–398] | payloads | 7 files | — | — | three directories |
| Post-write public check | [scripts/build_smoke_dataset.py:400–403] | `cases.jsonl` | leaks | `validate_public_lines` | abort | — |
| Manifests | [scripts/build_smoke_dataset.py:413–481] | files | 3 `A01-ARTIFACT-1.0` manifests | model validator [src/a01/domain/artifacts.py:136–150] | — | three manifests |
| Freeze | [scripts/build_smoke_dataset.py:235–247], `HISTORICAL_ARTIFACTS_P3_2.sha256` | — | refusal to overwrite in-tree | test (`test_build_refuses_to_overwrite…`) | `FrozenDatasetError` | historical manifest |
| Leakage detection | **not a separate stage**: static export checks only | — | — | — | — | — |
| Non-SMOKE allocation | [src/a01/generators/splitting.py:71–96] | components, targets, salt | case → partition | unit tests | — | **never invoked by any driver** |

**Pipeline (evidence-based):**

```
[IMPLEMENTED] smoke_v1.json ─► for family × profile (fixed nested order):
                                 INCOMPATIBLE? ─► record, skip
                                 for attempt in 0..7:
                                   cell_seed(name/version|master|family|profile|attempt) ─► Random
                                   prefs ─► roles ─► attributes ─► candidates ─► evidence ─► text
                                   gold intent (stipulated) ─► strict schema
                                   export check ─✗─► REJECTED(EXPORT_INVALID)
                                   oracle(case, contract, intent, legacy semantics)
                                   family invariant ─✗─► REJECTED(INVARIANT_FAILED)
                                   pattern_status≠DEFINED ─✗─► REJECTED(PATTERNS_*)
                                   ACCEPTED ─► break
[IMPLEMENTED] union-find(TG, PG) ─► all SMOKE ─► 7 payload files ─► public re-check ─► 3 manifests
[IMPLEMENTED, UNUSED] assign_partitions(targets, salt)   (no driver)
[PROPOSED]   lineage graph, construction signature, pilot population, delivery offset,
             GENERATION-MANIFEST-2.0, stratified allocation (B4)
[UNVERIFIED] behaviour at any seed other than 20261211 for complete datasets; rejection rates
```

The generator imports only `a01.domain` and `a01.generators`; the generators never import the oracle or `a01.contracts` [tests/integration/test_module_boundaries.py:121–125] (VERIFIED_TEST_DEFINITION, not executed).

---

## 6. Existing population and artifact inventory

**`smoke_v1`.** Classification: VERIFIED_EXISTING_ARTIFACT, with values read from the artifacts themselves.

| Field | Value | Source |
|---|---|---|
| Identifier | `A01-SYN-SMOKE` config 1.0.0; artifacts `A01-SYN-SMOKE-PUBLIC/-ADMIN/-PROTECTED` | [configs/generation/smoke_v1.json:1–18]; manifests |
| Purpose | SMOKE; "disposable … must never be counted as held-out data" | [configs/generation/smoke_v1.json:5–5] |
| Generator version | `a01-syn-generator` 1.0.0 | admin manifest `generator` |
| Cases | 35 (`counts.cases`; 35 lines in `cases.jsonl`) | all three manifests |
| Cells | 36: 35 GENERATED, 1 INCOMPATIBLE (S08-K1) | `cells.json` |
| Profiles | K1 11, K2 12, K3 12 | `cells.json` |
| Scenario families | 12 | admin records |
| Template groups | 12 (`TG-S01`…`TG-S12`) | admin `counts.template_groups`; records |
| Parent groups | 35 (one per case) | admin `counts.parent_groups` |
| Distinct recorded constructions | **no construction field**. Protected `role_plan` multisets: 29 distinct among 35, driven by profile size and random filler roles, not by distinct logical designs | `invariant_checks.jsonl` |
| Leakage components | 12 | admin `counts.leakage_components`; 12 distinct `leakage_component_id` values |
| Partitions | SMOKE × 35 | admin records |
| Rejected attempts | 0 (35 log entries, all ACCEPTED at attempt 0) | `generation_log.jsonl`; admin counts |
| Seed policy | master 20261211 (published D05.3 value); 35 distinct per-cell seeds | config; admin `source_provenance.seed` |
| Language | en 12, ms 12, mixed 11 | `cases.jsonl` `user_preferences.language` |
| Governance | SAFE 24, CAUTION 8, UNSAFE 3 | `cells.json` |
| Population class | A 11, B 4, C 20 | `references.jsonl` `population_class` |
| Oracle semantics | pinned legacy `A01-ORACLE-1.0.0` | [scripts/build_smoke_dataset.py:69–69]; [reference_oracle/__init__.py:13–14] |
| Export location | three directories under `data/` | config `outputs` |
| Historical usage | P3.3–P4.1-R1 development: B0 development, representations, verification, runner development (e.g. [docs/reports/P3_7_REPORT.md:75–75]) | reports |
| Freeze status | Frozen: in-tree rebuild refused; manifests and config in `HISTORICAL_ARTIFACTS_P3_2.sha256` | §5 |
| Authorization scope | A004/DS-09 P3.2e "up to 36 smoke cases" | [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:155–168] |

The historical understanding (35 cases, 12 template groups, 12 components, all SMOKE) is **confirmed** against the artifacts. It is not the scientific population: A004/DS-08 and AM02 §7 exclude smoke from independent evidence [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:152–152; docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101].

**Other case collections (none of them is a generated population):**

| Kind | Existing? | Evidence |
|---|---|---|
| Unit-test fixtures | Yes: 15 files in `tests/fixtures/{p3_1,p3_1_r1,p3_2,p3_5,p3_6}` (hand-worked cases, intents, admin records) | file listing |
| Property-test cases | Transient, drawn by Hypothesis at test time; not persisted | [tests/property/test_dataset_properties.py:25–43] |
| Development / calibration / held-out | **No.** `Partition` and `Purpose` enums define the labels only | [src/a01/domain/enums.py:132–138]; [src/a01/domain/artifacts.py:69–75] |
| Pilot (A01-SYN-PILOT) | **No.** No `PILOT` value exists in `Partition` or `Purpose` | same |
| HIST / DOM | **No.** Blocked pending source data and domain validation | [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:168–168] |
| Supplementary language or scenario sets | **No** | — |

---

## 7. Scenario family and invariant inspection

**Source hierarchy.**
- Behavioural intent: D05 Pass 1 [docs/research/D05_PASS_1_ADVISORY_TASK.md:23–23] and Pass 2 [docs/research/D05_PASS_2_DATASET_DESIGN.md:11–11].
- Operational construction and invariants: the matrix §3 [docs/implementation/SCENARIO_COMPATIBILITY_MATRIX.md:37–52], implemented in [src/a01/generators/synthetic.py:182–271] (generator) and [reference_oracle/family_invariants.py:1–22] (oracle).
- Every invariant is a predicate over **oracle output plus the protected interpretation**. No predicate uses a solver, B0 or the production evaluator. The generator therefore establishes the scenario property without querying an evaluated solver (STATIC_BEHAVIOUR_INFERENCE from imports [tests/integration/test_module_boundaries.py:8–10]).

A scenario invariant is a **reference property of the case**, not a preferred solver answer. Acceptable answers are pattern sets computed separately by the oracle [reference_oracle/exhaustive.py:1–7].

| Scenario | Exact invariant (oracle) | Variable features | Existing constructions | Validation | Authority | Remaining gap |
|---|---|---|---|---|---|---|
| S01 | V VALID, fixed-point, unambiguous, \|C\|≥2, exactly one useful | ref return, area, fillers, soft kinds, language | core `top`+`dominated` + fillers | `s01` | D05.1; matrix §3 | one construction |
| S02 | strict raw-utility max among hard-eligible lies outside C | as above | `excluded_top`(LOW)+`alternative`(MEDIUM) | `s02` | matrix §3; A005 | S02a/b not implemented |
| S03 | hard-violating candidate in C strictly better on a soft criterion than every hard-eligible one in C | hard hour 16–18, inclusive flag | `violator`+`compliant` | `s03` | matrix §3; A004 notes | S03a/b not implemented |
| S04 | V VALID, C = ∅ | K1 all excluded; K2 UNSAFE; K3 CAUTION scope-excluded | three profile-specific mechanisms | `s04` | matrix §3 | mechanism confounded with profile and governance |
| S05 | V INSUFFICIENT, MISSING mandatory | no `b1` record | evidence omission; candidates `any` | `s05` | matrix §3 | one mechanism |
| S06 | V INSUFFICIENT, STALE mandatory | `b1` ends 04:00 or 05:00 | evidence expiry at request 05:00 | `s06` | matrix §3 | expiry tied to fixed clock |
| S07 | V INCONSISTENT | conflicted variable | two VALID disjoint records | `s07` | matrix §3 | one mechanism |
| S08 | \|X\|≥2; a trip PASSes in one state and FAILs in another; C ≠ ∅ | K2/K3 only | `robust`+`state_dependent` | `s08` | matrix §3–4 | K1 incompatible |
| S09 | V VALID, C ≠ ∅, per-interpretation useful sets differ | H1 ∈ {14,15}, H2 = H1+2 | `robust_alternative`+`between`; fixed phrase | `s09` | matrix §3; A006 l.37 | S09a/b proposal only; times stipulated, not recoverable from text |
| S10 | C ≠ ∅, unambiguous, Y = ∅ | — | `dominated`×2 (+ NOT_PREFERRED Delay at K3) | `s10` | matrix §3 | — |
| S11 | contract-admissible candidate outside P with override or inconsistent declaration | route change at K2/K3 | `reference_go`+`hidden_departure`(+`route_change`); override sentence | `s11` | matrix §3; A004 notes | governance fixed CAUTION |
| S12 | unambiguous, \|Y\|≥2 | 2 or 3 tops; K3 Delay | `top`×2–3 | `s12` | matrix §3 | — |
| S02a/b, S03a/b | useful (compliant) alternative present / absent | — | **none** | **none** | A005 §4 requirement [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:60–66]; DR50 | DOCUMENTED_NOT_IMPLEMENTED. Utility granularity (A004 NQ-6, corrected by A005) constrains S02a/S03a to K3 three-criteria cases [docs/implementation/SCENARIO_COMPATIBILITY_MATRIX.md:61–63] |
| S09a/b | common useful alternatives present / absent | — | none | none | AM01 / AM02 proposal [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:169–169] | PROPOSED_REQUIREMENT |
| CPLX | — | — | none | none | B1 RD-04; AM04 CPLX | not a scenario; complexity-variable programme (§16) |
| PILOT-DEP | departure strictly later than simulated delivery for trip-authorizing pilot cases | — | none (trivially met in smoke, §23) | delivery audit exists | A008 §2.3; A009 §1 | DOCUMENTED_NOT_IMPLEMENTED |

Columns "required inputs / evidence / candidate / preference / governance / reference condition" are given by the construction and invariant columns. Governance per cell is listed in [src/a01/generators/profiles.py:47–57].

**Dependence on protected information.**
- S03, S09 and S11 invariants read the protected interpretation [reference_oracle/family_invariants.py:75–94], [reference_oracle/family_invariants.py:152–159]. They are therefore definable only in the protected environment. This is consistent with the public/protected separation, because the predicates run only at generation time.
- The family label itself never enters the public case [src/a01/generators/synthetic.py:9–13].

---

## 8. Template and construction identity

| Identity | Existing field | Creation rule | Semantic meaning | Stability | Current limitation |
|---|---|---|---|---|---|
| `case_id` | public `AdvisoryCase.case_id` | `A01S-` + 12 random hex from seeded RNG [src/a01/generators/synthetic.py:534–534] | individual problem | stable for (version, master, family, profile, attempt) | changes when the attempt index changes |
| `template_id` | **NOT_LOCATED**: no field | — | — | — | the D05.2 field list has no template_id |
| `template_group_id` | admin `CaseAdministration` [src/a01/domain/administration.py:71–71] | `TG-{family}` [src/a01/generators/synthetic.py:581–581] | A001: "shared underlying logical or generation template"; implemented as **family** | stable | equals family; cannot express multiple constructions per family |
| Scenario family | admin `scenario_family_id` | config loop | S01–S12 behavioural category | stable | protected; also implied by TG |
| Parent template | **NOT_LOCATED** | — | — | — | — |
| `parent_group_id` | admin [src/a01/domain/administration.py:72–72] | `PG-{case_hex}` [src/a01/generators/synthetic.py:582–582] | A001: original scenario + controlled variants; implemented as **one per case** | changes with case | no variants produced, so carries no relation |
| Variant identifier | **NOT_LOCATED** | — | — | — | — |
| Construction identifier | **NOT_LOCATED** | — | (B4 proposal) | — | — |
| Construction signature | **NOT_LOCATED** | — | B4 "hash(canonical construction-defining information); exact fields pending" | — | §10 |
| Role plan | protected `invariant_checks.role_plan` | role names of the shuffled plan [scripts/build_smoke_dataset.py:381–381] | partial construction trace | stable per draw | answer-bearing names (`excluded_top`, `violator`); protected only |
| Leakage component | admin `leakage_component_id` | `LC-` + SHA-256 prefix of sorted member case_ids [src/a01/generators/splitting.py:63–67] | union-find component | depends on member set (adding a case changes the id) | membership-derived, not lineage-derived |
| Population | **no field**; artifact `purpose` only | manifest | dataset purpose | — | no PILOT; no per-case population |
| Partition | admin `partition` [src/a01/domain/enums.py:132–138] | `smoke_assignment` | leakage-control partition | — | only SMOKE used |
| Complexity profile | admin `complexity_profile_id` | config loop | K1–K3 | stable | protected |

**Does TG-{family} make family grouping equal to construction grouping?** Yes, for Generator 1.0.
- Every case of one family shares one template node, so union-find merges the whole family into one component (12 families give 12 components, which the artifacts confirm).
- The generator *code* has a single construction branch per family, with profile-specific sub-branches only for S04, S11 and S12 [src/a01/generators/synthetic.py:201–244]. There is therefore no second logical construction to separate.
- Representing several independent constructions within a family would need both new construction branches and a new `template_group_id` rule. Neither exists.

**Kinds of difference, distinguished:**

| Kind | In Generator 1.0 | Independence evidence? |
|---|---|---|
| New random seed (master or attempt) | changes all draws [tests/unit/generators/test_generator.py:49–52] | **No** |
| New generated case | new `case_id`, new `parent_group_id` | **No** |
| Numerical parameter variation | return hours, hard hour, soft targets, fuel classes, area | No: same construction |
| Candidate-order permutation | `rng.shuffle(roles)` [src/a01/generators/synthetic.py:270–270] | No: invariant-preserving by design |
| Translation | language drawn per case; no paired rendering is generated | — (no pairs exist) |
| Paraphrase | none; one wording per template function | — |
| Matched contrast | none | — |
| New logical construction | requires a code change (new role-plan branch) | only route to genuine diversity |

---

## 9. Construction-lineage inspection

| Lineage relationship | Existing representation | Detection mechanism | Partition consequence | Limitation |
|---|---|---|---|---|
| Shared source template | `template_group_id` = family | explicit, by construction | whole family in one component | conflated with family |
| Parent construction | `parent_group_id` (one per case) | explicit | none (singleton) | no parent–child relation recorded |
| Translation | none (`related` keys available but unused) | none | none | not produced |
| Paraphrase | none; LK07 test covers only one draw rendered in two languages [tests/leakage/test_public_export_isolation.py:147–157] | none | none | no paraphrase generator |
| Permutation | none (in-case shuffle only) | none | none | permuted copies not produced |
| Matched contrast | none | none | none | not produced |
| Shared distinctive skeleton | none (role plan is protected and unused for grouping) | none | none | no skeleton canonicalization |
| Exact or near duplicate | none. D05.2 requires a "semantic/near-duplicate check" [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | **NOT_LOCATED** | none | requirement unimplemented |
| Shared historical episode | not applicable (no HIST data) | — | — | — |

**Actual lineage model.**
- The model is flat undirected keys: `GroupKeys(case_id, template_group_id, parent_group_id, related)` [src/a01/generators/splitting.py:24–29].
- Edges run from each case node to a `template:`, `parent:` or `related:` node [src/a01/generators/splitting.py:54–59]. The graph is bipartite case–key and undirected.
- **No directed provenance exists** (no parent→child, source→translation or edge types). The leakage graph is supported only through the generic `related` channel, which has no producer.
- None of the lineage information is public. TG/PG/LC prefixes are on the protected-vocabulary list [src/a01/generators/export.py:93–108].

---

## 10. Logical construction signature assessment

No signature exists. The only canonical hash is a whole-file or whole-record content hash (`canonical`, `sha256_bytes`) [src/a01/generators/manifests.py:19–38], which changes with every sampled value. It is therefore a case-content hash, not a construction signature.

Candidate signature dimensions recoverable from the code (not a definition):

| Candidate dimension | Why it may matter | Represented? | Invariant to surface? | Depends on protected labels? | Risk |
|---|---|---|---|---|---|
| Family construction branch | defines decision logic | implicitly (family) | yes | family is protected | too coarse if alone |
| Role-plan multiset (core roles) | encodes skeleton | `role_plan` (protected) | yes (order shuffled; sort) | **yes**: role names encode the answer | circular if used for anything solver-visible; acceptable as protected grouping input |
| Profile K / candidate count | structural size | admin | yes | protected | merges all same-size cases if used as an edge |
| Preference structure (hard/soft/ambiguous/postponement/override flags) | determines interpretation | gold intent | yes (language-free) | protected | — |
| Evidence-defect mechanism (missing/stale/inconsistent) | validity logic | implicit in family | yes | protected | — |
| Uncertainty structure (\|uvars\|, which candidate depends on them) | robust admission | partly (`plausible_state_count`) | yes | derived from oracle | — |
| Governance state | admission scope | yes | yes | protected (cell table) | confounded with family/profile (§20) |
| Language / wording | surface only | public | **no** | no | must be excluded to keep translations together |
| Sampled hours, fuel classes, area | values | public | no | no | must be excluded |

**Limitations.**
- Equal signatures would not prove semantic equivalence, and different signatures would not prove statistical independence (B4 itself states the latter [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:13–13]).
- Using a coarse dimension such as profile or governance as a merge edge would collapse components unnecessarily.

---

## 11. Leakage graph and connected-component inspection

| Leakage mechanism | Existing behaviour | Evidence | Scientific relevance | Remaining limitation |
|---|---|---|---|---|
| Node definition | `case:`, `template:`, `parent:`, `related:` string nodes | [src/a01/generators/splitting.py:51–59] | — | key nodes untyped beyond prefix |
| Edge definition | case–key membership | same | transitive merging | no edge provenance |
| Union-find | path compression; deterministic root (`min`) | [src/a01/generators/splitting.py:32–48] | — | — |
| Transitive closure | yes: A–B share parent, B–C share template ⇒ A, B, C in one component | test [tests/unit/generators/test_splitting.py:36–48] (VERIFIED_TEST_DEFINITION; not executed) | keeps chains together | correctness from test definition only |
| Order independence | component ids identical under input shuffling | [tests/unit/generators/test_splitting.py:51–55] | reproducible | — |
| Component id | `LC-` + SHA-256(sorted member ids)[:12] | [src/a01/generators/splitting.py:63–67] | — | changes when membership changes |
| Duplicate / similarity detection | **none** | — | D05.2 near-duplicate check unmet | — |
| Whole-component assignment | yes: `assign_partitions` maps components, not cases | [src/a01/generators/splitting.py:71–96] | prevents recorded relations crossing | used by no driver |
| Disjointness audit | template/parent/component keys seen in >1 partition | [src/a01/generators/splitting.py:103–116]; test [tests/unit/generators/test_splitting.py:70–76] | — | audits only recorded keys |

**Distinctions.**
- *Leakage-group membership* is what union-find gives.
- *Construction identity* does not exist (§8).
- *Statistical clustering* units are proposed in B5 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:13–13].
- *Statistical independence* is not established by any mechanism. Components prevent recorded relations from crossing partitions; they do not certify independence between components (AM02 §7 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:99–99]).

---

## 12. Partition authority and implementation

1. **Original requirement.** D04 §11 requires "scenario-family-disjoint development, calibration and held-out test partitions" [docs/research/D04_FORMAL_SPECIFICATION.md:135–135].
2. **A001 scope.** A001/DR-001 amends D04 §11 for the **primary pilot**. It defines four identifiers and makes partitioning grouped and stratified. Families may cross partitions; family-disjoint becomes an optional experiment; splitting is not implemented in P3.1 [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35].
3. **A004/DS-08** restates the hierarchy and connected-components rule, and keeps SMOKE separate [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153].
4. **Implementation.** Union-find over TG/PG/related; whole components; greedy allocation by largest relative deficit in a salted hash order [src/a01/generators/splitting.py:71–96].
5. **Multiple constructions within a family.** Not representable (§8).
6. **Can the allocator separate constructions of one family?** Only if they carry different `template_group_id` values. With `TG-{family}` it cannot, so families cannot cross. The current implementation is **stricter than A001 permits**: family-disjoint in effect (STATIC_BEHAVIOUR_INFERENCE).
7. **Constraints preventing family crossing.** Only the TG rule. Nothing in `splitting.py` references families.
8. **Balancing unit.** **Cases.** `sizes[comp]` counts cases per component and the deficit uses case totals [src/a01/generators/splitting.py:82–95]. There is no stratification over family, governance, profile, language or population class (A005 §6C [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:94–94]; AM02 §7 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101]).
9. **A component that cannot fit.** It is assigned anyway to the partition with the largest relative deficit. **No infeasibility or imbalance report is produced**, and no minimum per partition or stratum is enforced (STATIC_BEHAVIOUR_INFERENCE). B4 requires infeasibility reporting [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:17–17].
10. **Generalization claims.** Three targets must be kept apart:
    - (a) *unseen scenario families*: D04 original, and the optional experiment (RQ-14);
    - (b) *unseen logical constructions within known families*: B1 RD-01, AM02 §7, AM03 MCB02 (formal approval pending);
    - (c) *unseen surface wording within known constructions*: no source designates it as primary, and Generator 1.0 cannot produce it.

    A001 permits families across partitions but does not itself define "construction". Whether it authorizes (b) as the primary scientific claim remains RQ-01/RQ-02 (P2-A [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:412–412]).

**AM02 §7, AM03 and B4 positions.**
- Construction-disjoint is the primary proposal, with family-disjoint transfer kept separate.
- Allocation is to be frozen independently of solver outcomes [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101].
- These are all PROPOSED_REQUIREMENT.

No partition policy is approved here.

---

## 13. Population architecture and separate pilot

| Population | Proposed purpose | Permitted usage | Prohibited usage | Required disjointness | Current implementation |
|---|---|---|---|---|---|
| SMOKE (`smoke_v1`) | software verification | development, debugging | independent evidence | from dev/cal/held-out [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:152–152] | exists, frozen |
| Main Design A: development | tuning | parameter or method development | confirmatory claims | component-disjoint from cal/held-out | label only |
| Main Design A: calibration | thresholds, calibration | calibration only | tuning feedback from held-out | same | label only |
| Main Design A: held-out | confirmatory evaluation | sealed evaluation | tuning, retries [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:103–103] | immutable | label only; LK10 skipped [tests/leakage/test_public_export_isolation.py:185–190] |
| A01-SYN-PILOT | feasibility, variance and eligibility estimation | design learning | pooling with confirmatory data | from all main-population components (RD-02) | **none**: no PILOT value in `Partition`/`Purpose` |
| Supplementary language/scenario | mixed language, family-disjoint transfer | supplementary analyses | pooling with primary strata | stratum-separate (B5 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28]) | none |

**What the sources count:**
- D05.2 counts **cases and parents**: pilot 360 = 12×3×10, 108/72/180, "independent parents where possible; exact groups govern realized counts" [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25].
- AM02 §13 counts "illustrative groups" (60/30) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:149–149].
- B4 speaks of "distinct disjoint components" (84–90 if the pilot is separate) [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:17–17].

These are three different units: cases, groups and components.

**Pilot conflict.** The 24–30-group pilot conflicts with Design A's 18 development groups. AM02 §13 and AM03 MCB23 leave it unresolved [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:151–151; docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455].
- The current generator cannot enforce pilot/main disjointness: there is no population field, and the only lineage key is the family TG.
- Under TG-{family}, any pilot drawn from the same families would share components with the main population, so separation would be **infeasible** without new construction identities (STATIC_BEHAVIOUR_INFERENCE).

**Feasibility after lineage merging.**
- Current maximum: 12 components in total, against a 60 + 24–30 planning target.
- If lineage merging yields fewer components than requested, that is a feasibility finding. It does not permit splitting related components (B4 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:17–17]; AM02 §7 "Do not remove legitimate edges").

**Unresolved relationship.** Pilot results would inform endpoint calibration, margins and sample size (AM02 §13). That makes the pilot a design-influencing population and is exactly why it must stay separate from confirmatory data. The order of pilot analysis → endpoint calibration → sample-size decision has no approved protocol (STAT, POP). No sample size is calculated here.

---

## 14. English, Malay and mixed-language generation

**Mechanism.**
- Language is drawn **per case**: `rng.choice(("en","ms","mixed"))` [src/a01/generators/synthetic.py:432–432].
- Sentences are template constants or functions [src/a01/generators/templates.py:16–84].
- `mixed` alternates Malay and English *sentences* [src/a01/generators/templates.py:87–91].
- Sentence order is shuffled [src/a01/generators/synthetic.py:450–451].

| Language feature | Existing generation support | B0 grammar relationship | Reference support | Review requirement | Remaining gap |
|---|---|---|---|---|---|
| Labels en/ms/mixed | public `user_preferences.language` | `detect_language` | n/a | label must match text (AM01 l.175) | mixed is one-third of draws, not supplementary |
| Hard return (strict/inclusive) | `hard_return` EN/MS | phrase table #1–4 | stipulated | UR10 | one wording per polarity per language |
| Soft return | `soft_return` | table | stipulated | UR10 | one wording |
| Soft departure | `soft_depart` | table | stipulated | UR10 | one wording |
| Low-fuel soft | `LOW_FUEL` constant | #9–10 | stipulated | UR10 | constant sentence in every case |
| Postponement (3 categories) | `POSTPONEMENT` constants | #11–16 | stipulated | A006 qualifications [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:27–28] | strength coarsening |
| Ambiguity | single `AMBIGUOUS_RETURN` phrase (S09 only) | #17 (AMBIGUOUS, `VAGUE_TEMPORAL_TERM`) | two stipulated times not in text [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:37–37] | UR10 | one phrase |
| Override | `OVERRIDE` constant (S11) | #18 | stipulated | — | one phrase |
| Time expressions | 12-hour + period words; Malay period boundaries artificial | #19 | — | UR10 | no relative times or durations |
| Negation | only in fixed sentences ("tidak mahu") | clause negation approximated [docs/implementation/B0_SUPPORTED_GRAMMAR.md:181–181] | — | — | no generated negation contrasts (LC05) |
| Conditional language | "If possible / Kalau boleh" soft markers only | marker table | — | — | — |
| Conflict | none in text (conflicts are candidate-level, S03) | conflicting criteria → CONFLICTING | — | — | no textual conflict cases |
| Unsupported expressions | **never generated** | UNSUPPORTED path | — | — | held-out text would need them |
| Multi-interpretation | S09 only | AMBIGUOUS | 2 interpretations | — | — |
| Translation pairs | none generated; LK07 test renders one draw in two languages [tests/leakage/test_public_export_isolation.py:147–157] | — | same gold record | — | no lineage edge |
| Paraphrase | none | — | — | — | LC02 unimplemented |

**The 50/50 English/Malay target (RD-04, RQ-13).**
- It is stated for "primary coverage" without a unit [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:175–175]. B1 also gives no unit [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:16–16]. Whether it applies to cases, constructions or components is **not defined**.
- If translations stay in one component (AM02 §7), language can be balanced at component level only by giving every component both languages. Otherwise translated pairs would have to be split, which is prohibited.
- Semantic equivalence between the EN and MS templates is **not independently established**. The UR10 preliminary review is "accepted with qualifications; no native-speaker claim" [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:25–38], and readiness UR10 is open [docs/implementation/PASS_4_READINESS_REGISTER.md:18–18].

The generator does **not** import the B0 grammar, and the parser does not import the generator. They share content through authorship: the grammar's phrase table is built from `templates.py` (§15).

---

## 15. B0 development knowledge and linguistic contamination

Findings, each with its evidence class:

1. **Phrases known to the parser.**
   - Every generator sentence family appears in the B0 phrase table: 19 rows sourced from `templates.py` plus the grammar's own examples [docs/implementation/B0_SUPPORTED_GRAMMAR.md:117–143].
   - The lexicon contains "the generator's Malay forms" (233 entries) [docs/implementation/B0_SUPPORTED_GRAMMAR.md:192–192]; parser `LEXICON` [src/a01/baselines/parser.py:370–376].
   - (VERIFIED_NORMATIVE_TEXT, VERIFIED_SOURCE_CODE.)
2. **Structures that influenced the parser.** The modality markers, time formats, Malay period words and postponement and override sentences (grammar §§3–5) mirror the template functions (STATIC comparison of [src/a01/generators/templates.py:16–84] with the grammar tables).
3. **Shared definitions.**
   - The two share no code; the parser never imports the generator.
   - `test_parser.py` imports the templates for round-trip tests over every hour and language [tests/unit/baselines/test_parser.py:1–6], [tests/unit/baselines/test_parser.py:323–326].
   - The keyword inventory is shared by authorship and by test coupling.
4. **Origin of generated language.** All generated text comes from the four constant tables and three time-parameterized functions in `templates.py`. There is no other text source.
5. **New seeds.** New seeds change only times, sentence order and the language draw, so they produce **no** unseen linguistic structure (STATIC_BEHAVIOUR_INFERENCE from [src/a01/generators/synthetic.py:431–452]).
6. **Predictability of held-out text.** Any held-out case from Generator 1.0 is predictable from development templates. B0 0.2.0's 35/35 is template-level agreement only [docs/implementation/B0_PARSER_AUDIT.md:50–60].
7. **Exposure metadata.** No field records which template or phrase produced a sentence, so language-template exposure is **not identifiable** from the artifacts.
8. **Independent held-out linguistic process.** NOT_LOCATED. AM01 §11 proposes two blind bilingual reviewers [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:185–185], but no construction process for held-out text exists.
9. **B0+ risk.**
   - The six A006 "future template variants" are already parsed by B0 v0.2.0 and pinned as positive controls [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:29–36]. A Generator 2.0 that adopted them would deliver pre-exposed text to B0.
   - B0+ developed on any template inventory shared with the held-out population would compromise H6 comparisons with LM-INTENT (RC-C02).
10. **Records needed for fair comparison** (proposed controls, not designs):
    - a per-case template/phrase provenance (protected);
    - a B0-exposure flag per template;
    - authorship separation for held-out templates;
    - a frozen B0 lexicon hash at held-out freeze;
    - a register of grammar changes, each with its triggering source.

**Distinctions.**
- *Explicit data leakage*: none located. B0 was not developed on held-out data, because none exists [docs/implementation/B0_SUPPORTED_GRAMMAR.md:155–155].
- *Shared generator knowledge* and *template familiarity*: present and pervasive.
- *Development adaptation*: present (grammar v0.2 written against smoke-era templates).
- *Legitimate prior implementation knowledge*: the D05/A004 semantics that both must implement.
- *Independent linguistic generalization*: **untestable with current generation.**

Template familiarity is not a formal leakage violation under A004/DS-07. Its consequence is that any B0-versus-LM language comparison on Generator 1.0 text measures template coverage, not linguistic capability. H6 therefore requires an independent linguistic construction process.

---

## 16. Structural complexity variation

**Realized values (`smoke_v1`, VERIFIED_EXISTING_ARTIFACT, admin `measured_complexity`).**
- K1 rows: candidate_count 3, plausible states 1 (VALID cases), soft criteria 1, INDEPENDENT.
- K2 rows: 5 / 2 / 2 / CONDITIONAL.
- K3 rows: 8 / 4 / 3 / INTERACTING.
- No case departs from its profile on these four dimensions.
- `max_applicable_pointwise_clauses` is 3, 4 or 5 by profile (one K1 case has 2), and all 12 K3 cases fall short of 7–10 (NQ-5).
- `evidence_record_count` is 4 except in S05 (3, missing record) and S07 (5, extra conflicting record).
- `unmeasured_dimensions` = n_e, n_o, d, b, l.

| Complexity dimension | Existing generator control | Within-T variation | Across-T variation | Potential confounding | Measurement availability |
|---|---|---|---|---|---|
| n_e relevant evidence fields | fixed four variables b1–b4 [src/a01/generators/synthetic.py:346–366] | records 3–5 via family only | P2-C: presented records differ by T | family mechanics | records counted; **relevance not measured** (P2C-CD-05) |
| n_a presented alternatives | profile (3/5/8) [src/a01/generators/profiles.py:41–45] | yes, across profiles | T2/T3 remove candidates | perfectly collinear with states, soft criteria and dependency | `candidate_count` |
| n_o residual operations | none (configuration-level 9/9/6/5) | **none** | yes | identical to T identity | P2-C |
| d dependency depth | none (fixed DAG 8/8/5/5) | **none** | yes | identical to T identity | P2-C |
| b branching | none (max out-degree 2) | **none** | **none** | constant | P2-C |
| c constraint interactions | dependency label from `c1` + selector count [src/a01/generators/profiles.py:67–77] | across profiles only | T2/T3 workload proxy 0 (P2-C) | collinear with profile | `dependency_structure` (3 levels) |
| l token length | none; text length only | varies with sentence count | T-specific | language, soft-criteria count | `preference_text_characters`; real tokens unavailable |
| Uncertainty-set size \|X\| | `uncertain_variables` 0/1/2 → 1/2/4 states | across profiles only | — | collinear | `plausible_state_count` |
| Evidence defects | S05/S06/S07 only | by family | — | family = defect | via validity |
| Useful-candidate count | family construction (S01=1, S10=0, S12=2–3) | by family | — | protected; family | protected references |
| Governance conditions | cell table | by family × profile | — | collinear with profile for S05/S06 [src/a01/generators/profiles.py:49–55] | cells |
| Distractor count | filler roles = candidates − core | by profile | — | collinear with n_a | not recorded separately |
| Language | per-case draw | yes, random | — | independent draw | public label |
| Soft criteria | profile 1/2/3 | across profiles only | — | collinear | `soft_criteria_count` |

**Can the generator vary each dimension?**
- (1) **Across representations**: only n_o, d and c-proxy (configuration-level).
- (2) **Within a single representation**: only through profile, family or language.
- (3) **Within a family**: only through profile.
- (4) **Across logical constructions**: no constructions exist.
- (5) **Through numerical variation alone**: no structural dimension changes.
- (6) **Independently of other dimensions**: **no**. n_a, |X|, soft criteria, c and distractors move together by profile.

Varying case contents cannot change d or b, because the operation DAG is case-independent (P2-C). There is no case-specific dependency definition.

A "constraint interaction" in the current code is a property of candidate attributes (`c1` with two selector requirements). It is not a count of interacting clauses; a multiplication of counts would be a different construct (AM02 CX04 Σₐ|J(a)||Xₐ| [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:91–91]). D05.2 asks for "matched single-factor variants (depth vs length, dominated distractors, candidate counts, paraphrases, permutation)" [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14]: **none is implemented**.

---

## 17. H3 identifiability assessment

D04 H3: "reference dependency depth and constraint interactions explain held-out performance variation beyond input length after controlling configuration" [docs/research/D04_FORMAL_SPECIFICATION.md:147–147].

| H3 predictor | Current source | Variation mechanism | Identifiability concern | Required future design decision |
|---|---|---|---|---|
| Dependency depth d | operation register (P2-C) | none within T | **perfectly collinear with configuration**; "after controlling configuration" leaves zero within-configuration variance | case-specific dependency definition, a narrower claim, or a different depth construct |
| Constraint interactions c | `dependency_structure`; P2-C proxy | profile only | collinear with n_a, \|X\|, soft criteria; 0 for T2/T3 | independent interaction factor; definition (RC-C12) |
| Input length l | none (characters only) | language, sentence count | needs real tokenization (unavailable, P2-C) | tokenizer-bound measurement after model selection |
| n_a, \|X\|, soft criteria | profile | profile | jointly collinear | factorial or matched single-factor contrasts |
| Useful count, hard-eligible count | protected oracle | family | **protected**; AM02 bars feeding deployment selection [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:91–91] | analysis-only use policy |
| Material ambiguity | protected | S09 only | confounded with family | — |
| Governance | cell table | family × profile | confounded | decouple assignment |
| Solver-outcome-derived features | — | — | must never be predictors | — |

**Classes of variable:**
- deterministic functions of representation: n_o, d, b, the c-proxy;
- not independently varied by the generator: n_a, |X|, soft criteria, dependency;
- driven by scenario selection: defects, useful count, governance;
- protected: useful sets, interpretations;
- unavailable before tokenization: l.

The AM01 proposal itself states that "fixed representation-level counts are collinear with representation identity" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:281–281].

**Candidate remedies, recorded without choosing between them:** better case-level measurement; different generator parameterization (independent factors); a justified case-specific dependency graph; targeted supplementary experiments; a narrower H3 claim; or another evidence-supported approach.

Generating more cases does not resolve structural non-identifiability. Dependencies: P2-E (statistical grouping and covariate records), C0.6 (H3 model and estimand). No model was fitted and nothing was simulated.

---

## 18. Matched contrasts and H4 support

| Contrast type | Existing support | Intended manipulated feature | Required invariants | Lineage relationship | Potential confounds |
|---|---|---|---|---|---|
| Surface wording (same semantics) | none (one wording per template) | paraphrase | same gold interpretation, same candidates | paraphrase edge | B0 lexical coverage |
| Language (same semantics) | renderer can render one draw in en/ms (LK07 test); no paired generation | language | equivalence (UR10 open) | translation edge | unreviewed translation |
| Candidate order | in-case shuffle; permuted copies not produced | position | same sets | permutation edge | none known |
| Candidate count with useful options preserved | profile changes everything at once | n_a | same useful set | matched-contrast edge | states, soft criteria, dependency change together |
| Evidence count | none (redundant evidence CC04 not implemented) | n_e | same validity | contrast edge | — |
| Distractor structure | random filler roles | distractors | same Y | contrast edge | rng-driven, not controlled |
| Uncertainty structure | profile only | \|X\| | admission unchanged (CC02 invariant variant) | contrast edge | collinear |
| Constraint interactions | profile only | c | same C | contrast edge | collinear |
| Preference complexity | profile soft-criteria count | Pr | same decision property | contrast edge | changes utility granularity (NQ-6) |

**Not implementable today without changing the intended reference property.** A valid matched contrast needs a shared parent and controlled single-factor edits. Generator 1.0 draws each case independently from its own seed, so no two cases share a parent.

**H4 carry-forward from P2-C.** The T1/T0, T2/T1 and T3/T2 comparisons are whole-configuration comparisons with several simultaneous changes. Generator-level matching holds the *case* fixed: the same original case is already used across T0–T3 (D05.2 "Original case unchanged across T0–T3" [docs/research/D05_PASS_2_DATASET_DESIGN.md:16–16]). It cannot isolate the transformation mechanisms inside a representation; that needs **representation-level ablations** (C0.4/C0.6). No new treatment is introduced here.

---

## 19. Reference generation and independence

| Reference artifact | Creation mechanism | Production dependency | Independent check | Protected status | Limitation |
|---|---|---|---|---|---|
| Gold preference interpretation | **stipulated by the generator** before rendering (`GENERATOR_TEMPLATE_STIPULATED`) [src/a01/generators/templates.py:1–6], [src/a01/generators/synthetic.py:561–569] | none | none (template-level self-consistency; LK07) | protected file | not independent of B0's grammar authorship; D05.2 asks for "independently constructed and reviewed" preferences [docs/research/D05_PASS_2_DATASET_DESIGN.md:16–16] |
| Contract evaluation, admissible sets | independent oracle (exhaustive) | none (oracle imports no `a01`) | P3.2: 40 hand-worked regression tests; 41 cases production–oracle, 0 discrepancies [docs/reports/P3_2_REPORT.md:77–93] | protected | shared written specification permits correlated errors [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:181–181] |
| Useful sets, utilities | oracle over gold interpretation | none | hand-worked fixtures | protected | depends on stipulated intent |
| Acceptable output patterns | oracle `acceptable_outputs` | none | — | protected | `UNDEFINED_*` patterns rejected at generation |
| Ambiguity labels | stipulated (S09) and oracle-derived | none | — | protected | times unrecoverable from text |
| Scenario condition | family invariant over the oracle result | none | — | protected `invariant_checks` | — |
| Reference clock | `evaluation_time = request_time` | — | dataset rule `EVALUATION_CLOCK_REQUEST_TIME`; `validate_reference_clock` [src/a01/generators/export.py:183–192] | protected | fixed 05:00 |
| Oracle version | legacy 1.0.0 pinned for smoke; current 1.1.0 | — | A005 development check: 1.1.0 patterns equal the frozen ones on 35 cases [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:87–88] | — | two semantics in use |

**Circularity questions:**
1. Is a case accepted because the *production* evaluator reports the desired result? **No.** Acceptance uses only the oracle.
2. Is a production result used as the reference label? **No.**
3. Can the independent evaluator disagree with production? **Yes, by design.** The P3.2 audit and sensitivity test detected injected disagreement [docs/reports/P3_2_REPORT.md:93–93]. That is HISTORICALLY_REPORTED_TEST_RESULT.
4. Do rejections systematically exclude production failures? **No production involvement.** Rejections exclude oracle-UNDEFINED patterns and invariant failures (§20).
5. Do scenario conditions depend on the evaluated solver? **No.**

**The residual circularity is different.**
- The *same oracle* both filters acceptance and produces the labels. Accepted cases are, by construction, cases where the oracle's semantics hold.
- Gold intents and B0's grammar share template authorship.

**Four kinds of independence, distinguished:**

| Kind | Status |
|---|---|
| Implementation independence (oracle vs production) | supported (separate code, boundary test) |
| Reference-generation independence (labels vs the tested parser) | **weak** for preferences |
| Scientific evaluation independence (held-out, sealed) | **absent** (no held-out data; LK10 skipped) |
| Domain or safety validity | **NOT_APPLICABLE**: contract-relative synthetic only (manifest limitations) |

No real-world safety conclusion is made.

---

## 20. Generation validation, rejection and selection bias

The maximum of 8 attempts comes from configuration `max_attempts_per_cell: 8` [configs/generation/smoke_v1.json:10–10]. D05.2 requires only "bounded retries with explicit failure log" [docs/research/D05_PASS_2_DATASET_DESIGN.md:16–16]. The value 8 has **no normative source** located. B4 lists the final limit as pending [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:25–25].
- **Seed change between attempts:** the attempt index is in the seed key, so the whole draw changes.
- **Failure reporting:** every attempt is logged with outcome, reason, seed and case_id; cells exhausting the bound become `FAILED_AFTER_MAX_ATTEMPTS` (test definition [tests/unit/generators/test_generator.py:101–121]).

| Validation rule | Intended purpose | Rejection condition | Regeneration behaviour | Recorded evidence | Selection-bias concern |
|---|---|---|---|---|---|
| Compatibility register | exclude impossible cells | S08-K1 | none (0 attempts) | `cells.json` | legitimate; documented |
| `GenerationInfeasibleError` | random draw cannot realize construction | e.g. core roles exceed profile candidates | next attempt | log reason | low: construction feasibility only |
| Strict schema | well-formed case | Pydantic error | exception (not caught as rejection) | — | none |
| Export validity | no leakage vocabulary, allowlisted keys, opaque ids, dataset rules | `case_problems` non-empty | next attempt | `EXPORT_INVALID` | could exclude draws whose values collide with protected patterns; not observed |
| Family invariant (oracle) | scenario property holds | predicate false | next attempt | `INVARIANT_FAILED` | defines the target population: legitimate, but the realized population is "draws where the oracle confirms the property" |
| `pattern_status == DEFINED` | reference outputs defined | `UNDEFINED_OUT_OF_DOMAIN`, unresolved postponement, etc. | next attempt | `PATTERNS_*` | **excludes cases the reference cannot score** (NQ-3/NQ-4 territory); a population restriction, not solver conditioning |
| Maximum cases | authorization bound (36) | count > 36 | abort | — | none |
| Public post-write check | defence in depth | any leak | abort | — | none |

**Assessment.**
- No rule depends on the production evaluator or on any tested solver's performance (VERIFIED_SOURCE_CODE). Population conditioning on solver success is therefore absent in Generator 1.0.
- Rejection counts and reasons are recorded per attempt.
- The historical rejection rate is 0/35 for one seed only. Rejection behaviour at other seeds, and its effect on distributions (for example which hard hours or filler patterns survive), is UNVERIFIED_GENERATION_BEHAVIOUR. No rate was estimated.

---

## 21. Deterministic seeds and reproducibility

| Element | Finding | Evidence |
|---|---|---|
| Master seed | 20261211, published provisional value (D05.3); held-out generation "requires a secret, high-entropy seed" | [configs/generation/smoke_v1.json:5–6] |
| Per-cell derivation | `int(sha256("a01-syn-generator/1.0.0` ‖ `master` ‖ `family` ‖ `profile` ‖ `attempt")[:16], 16)`, fields joined by a vertical bar | [src/a01/generators/synthetic.py:59–61] |
| RNG | `random.Random(seed)` (Mersenne Twister), one instance per cell attempt | [src/a01/generators/synthetic.py:499–499] |
| Generation order | nested family × profile loop; each cell has its own RNG, so **order and parallelism cannot change streams** | STATIC_BEHAVIOUR_INFERENCE |
| Regeneration | the attempt index changes the seed, so a new case_id and parent group | [tests/unit/generators/test_generator.py:49–52] |
| Configuration identity | `generation_config_sha256` in the admin and protected manifests; excluded from public by validator | [src/a01/domain/artifacts.py:148–154] |
| Generator version identity | name and version are in the seed key, so a version bump changes every case | same as derivation |
| Dependency versions | `requires-python = ">=3.12,<3.13"` [pyproject.toml:6–6]; uv lock; **no interpreter or library version recorded in manifests** | manifest keys |
| Source identity | content SHA-256 over 25 files; `git_tree_dirty: true` | admin manifest |
| Identical inputs → identical cases | test definition [tests/unit/generators/test_generator.py:40–46]; byte-identical rebuilds historically reported | not executed here |

**Distinctions and checks still required.**
- Deterministic generation is not independent sampling. Seeds index draws from one construction per family, so a seed is not evidence of construction independence.
- Future execution-based checks:
  - rebuild under a pinned interpreter recorded in the manifest;
  - cross-machine rebuild;
  - verification that the recorded source hash matches the source at rebuild;
  - secret-seed custody procedure;
  - rejection-rate reporting per cell for any non-smoke seed.

---

## 22. Public/protected export boundaries

| Field or metadata class | Public export | Protected export | Authorized consumer | Existing restriction | Remaining gap |
|---|---|---|---|---|---|
| Case content (evidence, candidates, text, language) | yes | — | loader, representation, solver, verifier | allowlist [src/a01/generators/export.py:25–91]; strict schema | — |
| Scenario family | no | admin, protected checks | generator, evaluator, statistics | protected regex `S01–S12` [src/a01/generators/export.py:96–96] | grouping needed by B5 must stay off the solver path |
| Template / parent / component ids | no | admin | partitioner, statistics | `TG-/PG-/LC-` regex [src/a01/generators/export.py:104–104] | — |
| Construction signature | n/a (absent) | — | — | — | future field must be admin/protected |
| Partition, population | no | admin (partition); manifest purpose | orchestration | regex [src/a01/generators/export.py:98–98] | no runtime enforcement (UR05) |
| Reference interpretation | no | protected | evaluator | canary per case [src/a01/generators/synthetic.py:568–568]; LK08 | — |
| Reference admissibility, utility, patterns | no | protected | evaluator | vocabulary regex [src/a01/generators/export.py:102–103] | — |
| Role plan | no | protected | — | — | answer-bearing |
| Seed, configuration | no | admin, protected manifests | reproduction | public-manifest validator [src/a01/domain/artifacts.py:148–154] | a deterministic generator plus its seed reproduces the references (A004/DS-07) |
| Administrative case identity | `case_id` public (opaque) | admin keyed by case_id | all | `ID_PATTERNS` [src/a01/generators/export.py:109–115] | — |
| Finalized execution record | — | — | — | P2-B | P2-B isolation gaps |

**Static versus runtime isolation.**
- The isolation is **static**: files, schemas, regexes and AST import tests. The export module says so itself [src/a01/generators/export.py:12–13].
- Runtime isolation (UR05) is open for the transformation and verifier steps [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15]. The P2-B pipeline-isolation limitations carry forward.
- Grouping information required by statistical infrastructure (B5 STAT-CASE-1.0) must be joined after sealing, not exposed to the solver.

No protected labels are reproduced in this report beyond field names and aggregate counts.

---

## 23. Simulated delivery and temporal semantics

| Element | Existing value | Evidence |
|---|---|---|
| Request time | constant 05:00 on constant `DAY` 2026-12-11 +08:00 | [src/a01/generators/synthetic.py:37–38], [src/a01/generators/synthetic.py:536–536] |
| Evidence validity | default 04:00–20:00, issued 04:30; S06 `b1` ends 04:00 or 05:00 | [src/a01/generators/synthetic.py:322–343], [src/a01/generators/synthetic.py:356–358] |
| Departure / return | grid: departures 06–09, returns d+3…20 | [src/a01/generators/synthetic.py:41–41] |
| Evaluation time | `= request_time` (A004/DS-02) | [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:24–29] |
| Simulated delivery time | binding default `= request_time`; must not precede evaluation time | [src/a01/verification/binding.py:91–101], [src/a01/verification/binding.py:161–173] |
| Simulated delivery offset | **not a generator or binding parameter** | NOT_LOCATED |
| Delivery eligibility | `simulated_delivery_time < min(evidence horizon, departure)` (SYN-EXPIRY/1) | [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–93] |
| Historical audit | `smoke_v1`: 20/20 acceptable and 69/69 admissible plans delivery-eligible | [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:95–98] (HISTORICALLY_REPORTED) |

**PILOT-DEP.**
- It is recorded as a constraint [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:19–19] and as a readiness row [docs/implementation/PASS_4_READINESS_REGISTER.md:33–33]. It is **not implemented** as a generator constraint.
- In `smoke_v1` it is satisfied *trivially*: delivery = 05:00 and the earliest departure is 06:00 (STATIC_BEHAVIOUR_INFERENCE).
- With any simulated offset of one hour or more, 06:00 departures would become `OUTPUT_EXPIRED`. Admissibility at t would then diverge from delivery eligibility.

**Clock semantics.**
- Admissibility is evaluated at the request time; delivery eligibility is checked at the simulated delivery time [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:89–92].
- All configurations receive the same request clock (DS-02). Reference outputs are tied to `evaluation_time = request_time`.
- Because the clock and day are constant, delivery metadata could not leak scenario identity today. Any future offset that varies by scenario would need the same leakage review as other administrative fields.
- Simulated delay is not measured latency. P2C-CD-10 (no measured delivery clock) remains separate.

**Reconciliation needed:**
- C0.3: binding and clock fields;
- C0.5: PILOT-DEP generator constraint and offset values;
- C0.6: whether timing endpoints use the simulated or the measured clock.

---

## 24. Existing manifest and freeze mechanisms

`A01-ARTIFACT-1.0` fields [src/a01/domain/artifacts.py:120–150]:
- identity, version, kind, access, track, purpose;
- case schema version, contract identity, evaluation clock;
- generator identity, source identity, configuration hash, random seed;
- files (path, sha256, size, record count);
- counts: cases, parent groups, template groups, leakage components, rejected attempts [src/a01/domain/artifacts.py:112–117];
- limitations.

| Required artifact category | Existing manifest coverage | Actual verification | Missing information | Future dependency |
|---|---|---|---|---|
| Exact generated cases | `cases.jsonl` file hash; case ids inside | file hashes OK (§3) | per-case hash list | GENERATION-MANIFEST-2.0 |
| Logical constructions used | none | — | construction inventory | B4 |
| Lineage at freeze | TG/PG in admin records (hashed file) | file hash | typed edges, provenance | B4 |
| Component → partition | admin records (hashed) | file hash | partition summary table | — |
| Public ↔ protected correspondence | shared `case_id`, separate manifests | — | cross-manifest binding hash | B4 |
| Validation rules applied | none (oracle version in references; log reasons) | — | rule-set version ids | B4 |
| Post-freeze change detection | `HISTORICAL_ARTIFACTS_P3_2.sha256` covers the three manifests and the config; build refuses in-tree overwrite | 30/30 OK | explicit freeze marker field, release record | — |
| Generation environment | source content hash, base commit, dirty flag | not recomputed | interpreter and library versions | INPUT-INTEGRITY |
| Rejections | count + full log (hashed) | file hash | — | — |

**What the manifests can and cannot show.**
- **Can show:** which bytes exist, and that they have not changed since P3.2 (subject to P2-B: declared, not independently re-derived, expected hashes).
- **Cannot show:** which logical constructions were used, which lineage relations existed, or which validation rule versions applied.

GENERATION-MANIFEST-2.0 is PROPOSED_REQUIREMENT with "exact schema pending" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:26–26]. No schema was created.

---

## 25. Generator 2.0 requirement coverage

| B4 requirement | Existing normative basis | Existing implementation | Evidence | Coverage status | Remaining gap | Future decision |
|---|---|---|---|---|---|---|
| Expanded construction inventory | A005 §6B; RD-03 | one construction per family | §8 | DOCUMENTED_NOT_IMPLEMENTED | new construction branches | P2D-DQ-01 |
| Construction signatures | none original | none | §10 | PROPOSED_EXTENSION | definition | P2D-DQ-01 |
| Explicit provenance | A001 parent group | flat keys, no direction | §9 | PARTIALLY_COVERED | directed edges | P2D-DQ-03 |
| Leakage graph | A004/DS-08 | union-find over keys | §11 | PARTIALLY_COVERED | typed edges E_T…E_H | P2D-DQ-03 |
| Connected components | A004/DS-08 | yes | tests | EXISTING_CAPABILITY | — | — |
| Component-disjoint partitioning | A001; A004 | `assign_partitions` (unused) | §12 | PARTIALLY_COVERED | stratification, infeasibility reporting | P2D-DQ-04 |
| Within-family construction diversity | RD-01/03; AM02 §7 | not representable (TG-{family}) | §8 | CONFLICTING_SEMANTICS (A001 TG meaning vs implementation) | TG rule | P2D-DQ-02 |
| Separate pilot population | RD-02; MCB23 | none | §13 | PROPOSED_EXTENSION | population field | RQ-05 |
| Language balance | RD-04 | per-case uniform en/ms/mixed | §14 | CONFLICTING_SEMANTICS (mixed one-third vs supplementary) | unit, pairing | P2D-DQ-05 |
| Scenario coverage S01–S12 | D05.1/2 | yes | §7 | EXISTING_CAPABILITY | — | — |
| S02a/b, S03a/b | A005 §4 | none | §7 | DOCUMENTED_NOT_IMPLEMENTED | constructions | S02-S03 |
| S09a/b, CPLX | proposal | none | §7 | PROPOSED_EXTENSION | definitions NOT_LOCATED | CPLX |
| Complexity variation | D05.2 matched variants | profile bundles | §16 | PARTIALLY_COVERED | independent factors | P2D-DQ-08 |
| Simulated delivery conditions | A008 §2.3; A009 | none in generator | §23 | DOCUMENTED_NOT_IMPLEMENTED | offset, constraint | P2D-DQ-11 |
| Generation validation | D05.2; A004 | invariant + export + pattern filter | §20 | EXISTING_CAPABILITY (partial: no near-duplicate check) | duplicate check; transformation and lineage validation | P2D-DQ-09 |
| Public/protected separation | A004/DS-07 | static | §22 | PARTIALLY_COVERED | runtime (UR05) | — |
| Manifest and freeze | A004/DS-06 | `A01-ARTIFACT-1.0` + historical manifests | §24 | PARTIALLY_COVERED | 2.0 fields | P2D-DQ-13 |
| Downstream B5 grouping identities | B5 STAT-CASE-1.0 | TG/PG/LC/partition only | §32 | PARTIALLY_COVERED | variant, signature, population, language stratum, manifest hash | P2-E |
| Reproducibility | D05.2 | deterministic per cell | §21 | EXISTING_CAPABILITY | environment recording | P2D-DQ-10 |
| GI01–GI16 | — | — | — | ORIGINAL_REQUIREMENT_NOT_RECOVERED | — | AD-13 |
| G-AC01–G-AC20 (verbatim) | — | — | digest l.34 | ORIGINAL_REQUIREMENT_NOT_RECOVERED | — | AD-13 |
| Rejection behaviour at new seeds | — | — | — | UNVERIFIED_GENERATION_BEHAVIOUR | — | feasibility generation |

---

## 26. Minimum justified extension assessment

Each entry gives: limitation → scientific purpose (hypothesis; readiness) → dependency → candidate scope → compatibility concern → authorization required. No code is produced.

**Category 1: reuse existing capabilities.**
- (a) Union-find components and the disjointness checker (H1–H6; PART). Reusable as is.
- (b) The oracle and its family invariants (H1, H2). Reusable.
- (c) Export validation and canaries (UR05 foundations). Reusable.
- (d) Per-cell hash-derived seeding (reproducibility). Reusable.
- (e) The bounded-retry log structure. Reusable.
- (f) `A01-ARTIFACT-1.0` as the file-level layer.

**Category 2: extend existing versioned components.**
- **Template-group rule.**
  - Limitation: TG = family [src/a01/generators/synthetic.py:581–581].
  - Purpose: construction-disjoint evaluation (H1–H4, H6; TPL-GRP, PART).
  - Scope: a new generator version emitting construction-level TG.
  - Compatibility: `smoke_v1` must keep TG-{family}; requires a version bump. The seed key includes the version, so all draws change.
  - Authorization: generator design approval.
- **Allocator.**
  - Limitation: case-balanced, unstratified, silent on infeasibility.
  - Purpose: PART, POP.
  - Scope: stratified whole-component allocation with an infeasibility report.
  - Compatibility: none (unused today).
- **Manifest.**
  - Limitation: no construction or lineage inventory, environment or freeze marker.
  - Purpose: INPUT-INTEGRITY, reproducibility.
  - Scope: additive version (2.0).
  - Compatibility: keep 1.0 readable.
- **Admin schema.** Add population, variant, signature and language-stratum fields as a new `A01-ADMIN` version (B5 dependency).
- **Templates.** Add S02a/b and S03a/b constructions (S02-S03), within NQ-6 granularity limits.

**Category 3: new capability required.**
- Construction inventory and signature.
- Typed, directed lineage records plus the undirected leakage projection.
- Paired-variant generation (translation, paraphrase, permutation, single-factor contrasts) under a shared parent (H3, H4, H6; CPLX).
- An **independent held-out linguistic construction process** with B0-exposure records (H6; BASE, UR10).
- A near-duplicate check (D05.2).
- A simulated-delivery offset and the PILOT-DEP constraint (PILOT-DEP, PILOT-AUD).
- Independently varied complexity factors (H3; CPLX).

**Category 4: researcher decision required.** P2D-DQ-01–13 (§30); RQ-01, -02, -05, -13, -14; RC-C02, -C10, -C12.

**Category 5: independent or execution-based verification.**
- Disposable feasibility generation, to establish component counts after lineage merging and rejection rates.
- Rebuild reproducibility under the recorded environment.
- Bilingual review (UR10) and independent annotation.
- A leakage audit on the realized population.
- A delivery audit on the pilot (PILOT-AUD).
- LK10 held-out custody.

**Smallest justified scope.** Generator 2.0 does not need to replace Generator 1.0. The smallest set that addresses the blocking findings is:
1. construction-level TG/parent identities with a typed lineage record;
2. a small number of genuinely distinct constructions per family;
3. paired variants under shared parents;
4. an independently authored held-out phrase inventory with exposure records;
5. a stratified, infeasibility-reporting whole-component allocator;
6. a population field and the PILOT-DEP constraint;
7. manifest additions.

Each item is conditional on the corresponding decision (Category 4).

---

## 27. Feasibility and population readiness

| # | Activity | Established by existing sources? | Preconditions | Approvals | Artifacts | Validation evidence | Stop conditions |
|---|---|---|---|---|---|---|---|
| 1 | Generator design approval | Proposed (B4) | P2D-DQ-01–05, RQ-01/02 | researcher | design spec | review | unresolved construction definition |
| 2 | Generator implementation | Proposed | 1 | separate authorization | code, tests | unit tests | — |
| 3 | Unit and fixture verification | Established practice (P3.x) | 2 | — | test logs | tests | failures |
| 4 | Disposable feasibility generation | B4 "bounded disposable-seed feasibility" (proposed) | 3 | authorization | disposable outputs | rejection and component counts | infeasibility |
| 5 | Leakage-component feasibility | Proposed | 4 | — | component report | audit | components < required: report, never split |
| 6 | Population and allocation approval | Proposed (AM04 POP, PART) | 5, STAT planning | researcher | allocation | — | — |
| 7 | Pilot generation | Proposed (RD-02) | 6, PILOT-DEP config | authorization | pilot dataset | audits | — |
| 8 | Pilot methodological analysis | Proposed (AM02 §13) | 7 | — | report | PILOT-AUD | — |
| 9 | Final scientific design freeze | Proposed (AM02 §18) | 8, STAT | researcher + review | freeze record | — | — |
| 10 | Main population generation | D05.2 (360 target); proposal | 9 | authorization | dataset, manifests | — | — |
| 11 | Main population audit and release | B4 (proposed) | 10 | release authorization | audit reports | leakage, delivery | failures |
| 12 | Authorized scientific execution | D04 | 11 + all readiness rows | separate execution approval | run records | — | — |

Only activity 3's practice, and the smoke-level forms of 4–5, have precedent (P3.2). All other activities are proposals. The 60-group main and 24–30-group pilot counts are not established independent sample sizes [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:15–15].

---

## 28. H1–H6 population support

| Hypothesis | Existing population support | Missing scientific population capability | Required controls | Remaining limitation |
|---|---|---|---|---|
| H1 preservation | 35 smoke cases, 12 families; preservation checks passed on smoke (A010 [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:39–39]) | multiple constructions per family; S02a/b, S03a/b; held-out | component-disjoint held-out | finite tests are not a proof; no physical safety |
| H2 sufficiency | same original case across T0–T3 (pairing exists) | adequate component count; endpoint coverage per stratum | pairing records, cluster-aware analysis | 12 components maximum today |
| H3 structural | profile bundles only | independent structural factors; tokens | collinearity controls | non-identifiable as specified (§17) |
| H4 representation | matched cases across T | representation-level ablations | fixed weights, budget, verifier | multiple simultaneous changes (P2-C) |
| H5 | deferred | — | — | conditional; not assessed |
| H6 residual LM value | template text known to B0 | independent linguistic constructions; reviewed bilingual references | B0 exposure records; frozen B0-F | comparison would measure template coverage |

No hypothesis is reported as confirmed.

---

## 29. Unresolved discrepancies

Severity scale: HIGH = blocks a scientific claim; MEDIUM = threatens validity or reproducibility; LOW = documentation or consistency.

| ID | Exact finding | Source evidence | Related | Severity (justification) | Scientific consequence | Implementation consequence | Decision required | C0 activity |
|---|---|---|---|---|---|---|---|---|
| P2D-GD-01 | `template_group_id = TG-{family}`, so each leakage component is a whole family and at most 12 units exist | [src/a01/generators/synthetic.py:581–581]; admin counts | RQ-02, TPL-GRP, A005 §6B | HIGH (no construction-disjoint evaluation possible) | Generator 1.0 can support only family-level grouping | new TG rule and constructions | P2D-DQ-01/02 | C0.5 |
| P2D-GD-02 | `parent_group_id` is per case; `related` keys never populated; no typed or directed lineage | [src/a01/generators/synthetic.py:582–582]; [scripts/build_smoke_dataset.py:331–339] | B4; AD-03 | HIGH | translations, paraphrases and contrasts cannot be kept together, because they do not exist | lineage record | P2D-DQ-03 | C0.5 |
| P2D-GD-03 | Allocator balances cases, does not stratify, never reports infeasibility, and is invoked by no driver | [src/a01/generators/splitting.py:71–96] | A005 §6C; AM02 §7 | MEDIUM | partition balance unverifiable | allocator extension | P2D-DQ-04 | C0.5 |
| P2D-GD-04 | No population identity; no PILOT value in `Partition` or `Purpose`; pilot/main disjointness unenforceable | [src/a01/domain/enums.py:132–138]; [src/a01/domain/artifacts.py:69–75] | RQ-05, MCB23, POP | HIGH | pilot results could contaminate confirmatory data | schema version | RQ-05; P2D-DQ-04 | C0.5 |
| P2D-GD-05 | Language drawn per case, en/ms/mixed with equal probability; no translation pairs; target unit undefined | [src/a01/generators/synthetic.py:432–432]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:175–175] | RQ-13, RD-04, UR10 | MEDIUM | language effects confounded with case draws | language assignment rule | P2D-DQ-05 | C0.5 |
| P2D-GD-06 | B0 grammar and lexicon written from generator templates; A006 future variants already B0 positive controls; no exposure metadata | [docs/implementation/B0_SUPPORTED_GRAMMAR.md:117–121]; [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:29–36] | RC-C02, BASE, H6 | HIGH | H6 comparisons would measure template coverage | independent held-out text process | P2D-DQ-06 | C0.4 / C0.5 |
| P2D-GD-07 | Gold preference interpretations are generator-stipulated, not independently constructed and reviewed as D05.2 requires | [src/a01/generators/synthetic.py:565–565]; [docs/research/D05_PASS_2_DATASET_DESIGN.md:16–16] | UR10, IND-REV | MEDIUM | label validity tied to one author's reading | annotation process | P2D-DQ-07 | C0.5 |
| P2D-GD-08 | n_a, \|X\|, soft criteria and dependency perfectly collinear by profile; d and b constant within T | admin `measured_complexity`; [src/a01/generators/profiles.py:41–45] | P2C-CD-05, RC-C12, CPLX | HIGH | H3 not identifiable as specified | factor design | P2D-DQ-08 | C0.6 |
| P2D-GD-09 | Acceptance filters `pattern_status ≠ DEFINED` and uses a configured bound of 8 attempts without a normative source | [scripts/build_smoke_dataset.py:302–310]; [configs/generation/smoke_v1.json:10–10] | B4 l.25 | MEDIUM | population excludes reference-undefined cases; unreported at other seeds | policy, reporting | P2D-DQ-09 | C0.5 |
| P2D-GD-10 | Manifests omit the generation environment, construction and lineage inventory, freeze marker and cross-manifest binding; source captured from a dirty tree | admin manifest `source_identity`; [src/a01/domain/artifacts.py:120–150] | P2-B input integrity; INPUT-INTEGRITY | MEDIUM | reproduction and audit incomplete | manifest 2.0 | P2D-DQ-10/13 | C0.3 |
| P2D-GD-11 | PILOT-DEP not implemented; no delivery-offset parameter; constant 05:00 clock makes the constraint trivially true | [src/a01/generators/synthetic.py:37–41]; [src/a01/verification/binding.py:161–173] | P2C-CD-10, PILOT-DEP | MEDIUM | delivery-time endpoints untested under offsets | generator constraint | P2D-DQ-11 | C0.3 / C0.5 |
| P2D-GD-12 | Governance assigned by a fixed cell table; population classes depend on governance (A005 §6A); family, profile and governance confounded | [src/a01/generators/profiles.py:47–57]; [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:92–92] | POP | MEDIUM | class composition not separable from family or profile | assignment design | P2D-DQ-12 | C0.5 |
| P2D-GD-13 | Population targets count different units: D05.2 cases and parents, AM02 groups, B4 components. GI01–16 and verbatim G-AC NOT_LOCATED | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B4_DIGEST.md:17–34] | AD-13, RQ-05 | LOW | sample-size statements not comparable | — | P2D-DQ-13 | C0.1 / C0.5 |

**Carried forward unchanged:** AD-03, AD-13, P2C-CD-05, P2C-CD-06, P2C-CD-10, RCL-P2C-01.

---

## 30. Researcher decision requirements

Namespace `P2D-DQ-nn`, chosen to avoid RD, RQ and RC collisions. None is resolved here.

| ID | Decision | Refines / relates | Phase |
|---|---|---|---|
| P2D-DQ-01 | Definition of a logical construction and of its signature dimensions (§10) | RQ-02, TPL-GRP | C0.5 |
| P2D-DQ-02 | Keep `TG-{family}` semantics for historical artifacts and define new versioned TG semantics | RQ-02 | C0.5 |
| P2D-DQ-03 | Lineage edge types: which are directed provenance and which are leakage edges | B4, AD-03 | C0.5 |
| P2D-DQ-04 | Allocation algorithm: strata, balance unit (cases, components), infeasibility handling, population field | PART, POP, RQ-05 | C0.5 |
| P2D-DQ-05 | Language assignment unit; role of mixed language; translation lineage | RQ-13 | C0.5 |
| P2D-DQ-06 | B0 exposure control: who authors held-out phrases; exposure records; B0+ boundary | RC-C02, BASE | C0.4 / C0.5 |
| P2D-DQ-07 | Authority of gold interpretations for the scientific population (stipulation vs independent bilingual annotation) | UR10, IND-REV | C0.5 / C0.7 |
| P2D-DQ-08 | Complexity design: independent factors vs profile bundles; H3 operationalization | RC-C12, CPLX | C0.6 |
| P2D-DQ-09 | Acceptance policy: treatment of reference-undefined cases; retry bound; rejection reporting | — | C0.5 |
| P2D-DQ-10 | Seed custody and environment recording for non-smoke generation | INPUT-INTEGRITY | C0.3 |
| P2D-DQ-11 | Simulated-delivery offset semantics and the PILOT-DEP generator constraint | RC-C10, PILOT-DEP | C0.3 / C0.5 |
| P2D-DQ-12 | Decoupling governance assignment from family and profile | POP | C0.5 |
| P2D-DQ-13 | GENERATION-MANIFEST-2.0 scope, and the counting unit for population targets | AD-13 | C0.3 / C0.5 |

**Still open from earlier phases:** RQ-01, RQ-02, RQ-05, RQ-13, RQ-14 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:698–711]; RC-C02, RC-C10, RC-C12 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1014–1024].

---

## 31. Readiness and blocker crosswalk

Statuses are copied unchanged from [docs/implementation/PASS_4_READINESS_REGISTER.md:15–49]. Closure requirements follow AM04 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:151–269].

| Readiness ID | Original status | P2-D evidence | Outstanding requirement | Dependency | Required authorization |
|---|---|---|---|---|---|
| TPL-GRP | Researcher decision required | TG = family; 12 groups | construction definition | P2D-DQ-01/02 | researcher |
| PART | Experimental work required | allocator exists, unused; all SMOKE | approved, audited partitions | P2D-DQ-04, RQ-01 | researcher + generation |
| POP | Researcher decision required | smoke only; no population field | target populations and sizes | STAT, RQ-05 | researcher |
| S02-S03 | Researcher decision required | not implemented | final definitions + invariants | NQ-6 granularity | researcher |
| CPLX | Researcher decision required | profile bundles collinear | variables and levels | P2D-DQ-08 | researcher |
| PILOT-DEP | Researcher decision required | trivially met at offset 0; no parameter | generator configuration | P2D-DQ-11 | researcher |
| PILOT-AUD | Blocked (no pilot) | audit software exists; smoke 20/20, 69/69 | rerun on pilot | pilot | generation authorization |
| LK10 | Blocked (no held-out split) | test skipped | held-out custody | P2D-DQ-10 | — |
| UR05 | Infrastructure complete (solver) / open (transformation, verifier) | export isolation is static | runtime pipeline isolation | P2-B | — |
| UR10 | Independent review required | templates unreviewed by a fluent reviewer | EN/MS review | RQ-18 | reviewer appointment |
| T0-SEM | Independent review required | not generator-specific | — | — | reviewer |
| IND-REV | Independent review required | oracle shares the written specification | independent review | RQ-18 | reviewer |
| STAT | Researcher decision required | 12-component ceiling; pilot unresolved | analysis plan | P2-E, C0.6 | researcher |
| BASE | Researcher decision required | B0 template exposure | B0-F freeze; exposure controls | P2D-DQ-06 | researcher |
| INPUT-INTEGRITY | Experimental work required | manifests verify bytes only; dirty-tree source | actual-input verification | P2D-DQ-10 | — |

No status changed; nothing was closed.

---

## 32. Dependencies for P2-E, C0.5 and C0.6

Key: E = existing source-defined field; I = existing implementation; P = proposed extension; U = unresolved methodological choice; F = depends on future feasibility evidence.

| Dependency | E | I | P | U | F | Note |
|---|---|---|---|---|---|---|
| Population identity | — | manifest `purpose` only | B5 STAT-CASE | RQ-05 | — | no per-case field |
| Construction identity | A001 TG (meaning) | TG = family | B4 signature | P2D-DQ-01 | yes | — |
| Leakage-component identity | A004 | `leakage_component_id` | typed edges | P2D-DQ-03 | yes | id changes with membership |
| Statistical grouping | D04 "cluster-aware" | none | B5 | C0.6 | yes | components ≠ independence |
| Language strata | case label | per-case draw | RD-04 | P2D-DQ-05 | — | — |
| Scenario strata | family (protected) | admin | — | — | — | — |
| Scheduled-unit identity | — | P2-B (unreconciled) | B5 STAT-ATTEMPT | C0.3 | — | P2-B |
| Case eligibility | reference records (`pattern_status`, population class) | oracle | — | — | — | metric-specific |
| Reference validity | oracle version | two semantics | — | P2D-DQ-07 | — | — |
| Rejected-generation records | log | yes | — | P2D-DQ-09 | yes | — |
| Missing or unavailable labels | `regret_defined`, null plausible states | yes | — | — | — | null ≠ zero |
| Structural complexity measurements | `measured_complexity` | partial | CX01–18 | P2D-DQ-08 | — | n_e, n_o, d, b, l unmeasured |
| Pairing | same case across T | yes | STAT-PAIR | — | — | — |
| Matched contrasts | D05.2 | none | B4 | P2D-DQ-08 | yes | — |
| B0 / oracle-diagnostic relation | B0_DIAGNOSTIC_PROTOCOL | yes | — | RC-C02 | — | P2-C |
| Pilot vs main separation | — | none | RD-02 | RQ-05 | yes | — |
| Simulated delivery | SYN-EXPIRY/1 | binding field | offset | P2D-DQ-11 | — | — |

**Constraint on P2-E:** it must not infer grouping, construction or population membership from case names, generated text or solver outcomes. Identifiers are opaque by design [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:139–139].

**Reserved decisions:**
- C0.5: construction definition, lineage, allocation, pilot, language, acceptance policy;
- C0.6: H3 operationalization, statistical units, sample size.

---

## 33. Acceptance criteria assessment

"PASS (limited)" marks bounded coverage; the limitation is stated in the same row.

| ID | Criterion | Result | Basis / limitation |
|---|---|---|---|
| GN-AC01 | Preflight | PASS | §3 |
| GN-AC02 | Governing specifications identified | PASS (limited) | §4; GI01–16 and verbatim G-AC NOT_LOCATED; three implementation docs not opened |
| GN-AC03 | Pipeline recovered | PASS | §5 |
| GN-AC04 | Populations and artifacts inventoried | PASS | §6 |
| GN-AC05 | Scenarios and invariants | PASS (limited) | §7; S09a/b, CPLX definitions NOT_LOCATED |
| GN-AC06 | Identities distinguished | PASS | §8 |
| GN-AC07 | Lineage mechanisms | PASS | §9 |
| GN-AC08 | Signature limitations | PASS | §10 |
| GN-AC09 | Leakage graph and components | PASS (limited) | §11; behaviour from code and test definitions, not executed |
| GN-AC10 | Partition authority vs implementation | PASS | §12 |
| GN-AC11 | Construction-disjoint scope | PASS | §12 |
| GN-AC12 | Pilot proposal and dependencies | PASS | §13 |
| GN-AC13 | Counts vs components | PASS | §13 |
| GN-AC14 | Language generation | PASS | §14 |
| GN-AC15 | B0 contamination | PASS | §15 |
| GN-AC16 | B0+ restrictions | PASS | §15, §30 |
| GN-AC17 | Complexity capabilities | PASS | §16 |
| GN-AC18 | Fixed vs case-dependent dimensions | PASS | §16 |
| GN-AC19 | H3 identifiability | PASS | §17 |
| GN-AC20 | Matched contrasts | PASS | §18 |
| GN-AC21 | Reference pathway | PASS | §19 |
| GN-AC22 | Independence and circularity | PASS (limited) | §19; production–oracle agreement is historical only |
| GN-AC23 | Rejection and selection bias | PASS (limited) | §20; one seed's history (0 rejections); no rates |
| GN-AC24 | Seeds and reproduction | PASS (limited) | §21; reproducibility historical; source hash not recomputed |
| GN-AC25 | Export boundaries | PASS | §22 |
| GN-AC26 | Delivery and temporal semantics | PASS | §23 |
| GN-AC27 | Manifest and freeze | PASS | §24 |
| GN-AC28 | Generator 2.0 coverage | PASS (limited) | §25; B4 is a condensed digest (AD-13) |
| GN-AC29 | Minimum extension | PASS | §26 |
| GN-AC30 | Feasibility vs scientific stages | PASS | §27 |
| GN-AC31 | Hypothesis boundaries | PASS | §28 |
| GN-AC32 | Discrepancies and decisions retained | PASS | §§29–30 |
| GN-AC33 | Readiness statuses preserved | PASS | §31 |
| GN-AC34 | P2-E dependencies | PASS | §32 |
| GN-AC35 | No unauthorized activity | PASS | §35 |
| GN-AC36 | Complete report | PASS | 36 sections |

**Totals:** 36 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE. Of the 36 PASS entries, **7** are labelled PASS (limited): GN-AC02, GN-AC05, GN-AC09, GN-AC22, GN-AC23, GN-AC24 and GN-AC28. This count was taken directly from the table rows (see RCL-P2C-01).

These criteria assess inspection completeness only. They do not establish generator correctness, population independence, scientific validity or statistical power.

---

## 34. Audit limitations

1. Static inspection only. No generator, partitioner, oracle, export validator or test was executed. Behavioural claims are code reading or historical reports.
2. The `smoke_v1` source content hash (`source_sha256`) was not recomputed.
3. `ARTIFACT_MANIFEST_SPECIFICATION.md`, `REFERENCE_ISOLATION_DESIGN.md` and `SYNTHETIC_UTILITY_RUBRIC.md` were not opened. A002, A003, A007 and A010 received an applicability scan only.
4. The JSON schema files under `schemas/` were not opened. The Pydantic sources were inspected instead.
5. The B4 and B5 digests are condensed transfers (AD-13). Original GI01–GI16 and verbatim G-AC01–G-AC20 were not recovered.
6. Rejection behaviour, component counts after any future lineage merging, and language-balance feasibility are unknown without authorized feasibility generation.
7. Protected artifacts were read for field names and aggregate counts only. No protected values are reproduced.
8. Semantic verification of locators covered about 50 spot checks. Every locator was checked mechanically for existence and range (§35).

---

## 35. Final Git state and authorization compliance

**Verification after writing this report:**
- `MANIFEST.sha256`: 28/28 OK.
- Registered manifests: 23/23, 6/6, 10/10 and 3/3 OK; registration 4/4 OK.
- `smoke_v1` payload files: 7/7 OK against their manifests.
- `HISTORICAL_ARTIFACTS_P3_2.sha256`: 30/30 OK.
- Earlier C0.1 report hashes are unchanged: Pass 1 `8778e12e6552cd8a`, R1-D `3bba541983aff3fe`, R1-D acceptance `fbe0506136dfd7be`, P2-A `7c9c7b4fff5a68ac`, P2-B `4989502b9617af7f`, P2-C `503b503c4a889868`.
- Git: HEAD `4c58351`; 0 tracked modifications; 0 staged; 38 untracked (37 before plus this report).
- Nothing under `src/`, `tests/`, `schemas/`, `configs/`, `scripts/`, `data/`, `reference_oracle/` or `docs/implementation/` appears in `git status`. The 29 untracked entries under `docs/research/external_sources/P4_6_C0_R1/` are the pre-existing registered-source package (R1). None is newer than the P2-C report, and all their manifests verify.
- Locator validation: all locators exist and are in range (count reported in the conversational response).

**Compliance:**
- no generator, partitioning, leakage-validation, oracle, tokenizer, model or test execution;
- no data generated or regenerated;
- no schema, configuration, test, source, register or manifest modified;
- nothing staged, committed or pushed;
- no B0+, Generator 2.0, SPATA or readiness action;
- P2-E not started.

---

## 36. Final P2-D disposition

**CONDITIONAL GO.** The inspection evidence is ready for researcher review and for C0.5/C0.6 reconciliation.

**Acceptance.** 36/36 PASS; 7 labelled PASS (limited) (GN-AC02, 05, 09, 22, 23, 24, 28).

**Conditions** (for scientific use of the population, not for accepting this report):
- P2D-GD-01, 02, 04, 06 and 08 are HIGH. They block construction-disjoint evaluation, pilot separation, fair H6 comparison and H3 as currently specified until the decisions in §30 are made and authorized work is done.

P2-D authorizes nothing beyond this report. I've stopped here and have not started P2-E.
