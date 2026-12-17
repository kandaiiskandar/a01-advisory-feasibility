# P4.6-C0.1-P1 — Repository and Research Artifact Discovery Report

| Field | Value |
|---|---|
| Phase | P4.6-C0 — Source Reconciliation and Implementation Contract Freeze |
| Activity | C0.1 Repository and Source Inventory, **Pass 1: Repository and Research Artifact Discovery** |
| Repository | `a01-advisory-feasibility` (local root sanitized as `<REPO>`) |
| Audited branch | `main` |
| Audited commit | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (committed 2026-12-13T01:04:42+08:00) |
| Audit date | 2026-12-16 |
| Report status | **PASS 1 DISCOVERY — FOR RESEARCHER REVIEW.** Not committed. No finding in this report is an approval, a closure or a reconciliation. |
| Authority | Researcher message "P4.6-C0.1 — Repository and Source Inventory, Pass 1", as amended by "Amendment — Audit Report Persistence" (create this one report file and its directory only) |
| Destination rationale | Earlier review and audit reports live as flat files in `docs/review/` (for example `P4_1_SOURCE_AUDIT_REPORT.md` and `P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md`), and directory names use underscores (for example `p4_1_r1_verification`). The proposed `P4.6-C0/C0.1_REPOSITORY_AND_SOURCE_INVENTORY/` hierarchy was kept, but under `docs/review/`, with dots replaced by underscores. |

**Evidence locator format.** Locators are written as `[path:start–end]`. Line numbers refer to the file at the audited commit. Untracked files are read as they stood on 2026-12-16.

**Evidence classes:**
- `VERIFIED_FROM_SOURCE`
- `HISTORICALLY_REPORTED`
- `INFERRED_FROM_CODE`
- `PROPOSED_IN_DOCUMENTATION`
- `NOT_LOCATED`
- `UNVERIFIED`

---

## 1. Executive summary

1. **Identity.** The repository is a local Git repository on `main` at `4c58351`: 23 commits and 631 tracked files.
   - `origin/main` points to the first commit only (`82c1de6`), so 22 local commits are unpushed.
   - Before this audit, the working tree held exactly two untracked files: the P4.6-A and P4.6-A-R1 review reports.
2. **Original normative sources present.**
   - D02, D03 and D04 are committed as direct Google Docs exports and are hash-pinned in `MANIFEST.sha256` (28 entries) [SOURCE_REGISTER.md:3–8].
   - D01 is present as the literature evidence base.
   - D05 Passes 1–3 are present only as **consolidated conversation specifications**, not verbatim exports [RESEARCH_CONTEXT.md:26–27].
3. **Approved amendment chain.**
   - Amendments A001–A010 and the decision registers DR01–DR117 are committed. Each amendment's status line cites a researcher authorization message.
   - The researcher messages themselves are **not stored** in the repository. Approval evidence is therefore self-recorded (§15, AC-02).
4. **Academic sources absent from the repository.** AM01–AM04 are not in the repository. They were read through the Google Drive connector in P4.6-A-R1, where they describe themselves as "working draft" or "DRAFT" V1.0 documents [docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md:19–22]. Also `NOT_LOCATED` in the repository, or in a filename search of its parent folder:
   - MD02, MD03 and MD06;
   - P4.2, P4.3, P4.4 and P4.5;
   - the P4.5-C simulations;
   - **P4.6-B1 to P4.6-B6**;
   - any approval record for RD-01–RD-16.
5. **RD-01–RD-16 have two meanings.**
   - The only P4.6 definition of RD-01–RD-16 is in an untracked working draft (the P4.6-A-R1 report, lines 196–211), where they are listed as *unresolved decisions*.
   - The committed record already uses **RD-01 and RD-02 for different P3.1 decisions** [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:52–53, 62–63]. This identifier collision is an authority concern (AC-05).
6. **Contracts.**
   - Fifteen of the eighteen requested contracts have committed definitions, implementations and JSON schemas or tests.
   - **Not located:** INPUT-MANIFEST-1.0, RUN-1.2, BINDING-1.2 and GENERATION-MANIFEST-2.0. These exist only as names in planning drafts or in the user's description.
   - R1-RUNREC is a committed **open** readiness item [docs/implementation/PASS_4_READINESS_REGISTER.md:88].
7. **Computational treatments.**
   - **Implemented** for development only: T0–T3, B0 0.2.0, B0-ORACLE-INTENT, the OP01–OP11 register, the operation-by-representation allocation, the T2 mask and the T3 delegation (D01–D05).
   - **Not located:** LM-INTENT, B0-F, an OP06 input/output contract for a language model, and a protocol separating component-level from end-to-end measurement.
8. **Models and runtime.**
   - No model is selected, registered, downloaded or executed. The model register holds bands only (`NOT_SELECTED_PASS_4`).
   - The dependency policy test forbids `mlx`, `mlx-lm` and similar packages.
   - Qwen3-0.6B, 1.7B and 4B do not appear anywhere. Qwen3-8B appears only as a literature citation in D03.
9. **Generator and populations.**
   - The generator is 1.0.0 and has only been run on the disposable `smoke_v1` set: 35 cases, 12 template groups (one per family) and 12 leakage components, all `SMOKE`.
   - Union-find whole-component partitioning is implemented but has been used only in `SMOKE` mode.
   - **Not located:** Generator 2.0, construction signatures, translation, paraphrase and permutation lineage, Design A and A01-SYN-PILOT.
10. **Statistics.**
    - Exact-rational descriptive metrics are implemented.
    - **Not located:** any bootstrap, Holm, intersection-union, non-inferiority or power code, any simulation source, and any statistical analysis plan in the repository.
    - D04 §11 and D05 Pass 2 hold only general statistical requirements.
11. **Assessment.** Pass 1 is complete for discovery, within the coverage stated in §18. The research direction can be traced to committed D02–D05 and A001–A010 sources. Nearly every **P4.6-era** normative source sits outside the repository or is missing, so Pass 2 must start with source recovery (§16, §17).

---

## 2. Repository identity and Git state

| Item | Value | Evidence |
|---|---|---|
| Repository name | `a01-advisory-feasibility` | `git rev-parse --show-toplevel` → `<HOME>/Documents/my_stuff/a01-advisory-feasibility` (VERIFIED_FROM_SOURCE) |
| Package title | "A01 Research Knowledge Package V1.0" | [README.md:1] |
| Current branch | `main` (only local branch) | `git branch -a`: `main`, `remotes/origin/main`, `remotes/origin/HEAD` |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` | `git log -1` |
| HEAD date and subject | 2026-12-13T01:04:42+08:00, "P4.1-R1: verification logs (p4_1_r1_verification, 11 logs) and P4.1-R1 report (CONDITIONAL GO)" | `git log -1` |
| Commit count | 23 | `git log --oneline \| wc -l` |
| Remote state | `origin/main` = `82c1de6` "first commit" (2026-12-11). `main` is 22 commits ahead and 0 behind, so nothing since P3.0 is pushed. | `git rev-list --count` |
| Tracked files | 631 | `git ls-files \| wc -l` |

**Phase commits** (VERIFIED_FROM_SOURCE, `git log`):

| Commit | Phase |
|---|---|
| `25497f2` | P3.0 |
| `852e795` | P3.1 |
| `21e61a2` | P3.1-R1 |
| `d76932e` | P3.2 |
| `a3b743b` | P3.3 |
| `b67c709` | P3.4 |
| `043d11a` | P3.5 |
| `88cfefe` | P3.6 |
| `c809938`, `ff8f86e`, `f095174`, `c27778a`, `aa88202`, `951a27a`, `cd9324b`, `774d723`, `2846309` | P3.7 |
| `bebec6a` | P3.7 acceptance, D05 Pass 3 closed |
| `de47efd` | P4.1 |
| `ca78988`, `bea5249`, `4c58351` | P4.1-R1 |

### 2.1 Working tree before this audit

| Path | State | Origin | Classification |
|---|---|---|---|
| `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md` | Untracked (478 lines; mtime 2026-12-16T15:17) | P4.6-A, earlier session | Uncommitted local artifact (WORKING_DRAFT) |
| `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` | Untracked (343 lines; mtime 2026-12-16T15:30) | P4.6-A-R1, earlier session | Uncommitted local artifact (WORKING_DRAFT) |

There were no modified tracked files and no staged changes (`git status --porcelain` showed only the two `??` lines above).

### 2.2 Files ignored by `.gitignore` but present locally

Per the DR20 artifact policy [.gitignore; docs/implementation/ARTIFACT_POLICY.md:3]:

- `review_bundles/`: eight source-review zip files, `A01_P3_1_R1_…_21e61a2.zip` to `A01_P4_1_R1_…_4c58351.zip`, plus one `.sha256`;
- `smoke_v1` payload files, whose manifests are tracked:
  - `data/synthetic/smoke_v1/cases.jsonl` (35 lines);
  - `data/protected_references/smoke_v1/{references,preference_interpretations,invariant_checks}.jsonl`;
  - `data/administrative/smoke_v1/{case_administration.jsonl,cells.json,generation_log.jsonl}`;
- tooling caches: `.venv/`, `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `.hypothesis/`;
- `scripts/__pycache__/`.

**Absent:** `models/`, `weights/` and `.cache/`.

### 2.3 Files created by this audit

| Path | Action |
|---|---|
| `docs/review/P4_6_C0/` and `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/` | Directories created (authorized by the amendment) |
| `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md` | This report (new file; nothing overwritten) |

---

## 3. Repository directory overview

| Directory | Tracked files | Contents | Role |
|---|---|---|---|
| `/` (root) | 14 | `AGENTS.md`, `CLAUDE.md`, `RESEARCH_CONTEXT.md`, `IMPLEMENTATION_PLAN.md`, `ACCEPTANCE_CRITERIA.md`, `SOURCE_REGISTER.md`, `README.md`, `MANIFEST.sha256` (read-only, 28 entries), `pyproject.toml`, `uv.lock`, `Makefile`, `.python-version`, `.gitignore` | V1.0 package governance and tooling |
| `docs/research/` | 7 | D01–D04 exports; D05 Pass 1–3 consolidations | Original research sources |
| `docs/prior_research/` | 2 | AAI2026 provenance and context summaries | Prior-work summaries |
| `docs/implementation/` | 83 | Decision registers, 10 amendments, about 40 specifications and protocols, P3.x plans, readiness and blocker registers, historical artifact hash lists | Implementation governance |
| `docs/reports/` | 143 | P3.0–P3.7 and P4.1-R1 reports; 8 `*_verification` folders; 2 example folders | Historical phase reports and logs |
| `docs/review/` | 7 tracked + 2 untracked (+ this report) | P4.1 audit and review documents; `HUMAN_REVIEW_PACKET.md`; P4.6-A/A-R1 drafts | Review evidence |
| `references/` | 9 | Competing-source PDFs for P02–P10 | Literature |
| `src/a01/` | 88 | Python package: `domain`, `contracts`, `generators`, `baselines`, `representations`, `verification`, `adapters`, `evaluation`, `experiments` (about 16,974 lines) | Implementation |
| `reference_oracle/` | 7 | Independent reference oracle (`A01-ORACLE-1.1.0`, with the legacy 1.0.0) | Independent evaluation |
| `schemas/` | 32 + 112 history | Current JSON Schemas; `history/p3_1` … `history/p3_7` frozen copies (4, 4, 7, 9, 12, 20, 26, 30 files) | Contract schemas |
| `configs/` | 13 | Contracts (2), generation (`smoke_v1.json`), baselines (`b0_v0_1.json`), models (`model_register_v0_1.json`), representations (T0–T3 v0.1 and v0.2) | Configuration |
| `data/` | 11 | READMEs, `.gitkeep` files and three `smoke_v1` manifests | Dataset manifests |
| `results/` | 3 | `.gitkeep` only | No results |
| `scripts/` | 11 | Development drivers, schema export, smoke build, integrity and rescore scripts | Tooling |
| `tests/` | 90 | Test files: unit (41), integration (15), leakage (6), property (5), regression (4). Also testkits and 15 fixtures. | Tests (not executed in this audit) |

---

## 4. Master research artifact inventory

**Git status codes:**
- `C@<hash>` = committed, with the last commit that touched the file;
- `U` = untracked;
- `I` = ignored local file;
- `EXT` = outside the repository;
- `—` = not located.

### 4.1 Research foundations and package documents

| Artifact ID | Actual title | Repository path | Version | Artifact type | Git status | Authority status | Evidence |
|---|---|---|---|---|---|---|---|
| D01 | "PhD Research Findings" | `docs/research/D01_LITERATURE_FINDINGS.md` | Google Docs export (undated) | Literature findings | C@25497f2; in MANIFEST | HISTORICAL_REPORT (evidence base, not requirements) | [docs/research/D01_LITERATURE_FINDINGS.md:1]; [SOURCE_REGISTER.md:4] |
| D02 | "D02 — Mathematical Abstraction Foundations" | `docs/research/D02_MATHEMATICAL_FOUNDATIONS.md` | Export; "Common preservation framework (provisional)" §5 | Mathematical foundation | C@25497f2; in MANIFEST | ORIGINAL_NORMATIVE | [docs/research/D02_MATHEMATICAL_FOUNDATIONS.md:1, 113]; [SOURCE_REGISTER.md:5] |
| D03 | "D03 — Targeted Abstraction–Model Capability Verification" | `docs/research/D03_CAPABILITY_VERIFICATION.md` | Export | Capability verification | C@25497f2; in MANIFEST | ORIGINAL_NORMATIVE | [docs/research/D03_CAPABILITY_VERIFICATION.md:1, 250]; [SOURCE_REGISTER.md:6] |
| D04 | "D04 — Formal Research Problem Specification" | `docs/research/D04_FORMAL_SPECIFICATION.md` | Export; status "Conditional GO for D05 experimental preparation" | Formal specification | C@25497f2; in MANIFEST | ORIGINAL_NORMATIVE (its thresholds are explicitly pending) | [docs/research/D04_FORMAL_SPECIFICATION.md:5, 175]; [SOURCE_REGISTER.md:7] |
| D05-P1 | "D05 Pass 1 — Advisory task and operational contract (consolidated V1.0)" | `docs/research/D05_PASS_1_ADVISORY_TASK.md` | Consolidated V1.0 | Task specification (OP01–OP11) | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY (normative input to D05 implementation, but not a verbatim export) | [docs/research/D05_PASS_1_ADVISORY_TASK.md:1, 26]; [RESEARCH_CONTEXT.md:26]; [SOURCE_REGISTER.md:9] |
| D05-P2 | "D05 Pass 2 — Scenario dataset and independent references (consolidated V1.0)" | `docs/research/D05_PASS_2_DATASET_DESIGN.md` | Consolidated V1.0 | Dataset design | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [docs/research/D05_PASS_2_DATASET_DESIGN.md:1, 25] |
| D05-P3 | "D05 Pass 3 — Representation and solver baselines (consolidated V1.0)" | `docs/research/D05_PASS_3_IMPLEMENTATION.md` | Consolidated V1.0 | Implementation specification | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [docs/research/D05_PASS_3_IMPLEMENTATION.md:1, 3] |
| CTX | "A01 research context — V1.0 (11 December 2026)" | `RESEARCH_CONTEXT.md` | V1.0 | Master context | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY ("derived implementation handoff") | [RESEARCH_CONTEXT.md:1]; [SOURCE_REGISTER.md:9] |
| POLICY | "Research agent policy — V1.0" | `AGENTS.md` | V1.0 | Agent governance | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY, designated "governing research policy" | [AGENTS.md:1]; [CLAUDE.md:3] |
| ACC | "Acceptance criteria — V1.0" | `ACCEPTANCE_CRITERIA.md` | V1.0 | Acceptance criteria | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [ACCEPTANCE_CRITERIA.md:1] |
| PLAN | "A01 implementation plan — V1.0" | `IMPLEMENTATION_PLAN.md` | V1.0 | Phase plan | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [IMPLEMENTATION_PLAN.md:1] |
| SRCREG | "Source register" | `SOURCE_REGISTER.md` | V1.0 package | Provenance register | C@25497f2; in MANIFEST | DECISION_RECORD (provenance) | [SOURCE_REGISTER.md:1–31] |
| TRACE-M | Traceability matrix | `docs/implementation/TRACEABILITY_MATRIX.md` | V1.0 package | Crosswalk | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [CLAUDE.md:3] |
| AAI-PROV | "AAI2026 environmental data — provenance and integrity summary" | `docs/prior_research/AAI2026_DATASET_PROVENANCE.md` | — | Prior-work summary | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY ("source-grounded"; the raw original is missing) | [SOURCE_REGISTER.md:27–30] |
| AAI-CTX | "AAI2026 research context — source-grounded working summary" | `docs/prior_research/AAI2026_RESEARCH_CONTEXT.md` | — | Prior-work summary | C@25497f2; in MANIFEST | CONSOLIDATED_SUMMARY | [docs/prior_research/AAI2026_RESEARCH_CONTEXT.md:1] |
| REF-PDF | Nine competing-source PDFs (P02–P10) | `references/P01-P05/*.pdf`, `references/P06-P10/*.pdf` | As uploaded | Literature | C@25497f2; in MANIFEST | AUTHORITY_UNCLEAR (literature copies "not newly audited"; P01 PDF absent) | [SOURCE_REGISTER.md:11–25] |
| AM01 | "AM01 — Master Academic Research Methodology V1.0" | — (Google Drive) | "Version 1.0, working draft for supervisor review, 14 December 2026" | Methodology | EXT | WORKING_DRAFT (self-described); no approval record located | [docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md:19] (HISTORICALLY_REPORTED) |
| AM02 | "AM02 — Experimental and Statistical Protocol V1.0" | — (Google Drive) | "Version 1.0, working protocol"; status DRAFT; Drive modified 2026-12-16 07:01:50Z | Experimental and statistical protocol | EXT | WORKING_DRAFT | [P4_6_A_R1…:20] (HISTORICALLY_REPORTED) |
| AM03 | "AM03 — Methodological Decision and Justification Register V1.0" | — (Google Drive) | "Version 1.0, working register" | Decision register | EXT | WORKING_DRAFT | [P4_6_A_R1…:21] (HISTORICALLY_REPORTED) |
| AM04 | "AM04 — Research Readiness and Implementation Register V1.0" | — (Google Drive) | "Version 1.0, working register"; status DRAFT | Readiness register | EXT | WORKING_DRAFT | [P4_6_A_R1…:22] (HISTORICALLY_REPORTED) |
| MD02, MD03, MD06 | Not located | — | — | Methodological decision records | — | NOT_LOCATED | §14, M-05 |

### 4.2 Governance, decisions and amendments

| Artifact ID | Actual title | Repository path | Version | Artifact type | Git status | Authority status | Evidence |
|---|---|---|---|---|---|---|---|
| DR-BASE | Decision register DR01–DR16 | `docs/implementation/DECISION_REGISTER.md` | V1.0 package | Decision log | C@25497f2; in MANIFEST | DECISION_RECORD | [docs/implementation/DECISION_REGISTER.md:16–20] |
| DR-AMD | Decision register amendments DR17–DR117 | `docs/implementation/DECISION_REGISTER_AMENDMENTS.md` | Append-only; last DR117 | Decision log | C@ca78988 | DECISION_RECORD | [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:14 (DR21) … DR117] |
| A001 | "Amendment 001 — P3.1 specification decisions" | `docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md` | A001 | Amendment | C@852e795 | APPROVED_AMENDMENT ("APPROVED by the researcher … 11 December 2026") | [AMENDMENT_001…:6] |
| A002 | "Amendment 002: Semantic recommendation scope and contract freeze (P3.1-R1)" | `…/AMENDMENT_002_SEMANTIC_SCOPE.md` | A002 | Amendment | C@21e61a2 | APPROVED_AMENDMENT for SR-01…SR-08 only; items marked PROPOSED or OPEN are not approved | [AMENDMENT_002…:6, 67, 125] |
| A003 | "Amendment 003: P3.1-R1 research decisions and contract freeze" | `…/AMENDMENT_003_CONTRACT_FREEZE.md` | A003 | Amendment | C@21e61a2 | APPROVED_AMENDMENT (basis: researcher message "P3.1-R1 — Research Decisions and Final Implementation Authorization") | [AMENDMENT_003…:3–6] |
| A004 | "Amendment 004: dataset and independent reference protocol (P3.2)" | `…/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md` | A004 | Amendment | C@d76932e | APPROVED_AMENDMENT (basis: "P3.1-R1 Acceptance and P3.2 Implementation Authorization") | [AMENDMENT_004…:3–6] |
| A005 | Deterministic baseline protocol | `…/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md` | A005 | Amendment | C@a3b743b | APPROVED_AMENDMENT | [AMENDMENT_005…:3] |
| A006 | "Amendment 006: representation protocol (P3.4)" | `…/AMENDMENT_006_REPRESENTATION_PROTOCOL.md` | A006 | Amendment | C@b67c709 | APPROVED_AMENDMENT (routine choices marked as such) | [AMENDMENT_006…:3] |
| A007 | Verification and evaluation protocol | `…/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md` | A007 | Amendment | C@043d11a | APPROVED_AMENDMENT | [AMENDMENT_007…:3] |
| A008 | Solver and resource protocol | `…/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md` | A008 | Amendment | C@88cfefe | APPROVED_AMENDMENT | [AMENDMENT_008…:3] |
| A009 | Integration and reproducibility protocol | `…/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md` | A009 | Amendment | C@cd9324b | APPROVED_AMENDMENT ("implemented in P3.7 (development scope)") | [AMENDMENT_009…:3, 7] |
| A010 | P4.1-R1 corrections | `…/AMENDMENT_010_P4_1_R1_CORRECTIONS.md` | A010 | Amendment | C@ca78988 | APPROVED_AMENDMENT (authority: "D05 Pass 4.1 Acceptance and P4.1-R1 Correction Authorization") | [AMENDMENT_010…:3–5, 239] |
| READY | Pass 4 readiness register | `docs/implementation/PASS_4_READINESS_REGISTER.md` | Updated through P4.1-R1 | Readiness register | C@ca78988 | DECISION_RECORD (holds P37-D1…D8 researcher decisions) | [PASS_4_READINESS_REGISTER.md:13–38, 44–53, 59–69, 77–88] |
| BLOCK | Blockers and missing inputs | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md` | Append-only through P3.7 | Blocker register | C@cd9324b | DECISION_RECORD | [BLOCKERS_AND_MISSING_INPUTS.md:42, 52–63, 139, 151] |
| TRACE-L | Traceability log | `docs/implementation/TRACEABILITY_LOG.md` | Through P4.1-R1 | Traceability | C@ca78988 | CONSOLIDATED_SUMMARY | [TRACEABILITY_LOG.md:30] |
| KL | Known limitations (+ amendments) | `docs/implementation/KNOWN_LIMITATIONS.md`, `KNOWN_LIMITATIONS_AMENDMENTS.md` | V1.0 + appended | Limitations | C@25497f2 / C@cd9324b | DECISION_RECORD | file headers |
| HIST-PL | P3.1 to P3.7 implementation plans; P3.1 proposal register; reviewed history copies | `docs/implementation/P3_*_IMPLEMENTATION_PLAN.md`, `P3_1_PROPOSAL_REGISTER.md`, `history/*.reviewed.md` | Per phase | Phase plans | C (various) | HISTORICAL_REPORT | [P3_1_R1_IMPLEMENTATION_PLAN.md:3]; [P3_2_IMPLEMENTATION_PLAN.md:3] |
| RD-P3 | RD-01, RD-02 (P3.1 namespace) | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md`; DR27–DR28 | P3.1 | Research decisions | C | DECISION_RECORD (resolved) | [BLOCKERS_AND_MISSING_INPUTS.md:52–53, 62–63]; [DECISION_REGISTER_AMENDMENTS.md:45–46] |
| RD-P46 | RD-01–RD-16 (P4.6 namespace) | `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` §C.2 | Draft | Decision list (unresolved at time of writing) | U | WORKING_DRAFT. The researcher's reported approval "as working research-planning principles" is **not recorded** in the repository. | [P4_6_A_R1…:192–211] |

### 4.3 Specifications and protocols in `docs/implementation/` (written during authorized phases)

| Artifact ID | File | Commit | Defines (in short) | Authority status |
|---|---|---|---|---|
| SPEC-ART | `ARTIFACT_MANIFEST_SPECIFICATION.md`, `ARTIFACT_POLICY.md` | d76932e | A01-ARTIFACT-1.0; DR20 data policy | ARTIFACT_POLICY: APPROVED (A002/SR-06) [ARTIFACT_POLICY.md:3]; spec: IMPLEMENTATION_EVIDENCE |
| SPEC-B0 | `B0_RANKING_SPECIFICATION.md`, `B0_SUPPORTED_GRAMMAR.md`, `B0_PARSER_AUDIT.md`, `B0_DIAGNOSTIC_PROTOCOL.md` | a3b743b / b67c709 | B0 0.2.0, grammar, B0-ORACLE-INTENT | IMPLEMENTATION_EVIDENCE under A005/A006; the grammar is explicitly ARTIFICIAL [B0_SUPPORTED_GRAMMAR.md:3] |
| SPEC-RUB | `SYNTHETIC_UTILITY_RUBRIC.md` | a3b743b | A01-RUBRIC-1.0, τ = 4/5, δ = 3/100 | IMPLEMENTATION_EVIDENCE; "ARTIFICIAL experimental semantics" [SYNTHETIC_UTILITY_RUBRIC.md:3, 57] |
| SPEC-SCM | `SCENARIO_COMPATIBILITY_MATRIX.md` | a3b743b | S01–S12 × K1–K3, S02a/b, S03a/b, S09a/b | IMPLEMENTATION_EVIDENCE; "P3.2 implementation record", all values ARTIFICIAL [SCENARIO_COMPATIBILITY_MATRIX.md:3] |
| SPEC-REP | `REPRESENTATION_REGISTER.md`, `REPRESENTATION_FIELD_MAPPING.md`, `REPRESENTATION_PRESERVATION_PROTOCOL.md`, `DELEGATION_OPERATION_REGISTER.md`, `T0_SEMANTIC_REVIEW.md` | b67c709 / 88cfefe | T0–T3, OP allocation, D01–D05 | IMPLEMENTATION_EVIDENCE under A006 |
| SPEC-VER | `VERIFIER_PROTOCOL.md`, `COMMON_OUTPUT_SPECIFICATION.md`, `REASON_CODE_REGISTER.md`, `SCOPE_PRESERVING_RENDERING.md`, `COUNTERFACTUAL_BINDING_PROTOCOL.md`, `METRIC_REGISTER.md` | 043d11a (METRIC_REGISTER @ca78988) | VERIFIER-1.0, RUN-1.0, DELIVERED-1.0, REASON-1.0, RENDER-1.0, CFB-1.0, MET/RES IDs | IMPLEMENTATION_EVIDENCE under A007 (and A010 for the METRIC_REGISTER update) |
| SPEC-SOL | `SOLVER_ADAPTER_SPECIFICATION.md`, `PROMPT_AND_TOKENIZATION_PROTOCOL.md`, `MODEL_MANIFEST_SPECIFICATION.md`, `HARDWARE_PROFILE_SPECIFICATION.md`, `RESOURCE_MEASUREMENT_PROTOCOL.md`, `EXECUTION_POLICY_REGISTER.md`, `COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md` | 88cfefe | ADAPTER-1.0, INFERENCE-1.0, PROMPT-1.0, CONTEXT-1.0, MODEL-MANIFEST-1.0, MODEL-REGISTER-0.1, HARDWARE-1.0, RESOURCE-1.0, RUN-1.1, CFB-1.1 | IMPLEMENTATION_EVIDENCE under A008 |
| SPEC-INT | `EXPERIMENT_RUNNER_SPECIFICATION.md`, `EXPERIMENT_MANIFEST_SPECIFICATION.md`, `LM_BINDING_SPECIFICATION.md`, `RUNTIME_ISOLATION_PROTOCOL.md`, `REFERENCE_ISOLATION_DESIGN.md`, `PROCESS_EXECUTION_PROTOCOL.md` | cd9324b | RUNNER-1.0, EXPERIMENT-CONFIG-1.0, EXEC-ARTIFACT-1.0, BINDING-1.1, MODEL-APPROVAL-1.0, ISOLATION-1.0 | IMPLEMENTATION_EVIDENCE under A009 |
| DEV | `DEVELOPMENT.md` | 852e795 | Developer workflow | IMPLEMENTATION_EVIDENCE |
| HASH | `MANIFEST.sha256` (28 entries; read-only mode `-r--r--r--`); `docs/implementation/HISTORICAL_ARTIFACTS*.sha256` (8 files) | 25497f2 / per phase | Integrity pins | IMPLEMENTATION_EVIDENCE |

### 4.4 Historical reports, review documents and evidence

| Artifact ID | Path | Commit | Type | Authority status |
|---|---|---|---|---|
| RPT-P3.0 … RPT-P3.7 | `docs/reports/P3_0_REPORT.md` … `P3_7_REPORT.md`, `P3_7_CHECKPOINT.md`, `P3_IMPLEMENTATION_FINAL_SUMMARY.md` | per phase | Phase reports | HISTORICAL_REPORT |
| RPT-P3.2 | `docs/reports/P3_2_REPORT.md` | d76932e | Generator and smoke report (12 TG / 35 PG / 12 components) | HISTORICAL_REPORT [P3_2_REPORT.md:45–60] |
| RPT-P3.7 | `docs/reports/P3_7_REPORT.md` | 774d723 | Integration report, CONDITIONAL GO, 2783 passed / 1 skipped | HISTORICAL_REPORT [P3_7_REPORT.md:3, 61, 75, 114] |
| RPT-P4.1-R1 | `docs/reports/P4_1_R1_REPORT.md` | 4c58351 | Correction report, CONDITIONAL GO | HISTORICAL_REPORT [P4_1_R1_REPORT.md:1–15] |
| VLOG | `docs/reports/p3_1_r1_verification/` … `p4_1_r1_verification/` (8 folders, 11–18 files each) | per phase | Verification logs and mutation harnesses | IMPLEMENTATION_EVIDENCE |
| EXAMPLES | `docs/reports/p3_4_examples/`, `p3_5_examples/` | b67c709 / 043d11a | Example outputs | IMPLEMENTATION_EVIDENCE |
| P4.1-AUD | `docs/review/P4_1_SOURCE_AUDIT_REPORT.md`, `P4_1_CONSOLIDATED_FINDINGS.md`, `P4_1_COMPLETE_PROMPT_EXAMPLES.md`, `P4_1_BILINGUAL_DELIVERY_EXAMPLES.md` | de47efd | P4.1 audit | HISTORICAL_REPORT |
| P4.1-R1-REV | `docs/review/P4_1_R1_FINDINGS_DISPOSITION.md`, `P4_1_R1_REVIEW_SUPPLEMENT.md` | ca78988 | Disposition | HISTORICAL_REPORT |
| HRP | `docs/review/HUMAN_REVIEW_PACKET.md` | 951a27a (regenerated in P4.1-R1) | Generated review packet; every item NOT_REVIEWED | IMPLEMENTATION_EVIDENCE |
| P4.6-A | `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md` | U | Feasibility and readiness audit (F01–F29, D-01–D-10) | WORKING_DRAFT |
| P4.6-A-R1 | `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` | U | AM01–AM04 reconciliation (RD-01–RD-16, D-11–D-14, tracks C/D/S) | WORKING_DRAFT |
| BUNDLES | `review_bundles/*.zip` (8 zips + 1 `.sha256`) | I | Source-review bundles per phase | IMPLEMENTATION_EVIDENCE (contents not opened in this pass) |
| SMOKE-DATA | `data/*/smoke_v1/*.manifest.json` (tracked) and payloads (ignored) | d76932e | Disposable smoke dataset | IMPLEMENTATION_EVIDENCE |

### 4.5 Expected artifacts not found as files (details in §14)

| Expected | Status |
|---|---|
| P4.2 (A–E) | NOT_LOCATED. P4.2-E was delivered in chat only, in an earlier session. |
| P4.3 | NOT_LOCATED. Referenced as a deferral target only [PASS_4_READINESS_REGISTER.md:69, 84, 87]. |
| P4.4, including P4.4-C | NOT_LOCATED. Referenced only in P4.1 and A010 documents. |
| P4.5 | NOT_LOCATED |
| P4.5-C simulations | NOT_LOCATED |
| P4.6-B1, B2, B3, B4, B5, B6 | NOT_LOCATED |
| D04 amendments | NOT_LOCATED (no file amends D04, and D04 is unchanged in MANIFEST) |
| AM02 amendments | NOT_LOCATED |

---

## 5. Normative source and authority inventory

### 5.1 Authority tiers established from repository evidence

| Tier | Sources | Basis for authority | Evidence class |
|---|---|---|---|
| T-1 Original normative exports | D02, D03, D04 (and D01 as evidence base) | "Exact Google Docs exports (read-only)"; hash-pinned | VERIFIED_FROM_SOURCE [SOURCE_REGISTER.md:3–8]; [MANIFEST.sha256] |
| T-2 Consolidated package specifications | D05 Pass 1–3; RESEARCH_CONTEXT; AGENTS; ACCEPTANCE_CRITERIA; IMPLEMENTATION_PLAN; DECISION_REGISTER DR01–DR16; TRACEABILITY_MATRIX | "consolidated conversation specifications, not verbatim exports"; "derived implementation handoff documents"; hash-pinned | VERIFIED_FROM_SOURCE [RESEARCH_CONTEXT.md:25–26]; [SOURCE_REGISTER.md:9] |
| T-3 Approved amendments | A001–A010; DR17–DR117 | Each status line cites a named researcher authorization message | VERIFIED_FROM_SOURCE for the *recorded* status; the approval messages themselves are NOT_LOCATED (AC-02) |
| T-4 Phase specifications | About 40 `docs/implementation/*` specifications and protocols | Written during authorized phases; authority inherited from the parent amendment; most have no own status line | INFERRED (AC-03) |
| T-5 Readiness and blocker registers | PASS_4_READINESS_REGISTER; BLOCKERS_AND_MISSING_INPUTS | Hold researcher decisions P37-D1…D8 and A010 statuses | VERIFIED_FROM_SOURCE |
| T-6 External academic sources | AM01–AM04 | Self-described WORKING_DRAFT / DRAFT V1.0; no approval record anywhere in the repository; not in the repository | HISTORICALLY_REPORTED [P4_6_A_R1…:19–22] |
| T-7 P4.6 planning drafts | P4.6-A, P4.6-A-R1 (untracked); P4.6-B1…B6 (not located) | No approval evidence | WORKING_DRAFT / NOT_LOCATED |

### 5.2 Normative-source observations

1. **No document in the repository supersedes D04.** Later choices, such as group-disjoint partitioning and the artificial rubric, are recorded as amendments and implementation specifications. They are not D04 amendments. Any P4.6 departure from D04 needs a D04 amendment record, and none has been located. Example: construction-disjoint partitions within families (RD-01 in the P4.6 namespace), compared with D04's "scenario-family-disjoint" partitions [docs/research/D04_FORMAL_SPECIFICATION.md:135]. (VERIFIED_FROM_SOURCE / NOT_LOCATED)
2. **D05 Pass 2 already holds the pilot planning targets** that AM02 later restates [docs/research/D05_PASS_2_DATASET_DESIGN.md:25]:
   - a pilot target of 360 = 12×3×10 cases;
   - a 30/20/50 split, giving 108/72/180;
   - a "456 total planning target … not guaranteed counts";
   - zero-failure bound ≈ 1.65% at n = 180.

   These are **planning targets**, not repository state. (PROPOSED_IN_DOCUMENTATION)
3. **The Pass 4 dependency on statistics is explicit.** The STAT row reads "Researcher decision required", with "exact-rational metrics; no hypothesis tests" [PASS_4_READINESS_REGISTER.md:35]. D04 marks statistics "Pending" [D04_FORMAL_SPECIFICATION.md:175].

---

## 6. Research decision and amendment inventory

| Record family | Range located | Location | State | Notes |
|---|---|---|---|---|
| Package decisions | DR01–DR16 | `DECISION_REGISTER.md` | Committed, MANIFEST-pinned | DR12 "Actual model choices/resource limits/risk thresholds pending" [DECISION_REGISTER.md:16] |
| Amendment decisions | DR17–DR117 | `DECISION_REGISTER_AMENDMENTS.md` | Committed | Append-only; P3.1 RD-01 and RD-02 appear as DR27 and DR28 [:45–46] |
| Amendments | A001–A010 | `docs/implementation/amendments/` | Committed | See §4.2 for approval wording |
| Readiness items | UR05, LM-BIND, T0-SEM, UR10, IND-REV, MODEL, BACKEND, HW, EDGE, CTX, INF, INV, RES-THR, TPL-GRP, PART, POP, S02-S03, CPLX, PILOT-DEP, PILOT-AUD, STAT, BASE, LK10, SPATA | `PASS_4_READINESS_REGISTER.md:15–38` | Open | None closed by this audit |
| P3.7 researcher decisions | P37-D1…P37-D8 (including P37-D4 INPUT-INTEGRITY and P37-D5 warm workers) | `PASS_4_READINESS_REGISTER.md:46–53` | Recorded | — |
| P4.1 items | P41-PUBSEM, POSTP, MET05, MET10, REASON, LANG, RENDER, CLARIFY, PROTO | `PASS_4_READINESS_REGISTER.md:61–69, 79–87` | Some corrected (versioned); several still need independent review | — |
| R1-RUNREC | 1 | `PASS_4_READINESS_REGISTER.md:88` | Open | "render/reason 1.1 and the output-instruction version are not yet part of a run-record contract (RUN-1.0 literals)" |
| Blockers | P3.0 rows, then append-only status rows (RD-01, RD-02, PILOT-DEP, …) | `BLOCKERS_AND_MISSING_INPUTS.md` | Committed | [:42, :58, :139, :151] |
| Open after A010 | UR05, INPUT-INTEGRITY, WARM-WORKER, REPRO … | `AMENDMENT_010…:239` | Open | — |
| P4.6 RD-01–RD-16 | 16 | Untracked P4.6-A-R1 report §C.2 | Draft; approval as "working principles" NOT_LOCATED | AC-05 |
| D04 amendment records | — | — | NOT_LOCATED | M-09 |
| AM02 amendment records (including MD06-B1) | — | — | NOT_LOCATED; P4.6-A-R1 found no change record in AM02 [P4_6_A_R1…:309, 328] | M-10 |
| P4.6-B1 "Research Decisions and Protocol Amendments" | — | — | NOT_LOCATED | M-11 |
| P4.6-B6 implementation authorization | — | — | NOT_LOCATED; no implementation authorization is recorded after A010 | M-16 |

---

## 7. Common interface and contract inventory

**Status meanings:**
- **Normative-implemented:** defined in a committed specification under an approved amendment and implemented in code.
- **Proposed:** named only in drafts.

| Contract | Definition location | Version | Implementation | Schema / validation | Tests | Historical evidence | Status |
|---|---|---|---|---|---|---|---|
| INPUT-MANIFEST-1.0 | NOT_LOCATED | — | NOT_LOCATED | — | — | Related requirement: INPUT-INTEGRITY [PASS_4_READINESS_REGISTER.md:49]; open [AMENDMENT_010…:239]. Possible predecessors: A01-ARTIFACT-1.0 dataset manifests [src/a01/domain/artifacts.py:121; ARTIFACT_MANIFEST_SPECIFICATION.md; schemas/artifact_manifest.schema.json]; `A01-SOLVER-VISIBLE-MANIFEST-1.0` [src/a01/experiments/runner.py:431]; `A01-EXEC-MANIFEST-1.0` and `A01-EVAL-MANIFEST-1.0` [runner.py:89–90]; `scripts/verify_source_integrity.py` | Not located; requirement only |
| RUN-1.0 | `COMMON_OUTPUT_SPECIFICATION.md`; A007-15 [AMENDMENT_007…:51]; DR83 | A01-RUN-1.0 | [src/a01/verification/records.py:37, 252] | `schemas/run_record.schema.json` | unit/verification/*, integration/test_verification_development.py | P3.5 logs | Normative-implemented (historical default) |
| RUN-1.1 | `SOLVER_ADAPTER_SPECIFICATION.md`; A008 | A01-RUN-1.1 | [src/a01/verification/execution.py:263–267]: `binding: ExecutionBinding` (BINDING-1.0); also [runner.py:393] | `schemas/run_record_v1_1.schema.json` (+ history p3_6, p3_7) | integration/test_execution_attempts.py | P3.6 report; p3_7 log 16 | Normative-implemented |
| RUN-1.2 | NOT_LOCATED in committed sources; proposed in [P4_6_A_R1…:245] | — | — | — | — | — | Proposed |
| BINDING-1.0 | A007; `COMMON_OUTPUT_SPECIFICATION.md` | A01-BINDING-1.0 | [src/a01/verification/binding.py:34, 82] | `schemas/execution_binding.schema.json` | unit/contracts/test_binding.py | P3.5 | Normative-implemented (the binding carried by RUN-1.1) |
| BINDING-1.1 | `LM_BINDING_SPECIFICATION.md:1–40`; A009 §8 | A01-BINDING-1.1 | [src/a01/experiments/lm_binding.py:34, 54] | `schemas/lm_execution_binding.schema.json` | unit/experiments/test_artifacts_and_lm_binding.py | P3.7 mutation checks [docs/reports/p3_7_verification/09_mutation_checks.py] | Normative-implemented as the **LM approval binding**, "accepted as infrastructure only" [PASS_4_READINESS_REGISTER.md:48]. It is not the run-record binding (D-11). |
| BINDING-1.2 | NOT_LOCATED; proposed in [P4_6_A_R1…:245] | — | — | — | — | — | Proposed |
| R1-RUNREC | [PASS_4_READINESS_REGISTER.md:88]; [docs/reports/P4_1_R1_REPORT.md] | readiness item | — | — | — | P4.1-R1 | Open requirement |
| DELIVERED-1.0 | `COMMON_OUTPUT_SPECIFICATION.md` | A01-DELIVERED-1.0 | [src/a01/verification/records.py:36, 177] | `schemas/delivered_output.schema.json` | unit/verification/test_verifier.py, test_pipeline.py | P3.5 | Normative-implemented |
| EXEC-ARTIFACT-1.0 | `EXPERIMENT_MANIFEST_SPECIFICATION.md`; renamed in f095174 | A01-EXEC-ARTIFACT-1.0 | [src/a01/experiments/artifacts.py:28, 54] | `schemas/execution_artifact.schema.json` | unit/experiments/test_artifacts_and_lm_binding.py | P3.7 | Normative-implemented |
| RUNNER-1.0 | `EXPERIMENT_RUNNER_SPECIFICATION.md`; A009 §9–11 | A01-RUNNER-1.0 | [src/a01/experiments/runner.py:1–4, 87] | none dedicated (configuration schema below) | integration/test_experiment_runner.py, test_experiment_development.py | p3_7 log 16 | Normative-implemented (development scope: B0 and mock only) |
| EXPERIMENT-CONFIG-1.0 | `EXPERIMENT_RUNNER_SPECIFICATION.md` | A01-EXPERIMENT-CONFIG-1.0 | [runner.py:88, 116]; `memory_interval_ms` default 5 [runner.py:129] | `schemas/experiment_config.schema.json` | integration/test_experiment_runner.py | P3.7 | Normative-implemented |
| ADAPTER-1.0 | `SOLVER_ADAPTER_SPECIFICATION.md`; A008 | A01-ADAPTER-1.0 | [src/a01/adapters/base.py:38, 151] | `schemas/adapter_identity.schema.json` | unit/adapters/test_adapter_base.py | P3.6 | Normative-implemented |
| INFERENCE-1.0 | `SOLVER_ADAPTER_SPECIFICATION.md`; A008 | A01-INFERENCE-1.0 | [base.py:39, 124–142] (GREEDY / SAMPLING / NOT_APPLICABLE; `max_new_tokens`) | `schemas/inference_config.schema.json` | unit/adapters/test_adapter_base.py | P3.6 | Normative-implemented; no values selected (INF readiness row) |
| PROMPT-1.0 | `PROMPT_AND_TOKENIZATION_PROTOCOL.md` | A01-PROMPT-1.0 | [src/a01/adapters/prompting.py:28, 176, 214] | none located (UNVERIFIED) | unit/adapters/test_prompting_and_tokens.py | P3.6 | Normative-implemented |
| OUTPUT-INSTR-1.0 / 1.1 | A008; A010 (1.1 reason guide) | A01-OUTPUT-INSTR-1.0, 1.1 | [prompting.py:29, 57, 154–157]; `FormattedPrompt.output_format_version` defaults to 1.0 [prompting.py:177] | none located (UNVERIFIED) | regression/test_p4_1_r1_corrections.py | P4.1-R1 | Normative-implemented; 1.1 is not bound in RUN-1.x (R1-RUNREC) |
| CONTEXT-1.0 | `PROMPT_AND_TOKENIZATION_PROTOCOL.md`; A008 §7–8 | A01-CONTEXT-1.0 | [src/a01/adapters/tokenization.py:1–12, 26, 115] | none located (UNVERIFIED) | unit/adapters/test_prompting_and_tokens.py | P3.6 | Normative-implemented; artificial capacity only |
| MODEL-MANIFEST-1.0 | `MODEL_MANIFEST_SPECIFICATION.md` | A01-MODEL-MANIFEST-1.0 | [src/a01/adapters/models.py:28, 40] | nested in `schemas/model_register.schema.json` (INFERRED; UNVERIFIED) | unit/adapters/test_resources_hardware_models.py | P3.6 | Normative-implemented; every manifest is `NOT_SELECTED_PASS_4` |
| MODEL-REGISTER-0.1 | `MODEL_MANIFEST_SPECIFICATION.md`; A008 §6 | A01-MODEL-REGISTER-0.1 | [models.py:29, 103]; `configs/models/model_register_v0_1.json` (status `PROVISIONAL_BANDS_FINAL_REGISTER_PASS_4`) | `schemas/model_register.schema.json` | as above | P3.6 | Normative-implemented, provisional |
| MODEL-APPROVAL-1.0 | `LM_BINDING_SPECIFICATION.md:28` | A01-MODEL-APPROVAL-1.0 | [lm_binding.py:45] | `schemas/model_approval.schema.json` | unit/experiments/test_artifacts_and_lm_binding.py | P3.7; "approval gate refuses all" [PASS_4_READINESS_REGISTER.md:16] | Normative-implemented; no approval record exists |
| GENERATION-MANIFEST-2.0 | NOT_LOCATED | — | — | — | — | Current equivalent: generator `a01-syn-generator` 1.0.0 recorded inside A01-ARTIFACT-1.0 manifests [data/synthetic/smoke_v1/smoke_v1.public.manifest.json]; configuration `A01-SYN-SMOKE` 1.0.0 [configs/generation/smoke_v1.json] | Not located |

**Other versioned contracts located.** These are relevant to C0 freeze scope. All were VERIFIED_FROM_SOURCE by `grep` over `src/` and `reference_oracle/`.

| Contract | Location |
|---|---|
| A01-ARTIFACT-1.0 | `domain/artifacts.py:121` |
| A01-ADMIN-1.0 / 1.1 | `domain/administration.py:67` |
| A01-INTENT-1.0 | `domain/reference.py:28, 126` |
| A01-REF-1.0 / 1.1 | `domain/reference.py:225, 247` |
| A01-ORACLE-1.0.0 / 1.1.0 | `reference_oracle/__init__.py:9, 13` |
| A01-RUBRIC-1.0 | — |
| A01-SCORING-1.0 / 1.1 | `evaluation/scoring_v11.py:29, 45` |
| A01-METRICS-1.0 / 1.1 | `evaluation/metrics_v11.py:30` |
| A01-RESOURCE-METRICS-1.0 | `evaluation/resource_metrics.py:35` |
| A01-RESOURCE-1.0 | — |
| A01-HARDWARE-1.0 | `adapters/hardware.py:26, 32` |
| A01-ISOLATION-1.0 | `experiments/isolation.py:46` |
| A01-ISOLATION-AUDIT-1.0 | — |
| A01-WORKER-1.0 | — |
| A01-ISOLATED-WORKER-1.0 | — |
| A01-EXECUTION-1.0 | `verification/execution.py:94` |
| A01-SHORT-CIRCUIT-1.0 | `verification/execution.py:96` |
| A01-REASON-1.0 / 1.1 | `verification/reason_codes.py:256` |
| A01-RENDER-1.0 / 1.1 | `verification/rendering.py:41` |
| A01-VERIFIER-1.0 | — |
| A01-PARSE-1.0 | — |
| A01-PROPOSAL-1.0 | — |
| A01-REJECT-1.0 | — |
| A01-RAW-RESPONSE-1.0 | — |
| A01-COMMON-JSON-1.0 | — |
| A01-CFB-1.0 / 1.1 | `evaluation/counterfactual.py:45, 197, 219` |
| A01-DELIVERY-AUDIT-1.0 | — |
| A01-SOLVER-INSTR-0.1 / 0.2 | — |
| A01-REPR-SEMANTICS-0.1 / 0.2 | — |
| A01-REPR-META-0.1 | — |
| A01-REPR-PAYLOAD-0.1 | — |
| A01-T0-SEM-1.0 | — |
| A01-TOKEN-1.0 | — |
| A01-B0-0.2 | — |
| A01-B0-INTENT-0.1 / 0.2 | `baselines/intent.py:21, 144` |
| A01-B0-PARSER-0.2 | — |
| A01-B0-RAW-0.1 / 0.2 | — |
| A01-B0-ADAPTER-1.0 | — |

---

## 8. Computational treatment inventory

| Treatment / definition | Specification location | Implementation | Status | Evidence class |
|---|---|---|---|---|
| **B0-F** | NOT_LOCATED in committed sources. The name appears only in the P4.6-A drafts, attributed to AM02. | Nearest existing: deterministic baseline B0 0.2.0 [`src/a01/baselines/{b0,parser,ranking,decision,intent,proposal,templates,config}.py`; `B0_RANKING_SPECIFICATION.md:3`; `configs/baselines/b0_v0_1.json`] | B0: IMPLEMENTATION_PRESENT; B0-F: NOT_LOCATED | VERIFIED_FROM_SOURCE / NOT_LOCATED |
| **T0** complete narrative | A006 §7 [AMENDMENT_006…:111–127]; `REPRESENTATION_REGISTER.md`; `T0_SEMANTIC_REVIEW.md` | `src/a01/representations/t0_narrative.py`; `configs/representations/t0_v0_1.json`, `t0_v0_2.json` | IMPLEMENTATION_PRESENT; human review T0-SEM still open [PASS_4_READINESS_REGISTER.md:17] | VERIFIED_FROM_SOURCE |
| **T1** structured | A006 §8 [:128–135] | `representations/t1_structured.py`; t1 v0.1 and v0.2 configurations | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| **T2** contextual masking | A006 §9 [:136–156] | `representations/t2_masked.py:1–15, 62–70` (retained IDs = production `effective_admissible_ids`, exactly) | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| **T3** static deterministic delegation | A006 §10 [:157–173]; `DELEGATION_OPERATION_REGISTER.md:47–58` | `representations/t3_delegated.py:67, 173–186`; `_fixed_delegation` validator [representations/base.py:87–106] | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| **LM-INTENT** | NOT_LOCATED in committed sources. Nearest committed predecessor: readiness row BASE, "Strong baselines, including the language-intent + deterministic-ranking comparator", researcher decision required [PASS_4_READINESS_REGISTER.md:36] | — | NOT_LOCATED | NOT_LOCATED |
| **B0-ORACLE-INTENT** | A005/BD-06; `B0_DIAGNOSTIC_PROTOCOL.md` | `src/a01/evaluation/b0_oracle_intent.py:1–4` (evaluation only; gold intent replaces B0's parse) | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| **OP01–OP11** (authoritative origin) | D05 Pass 1 [docs/research/D05_PASS_1_ADVISORY_TASK.md:26]; restated, "unchanged", with dependencies in [DELEGATION_OPERATION_REGISTER.md:3–19] | `src/a01/representations/operations.py:26` (`OperationId`), `:74` (`OperationRole`), `:102` (`DelegatedOperationId`), `:125–142` (depth and branching) | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| **Operation-by-configuration allocation** | [DELEGATION_OPERATION_REGISTER.md:25–31]; [AMENDMENT_006…:208–225] (§13, table :214–216) | `operations.py:125` (`operations_with`); `evaluation/representation_accounting.py` | IMPLEMENTATION_PRESENT for **representations T0–T3**. Allocation for solver configurations (B0-F, LM-INTENT, language model) NOT_LOCATED. | VERIFIED_FROM_SOURCE / NOT_LOCATED |
| **T2 masking enforcement boundary** | A006 §9 [:136–156]; §12 empty admissible set [:198–207] | `t2_masked.py:62–70` (masking from `SyntheticContractEvaluator`) | Located at the representation level. The P37-D2 requirement to isolate transformations from protected data is open (UR05) [PASS_4_READINESS_REGISTER.md:15, 47]. | VERIFIED_FROM_SOURCE |
| **T3 deterministic delegation boundary** | A006 §10; register §§ D01–D05 [:47–58] ("the solver must still compare return times…", :55) | `t3_delegated.py`; `base.py:87–106` | Located | VERIFIED_FROM_SOURCE |
| **LM-INTENT OP06 input and output contract** | NOT_LOCATED. The P4.6-A-R1 draft records it as unspecified [P4_6_A_R1…:83–100]. | — | NOT_LOCATED | NOT_LOCATED |
| **Component-level vs end-to-end measurement** | Timing only: stage intervals vs separate end-to-end time [RESOURCE_MEASUREMENT_PROTOCOL.md:28–36]; MET15 [METRIC_REGISTER.md:83]; RES10/RES11 [:120–121]; B0-ORACLE-INTENT isolates ranking from parsing for B0 only | `adapters/resources.py`; `evaluation/resource_metrics.py` | **Quality**-level separation of component and end-to-end measurement (for example OP06 interpretation accuracy vs end-to-end advisory quality) NOT_LOCATED | VERIFIED_FROM_SOURCE / NOT_LOCATED |
| REASON and rendering interfaces | `REASON_CODE_REGISTER.md`; `SCOPE_PRESERVING_RENDERING.md`; A010 | `verification/reason_codes.py` (REASON-1.0/1.1), `verification/rendering.py` (RENDER-1.0/1.1) | IMPLEMENTATION_PRESENT; Malay wording review UR10 open [PASS_4_READINESS_REGISTER.md:18] | VERIFIED_FROM_SOURCE |
| Narrative and structured representations | `REPRESENTATION_FIELD_MAPPING.md`; `REPRESENTATION_PRESERVATION_PROTOCOL.md` | `representations/{facts,instructions,semantics,base}.py`; `evaluation/preservation.py`, `representation_leakage.py` | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| Admissibility masking (production) | D04 §5; A003 | `contracts/admissibility.py`, `validity.py`, `uncertainty.py`, `semantic_scope.py`, `governance.py` (C0–C3; delivery eligibility C2 only [governance.py:4–6]) | IMPLEMENTATION_PRESENT | VERIFIED_FROM_SOURCE |
| Preference interpretation | D05-P1 OP06; A005 | Gold intent `A01-INTENT-1.0` [domain/reference.py:28, 126] (protected); B0 parse [baselines/parser.py, intent.py] | IMPLEMENTATION_PRESENT for B0 and the oracle; language-model interpretation NOT_LOCATED | VERIFIED_FROM_SOURCE |
| Independent evaluation | A004 (oracle), A007 | `reference_oracle/` (ORACLE-1.1.0); `evaluation/scoring.py`, `scoring_v11.py`, `metrics.py`, `metrics_v11.py`, `counterfactual.py`, `delivery_eligibility.py` | IMPLEMENTATION_PRESENT; independent review IND-REV open [PASS_4_READINESS_REGISTER.md:19] | VERIFIED_FROM_SOURCE |

---

## 9. Model and runtime inventory

**Category codes:**
- **PROP:** proposed model.
- **REG:** registered model.
- **LOCAL:** locally available model artifact.
- **ADPT:** implemented inference adapter.
- **HRV:** historical runtime verification.

| Item | Status | Evidence |
|---|---|---|
| Qwen3-0.6B | PROP: NOT_LOCATED in the repository. REG, LOCAL, ADPT and HRV: none. | `grep -r Qwen3`: only D03 |
| Qwen3-1.7B | As above | — |
| Qwen3-4B | As above | — |
| Qwen3-8B | Literature citation only (L3 study models in D03). Not a proposed A01 model in committed sources. | [docs/research/D03_CAPABILITY_VERIFICATION.md:85] |
| Model bands | M1 about 0.5B, M2 about 1.5B, M3 about 3B, M4 about 7–8B, "provisional capacity bands, not model choices" | [D04_FORMAL_SPECIFICATION.md:139]; [D05_PASS_3_IMPLEMENTATION.md:27]; `configs/models/model_register_v0_1.json` (each manifest `NOT_SELECTED_PASS_4`) |
| MLX runtime | Prohibited in the current dependency policy: `mlx` and `mlx-lm` appear in the forbidden list. Not installed. | [tests/unit/test_dependency_policy.py:24]; [docs/reports/P3_0_REPORT.md:80]; `pyproject.toml` dependencies are psutil and pydantic (+ dev tools) |
| Quantization configuration | No quantization field located in INFERENCE-1.0 (INFERRED from `base.py:124–142`). D04 places decoding and quantization in κ. | [RESEARCH_CONTEXT.md:16]; NOT_LOCATED as a configuration |
| Model manifests | Contract implemented; no real manifest | [src/a01/adapters/models.py:28, 40]; `MODEL_MANIFEST_SPECIFICATION.md` |
| Model registration | MODEL-REGISTER-0.1, bands only | `configs/models/model_register_v0_1.json` |
| Model approval | MODEL-APPROVAL-1.0 implemented; **no approval record exists**; the gate refuses all | [LM_BINDING_SPECIFICATION.md:28]; [PASS_4_READINESS_REGISTER.md:16] |
| Tokenizers | Interface `A01-TOKEN-1.0`; only `ArtificialMockTokenizer` exists; counts are `UNAVAILABLE_NO_TOKENIZER` without a model tokenizer | [src/a01/adapters/tokenization.py:1–12, 75–90] |
| Chat templates | Mentioned as part of the complete formatted prompt; no template implementation | [tokenization.py:3–4] (INFERRED) |
| Greedy decoding | `decoding: GREEDY \| SAMPLING \| NOT_APPLICABLE_DETERMINISTIC_SOLVER`; GREEDY forbids positive temperature | [src/a01/adapters/base.py:126–142] |
| Thinking-mode configuration | NOT_LOCATED (no `thinking` field in `adapters/`) | grep `thinking` over `src/a01/adapters`: no match |
| Context and output-token limits | `max_new_tokens` [base.py:130]; context check CONTEXT-1.0, outcome `CONTEXT_CAPACITY_EXCEEDED` [tokenization.py:10] | VERIFIED_FROM_SOURCE |
| Persistent workers | **Not implemented.** Each `generate` launches one sandboxed worker that is never reused. Warm workers are a P37-D5 requirement. | [src/a01/experiments/worker_adapter.py:5]; [PASS_4_READINESS_REGISTER.md:50]; open after A010 [AMENDMENT_010…:239] |
| Warm-reset mechanism | NOT_LOCATED. Only COLD/WARM definitions exist. | [RESOURCE_MEASUREMENT_PROTOCOL.md:31–36] |
| Resource measurement | RES00–RES33, nearest-rank quantiles; 5 ms memory sampling default | `evaluation/resource_metrics.py:8–10, 35, 76`; `adapters/resources.py`; [runner.py:129]; [METRIC_REGISTER.md:120–121] |
| Timing instrumentation | `time.perf_counter_ns`; stages that do not overlap; separate end-to-end time | [RESOURCE_MEASUREMENT_PROTOCOL.md:28–30]; A007-15 [AMENDMENT_007…:51] |
| Hardware profile | HARDWARE-1.0; DEV_HOST observed; BENCHMARK_HOST and TARGET_EDGE_PROFILE are researcher decisions | [adapters/hardware.py:26, 32]; [PASS_4_READINESS_REGISTER.md:22] |
| Inference adapters | Only B0 and the scripted mock (`SCRIPTED_MOCK_NOT_AI`). No language-model backend adapter. | [src/a01/adapters/solvers.py:1–4, 47, 90–110]; BACKEND row [PASS_4_READINESS_REGISTER.md:21] |
| Local model artifacts | None: `models/`, `weights/` and `.cache/` are absent in the repository. Hugging Face cache directory absent. | `ls` (VERIFIED_FROM_SOURCE, read-only listing) |
| Historical runtime verification | Isolation audit 17/17 denied, 3/3 allowed, for B0 and the mock only | [P3_7_REPORT.md:75] (HISTORICALLY_REPORTED) |

---

## 10. Generator and population inventory

| Item | Status | Evidence | Class |
|---|---|---|---|
| Existing scenario generator | `a01-syn-generator` 1.0.0 | `src/a01/generators/{synthetic,templates,profiles,splitting,export,manifests}.py`; manifest `generator` field | VERIFIED_FROM_SOURCE |
| Generator 2.0 | NOT_LOCATED | grep `GENERATION-MANIFEST`, `Generator 2.0`: no committed match | NOT_LOCATED |
| Logical template inventory | One template group per family: `template_group_id=f"TG-{family}"` | [src/a01/generators/synthetic.py:581] | VERIFIED_FROM_SOURCE |
| Template-group identifiers | `template_group_id`, `parent_group_id` (`PG-{case_hex}`) | [synthetic.py:105–106, 581–582]; [src/a01/domain/administration.py:3–7, 71–72] | VERIFIED_FROM_SOURCE |
| Construction signatures | NOT_LOCATED | grep `construction_signature`: no match | NOT_LOCATED |
| Parent and variant lineage | Parent group per case only; controlled variants are described in D05-P2 | [D05_PASS_2_DATASET_DESIGN.md:25]; [synthetic.py:582] | PROPOSED_IN_DOCUMENTATION (variants) / VERIFIED (parent ID) |
| Translation, paraphrase and permutation relationships | NOT_LOCATED as relationships. Language is drawn per case: `rng.choice(("en","ms","mixed"))`. | [synthetic.py:432, 451]; [templates.py:87–91] | INFERRED_FROM_CODE |
| Matched contrasts; construction skeletons; duplicates; historical episodes | NOT_LOCATED in code. D05-P2 lists "paraphrase, reordered candidates, controlled variants, paired products" as group-ID scope. | [D05_PASS_2_DATASET_DESIGN.md:25] | PROPOSED_IN_DOCUMENTATION |
| Leakage graph / connected components / union-find | Implemented: `_UnionFind`; template, parent and `related` keys; whole components never split | [src/a01/generators/splitting.py:5, 25–62] | VERIFIED_FROM_SOURCE |
| Whole-component partitioning | `assign_partitions` (greedy, salted) implemented; only `smoke_assignment` has been used | [splitting.py:71–100] | VERIFIED_FROM_SOURCE / HISTORICALLY_REPORTED |
| Construction-disjoint evaluation | NOT_LOCATED (D04 specifies family-disjoint partitions [D04:135]) | — | NOT_LOCATED |
| Design A (360 / 60 groups) | NOT_LOCATED in the repository (AM02 term). D05-P2 pilot target 360 = 12×3×10. | [D05_PASS_2_DATASET_DESIGN.md:25] | PROPOSED_IN_DOCUMENTATION |
| A01-SYN-PILOT | NOT_LOCATED (`grep SYN-PILOT`: 0 files) | — | NOT_LOCATED |
| S01–S12 | Families implemented; compatibility matrix | `SCENARIO_COMPATIBILITY_MATRIX.md`; `generators/profiles.py` | VERIFIED_FROM_SOURCE |
| S02a/b, S03a/b, S09a/b | Documented variants; S02-S03 final definitions are a researcher decision | `SCENARIO_COMPATIBILITY_MATRIX.md`; `SYNTHETIC_UTILITY_RUBRIC.md`; A005; [PASS_4_READINESS_REGISTER.md:31] | VERIFIED_FROM_SOURCE (open) |
| CPLX | Researcher decision required (no variables or levels) | [PASS_4_READINESS_REGISTER.md:32] | VERIFIED_FROM_SOURCE |
| English and Malay populations | POP: researcher decision required; P41-LANG rule decided (A010 §6), population audit deferred to P4.3 | [PASS_4_READINESS_REGISTER.md:30, 84] | VERIFIED_FROM_SOURCE |
| PILOT-DEP | Open (Pass 4) | [AMENDMENT_009…:19]; [BLOCKERS_AND_MISSING_INPUTS.md:139, 151]; [PASS_4_READINESS_REGISTER.md:33] | VERIFIED_FROM_SOURCE |
| Simulated-delivery offsets | Delivery-time eligibility audit implemented; offsets are bound in the execution binding | [src/a01/evaluation/delivery_eligibility.py:1–4]; `verification/binding.py`; `verifier.py` | VERIFIED_FROM_SOURCE |
| Public and protected exports | `smoke_v1` public, protected and administrative manifests (`A01-ARTIFACT-1.0`) | `data/synthetic/smoke_v1/smoke_v1.public.manifest.json` etc.; `generators/export.py` | VERIFIED_FROM_SOURCE |
| Generation manifests | A01-ARTIFACT-1.0 manifests only. Public manifest `counts.template_groups`, `parent_groups` and `leakage_components` are `null`. `source_identity.git_tree_dirty: true` at base commit `21e61a2`. | smoke public manifest (read with `json.load`) | VERIFIED_FROM_SOURCE |
| Leakage and delivery audits | Representation leakage LK01–LK04, LK08 [evaluation/representation_leakage.py:1–4]; DELIVERY-AUDIT-1.0; LK10 held-out control skipped ("UNTESTED") | [PASS_4_READINESS_REGISTER.md:37] | VERIFIED_FROM_SOURCE |
| Existing datasets | Only `smoke_v1`: 35 cases (36 cells, S08-K1 incompatible); seed 20261211 (public, disposable); SAFE 24 / CAUTION 8 / UNSAFE 3 | [configs/generation/smoke_v1.json]; [P3_2_REPORT.md:45–60] | VERIFIED_FROM_SOURCE / HISTORICALLY_REPORTED |

**Historical observations compared with planning targets:**

| Figure | Nature | Source |
|---|---|---|
| 12 template groups; 12 leakage components; 35 parent groups | **Historical observation** of `smoke_v1` at P3.2 | [P3_2_REPORT.md:51] |
| 360 pilot cases; 108/72/180; 456 total | **Planning target** ("not guaranteed counts") | [D05_PASS_2_DATASET_DESIGN.md:25] |
| Design A: 360 cases / 60 groups; pilot of 24–30 groups | **Planning target** from AM02 (external, draft); not in the repository | [P4_6_A_R1…:102–118] (HISTORICALLY_REPORTED) |

---

## 11. Statistical and evaluation inventory

**Category codes:**
- **MP:** methodological proposal.
- **AS:** approved statistical specification.
- **IU:** implemented utility.
- **SC:** simulation code.
- **SR:** simulation results.
- **ER:** experimental results.

| Item | Category | Location | Status |
|---|---|---|---|
| Endpoint definitions (MET/RES) | IU (descriptive, exact-rational) | `METRIC_REGISTER.md` (53 MET rows + RES rows); `evaluation/metrics.py:1–4`, `metrics_v11.py`, `resource_metrics.py` | Implemented; IND-REV open |
| Evaluation reference contract | IU | `reference_oracle/` (ORACLE-1.1.0); REF-1.1 [domain/reference.py:225, 247] | Implemented |
| Independent safety assessment | IU (contract-relative) | `evaluation/scoring*.py`; `counterfactual.py`; `delivery_eligibility.py` | Implemented; domain review (A01-DOM) not started |
| Preference interpretation evaluation | IU (B0 only) | `b0_oracle_intent.py`; `preference_interpretations.jsonl` (protected, smoke) | Partial; no language-model interpretation scoring |
| Paired experimental observations | MP | "paired scenario comparisons" [D04:135]; pairing in `COMMON_OUTPUT_SPECIFICATION.md`, `EXPERIMENT_RUNNER_SPECIFICATION.md` (grep `paired`) | No paired analysis data structure located (INFERRED) |
| Construction-component identifiers | IU (`leakage_component_id`) | `domain/administration.py:76` | Present (ADMIN-1.1) |
| Session identifiers | NOT_LOCATED | grep `session_id` over `src`: no match | — |
| Endpoint eligibility | IU (partial) | delivery eligibility; metric populations | Present for existing metrics |
| Failure and missingness | IU | metric missing-data and zero-denominator handling [metrics.py:3–4] | Present |
| Case-weighted estimators | IU (implicitly; aggregation over cases) | `metrics.py` | INFERRED_FROM_CODE |
| Group-weighted estimators | NOT_LOCATED | — | — |
| Latency and resource measurement | IU | §9 | Present |
| Counterfactual C1 investigation | IU (evaluation); C1 generation design NOT_LOCATED | `evaluation/counterfactual.py:1–4`; `COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md` | Present (evaluation side) |
| P4.5-C simulations | SC / SR | NOT_LOCATED | Reported only via AM02 (seed 20261214, 4,000 replicates) [P4_6_A_R1…:32] |
| AM02 §14 | MP | External (AM02, draft) | Not in the repository |
| Clustered bootstrap | MP | D04 "cluster-aware uncertainty intervals" [D04:135]; no code | NOT_LOCATED as code or specification |
| Non-inferiority | MP | No committed match outside the P4.6 drafts | NOT_LOCATED |
| Multiplicity control | MP | D04 δ/K Bonferroni-style simultaneous bounds [D04:137]; D05-P2 "Bonferroni for fixed multiple candidates" [D05-P2:25] | Proposal only |
| Holm procedure | — | No committed match outside the P4.6 drafts | NOT_LOCATED |
| Intersection-union testing | — | 0 files | NOT_LOCATED |
| Power and sample-size planning | MP | "Power/paired effect planning in Pass 4, not justified by count alone" [D05-P2:25]; D04 statistics "Pending" [D04:175]; STAT readiness row [PASS_4_READINESS_REGISTER.md:35] | Open |
| Statistical libraries | — | No numpy, scipy or pandas in `pyproject.toml`; no statistics code in `src/`, `scripts/` or `reference_oracle/` (grep `bootstrap\|holm\|confidence\|wilson\|clopper\|hoeffding\|scipy\|numpy`: no match) | NOT_LOCATED |
| Actual experimental results | ER | `results/runs/` and `results/summaries/` hold only `.gitkeep` | None (development logs only) |

---

## 12. Existing implementation inventory

| Component ID | Component name | Source path | Related specification | Implementation status | Test path | Historical evidence | Notes |
|---|---|---|---|---|---|---|---|
| IC-01 | Domain models | `src/a01/domain/*.py` | A001–A004; schemas `case`, `contract`, `case_administration` | IMPLEMENTATION_PRESENT | `tests/unit/domain/*` | P3.1/P3.2 logs | Strict frozen pydantic |
| IC-02 | Contract evaluation / admissibility | `src/a01/contracts/*.py` | A002, A003; D04 §5 | IMPLEMENTATION_PRESENT | `tests/unit/contracts/*`; `property/test_contract_properties.py` | P3.1-R1 | Governance C0–C3 |
| IC-03 | Synthetic generator 1.0.0 | `src/a01/generators/synthetic.py`, `templates.py`, `profiles.py` | A004; D05-P2 | IMPLEMENTATION_PRESENT (smoke scope) | `tests/unit/generators/test_generator.py`; `integration/test_smoke_dataset.py`; `property/test_dataset_properties.py` | p3_2 logs 08, 11 | One TG per family |
| IC-04 | Leakage components / partitioning | `src/a01/generators/splitting.py` | A004/DS-08 | PARTIAL_IMPLEMENTATION (used only in SMOKE mode) | `tests/unit/generators/test_splitting.py` | P3.2 | Construction lineage absent |
| IC-05 | Export and manifests | `src/a01/generators/export.py`, `manifests.py`; `domain/artifacts.py` | ARTIFACT-1.0 | IMPLEMENTATION_PRESENT | `leakage/test_public_export_isolation.py`; `integration/test_historical_artifacts.py` | P3.2 | No generation-manifest 2.0 |
| IC-06 | Reference oracle | `reference_oracle/*` | A004, A005; ORACLE-1.1.0 | IMPLEMENTATION_PRESENT | `unit/oracle/*`; `regression/test_oracle_*.py`; `integration/test_production_oracle_agreement.py` | production oracle audit logs (P3.2–P4.1-R1) | Legacy 1.0.0 kept for smoke_v1 |
| IC-07 | B0 baseline 0.2.0 | `src/a01/baselines/*` | A005, A006 §3; B0 specifications | IMPLEMENTATION_PRESENT | `unit/baselines/*`; `property/test_b0_oracle_agreement.py`; `leakage/test_b0_isolation.py` | b0 development logs | Not "B0-F" |
| IC-08 | B0-ORACLE-INTENT | `src/a01/evaluation/b0_oracle_intent.py` | A005/BD-06 | IMPLEMENTATION_PRESENT | (B0 tests; UNVERIFIED which file) | P3.3 | Evaluation only |
| IC-09 | Representations T0–T3 | `src/a01/representations/*` | A006; A010 (v0.2 semantics) | IMPLEMENTATION_PRESENT | `unit/representations/*`; `property/test_representation_properties.py`; `leakage/test_representation_isolation.py`; `integration/test_representations_development.py`, `test_t0_semantics_population.py` | representation development logs | T0-SEM human review open |
| IC-10 | Operation accounting | `representations/operations.py`; `evaluation/representation_accounting.py` | A006 §13 | IMPLEMENTATION_PRESENT | `unit/representations/test_representations.py` | P3.4 | Representations only |
| IC-11 | Preservation and leakage evaluation | `evaluation/preservation.py`, `representation_leakage.py`, `t0_semantics.py` | A006 §§11, 14 | IMPLEMENTATION_PRESENT | `unit/representations/test_preservation.py`; `unit/evaluation/test_t0_semantics.py` | P3.4–P3.6 | — |
| IC-12 | Verifier, records, rendering, reasons | `src/a01/verification/*` | A007; A010 | IMPLEMENTATION_PRESENT | `unit/verification/*`; `property/test_verification_properties.py`; `leakage/test_verification_isolation.py` | verification development logs | RUN-1.0 / RUN-1.1 |
| IC-13 | Execution / short circuit / RUN-1.1 | `verification/execution.py` | A008 | IMPLEMENTATION_PRESENT | `integration/test_execution_attempts.py`, `test_execution_development.py` | P3.6 | Binds BINDING-1.0 |
| IC-14 | Adapter base, inference and prompting | `adapters/base.py`, `prompting.py`, `tokenization.py` | A008 | IMPLEMENTATION_PRESENT (interfaces) | `unit/adapters/test_adapter_base.py`, `test_prompting_and_tokens.py` | P3.6 | No model backend |
| IC-15 | Concrete solvers | `adapters/solvers.py` | A008 §§4–5 | PARTIAL_IMPLEMENTATION (B0 + mock only) | `leakage/test_adapter_isolation.py` | P3.6 | — |
| IC-16 | Language-model backend adapter (MLX or other) | NOT_LOCATED | BACKEND readiness row | NOT_LOCATED | — | — | — |
| IC-17 | Model register / manifests | `adapters/models.py`; `configs/models/model_register_v0_1.json` | A008 §6 | STUB_OR_PLACEHOLDER (bands only) | `unit/adapters/test_resources_hardware_models.py` | P3.6 | — |
| IC-18 | Hardware and resources | `adapters/hardware.py`, `resources.py`; `evaluation/resource_metrics.py` | A008 §§9–11 | IMPLEMENTATION_PRESENT | `unit/evaluation/test_resource_metrics.py`; `unit/adapters/test_resources_hardware_models.py` | P3.6/P3.7 | RES31/RES32 unavailable |
| IC-19 | Isolation and workers | `experiments/isolation.py`, `worker_main.py`, `worker_adapter.py` | A009 §§5–7 | IMPLEMENTATION_PRESENT (macOS Seatbelt, cold only) | `integration/test_isolated_execution.py`; `test_module_boundaries.py` | P3.7 isolation audit 17/17 | No persistent or warm worker |
| IC-20 | Runner, experiment config, execution artifact | `experiments/runner.py`, `artifacts.py` | A009 §§9–11 | IMPLEMENTATION_PRESENT (development scope) | `integration/test_experiment_runner.py`, `test_experiment_development.py` | p3_7 log 16 | — |
| IC-21 | LM binding and model approval | `experiments/lm_binding.py` | A009 §8 | IMPLEMENTATION_PRESENT (infrastructure only) | `unit/experiments/test_artifacts_and_lm_binding.py` | P3.7 mutations | Gate refuses all |
| IC-22 | Scoring and metrics 1.0/1.1 | `evaluation/scoring.py`, `scoring_v11.py`, `metrics.py`, `metrics_v11.py` | A007; A010 | IMPLEMENTATION_PRESENT | `unit/evaluation/test_scoring.py`, `test_metrics.py`; `regression/test_p4_1_r1_corrections.py` | p4_1_r1 log 10 (rescore) | — |
| IC-23 | Counterfactual binding (CFB) | `evaluation/counterfactual.py` | A007 §12; A008 §1 | IMPLEMENTATION_PRESENT (evaluation) | `unit/evaluation/test_counterfactual.py` | P3.5/P3.6 | C1 generation not designed |
| IC-24 | Delivery-eligibility audit | `evaluation/delivery_eligibility.py` | A008 §2 | IMPLEMENTATION_PRESENT | `unit/evaluation/test_delivery_eligibility.py` | P3.6 | PILOT-AUD blocked |
| IC-25 | Human review packet | `scripts/build_human_review_packet.py` | A009 | IMPLEMENTATION_PRESENT | `unit/test_human_review_packet.py` | p4_1_r1 log 11 | All NOT_REVIEWED |
| IC-26 | Source integrity | `scripts/verify_source_integrity.py` | MANIFEST policy | IMPLEMENTATION_PRESENT | `integration/test_source_integrity.py` | integrity logs per phase | Not INPUT-INTEGRITY |
| IC-27 | LM-INTENT | NOT_LOCATED | — | NOT_LOCATED | — | — | — |
| IC-28 | B0-F | NOT_LOCATED | — | NOT_LOCATED | — | — | — |
| IC-29 | Generator 2.0 / construction lineage | NOT_LOCATED | — | NOT_LOCATED | — | — | — |
| IC-30 | Neutral statistical data layer / inference | NOT_LOCATED | — | NOT_LOCATED | — | — | — |
| IC-31 | Input-integrity verification (P37-D4) | NOT_LOCATED | INPUT-INTEGRITY | NOT_LOCATED | — | — | Open |

---

## 13. Existing test and historical verification inventory

**Test definitions present** (tracked; **not executed** in this audit):

| Directory | Test files |
|---|---|
| `tests/unit/` | 41 |
| `tests/integration/` | 15 |
| `tests/leakage/` | 6 |
| `tests/property/` | 5 |
| `tests/regression/` | 4 |

Also present: `tests/a01_testkit.py`, `tests/verification_kit.py`, `tests/conftest.py`, and 15 fixture files under `tests/fixtures/`. Test markers are declared in [pyproject.toml:51–55].

**Historical verification results.** These were reported with their original context and were not re-run here.

| Phase | Commit | Result | Source | Class |
|---|---|---|---|---|
| P3.7 | `774d723` (report) | Full suite 2783 passed, 1 skipped (LK10 "UNTESTED", by design); thorough Hypothesis profile 23 passed; isolation audit 17/17 denied, 3/3 allowed | [docs/reports/P3_7_REPORT.md:61, 63, 75]; `docs/reports/p3_7_verification/02_pytest_full.log` | HISTORICALLY_REPORTED |
| P3.7 | — | One full-suite stall, not reproduced and not diagnosed (P37-D8) | [P3_7_REPORT.md:114]; [PASS_4_READINESS_REGISTER.md:53] | HISTORICALLY_REPORTED |
| P4.1-R1 | `4c58351` | Full suite 2882 passed, 1 skipped | `docs/reports/p4_1_r1_verification/02_pytest_full.log` (last summary line) | HISTORICALLY_REPORTED |
| P3.1-R1 … P3.6 | per phase | Environment, pytest, marker, property, static, schema, integrity, smoke rebuild, mutation and development logs (11–16 files per phase) | `docs/reports/p3_*_verification/` | HISTORICALLY_REPORTED (contents not re-read in this pass) |
| Integrity pins | per phase | `HISTORICAL_ARTIFACTS*.sha256` (8 files); `MANIFEST.sha256` (28) | `docs/implementation/` | Not recomputed in this pass |
| Source bundles | per phase | 8 zips with phase commit in the file name | `review_bundles/` (ignored) | Not opened |

These are development-scope results over fixtures and `smoke_v1` only, with B0 and the mock solvers. No language model, pilot, held-out data or statistical inference is covered.

---

## 14. Missing or unavailable artifact register

**Search methods used throughout:**
- `grep -rIlE` over the whole working tree, excluding `.git`, `.venv`, caches and `review_bundles`, run both with and without the two untracked P4.6 drafts;
- `git ls-files`;
- `find .. -maxdepth 3` filename search in the repository's parent folder, for `*P4_6*`, `*P4.6*`, `AM0[1-4]*`, `*MD0[236]*`, `*P4_2*`, `*P4_4*` and `*P4_5*`. The only match was an unrelated false positive outside the repository.

Google Drive was **not** searched in this pass (external resource; see §18).

| Missing ID | Expected artifact | Search locations | Search method | Discovery status | Potential consequence | Recommended next action |
|---|---|---|---|---|---|---|
| M-01 | AM01 Master Academic Research Methodology | Repository; parent folder | grep `AM01`; filename find | NOT_LOCATED in the repository. Exists externally (Drive), read in P4.6-A-R1. | Normative status of the methodology cannot be pinned to a version or hash in the repository | Researcher to supply a frozen export (Markdown/DOCX/PDF) with version and approval status for repository import (proposed future activity) |
| M-02 | AM02 Experimental and Statistical Protocol | as M-01 | as M-01 | NOT_LOCATED in the repository; external DRAFT; last modified 2026-12-16 | Statistical protocol version unstable; contract freeze would bind a moving source | Frozen export plus change record |
| M-03 | AM03 Decision and Justification Register | as M-01 | as M-01 | NOT_LOCATED in the repository; external | MCA/MCB justifications not traceable | Frozen export |
| M-04 | AM04 Readiness and Implementation Register | as M-01 | as M-01 | NOT_LOCATED in the repository; external DRAFT | Two readiness registers (repository and AM04) could diverge | Frozen export; decide which register is authoritative |
| M-05 | MD02, MD03, MD06 records (including MD06-A1/A2/B1 working records) | Repository; parent folder | grep `MD0[236]`; filename find | NOT_LOCATED (MD06-A1/A2 visible only inside AM03, per P4.6-A-R1) | MD06-B1 corrections cannot be traced [P4_6_A_R1…:309] | Request originals |
| M-06 | P4.2 (A–E) planning artifacts | as M-05 | grep `P4\.2`; filename find | NOT_LOCATED (P4.2-E was a chat-only report) | Hardware and integration feasibility basis unrecorded | Request originals; or re-record P4.2-E as a document if authorized |
| M-07 | P4.4 (including P4.4-C) | as M-05 | grep `P4\.4` | NOT_LOCATED; only forward references in P4.1/A010 documents | Planning basis for later decisions unavailable | Request originals |
| M-08 | P4.5 and **P4.5-C simulation code, seeds and outputs** | as M-05 | grep `P4\.5`, `bootstrap`, `simulation`; filename find | NOT_LOCATED (reported only in AM02 §14) | Statistical power and design claims cannot be reproduced; blocks inference approval | Recover code and outputs; reproduction is a future authorized activity |
| M-09 | D04 amendment records | `docs/implementation/amendments/`, `docs/research/` | listing; grep `D04 amend` | NOT_LOCATED | P4.6 departures from D04 (for example partition scope) lack a formal basis | Draft a D04 amendment for researcher approval (future) |
| M-10 | AM02 amendment records | Repository | grep | NOT_LOCATED | AM02 changes are not traceable | Request change log or Drive revision history (with permission) |
| M-11 | P4.6-B1 Research Decisions and Protocol Amendments | Repository; parent folder | grep `P4\.6-B`, `B1`; filename find | NOT_LOCATED | RD-01–RD-16 approval and protocol amendments are unrecorded | Supply B1, or record the RD approval in a decision register (future, authorized) |
| M-12 | P4.6-B2 Common Versioned Interfaces and Integrity Design | as M-11 | as M-11 | NOT_LOCATED | INPUT-MANIFEST-1.0, RUN-1.2 and BINDING-1.2 definitions unavailable | Supply B2 |
| M-13 | P4.6-B3 Computational Integration and LM-INTENT Design | as M-11 | as M-11 | NOT_LOCATED | OP06 contract and LM-INTENT allocation unavailable | Supply B3 |
| M-14 | P4.6-B4 Generator 2.0 and Construction-Lineage Design | as M-11 | as M-11 | NOT_LOCATED | GENERATION-MANIFEST-2.0 and lineage design unavailable | Supply B4 |
| M-15 | P4.6-B5 Neutral Statistical Data Infrastructure Design | as M-11 | as M-11 | NOT_LOCATED | Data-layer schema unavailable | Supply B5 |
| M-16 | P4.6-B6 Consolidated Review and Implementation Authorization | as M-11 | as M-11 | NOT_LOCATED | No recorded authorization basis beyond A010 | Supply B6 |
| M-17 | RD-01–RD-16 approval record ("working research-planning principles") | Repository | grep `RD-0[1-9]\|RD-1[0-6]` | NOT_LOCATED (only the draft list in the untracked P4.6-A-R1 report, and different P3.1 RD-01/RD-02) | Approval is unverifiable; ID collision | Record approval with a non-colliding namespace (future) |
| M-18 | INPUT-MANIFEST-1.0 | `src/`, `schemas/`, `docs/` | grep `INPUT-MANIFEST` | NOT_LOCATED | INPUT-INTEGRITY (P37-D4) cannot be satisfied | Pass 2: compare with ARTIFACT-1.0, SOLVER-VISIBLE-MANIFEST and EXEC-MANIFEST |
| M-19 | RUN-1.2 | as M-18 | grep `RUN-1\.2` | NOT_LOCATED (draft name only) | R1-RUNREC remains open | Pass 2 contract inspection |
| M-20 | BINDING-1.2 | as M-18 | grep `BINDING-1\.2` | NOT_LOCATED (draft name only) | As M-19 | As M-19 |
| M-21 | GENERATION-MANIFEST-2.0 | as M-18 | grep `GENERATION-MANIFEST` | NOT_LOCATED (0 files) | No generator 2.0 lineage contract | Requires B4 |
| M-22 | LM-INTENT specification and OP06 contract | as M-18 | grep `LM-INTENT` | NOT_LOCATED in committed sources | Strong-baseline comparison undefined | Requires B3 and AM02 export |
| M-23 | B0-F specification | as M-18 | grep `B0-F` | NOT_LOCATED in committed sources | Baseline identity ambiguous (B0 0.2.0 vs B0-F) | Requires AM02/B3 |
| M-24 | Qwen3 0.6B/1.7B/4B/8B selection and manifests | Repository; Hugging Face cache path | grep `Qwen3`; `ls` | NOT_LOCATED (8B as a literature citation only) | MODEL readiness item open | Researcher model decision (future) |
| M-25 | MLX backend / thinking-mode configuration / warm-reset | `src/`, `pyproject.toml` | grep `mlx`, `thinking`, `reset` | NOT_LOCATED; MLX is currently forbidden by the policy test | Backend integration needs a dependency-policy amendment | Future authorization |
| M-26 | Design A / A01-SYN-PILOT / construction signatures | Repository | grep | NOT_LOCATED | Pilot population undefined in the repository | Requires B4 / AM02 |
| M-27 | Session identifiers, group-weighted estimators, clustered bootstrap, Holm, IUT, non-inferiority | `src/`, `docs/` | grep | NOT_LOCATED | No statistical data layer or inference | Requires B5 and AM02 §14 |
| M-28 | Original researcher authorization messages for A001–A010 and P3/P4 acceptances | Repository | listing; grep "Authorization" | NOT_LOCATED as stored messages (titles quoted in amendments) | Approval evidence is secondary (recorded by the implementing agent) | Optionally archive the messages (future) |
| M-29 | AAI2026 raw originals (final manuscript PDF, A18.1 audit report, CSVs, classifier scripts); P01 PDF | Repository | SOURCE_REGISTER | NOT_LOCATED (already recorded as missing) [SOURCE_REGISTER.md:27–31] | HIST track blocked | Unchanged; previously recorded |

---

## 15. Conflicting versions and authority concerns

| ID | Concern | Evidence | Severity for C0 |
|---|---|---|---|
| AC-01 | **The P4.6-era normative sources are not in the repository.** AM01–AM04 are external and self-described as drafts. P4.6-B1–B6 are not located. A contract freeze cannot cite repository-pinned versions. | §4.1; M-01–M-04, M-11–M-16 | High |
| AC-02 | **Approval evidence for A001–A010 is self-recorded.** Each amendment quotes the title of a researcher message, but the messages are not archived. | [AMENDMENT_001…:6]; [AMENDMENT_010…:3–5]; M-28 | Medium |
| AC-03 | **About 40 implementation specifications have no status line of their own.** Their authority is inherited from a parent amendment. Whether every clause was approved, or was a "routine" implementation choice, varies by document; A005–A008 mark routine choices. | §4.3; [AMENDMENT_006…:3] | Medium |
| AC-04 | **AM documents are V1.0 working drafts but are used as authorities.** AM02 was modified on 2026-12-16 after the R1 read. The user states that V1.1 is not finalized. | [P4_6_A_R1…:19–22] | High |
| AC-05 | **RD identifier collision.** P3.1 RD-01 and RD-02 (resolved; DR27–DR28) and P4.6 RD-01–RD-16 share one namespace. The P4.6 approval is unrecorded. | [BLOCKERS_AND_MISSING_INPUTS.md:52–53, 62–63]; [P4_6_A_R1…:196–211] | Medium |
| AC-06 | **BINDING-1.1 has two meanings.** AM01 §23 / AM02 §4 treat "BINDING-1.1" as the applicable run binding. In code it is the language-model approval binding, and RUN-1.1 carries BINDING-1.0 (D-11). | [lm_binding.py:34, 54]; [execution.py:263–267]; [P4_6_A_R1…:130, 231] | High |
| AC-07 | **Partition basis.** D04 specifies scenario-family-disjoint partitions. The P4.6 planning (RD-01) proposes construction-disjoint partitions within families. No D04 amendment exists. | [D04_FORMAL_SPECIFICATION.md:135]; [P4_6_A_R1…:196] | High |
| AC-08 | **Defaults vs versioned corrections.** Historical defaults (RUN-1.0 literals, OUTPUT-INSTR-1.0 default, ORACLE-1.0.0 for smoke_v1) coexist with corrected versions. The P4.1-R1 acceptance rule requires explicit binding. | [prompting.py:177]; [reference_oracle/README.md:29–30]; [PASS_4_READINESS_REGISTER.md:88] | Medium |
| AC-09 | **Language population.** The generator draws en/ms/mixed uniformly. AM02 proposes balanced EN/MS with mixed as supplementary (D-12). POP is a researcher decision. | [synthetic.py:432]; [PASS_4_READINESS_REGISTER.md:30] | Medium |
| AC-10 | **MLX is forbidden** by the committed dependency policy test, while P4.6 planning assumes an MLX runtime. | [tests/unit/test_dependency_policy.py:24] | Medium (requires an amendment before backend work) |
| AC-11 | **Two readiness registers:** the repository's `PASS_4_READINESS_REGISTER.md` and the external AM04. P4.6-A-R1 found them aligned at `4c58351`, but nothing pins their synchrony. | [P4_6_A_R1…:22] | Low–Medium |
| AC-12 | **Smoke manifest provenance:** `git_tree_dirty: true` at base `21e61a2`; group counts `null`. These are historical facts and acceptable for a disposable smoke set, but should not serve as a template for pilot manifests. | smoke public manifest | Low |
| AC-13 | **D05 Pass 1–3 are consolidations, not exports,** yet they hold the authoritative OP01–OP11 definition. | [RESEARCH_CONTEXT.md:26]; [D05_PASS_1_ADVISORY_TASK.md:26] | Low (OP list consistent with DELEGATION_OPERATION_REGISTER) |

---

## 16. Preliminary blocker observations

These are observations only. No blocker is opened or closed by this report, and every readiness item keeps its current status.

1. **PB-01 Source custody (blocks C0 freeze).** A contract freeze needs pinned sources. AM01–AM04 and P4.6-B1–B6 are not in the repository (AC-01, AC-04).
2. **PB-02 Run-record contract (R1-RUNREC).** RUN-1.2 and BINDING-1.2 are not located. RUN-1.1 binds BINDING-1.0, and the corrected render, reason and output-instruction versions are unbound (AC-06, AC-08).
3. **PB-03 Input integrity (P37-D4).** INPUT-MANIFEST-1.0 is not located, and there is no implementation.
4. **PB-04 Computational treatments.** There are no LM-INTENT or B0-F specifications or OP06 contract (M-22, M-23). There is no language-model backend and no persistent worker, and MLX is policy-forbidden (AC-10).
5. **PB-05 Model selection.** MODEL, BACKEND, INF, HW, EDGE and CTX remain researcher decisions. No model approval record exists.
6. **PB-06 Population and partitioning.** Generator 2.0 and construction lineage are not located. Only one template group per family exists. Partitioning has never run beyond SMOKE. There is no D04 amendment for the partition basis (AC-07). TPL-GRP, PART, POP, S02-S03, CPLX and PILOT-DEP remain open.
7. **PB-07 Statistics.** There is no statistical code or approved plan, and the P4.5-C simulations are missing (M-08, M-27). STAT is open.
8. **PB-08 Isolation (UR05 remainder; P37-D2).** Full public-pipeline isolation of transformations and the verifier remains open.
9. **PB-09 Human and independent review.** T0-SEM, UR10 and IND-REV remain open, and every packet item is NOT_REVIEWED.
10. **PB-10 Reproducibility observation.** The P37-D8 full-suite stall is undiagnosed.

---

## 17. Recommended Pass 2 inspection targets

**Priority codes:**
- **P1:** critical normative source.
- **P2:** critical implementation dependency.
- **P3:** supporting historical evidence.
- **P4:** supplementary documentation.

### P1 — Critical normative sources

| # | Target | Reason |
|---|---|---|
| 1 | `docs/research/D04_FORMAL_SPECIFICATION.md` (whole; §§5, 10–11, table at :175) | Root formal authority; partition basis, κ binding, statistics status |
| 2 | `docs/research/D05_PASS_1_ADVISORY_TASK.md` | Authoritative OP01–OP11 and language roles (OP06/09/10) |
| 3 | `docs/research/D05_PASS_2_DATASET_DESIGN.md` | Population, partition and pilot targets; statistical requirements |
| 4 | `docs/research/D05_PASS_3_IMPLEMENTATION.md` | Solver and representation baseline specification, model bands |
| 5 | `docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md` (§§9, 10, 12, 13) | T2/T3 boundaries; operation allocation |
| 6 | `docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md` | ADAPTER, INFERENCE, PROMPT, CONTEXT, MODEL contracts; RUN-1.1 |
| 7 | `docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md` | RUNNER, EXPERIMENT-CONFIG, BINDING-1.1, isolation, PILOT-DEP |
| 8 | `docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md` | Corrected versions; open-item list (:239) |
| 9 | `docs/implementation/PASS_4_READINESS_REGISTER.md` | Authoritative open-item state |
| 10 | **External, to be supplied as frozen exports:** AM01–AM04; P4.6-B1–B6; MD02/MD03/MD06; P4.2/P4.4/P4.5; P4.5-C code and outputs | Required before any reconciliation or freeze. Not inspectable read-only from the repository. |

### P2 — Critical implementation dependencies

| # | Target | Reason |
|---|---|---|
| 11 | `src/a01/verification/execution.py` (:94–153, :249–300) and `src/a01/verification/records.py` | RUN-1.0/1.1 structure; the binding gap |
| 12 | `src/a01/verification/binding.py` and `src/a01/experiments/lm_binding.py` | BINDING-1.0 vs BINDING-1.1 (AC-06) |
| 13 | `src/a01/experiments/runner.py`, `artifacts.py` | RUNNER, EXPERIMENT-CONFIG, EXEC/EVAL/SOLVER-VISIBLE manifests (INPUT-MANIFEST predecessors) |
| 14 | `src/a01/adapters/base.py`, `prompting.py`, `tokenization.py`, `models.py`, `solvers.py` | Inference, prompt and context contracts; backend insertion point |
| 15 | `src/a01/experiments/isolation.py`, `worker_main.py`, `worker_adapter.py` | Cold-only worker; isolation scope (UR05) |
| 16 | `src/a01/representations/operations.py`, `base.py`, `t2_masked.py`, `t3_delegated.py`; `src/a01/evaluation/representation_accounting.py` | Operation allocation and boundaries |
| 17 | `src/a01/generators/synthetic.py`, `splitting.py`, `export.py`, `manifests.py`; `src/a01/domain/administration.py`, `artifacts.py` | Generator 1.0 lineage fields; manifest shape for GENERATION-MANIFEST-2.0 |
| 18 | `src/a01/evaluation/metrics.py`, `metrics_v11.py`, `scoring_v11.py`, `resource_metrics.py`, `counterfactual.py`, `b0_oracle_intent.py` | Endpoint and eligibility basis for the neutral data layer |
| 19 | `schemas/run_record_v1_1.schema.json`, `execution_binding.schema.json`, `lm_execution_binding.schema.json`, `experiment_config.schema.json`, `execution_artifact.schema.json`, `artifact_manifest.schema.json`, `inference_config.schema.json`, `model_register.schema.json`, `model_approval.schema.json` | Schema-level contract reconciliation |
| 20 | `tests/unit/test_dependency_policy.py` | MLX prohibition (AC-10) |

### P3 — Supporting historical evidence

| # | Target | Reason |
|---|---|---|
| 21 | `docs/implementation/LM_BINDING_SPECIFICATION.md`, `EXPERIMENT_RUNNER_SPECIFICATION.md`, `EXPERIMENT_MANIFEST_SPECIFICATION.md`, `SOLVER_ADAPTER_SPECIFICATION.md`, `PROMPT_AND_TOKENIZATION_PROTOCOL.md`, `MODEL_MANIFEST_SPECIFICATION.md`, `RESOURCE_MEASUREMENT_PROTOCOL.md`, `RUNTIME_ISOLATION_PROTOCOL.md`, `REFERENCE_ISOLATION_DESIGN.md`, `DELEGATION_OPERATION_REGISTER.md`, `METRIC_REGISTER.md`, `ARTIFACT_MANIFEST_SPECIFICATION.md` | Phase specifications behind each contract (AC-03) |
| 22 | `docs/reports/P3_2_REPORT.md`, `P3_7_REPORT.md`, `P4_1_R1_REPORT.md`; `docs/reports/p3_7_verification/16_experiment_development.log`; `docs/reports/p4_1_r1_verification/02_pytest_full.log` | Historical verification context |
| 23 | `docs/implementation/DECISION_REGISTER_AMENDMENTS.md`, `BLOCKERS_AND_MISSING_INPUTS.md` | Decision trail; RD collision |
| 24 | `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md`, `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` (untracked drafts) | Prior P4.6 findings, D-01–D-14 and RD-01–RD-16 lists (WORKING_DRAFT) |

### P4 — Supplementary documentation

| # | Target | Reason |
|---|---|---|
| 25 | `SOURCE_REGISTER.md`, `RESEARCH_CONTEXT.md`, `TRACEABILITY_MATRIX.md`, `TRACEABILITY_LOG.md` | Provenance and crosswalk |
| 26 | `SCENARIO_COMPATIBILITY_MATRIX.md`, `SYNTHETIC_UTILITY_RUBRIC.md` | S-variant and rubric constants |
| 27 | `docs/review/HUMAN_REVIEW_PACKET.md` | Review status (all NOT_REVIEWED) |

---

## 18. Audit limitations

1. **Coverage.**
   - Read in full or by targeted section: the files cited above.
   - Inspected by identifier search only: the remaining tracked files.
   - **Not inspected:**
     - the content of the 112 history schemas;
     - most verification logs (only the final pytest summaries of P3.7 and P4.1-R1 were read);
     - most test-function bodies;
     - the eight `review_bundles` zips;
     - per-file Git history beyond the last touching commit.
2. **External sources.**
   - Google Drive was not accessed in this pass. AM01–AM04 facts are taken from the earlier P4.6-A-R1 read (HISTORICALLY_REPORTED) and may be stale; AM02 changed on 2026-12-16.
   - P4.6-B1–B6 may exist outside the repository. This audit establishes only that they are NOT_LOCATED in the repository and in a depth-3 filename search of its parent folder.
3. **No execution.** Test, schema and integrity status is historical; nothing was run. Hashes in `MANIFEST.sha256` and `HISTORICAL_ARTIFACTS*.sha256` were not recomputed.
4. **Search sensitivity.**
   - Identifier searches are lexical. An artifact stored under an unexpected name or without the identifiers searched for could have been missed. Synonyms were added where obvious, for example `union-find`, `connected component`, `pair_id` and `session_id`.
   - Some `NOT_LOCATED` results (Holm, non-inferiority, Design A) match only the two untracked P4.6 drafts, which merely restate AM02.
5. **Authority classification** depends on status wording inside the documents. Recorded approvals were not independently verified against the original researcher messages (AC-02).
6. **Line numbers** refer to the audited commit `4c58351`, and to the untracked drafts as of 2026-12-16.

---

## 19. Read-only compliance declaration

- **Created:** one directory pair (`docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/`) and this single report, as permitted by "Amendment — Audit Report Persistence".
- **Not modified, renamed, moved or deleted:** any existing file, including the two pre-existing untracked P4.6 drafts.
- **Not changed:** source code, tests, configurations, schemas, datasets, manifests, registers, amendments and readiness items. No readiness item or blocker was closed.
- **No Git mutation:** no commit, branch, stash, tag or push.
- **No execution:**
  - no dependencies installed or updated;
  - no models, tokenizers or other files downloaded;
  - no tests, simulations, experiments or inference run;
  - no data generated.
- **Commands used:** read-only `git` (`status`, `log`, `branch`, `ls-files`, `rev-list`, `rev-parse`), `ls`, `find`, `grep`, `sed`, `wc`, `stat`, and `python3 -c` used only to `json.load` committed manifest and configuration files for display.
- **No external access:** no external service was contacted in this pass.
- **Privacy:** local paths are sanitized (`<REPO>`, `<HOME>`, `<PARENT>`). No host name, user name, credential or serial number is recorded.
- **No new decision status asserted:** no RD-01–RD-16 decision, AM setting or B1–B6 design detail is treated as approved or normative.

---

## 20. Final Pass 1 assessment

| Completion criterion | Met? | Where |
|---|---|---|
| Repository identity and Git state recorded | Yes | §2 |
| Relevant existing research artifacts inventoried | Yes (within §18 coverage) | §4 |
| Normative sources distinguished from summaries and drafts | Yes, where evidence permits | §5 |
| Computational, generator, integrity and statistical components located | Yes; absent items marked NOT_LOCATED | §§7–12 |
| Missing or ambiguous artifacts identified | Yes: 29 entries | §14 |
| Findings carry traceable evidence | Yes | throughout |
| Prioritized Pass 2 inventory prepared | Yes: 27 targets | §17 |
| Read-only compliance maintained | Yes | §19 |

**Assessment: Pass 1 COMPLETE (bounded coverage).**

The committed repository is a coherent, well-versioned **development-stage** implementation, covering P3.0–P4.1-R1, A001–A010 and DR01–DR117. Its committed normative basis is D02–D05.

**Not in the repository:**
- the P4.6 design layer that C0 is meant to reconcile and freeze: AM01–AM04, P4.6-B1–B6 and the RD-01–RD-16 approval;
- its antecedents: MD02/03/06, P4.2, P4.4, P4.5 and the P4.5-C simulations.

**Recommended start for Pass 2:**
- **Recover the sources:** obtain frozen, versioned exports of the external sources.
- **Bounded inspection:** inspect the P1 and P2 repository targets in §17.

Pass 2 has not been started.

**Inventory counts in this report:**

| Item | Count |
|---|---|
| Master inventory entries (§4.1–4.4) | 63 |
| Expected items listed as not found (§4.5) | 8 |
| Missing-artifact register (§14) | 29 |
| Authority concerns (§15) | 13 |
| Preliminary blocker observations (§16) | 10 |
| Pass 2 targets (§17) | 27 |
