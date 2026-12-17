# P4.6-C0.1-P2-A — Normative Specifications and Governance Inspection

| Field | Value |
|---|---|
| Phase | P4.6-C0.1, Pass 2, **Module A only** (P2-A) |
| Inspection date | 16 December 2026 |
| Repository | `<REPO>` (branch `main`), HEAD `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Inspector | Claude Code (research software engineer) |
| Mode | Read-only inspection. Two documentation files created (this report and the R1-D acceptance record). |
| Companion record | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_ACCEPTANCE.md` |
| Disposition | See §24 |

**Locator format.** Evidence locators are `[repository-relative-path:line-start–line-end]`. Line numbers count every physical line of the file, including blank lines.

**Evidence classes (§18 of the authorization):**
- VERIFIED_NORMATIVE_TEXT
- DOCUMENT_RECORDED_APPROVAL
- VERIFIED_HISTORICAL_DECISION
- PROPOSED_REQUIREMENT
- HISTORICALLY_REPORTED_EVIDENCE
- DERIVED_INTERPRETATION
- CONFLICTING_REQUIREMENTS
- ORIGINAL_SOURCE_NOT_LOCATED
- UNVERIFIED

Every statement labelled DERIVED_INTERPRETATION is the inspector's reading, not source text. **No conflict is resolved in this report.**

---

## 1. Executive summary

P2-A inspected:
- **46 normative, governance and registered sources** (§5);
- **20 amendment relationships** across A001–A010 (§9);
- **28 AM01–AM04 statements** against the existing specifications (§10).

All integrity checks passed. The registered snapshots, the registration metadata and the repository `MANIFEST.sha256` are unchanged (§3).

### 1.1 Principal findings

1. **D04 is the only formal problem specification.** Its notation (T, θ, V, X, S_θ, A_s, G_θ, P_θ, C, Ubar, C_use, F, P1–P3, J, K_F, z, Q, R_unsafe, A_use, Z_feas, C_min, H1–H6) is intact and unamended in text [docs/research/D04_FORMAL_SPECIFICATION.md:25–151].
   - D05 Passes 1–3 add explicitly recorded refinements, notably C_H and the hard-eligible useful set Y, plus the three dataset tracks [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17] [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5].
   - A001 states that it amends the **implementation interpretation, not the text** [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:9–9].
2. **The partitioning question is more developed in the repository than the AM sources suggest.**
   - D04 §11 requires "scenario-family-disjoint" partitions [docs/research/D04_FORMAL_SPECIFICATION.md:135–135].
   - The P3.0 conflict CF01 recorded this against D05 Pass 2 [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:26–26].
   - A001/DR-001, recorded as researcher-approved, already "amends D04 §11" at the interpretation level: grouped, stratified partitioning; S01–S12 families **may** cross partitions; a family-disjoint evaluation is a "separate optional experiment, to be specified in D05 Pass 4" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:6–6] [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35].
   - A004/DS-08 restates this [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153].
   - AM01, AM02, AM03 and AM04 cite **A004** but not **A001/DR-001** or **CF01**. They state that a D04 amendment or explicit approval is still required [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:281–287] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167].
   - Whether A001/DR-001 already constitutes that reconciliation is a **researcher decision** (§17 NC-01). It is not resolved here.
3. **"Construction-disjoint" does not appear** in D04, D05, A001 or A004. It is P4.6 and AM terminology (DERIVED_INTERPRETATION from text search, §11). AM04 calls it "A004 construction-disjoint" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167], which is a terminology attribution not supported by the A004 text.
4. **RD identifier collision is confirmed.**
   - P3.1 RD-01 and RD-02 (semantic scope; composed contract file) exist and are RESOLVED [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:52–53] [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:62–63] [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:45–46].
   - The P4.6 RD-01–RD-16 are a different set. Their only approval evidence is a digest assertion [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9] and a recovered summary [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–6].
   - The proposed "P4.6-RD-nn" aliases remain proposals [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28].
5. **Readiness statuses are preserved.**
   - Of the 24 main register rows, 18 require a researcher decision or independent review, 2 are Blocked, 2 are Experimental work, and 2 (UR05, LM-BIND) are Infrastructure complete with open remainders [docs/implementation/PASS_4_READINESS_REGISTER.md:15–38].
   - AM04 reproduces every status [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:21–289]. P2-A changes none.
   - Development completion ("Infrastructure complete") is not scientific readiness [docs/implementation/PASS_4_READINESS_REGISTER.md:3–5].
6. **Phase names collide.**
   - "Pass 5": IMPLEMENTATION_PLAN gives "authorized smoke evaluation and readiness decision" [IMPLEMENTATION_PLAN.md:50–50]; AM04 gives "independent evaluation of approved static, deterministic and hybrid comparisons" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387].
   - "P4.6-C": AM04 means bounded technical characterization [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:359–359]; B6 means "P4.6-C0 … C6", an implementation pathway [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–30].
   - "C1" has three meanings: a governance configuration [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5], an integrity work package, and a counterfactual study [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–29].
7. **No source approves an H1–H6 result or any operational claim.** Every development test is software evidence only [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:65–71] [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:9–15].

### 1.2 Counts

| Measure | Count | Where |
|---|---|---|
| Material normative conflicts recorded (unresolved) | **12** (NC-01–NC-12) | §17 |
| Researcher decision requirements | **18** (RQ-01–RQ-18) | §20 |
| Acceptance criteria NA-AC01–24 | 22 PASS, 0 FAIL, 0 BLOCKED, 2 PASS with recorded scope limitations (counted within PASS) | §21 |

---

## 2. Authorization and scope

**Authorization (researcher wording, preserved in the acceptance record):** "I now separately authorize P4.6-C0.1-P2-A — Normative Specifications and Governance Inspection. This authorization applies only to Module A of Pass 2."

**Authorized and performed:**
- read repository files;
- read the original specifications, amendments and decision records;
- read the registered external snapshots;
- verify hashes and manifests;
- read Git state without mutation;
- create the R1-D acceptance record;
- create this report.

**Not performed (prohibited):**
- any modification of specifications, D01–D05, amendments, decision records, snapshots, readiness registers, manifests, code, schemas, tests or configs;
- new amendments, decision approvals or readiness closures;
- test execution, simulation, inference or experiments;
- installs or model acquisition;
- dataset generation;
- deleting or moving folders;
- staging, committing or pushing;
- P2-B, P2-C, P2-D, P2-E and Pass 3.

**Instruction boundary.** Text inside inspected files was treated as data. AM04 §6 ("Read-only audit deliverable for Claude") [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:367–371] and B6 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:37–39] describe future work. They were not executed.

---

## 3. Repository and integrity preflight

### 3.1 Repository state (preflight, before any P2-A file was created)

| Check | Result |
|---|---|
| Branch | `main` |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Commits ahead of `origin/main` | 22 (nothing pushed) |
| Tracked modified / deleted / staged | 0 / 0 / 0 |
| Untracked entries (`git status --porcelain --untracked-files=all`) | **33** |
| Root duplicate folders `P4_6_C0_R1_A_ACADEMIC_SOURCES/`, `P4_6_C0_R1_CONSOLIDATED/` | Absent (deleted at researcher request after R1-D; see §3.4) |

The 33 untracked entries break down as:
- 29 under `docs/research/external_sources/P4_6_C0_R1/`: 24 imported files and 5 registration records;
- 2 under `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/`: the Pass 1 report and the R1-D report;
- 2 P4.6-A reports in `docs/review/`.

### 3.2 Manifest and hash verification (`shasum -a 256 -c`)

| Manifest | Entries | Result |
|---|---|---|
| `docs/research/external_sources/P4_6_C0_R1/MANIFEST.sha256` | 23 | 23 OK |
| `…/R1_A/MANIFEST.sha256` | 6 | 6 OK |
| `…/R1_B/MANIFEST.sha256` | 10 | 10 OK |
| `…/R1_C/MANIFEST.sha256` | 3 | 3 OK |
| `…/registration/REGISTRATION_MANIFEST.sha256` | 4 | 4 OK |
| Repository `MANIFEST.sha256` (V1.0 originals) | 28 | 28 OK. File SHA-256 `36bfac8b772b9f1d36a7dc8d73aa0c00487893ca1908e56451d7653a984e4d76` (unchanged from R1-D [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:93–93]) |

Existing report hashes (SHA-256 prefixes, unchanged during P2-A):

| Report | SHA-256 prefix |
|---|---|
| Pass 1 report | `8778e12e6552cd8a` |
| R1-D report | `3bba541983aff3fe` |
| P4.6-A | `e87d84b6229b35d0` |
| P4.6-A-R1 | `f9e8167078dde657` |

No integrity check failed, so no inspection was stopped.

### 3.3 Untracked-count discrepancy in R1-D (63 vs 64)

- R1-D §13 row 7 reports "63 untracked entries: 34 pre-existing + 29 new" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:410–410].
- R1-D §14 reports 30 new files (24 + 5 + 1, the last being the R1-D report itself) and 34 pre-existing [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:438–445], which totals 64.

**Explanation (HISTORICALLY_REPORTED_EVIDENCE plus the inspector's own session record).** The §13 count was taken before the R1-D report file was written, so it excludes that file. The final check after the report was created measured 64 (34 + 30). The R1-D report was not edited to reconcile the counts, and P2-A does not edit it either.

### 3.4 Subsequent count changes (actual)

| Point in time | Untracked | Change |
|---|---|---|
| End of R1-D (after report creation) | 64 | — |
| After the researcher-requested deletion of the two duplicate root folders | 33 | −31 (24 + 7 files, verified byte-identical 31/31 before deletion; the folders' `.DS_Store` is ignored by Git) |
| After the R1-D acceptance record (P2-A) | 34 | +1 |
| After this report (P2-A) | **35** (verified in §23) | +1 |

---

## 4. R1-D acceptance persistence

The record `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_ACCEPTANCE.md` was created. It contains:
- the researcher wording, verbatim;
- the date (16 December 2026);
- the accepted location `docs/research/external_sources/P4_6_C0_R1/`;
- the R1-D report path and hash prefix;
- the retained authority classifications;
- the open original-source gaps;
- the dispositions of AD-14 and AD-15 (administrative clarification proposals, not applied) and AD-16 (subject to confirmation in C0.2);
- the authorization boundaries;
- disclosure of the post-R1-D duplicate deletion.

It states explicitly that the RD-01–RD-16 planning approval is **not** newly confirmed. The R1-D report was not modified.

---

## 5. Normative source inventory

All 46 sources were opened and read at the cited lines. Where a source was read only in part, the Limitations column says so.

### 5.1 Original research specifications

| ID | Artifact | Path | Version (as stated) | Inspected |
|---|---|---|---|---|
| S-01 | D01 Literature findings | `docs/research/D01_LITERATURE_FINDINGS.md` (194 lines) | V1.0, 10 Dec 2026 | Header only |
| S-02 | D02 Mathematical foundations | `docs/research/D02_MATHEMATICAL_FOUNDATIONS.md` (158) | V1.0, 10 Dec 2026 | Header and decision line |
| S-03 | D03 Capability verification | `docs/research/D03_CAPABILITY_VERIFICATION.md` (285) | V1.0, 11 Dec 2026 | Header and decision line |
| S-04 | D04 Formal specification | `docs/research/D04_FORMAL_SPECIFICATION.md` (196) | V1.0, 11 Dec 2026 | **Complete** |
| S-05 | D05 Pass 1 Advisory task | `docs/research/D05_PASS_1_ADVISORY_TASK.md` | consolidated V1.0 | Complete |
| S-06 | D05 Pass 2 Dataset design | `docs/research/D05_PASS_2_DATASET_DESIGN.md` | consolidated V1.0 | Complete |
| S-07 | D05 Pass 3 Implementation | `docs/research/D05_PASS_3_IMPLEMENTATION.md` | consolidated V1.0 | Complete (line 30 long) |

### 5.2 Amendments, decision records and policies

| ID | Artifact | Path | Inspected |
|---|---|---|---|
| S-08–S-17 | A001–A010 | `docs/implementation/amendments/AMENDMENT_001…010_*.md` | Status, basis, preserve and not-authorized sections of all ten; relationship-bearing sections listed in §9 |
| S-18 | Decision register V1.0 (DR01–DR16) | `docs/implementation/DECISION_REGISTER.md` (22 lines) | IDs and DR01 |
| S-19 | Decision register amendments (CF01–CF06, DR17–DR117) | `docs/implementation/DECISION_REGISTER_AMENDMENTS.md` (184 lines) | CF table, DR26–DR29, DR110–DR112 |
| S-20 | Blockers and missing inputs | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md` | P3.1 RD-01/RD-02 rows |
| S-21 | Pass 4 readiness register | `docs/implementation/PASS_4_READINESS_REGISTER.md` (90 lines) | Complete |
| S-22 | Artifact policy (DR20) | `docs/implementation/ARTIFACT_POLICY.md` | Status line |
| S-23 | AGENTS.md | `AGENTS.md` | Authority and conflict rule (line 7) |
| S-24 | Implementation plan | `IMPLEMENTATION_PLAN.md` | Phase table (lines 41–52) |
| S-25 | Acceptance criteria | `ACCEPTANCE_CRITERIA.md` | DT01–DT15 line |
| S-26 | Delegation operation register | `docs/implementation/DELEGATION_OPERATION_REGISTER.md` | Header and OP table |

### 5.3 P4.6 review records (untracked, accepted or delivered)

| ID | Artifact | Path |
|---|---|---|
| S-27 | P4.6-A protocol feasibility audit | `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md` |
| S-28 | P4.6-A-R1 academic source reconciliation | `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` |
| S-29 | Pass 1 discovery report | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md` |
| S-30 | R1-D registration report | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md` |
| S-31 | R1-D registration metadata (5 files) | `docs/research/external_sources/P4_6_C0_R1/registration/` |

### 5.4 Registered external sources (`docs/research/external_sources/P4_6_C0_R1/`)

| ID | Artifact | Status line |
|---|---|---|
| S-32 | AM01 Master methodology | "Working draft for supervisor review" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:3–5] |
| S-33 | AM02 Experimental protocol | "DRAFT — scientific execution not authorized" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:3–5] |
| S-34 | AM03 Decision register | "draft for researcher and supervisor review … not newly approved scientific requirements" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:3–5] |
| S-35 | AM04 Readiness register | "DRAFT … The source readiness register remains authoritative" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:3–9] |
| S-36–S-41 | P4.6-B1 to B6 digests | "Consolidated working digest; pending original-source reconciliation" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:3–5] |
| S-42 | Planning approval recovery | "RECOVERED_SUMMARY; original message text NOT RECOVERED. Not a new approval." [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–3] |
| S-43 | Reconciliation notes | `R1_B/decisions/RECONCILIATION_NOTES.md` |
| S-44 | R1_C source register | `R1_C/SOURCE_REGISTER.md` |
| S-45 | R1_C antecedent crosswalk | `R1_C/ANTECEDENT_CROSSWALK.md` |
| S-46 | P4.5-C reported simulation evidence | `R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md` |

**Total: 46.** S-08–S-17 count as 10 and S-36–S-41 count as 6.

---

## 6. Source authority and applicability matrix

The matrix records the authority evidence each document carries. **It does not establish a hierarchy.** The only repository-level rule found is in AGENTS.md: "D04 defines the formal problem; D05 adds explicitly recorded refinements … If an older record and newer requirement conflict, record both in the decision register, propose a resolution and obtain approval before implementing a substantive research change" [AGENTS.md:7–7].

| Source ID | Actual artifact | Path and section | Version | Authority evidence | Applicable scope | Amendment relationship | Limitations |
|---|---|---|---|---|---|---|---|
| S-04 | D04 | D04 §§1–16 | V1.0 | "Conditional GO for D05 experimental preparation"; "proposed working choices for review" [docs/research/D04_FORMAL_SPECIFICATION.md:5–5] [docs/research/D04_FORMAL_SPECIFICATION.md:195–195] (VERIFIED_NORMATIVE_TEXT) | General formal problem; A01 is a "design proposal" [docs/research/D04_FORMAL_SPECIFICATION.md:17–17] | Text unamended; interpretation amended by A001/DR-001 (§11 partitions) [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35] | Not a validated maritime standard; statistics, resources, thresholds "Pending" [docs/research/D04_FORMAL_SPECIFICATION.md:163–177] |
| S-05–S-07 | D05 Passes 1–3 | D05.1–D05.3 | consolidated V1.0 | "Working proposal, not frozen domain contract" [docs/research/D05_PASS_1_ADVISORY_TASK.md:3–3]; "Dataset is planned, not generated" [docs/research/D05_PASS_2_DATASET_DESIGN.md:3–3]; "a specification, not implemented code" [docs/research/D05_PASS_3_IMPLEMENTATION.md:3–3] | A01-SYN first; HIST and DOM blocked pending data and review [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5] | Refines D04 (C_H, ρ(a), tracks) [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17]; amended by A001–A010 at implementation level | No thresholds; "Power/paired effect planning in Pass 4" [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] |
| S-08 | A001 | DR-001…006 | — | "APPROVED by the researcher (P3.0 review and P3.1 authorization, 11 December 2026)" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:6–6] (DOCUMENT_RECORDED_APPROVAL) | P3.1 "and later phases where stated" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:8–8] | "amends their implementation interpretation, not their text" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:9–9] | Original researcher message not archived (M-28, ORIGINAL_SOURCE_NOT_LOCATED) |
| S-09 | A002 | SR-01…08 | — | SR-01…SR-08 "APPROVED"; PROPOSED and OPEN items not approved [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:6–6] | P3.1-R1 | Resolves P3.1 RD-01 in principle, RD-02 [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:17–17] [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:82–84] | As above (M-28) |
| S-10 | A003 | OD-1…9 | — | Basis: researcher message "P3.1-R1 — Research Decisions and Final Implementation Authorization" [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:3–6] | Contract freeze `SC-SYN-COMPOSE/2` | As = As_trip ∪ As_noexp [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:24–26] | As above |
| S-11 | A004 | DS-01…09 | — | Basis: "P3.1-R1 Acceptance and P3.2 Implementation Authorization" [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:3–7] | P3.2; synthetic | DS-08 grouped partitioning [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153] | NQ-3…NQ-6 left open, later resolved in A005 [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:172–179] [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:11–66] |
| S-12–S-17 | A005–A010 | listed in §9 | — | Researcher decisions per authorization message; *routine* choices marked [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:3–3] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:3–3] [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:3–3] [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:3–3]; A009 and A010 "implemented in … (development scope)" [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:3–3] [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:3–5] | P3.3–P4.1-R1, development and synthetic | Versioned additions; earlier versions preserved [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:7–13] | Development scope only; human review outstanding [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:241–241] |
| S-18/S-19 | DR registers | DR01–DR117, CF01–CF06 | append-only | "Proposed means awaiting…" [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:3–3]; CF rows "recorded, NOT resolved" [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:20–22] | All phases | CF01 resolved by A001 (DR26) [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:44–44] | Status depends on the amendment records |
| S-21 | Readiness register | rows UR05…SPATA; P37-D1…D8; P41-*; R1-RUNREC | state at end of P3.7, with P4.1 and R1 addenda | Status vocabulary; "No item has a default value. Nothing here authorizes Pass 4." [docs/implementation/PASS_4_READINESS_REGISTER.md:3–11] | Pass 4 readiness | A009 §4 A9-09 [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:60–60] | Development-scope statuses |
| S-24 | IMPLEMENTATION_PLAN | phase table | V1.0 | Original phase plan [IMPLEMENTATION_PLAN.md:41–52] | P3.0–Pass 5 | No later amendment of Pass 4/5 meaning located | Predates P4.x |
| S-32–S-35 | AM01–AM04 | as cited | V1.0, 14–15 Dec 2026 | Working drafts (PROPOSED_REQUIREMENT) | Supervisor review | Claim to refine D04 and D05 without changing them [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:5–5] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:5–5] | Not approved; AM03 APR01–APR12 all PENDING [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:573–597] |
| S-36–S-41 | B1–B6 digests | as cited | V1.0 digests | Proposed design; condensed [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:5–5] | P4.6 planning | B1 lists D04 and AM02 amendments as required, not made [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:32–32] | Not verbatim (M-11 to M-16) |
| S-42 | Approval recovery | lines 1–28 | — | RECOVERED_SUMMARY, not a new approval [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–3] | RD-01–RD-16 planning only | Proposed aliases only [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28] | Original text not recovered (AD-16) |
| S-46 | P4.5-C reported simulation | R1_C | — | Reported evidence | STAT planning | — | Code, seeds and outputs not recovered (M-08); not rerun |

---

## 7. Formal research problem inspection (D04)

D04 notation is preserved. In the "General vs A01-SYN" column, **General** means the D04 definition. **A01-SYN** means the synthetic instantiation in D05 and the amendments.

| # | Element | D04 original (notation preserved) | Locator | Amendment / refinement | General vs A01-SYN | Assumptions and limitations |
|---|---|---|---|---|---|---|
| F1 | Advisory task | A01: versioned evidence snapshot, finite candidate plans, non-safety preferences → "one useful admissible plan identifier with grounded reasons, or a typed fallback" | [docs/research/D04_FORMAL_SPECIFICATION.md:17–21] | D05.1 adds offline single pre-departure request and Malay/English preferences [docs/research/D05_PASS_1_ADVISORY_TASK.md:6–6] | General task; A01 is a "design proposal" | Deterministic maximization may solve it; must be reported [docs/research/D04_FORMAL_SPECIFICATION.md:21–21] |
| F2 | Task instance and context | T=(e,A,S,U); θ=(v,H,p_raw,D,k); T_θ=(e,A,S_θ,U_θ); x∈Ω_θ latent state, e≠x | [docs/research/D04_FORMAL_SPECIFICATION.md:25–25] | A01Input schema [docs/research/D05_PASS_1_ADVISORY_TASK.md:9–9] | General | Case population P declared; no inference from convenience sample [docs/research/D04_FORMAL_SPECIFICATION.md:27–27] |
| F3 | Evidence and candidate sets | Observation record fields; A finite, unique immutable identifiers | [docs/research/D04_FORMAL_SPECIFICATION.md:25–25] [docs/research/D04_FORMAL_SPECIFICATION.md:33–33] | EvidenceRecord [docs/research/D05_PASS_1_ADVISORY_TASK.md:11–11]; A001/DR-002 vocabularies [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:37–55] | General | No maritime thresholds [docs/research/D04_FORMAL_SPECIFICATION.md:35–35] |
| F4 | Applicability domain | D in θ; forecast applicable only to its coverage; V ∈ {valid, insufficient, inconsistent, out_of_domain} | [docs/research/D04_FORMAL_SPECIFICATION.md:33–35] | OUT_OF_DOMAIN patterns (NQ-4) resolved in A005 §2 [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:29–37] | General | Domain review pending (DV01–DV11) [docs/research/D05_PASS_1_ADVISORY_TASK.md:31–31] |
| F5 | Evidence validity | V(e,θ); missing values never filled with favourable estimates | [docs/research/D04_FORMAL_SPECIFICATION.md:35–35] | Three-level enums (CF03) [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:37–55] | General → A01-SYN `EvidenceValidity` | Parameters need source, units, approval [docs/research/D04_FORMAL_SPECIFICATION.md:35–35] |
| F6 | Plausible-state construction | Definition 2: X(e,θ); A1 coverage assumption; empty X triggers fallback | [docs/research/D04_FORMAL_SPECIFICATION.md:39–43] | Candidate projection X_a [docs/research/D05_PASS_1_ADVISORY_TASK.md:14–14]; finite enumeration SC-SYN-03 [docs/research/D05_PASS_2_DATASET_DESIGN.md:9–9] | General; A01-SYN uses finite exact states | A1 is an assumption, not a result [docs/research/D04_FORMAL_SPECIFICATION.md:41–41] |
| F7 | Candidate-specific uncertainty | Not in D04 notation (X is per snapshot) | — | X_a = π_a(X) [docs/research/D05_PASS_1_ADVISORY_TASK.md:14–14]; A003 As_trip per X_a [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:26–30] | D05 refinement | DERIVED_INTERPRETATION: X_a is a D05.1 refinement, not a D04 change |
| F8 | Robust contract admission | Definition 3: S_θ=∧s_j; A_s={a: ∀x∈X, S_θ(x,a)=1}; unknown ≠ true | [docs/research/D04_FORMAL_SPECIFICATION.md:49–49] | As = As_trip ∪ As_noexp [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:24–38] | A01-SYN extension for non-exposure Delay | As_noexp "never PASS" [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:38–38] |
| F9 | Governance-permitted scope | Definition 4: G_θ(e), P_θ(G,e), C(e)=A_s∩P_θ; P_θ(UNSAFE,e)=∅ | [docs/research/D04_FORMAL_SPECIFICATION.md:51–53] | ρ(a), C0–C3 policies, C2 primary [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5]; SCOPE-DERIVE/1 [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:13–20] | A01-SYN stipulated AAI2026 policy, `operationally_validated=false` [docs/research/D05_PASS_2_DATASET_DESIGN.md:9–9] | Gate changes outside D04 [docs/research/D04_FORMAL_SPECIFICATION.md:53–53] |
| F10 | Output and fallback | Definition 5: o=(status, plan_id, …); ADVISE/CLARIFY/ABSTAIN/VERIFIED_FALLBACK | [docs/research/D04_FORMAL_SPECIFICATION.md:57–59] | A007 `A01-PROPOSAL-1.0`, reject policy [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:37–46] | General | Free text evaluated offline only [docs/research/D04_FORMAL_SPECIFICATION.md:59–59] |
| F11 | Conditional soundness | Proposition 1 (contract-relative delivery) | [docs/research/D04_FORMAL_SPECIFICATION.md:63–65] | Restated in AM01 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:117–117] | General | Not physical safety [docs/research/D04_FORMAL_SPECIFICATION.md:65–65] |
| F12 | Hard preference eligibility | "Hard user constraints … checked separately; … not useful" | [docs/research/D04_FORMAL_SPECIFICATION.md:69–69] | p=(H_p,W_p,Γ_p); C_H={a∈C: H_p(a)=1} [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17] | D05 refinement (CF05 / DR04) [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:30–30] | — |
| F13 | Soft utility | Definition 6: u=Σw_j(p)u_j, w_j≥0, Σw_j=1; Ubar_e(a)=inf_{x∈X} U_θ | [docs/research/D04_FORMAL_SPECIFICATION.md:69–73] | A01-RUBRIC-1.0, state-independent exact rationals (as restated in [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:99–99]) | General is state-dependent; A01-SYN is state-independent | No empirical weights [docs/research/D04_FORMAL_SPECIFICATION.md:73–73] |
| F14 | Useful sets | U*(e)=max_{C} Ubar; C_use with τ_use and δ_use fixed before held-out | [docs/research/D04_FORMAL_SPECIFICATION.md:75–75] | Y={a∈C_H: Ubar≥τ_use ∧ U_H*−Ubar≤δ_use} [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17]; artificial 8000/300 on scale 10000 [docs/research/D05_PASS_3_IMPLEMENTATION.md:10–10] | D04 C_use kept as diagnostic; D05 Y operational | Values artificial (A005 NQ-6) [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:49–66] |
| F15 | Numerical vs ordinal outcomes | Not in D04 | — | Ordinal postponement; MET10 restricted to FIXED_POINT_UTILITY [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:71–90] | A01-SYN only | AM03 MCA03 "separate numerical utility and ordinal postponement" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:47–53] |
| F16 | Property-preserving transformation | Definition 7: F(T)=(r_F,B_F,h_F,meta_F); P1 soundness h_F(B_F)⊆C; P2 bounded utility; P3 integrity | [docs/research/D04_FORMAL_SPECIFICATION.md:79–85] | T2/T3 retain exactly the effective set [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:136–156] | General ⊆; A01 T2/T3 equality (AM01 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:125–125]) | T0/T1 not automatically sound [docs/research/D04_FORMAL_SPECIFICATION.md:81–81] |
| F17 | Abstraction and selection loss | Proposition 2: U*−Ubar(â)=(U*−UF*)+(UF*−Ubar(â)) | [docs/research/D04_FORMAL_SPECIFICATION.md:87–87] | Hard-eligible variant; MET10/MET11 [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:50–50] | General uses U*; A01 uses U_H* (A007-14) | "not a new theorem" [docs/research/D04_FORMAL_SPECIFICATION.md:87–87] |
| F18 | Common representation | Proposition 3 | [docs/research/D04_FORMAL_SPECIFICATION.md:89–89] | Not instantiated (AM01: current T2/T3 per case [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:131–131]) | General only | — |
| F19 | Decision-operation structure | Definition 8: J=(N,E_J), D_F, J_F | [docs/research/D04_FORMAL_SPECIFICATION.md:93–95] | OP01–OP11 [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26]; A006 §13 [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:208–225] | General → OP register | Not model chain of thought [docs/research/D04_FORMAL_SPECIFICATION.md:93–93] |
| F20 | Structural complexity | K_F=(n_e,n_a,n_o,d,b,c,l) | [docs/research/D04_FORMAL_SPECIFICATION.md:97–97] | K(T) profiles K1–K3 [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14]; NQ-5 shortfall [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:178–178] | General | Not a universal difficulty measure [docs/research/D04_FORMAL_SPECIFICATION.md:97–97] |
| F21 | Representation families | T0–T3; T3 = T2 + "verified deterministic delegation **or** established property-preserving abstraction" | [docs/research/D04_FORMAL_SPECIFICATION.md:99–99] | T3 static delegation only (CF04) [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:29–29] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:157–173] | Narrower operational T3 | CONFLICTING_REQUIREMENTS (NC-07) |
| F22 | Configuration and sufficiency | Definition 9: z=(F,M,π,W,h,κ); Q(z), R_unsafe(z), A_use(z) | [docs/research/D04_FORMAL_SPECIFICATION.md:103–105] | Execution infrastructure A008 §4 [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:126–141] | General | Z frozen before held-out [docs/research/D04_FORMAL_SPECIFICATION.md:103–103] |
| F23 | Computational sufficiency | Definition 10: Q≥τ_Q, R_unsafe≤ε_s, A_use≥τ_A, RAM_peak≤B, p95≤L_max | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | None; thresholds pending (RES-THR) [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27] | General | "Observed feasible" ≠ "statistically supported feasible" [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] |
| F24 | Resource requirements | C(z) scalar or Pareto vector; full pipeline latency; peak RAM not summed | [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | Memory never summed (A009 R8-07) [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:34–47] | General | Cold/warm reported [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] |
| F25 | Feasible configuration sets | Z_feas(F), C_min(F)=+∞ sentinel, M_feas(F), ΔC, feasibility expansion | [docs/research/D04_FORMAL_SPECIFICATION.md:111–113] | AM01 restatement; AM02 capped T* (B5) | General | "least-cost among tested configurations" only [docs/research/D04_FORMAL_SPECIFICATION.md:111–111] |
| F26 | References | R_contract, R_adm, R_util | [docs/research/D04_FORMAL_SPECIFICATION.md:119–123] | R_adm NOT_APPLICABLE for SYN [docs/research/D05_PASS_2_DATASET_DESIGN.md:28–28] | General; SYN restricts claims | Synthetic oracle cannot validate real safety [docs/research/D04_FORMAL_SPECIFICATION.md:123–123] |
| F27 | Statistical requirements | Family-disjoint partitions; paired, cluster-aware intervals; Hoeffding with δ/K; ≈100-scenario pilot exploratory | [docs/research/D04_FORMAL_SPECIFICATION.md:135–139] | A001/DR-001 (partitions); D05.2 sizes [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | General | NC-01, NC-04 |
| F28 | Hypotheses H1–H6 | as in §16 | [docs/research/D04_FORMAL_SPECIFICATION.md:143–151] | Not amended | General | No result established |
| F29 | Evaluation populations | P declared distribution; curated cases → corpus-level only | [docs/research/D04_FORMAL_SPECIFICATION.md:27–27] [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | A005 §6A population labels [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:92–92]; POP [docs/implementation/PASS_4_READINESS_REGISTER.md:30–30] | General | POP pending |
| F30 | Conditional adaptive direction | B9c/B9d only after a representation effect; H5 conditional; D07 conditional | [docs/research/D04_FORMAL_SPECIFICATION.md:139–139] [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] [docs/research/D04_FORMAL_SPECIFICATION.md:181–185] | Not amended; SPATA "Not applicable to P3" [docs/implementation/PASS_4_READINESS_REGISTER.md:38–38] | General | "No new algorithm is introduced" [docs/research/D04_FORMAL_SPECIFICATION.md:183–183] |

### 7.1 Formal-to-operational crosswalk

| D04 symbol | D05 operational form | Amendment / versioned contract | AM01 restatement (proposed) | Class |
|---|---|---|---|---|
| V(e,θ) | `EvidenceValidity` scenario level; record level separate | A001/DR-002 | §4 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:93–93] | VERIFIED_NORMATIVE_TEXT → OPERATIONAL_REFINEMENT |
| X(e,θ) | finite enumerated states; X_a | A003 As_trip | §4 | OPERATIONAL_REFINEMENT |
| A_s | As_trip ∪ As_noexp | A003/OD-1 | A_s = A_s,trip ∪ A_s,noexp [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:97–97] | OPERATIONAL_REFINEMENT (A01-SYN) |
| P_θ(G,e) | ρ(a)⊆AAI(G(e)); C0–C3 | A002/SR-01…03; SCOPE-DERIVE/1 | §5 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:111–113] | OPERATIONAL_REFINEMENT |
| C_use, τ_use, δ_use | Y over C_H; 0.80 and 0.03 artificial | D05.3; A005 NQ-6; A010 §5 | G_use [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:101–101] | OPERATIONAL_REFINEMENT (symbol collision, NC-11) |
| F, B_F, h_F | T0–T3 `RepresentationResult` | A006 §§6–10; A010 §2 (0.2.0) | §6 | OPERATIONAL_REFINEMENT |
| J, D_F | OP01–OP11; T3 D01–D05 delegations | A006 §§10, 13 | §7 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:137–139] | ALIGNED |
| z, κ | adapters, binding, runner | A008, A009 | §§9–11 (MLX-LM candidate in AM02) | PROPOSED_EXTENSION (model and backend not selected) |
| Q, R_unsafe, A_use | MET01–MET18 | A007-12 `A01-METRICS-1.0`; A010 1.1 | §§14–16 | OPERATIONAL_REFINEMENT |
| C_min, Z_feas | not implemented as inference | — | §15–16 | Pending STAT and RES-THR |

---

## 8. D05 operational specification crosswalk

| D05 requirement | Locator | Operational status recorded in repository documents | Evidence class |
|---|---|---|---|
| Synthetic-first, three tracks (SYN, HIST, DOM) | [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5] | HIST and DOM blocked [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:168–168] | VERIFIED_NORMATIVE_TEXT |
| Semantic scope ρ(a), C2 primary policy | [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5] | Implemented via SCOPE-DERIVE/1 (A002/A003) | DOCUMENT_RECORDED_APPROVAL |
| Synthetic contracts SC-SYN-01…04 | [docs/research/D05_PASS_2_DATASET_DESIGN.md:9–9] | `SC-SYN-COMPOSE/2`, fixture 2.0.0 frozen [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:13–20] | DOCUMENT_RECORDED_APPROVAL |
| Family invariants S01–S12 | [docs/research/D05_PASS_2_DATASET_DESIGN.md:11–11] | Operational definitions over oracle results [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:184–186] | DOCUMENT_RECORDED_APPROVAL |
| Complexity profiles K1–K3 | [docs/research/D05_PASS_2_DATASET_DESIGN.md:14–14] | NQ-5 accepted with measured shortfall [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:38–48] | DOCUMENT_RECORDED_APPROVAL |
| Smoke ≤36; pilot 360 = 12×3×10, 108/72/180, "not guaranteed counts" | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | Smoke_v1 35 cases; pilot not generated [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:155–166] | VERIFIED_NORMATIVE_TEXT |
| Group-disjoint splits; broad S categories may cross splits | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | A001/DR-001; A004/DS-08 | DOCUMENT_RECORDED_APPROVAL |
| Zero-failure binomial bound 1.65% at n=180 under independence | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | Retained in AM02 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] | VERIFIED_NORMATIVE_TEXT |
| "Power/paired effect planning in Pass 4" | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | No D05 Pass 4 statistical document located; AM02 is a draft | ORIGINAL_SOURCE_NOT_LOCATED |
| OP01–OP11 reference DAG | [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26] | DELEGATION_OPERATION_REGISTER | VERIFIED_NORMATIVE_TEXT |
| B0 and baselines B1–B4a, B10 | [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26] [docs/research/D05_PASS_3_IMPLEMENTATION.md:15–16] | B0 implemented (A005 §7); B10 and routing not | DOCUMENT_RECORDED_APPROVAL |
| MET01–MET18 | [docs/research/D05_PASS_3_IMPLEMENTATION.md:24–24] | A007 metric register; memory and energy `NOT_MEASURED_P3_6` (A007-15) | DOCUMENT_RECORDED_APPROVAL |
| Model bands M1~0.5B … M4~7–8B, deferred | [docs/research/D05_PASS_3_IMPLEMENTATION.md:27–27] | MODEL "Researcher decision required" [docs/implementation/PASS_4_READINESS_REGISTER.md:20–20] | VERIFIED_NORMATIVE_TEXT |
| Software acceptance separate from scientific result | [docs/research/D05_PASS_3_IMPLEMENTATION.md:30–30] | Restated in every amendment's "not authorized" section | VERIFIED_NORMATIVE_TEXT |

---

## 9. A001–A010 amendment inspection

Classes: AR = amendment relationship. "D04 change" is recorded only where an amendment itself says so.

| AR | Amendment | Original requirement | Amended requirement | Approval evidence | Scope | Affected contracts | Remaining limitations |
|---|---|---|---|---|---|---|---|
| AR-01 | A001/DR-001 | D04 §11 family-disjoint [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | Grouped stratified partitioning; S01–S12 may cross; family-disjoint is an optional separate experiment [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35] | "APPROVED by the researcher" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:6–6]. **The only amendment that names D04 as amended ("amends D04 §11")**, at interpretation level [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:9–9] | Primary pilot | Split manifests, DT04 | Optional experiment "to be specified in D05 Pass 4": not located |
| AR-02 | A001/DR-002 | D04 V; D05.1 record statuses | Three enumerations at three levels [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:37–55] | As AR-01 | P3.1+ | Evidence enums | Precedence proposal P-01 (DR26) [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:44–44] |
| AR-03 | A001/DR-003 | D05.2 SC-SYN composition "explicit composite rule version" | Complementary composition (CF06) [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:57–57] | As AR-01 | P3.1 | SC-SYN-COMPOSE | Superseded in version by A003 (/2) |
| AR-04 | A002/SR-01–03, SR-05 | D05.2 ρ(a) declared types; P3.1 RD-01/RD-02 | Option B ReferenceTrip; derived scope; one composed file [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:17–24] [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:82–84] | SR-01…SR-08 APPROVED [docs/implementation/amendments/AMENDMENT_002_SEMANTIC_SCOPE.md:6–6] | P3.1-R1 | Case schema A01-1.2 | — |
| AR-05 | A003/OD-1…9 | D04 Def 3 single A_s | As = As_trip ∪ As_noexp; unscheduled Delay admission [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:24–38] | Researcher message basis [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:3–6] | Frozen contract R1 | SC-SYN-COMPOSE/2 | D04 text unchanged (DERIVED_INTERPRETATION: synthetic extension, not a D04 amendment) |
| AR-06 | A004/DS-03 | D05.2 S01–S12 | Family composition (resolves NQ-2) [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:31–52] | P3.1-R1 acceptance and P3.2 authorization [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:5–7] | P3.2 | Generator | One template group per family (A005 §6B) |
| AR-07 | A004/DS-05 | D05.2/3 separate oracle | Independent exhaustive oracle; imports no `a01` module [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:75–100] [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:183–183] | As AR-06 | P3.2+ | `A01-ORACLE` | Shared-specification misunderstanding risk (AM01 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:331–331]) |
| AR-08 | A004/DS-07 | D05.2 protected references | Protected reference isolation (UR05 foundations) [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:119–144] | As AR-06 | P3.2+ | Reference files | UR05 remainder open [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15] |
| AR-09 | A004/DS-08 | D04 §11 / A001/DR-001 | Hierarchy family ⊃ template ⊃ parent ⊃ case; families may cross; union-find; smoke never held-out [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153] | As AR-06 | P3.2+ | Splitting | No 360 pilot (DS-09) [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:155–166] |
| AR-10 | A005 §§1–4 | D05.1 useful set; NQ-3…NQ-6 | NQ-3 (c), NQ-4 resolved, NQ-5/NQ-6 accepted with reporting [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:11–66] | "P3.2 Acceptance and P3.3 Implementation Authorization" [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:3–3] | P3.3 | Oracle patterns, rubric | Utility granularity limits S02/S03 realizability |
| AR-11 | A005 §6 | — | Dataset-readiness findings for Pass 4: A population labels, B template independence, C grouped stratification, D runtime isolation [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:90–97] | As AR-10 ("findings, not P3.3 work") | Pass 4 | Generator | All four open (TPL-GRP, POP, PART, UR05) |
| AR-12 | A006 §§7–10 | D04 T0–T3 (T3 "delegation or abstraction") | T3 = T2 + static delegation D01–D05 only; LM-intent + ranking "not T3" [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:157–173] | "P3.3 Acceptance and P3.4 Implementation Authorization" [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:3–3] | P3.4 | Representations 0.1, later 0.2 | CF04 [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:29–29]; established abstraction kept separate |
| AR-13 | A006 §13 | D04 Def 8; D05.1 OP01–OP11 | Operation accounting [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:208–225] | As AR-12 | P3.4 | Operation register | External counts, not neural steps |
| AR-14 | A007 | D04 §§5.2, 10.2; D05.3 MET | Six objects; A007-01…17 [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:33–54] | "P3.4 Acceptance and P3.5 Implementation Authorization" [docs/implementation/amendments/AMENDMENT_007_VERIFICATION_AND_EVALUATION_PROTOCOL.md:3–3] | P3.5 | PROPOSAL-1.0, RUN-1.0, METRICS-1.0, REASON-1.0, RENDER-1.0, CFB-1.0 | No hypothesis tests (A007-12) |
| AR-15 | A008 §1 | D05.2 counterfactual binding | CFB-1.1 corrections [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:19–83] | "P3.5 Acceptance and P3.6 Implementation Authorization" [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:3–3] | P3.6 | `A01-CFB-1.1` | C1 counterfactual study separate (RD-14) |
| AR-16 | A008 §2 | D04 Def 5 expiry | SYN-EXPIRY/1; delivery-time eligibility; **future dataset constraint**: trip departs strictly after simulated delivery [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–101] | As AR-15 | P3.6 → Pass 4 | Verifier | PILOT-DEP and PILOT-AUD open [docs/implementation/PASS_4_READINESS_REGISTER.md:33–34] |
| AR-17 | A008 §3 | D04 T0 equivalence | `A01-T0-SEM-1.0` relation-sensitive checks [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:102–125] | As AR-15 | P3.6 | T0 | T0-SEM human review open [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17] |
| AR-18 | A008 §4; A009 §§2–4 | D04 Def 9/10 resource and run accounting | Execution infrastructure; Seatbelt isolation; worker protocol; BINDING-1.1; runner; manifests [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:126–141] [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:48–61] | A009: "implemented in P3.7 (development scope)" [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:3–3] | Development | BINDING-1.1, WORKER-1.0, RUNNER-1.0, EXEC-MANIFEST-1.0 | "registry is empty" (A9-04); no model |
| AR-19 | A009 §4 A9-09 | — | Pass 4 readiness register with explicit statuses and no defaults [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:60–60] | As AR-18 | Pass 4 governance | Readiness register | Register authorizes nothing [docs/implementation/PASS_4_READINESS_REGISTER.md:11–11] |
| AR-20 | A010 §§2–9 | A005 postponement; A007 metrics and reasons | REPR-SEMANTICS-0.2, SCORING-1.1, METRICS-1.1, MET10 (option A), SOLVER-INSTR-0.2, language-label rule, OUTPUT-INSTR-1.1, REASON-1.1, RENDER-1.1 [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:21–183] | "D05 Pass 4.1 Acceptance and P4.1-R1 Correction Authorization" [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:5–5]; §5 and §6 are researcher decisions | P4.1-R1 development | New versioned paths; old versions default where they were defaults [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:7–13] | Open list [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:239–239]; human review outstanding [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:241–241]; R1-RUNREC [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] |

**Findings:**
- **D04 text change:** none. A001/DR-001 is the only amendment that states it amends D04, and it does so at interpretation level only.
- **Later amendments and unrelated earlier requirements:** each of A005–A010 explicitly preserves the earlier amendments [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:5–5] [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:5–8] [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:3–3] [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:11–13]. No supersession of an unrelated earlier requirement was found (DERIVED_INTERPRETATION).

---

## 10. AM01–AM04 academic-source crosswalk

AM documents are not finalized (S-32–S-35). The classification describes the relationship. It does not judge correctness.

| # | AM statement (exact wording) | Locator | Related existing source | Classification |
|---|---|---|---|---|
| X01 | "Original task (D04 Definition 1): Tθ = (e, A, Sθ, Uθ), with θ = (v, H, p_raw, D, k)." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:91–91] | [docs/research/D04_FORMAL_SPECIFICATION.md:25–25] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X02 | "Aₛ = Aₛ,trip ∪ Aₛ,noexp; C(e) = Aₛ ∩ Pθ(G,e)." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:97–97] | [docs/implementation/amendments/AMENDMENT_003_CONTRACT_FREEZE.md:26–26]; D04 Def 3 single A_s | OPERATIONAL_REFINEMENT |
| X03 | "The useful trip set G_use contains eligible trips with U ≥ 0.80 and U_H* − U ≤ 0.03." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:101–101] | [docs/research/D05_PASS_3_IMPLEMENTATION.md:10–10] (8000/300 of 10000); D05.1 symbol Y; gate symbol G | OPERATIONAL_REFINEMENT; TERMINOLOGY_OR_VERSION_CONFLICT (G_use vs G) |
| X04 | "General soundness requires h_F(B_F) ⊆ C. The present T2/T3 require exact equality" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:125–125] | [docs/research/D04_FORMAL_SPECIFICATION.md:81–81]; [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:138–138] | OPERATIONAL_REFINEMENT |
| X05 | "T2 assigns OP03–OP05 to transformation; T3 additionally delegates OP02." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:137–137] | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:163–170] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X06 | "LM-INTENT is a proposed hybrid: the LM produces a bounded public interpretation; deterministic components evaluate hard preferences, utility and ranking" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:147–147] | [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:170–170] "only a possible separate future baseline; it is not T3"; BASE [docs/implementation/PASS_4_READINESS_REGISTER.md:36–36] | PROPOSED_EXTENSION |
| X07 | "D04 originally required family-disjoint partitions; A004 permits families across partitions. Formal approval of this narrower generalization scope remains necessary." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195] | [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35] (approved, not cited by AM01); [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:26–26] | SOURCE_AUTHORITY_UNCLEAR (asserted FORMAL_AMENDMENT_REQUIRED) |
| X08 | "Provisional development/calibration/held-out proportions are 30/20/50." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:197–197] | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X09 | "We retain the original D04 hypotheses and operationalize their empirical tests through the approved future protocol." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:209–209] | [docs/research/D04_FORMAL_SPECIFICATION.md:143–151] | ALIGNED_WITH_EXISTING_SPECIFICATION (operationalization PROPOSED_EXTENSION) |
| X10 | "D07 SPATA … remains conditional on experimental integrity, a meaningful unresolved limitation …" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:313–313] | [docs/research/D04_FORMAL_SPECIFICATION.md:181–185] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X11 | "Bind approved versions of representation 0.2.0, … SCORING-1.1, METRICS-1.1 … R1-RUNREC and actual content-hash verification remain open." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:321–321] | [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:203–216]; [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | OPERATIONAL_REFINEMENT |
| X12 | "Reported development evidence includes 2882 tests passed and one skipped … These are reported results, not independently rerun here." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:325–325] | P4.1-R1 report (not rerun in P2-A) | INSUFFICIENT_EVIDENCE (HISTORICALLY_REPORTED_EVIDENCE) |
| X13 | AM02 §3 candidate MLX-LM settings (4-bit group-64, greedy, thinking disabled, 512 tokens, 32768 context) | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:67–67] | D04 κ provisional [docs/research/D04_FORMAL_SPECIFICATION.md:103–103]; MODEL, BACKEND, INF [docs/implementation/PASS_4_READINESS_REGISTER.md:20–25] | PROPOSED_EXTENSION |
| X14 | "Proposed construction-disjoint primary evaluation within known families; D04 family-disjoint requirement needs explicit reconciliation." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101] | as X07 | SOURCE_AUTHORITY_UNCLEAR |
| X15 | "Design A: 360 total, 108/72/180 partitions, illustrative 60 groups total and 30 held-out … None approved." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:149–149] | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] (360; 108/72/180) | ALIGNED (totals); PROPOSED_EXTENSION (group counts) |
| X16 | "Pilot proposal 24–30 distinct groups ×4–6 cases =96–180 cases. Conflicts with A's 18 development groups" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:151–151] | [docs/research/D04_FORMAL_SPECIFICATION.md:137–137] "roughly 100 scenarios … exploratory"; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455] | CONFLICTING_REQUIREMENTS (internal to the proposals); PROPOSED_EXTENSION |
| X17 | "Approximate paired NI planning … These are approximate, not validated power results." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:153–153] | [docs/research/D04_FORMAL_SPECIFICATION.md:175–175] Statistics Pending; [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | PROPOSED_EXTENSION |
| X18 | "Preliminary P4.5-C simulation used 4000 replicates … code and outputs must be recovered/reproduced before formal reliance." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–157] | M-08 | INSUFFICIENT_EVIDENCE |
| X19 | "Zero violations independent Bernoulli upper bound 1−α^(1/n), n=180 gives 1.65% at .05 only under independence." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] | [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X20 | "NI optional for replacement, H0 Δ≤−δ, H1 Δ>−δ" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | Research hypothesis H1 [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | TERMINOLOGY_OR_VERSION_CONFLICT |
| X21 | MCB02 "Propose construction-disjoint within supported families; D04 family-disjoint differs. … Formal approval pending." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:281–287] | as X07 | FORMAL_AMENDMENT_REQUIRED (as asserted); SOURCE_AUTHORITY_UNCLEAR |
| X22 | MCB23 "24–30 groups pilot versus original 18 development groups; … Disposition: Unresolved." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455] | as X16 | CONFLICTING_REQUIREMENTS |
| X23 | APR01–APR12, all "PENDING" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:573–597] | — | SOURCE_AUTHORITY_UNCLEAR (pending approvals, not approvals) |
| X24 | "The source readiness register remains authoritative." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:9–9] | [docs/implementation/PASS_4_READINESS_REGISTER.md:1–11] | ALIGNED_WITH_EXISTING_SPECIFICATION |
| X25 | AM04 "Source status" lines for 27 IDs | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:21–289] | [docs/implementation/PASS_4_READINESS_REGISTER.md:15–53] | ALIGNED (all 27 match; LM-BIND, LK10 and SPATA carry added qualifying words, not status changes) |
| X26 | PART: "Explicit D04 family-disjoint vs A004 construction-disjoint approval" | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167] | A004 uses "leakage-control partition" and `template_group_id`; "construction" does not occur in DS-08 [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153] | TERMINOLOGY_OR_VERSION_CONFLICT |
| X27 | "P4.6-A … P4.6-F" sequencing | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:355–365] | B6 C0–C6 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–30]; current work "P4.6-C0.1" | TERMINOLOGY_OR_VERSION_CONFLICT; OUTSIDE_CURRENT_SCOPE |
| X28 | "Pass 5: independent evaluation of approved static, deterministic and hybrid comparisons." | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387] | [IMPLEMENTATION_PLAN.md:50–50] "Authorized smoke evaluation and readiness decision" | TERMINOLOGY_OR_VERSION_CONFLICT |

---

## 11. Partitioning authority inspection (AD-03)

| # | Question | Evidence | Finding (class) |
|---|---|---|---|
| 1 | Original family-disjoint requirement | "Use scenario-family-disjoint development, calibration and held-out test partitions; related variants and repeated runs remain together." [docs/research/D04_FORMAL_SPECIFICATION.md:135–135]. D04 also defines "an independently recorded scenario family g_i" per case [docs/research/D04_FORMAL_SPECIFICATION.md:27–27]. | VERIFIED_NORMATIVE_TEXT. D04 uses "scenario family" both as a per-case grouping (g_i) and in §11. CF01 recorded this ambiguity [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:26–26]. |
| 2 | What A004 permits | "A broad S01–S12 family may appear across partitions." Related templates, parents, paraphrases, reorderings and variants stay together; connected components [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153]. | DOCUMENT_RECORDED_APPROVAL (A004 basis [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:5–7]) |
| 3 | Whether A004 changes D04 | A004 does not state that it amends D04. **A001/DR-001** does: "Dataset partitioning (amends D04 §11)", with the same permissive rule [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35], while declaring that it amends "implementation interpretation, not their text" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:9–9]. DR26: "CF01 … resolved by A001" [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:44–44]. D05.2 already permitted cross-split categories [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25]. | CONFLICTING_REQUIREMENTS at text level (D04 text unchanged), with a DOCUMENT_RECORDED_APPROVAL of an interpretation-level amendment. Whether that suffices is undecided (RQ-01). |
| 4 | Construction-disjoint proposal | RD-01 "Construction-disjoint evaluation within scenario families; whole leakage components; D04 amendment required" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–13]; AM01, AM02, AM03 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:281–287] | PROPOSED_REQUIREMENT. The term is not used in D04, D05, A001 or A004 (text search, DERIVED_INTERPRETATION). Relation to `template_group_id` is unconfirmed (TPL-GRP [docs/implementation/PASS_4_READINESS_REGISTER.md:28–28]). |
| 5 | Unseen-family vs unseen-construction generalization | A001: family-disjoint is "a separate optional experiment, to be specified in D05 Pass 4" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:32–32]. AM01: "Entirely unseen-family transfer is separate" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195]. | ALIGNED in substance (both make family transfer separate). The D05 Pass 4 specification of the optional experiment is ORIGINAL_SOURCE_NOT_LOCATED. |
| 6 | Pilot status | No pilot generated [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:155–166]. RD-02: separate A01-SYN-PILOT of 24–30 groups [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:14–14]. MCB23 unresolved [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455]. PILOT-DEP and PILOT-AUD open [docs/implementation/PASS_4_READINESS_REGISTER.md:33–34]. | PROPOSED_REQUIREMENT; CONFLICTING_REQUIREMENTS (NC-04) |
| 7 | Amendment requirements | B1: "D04: construction-disjoint partitioning … not approved amendments" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:32–32]. M-09: no D04 amendment record located. AM04 PART closure evidence requires explicit approval [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167]. | ORIGINAL_SOURCE_NOT_LOCATED (no D04 amendment record exists) |
| 8 | Unresolved | (a) whether A001/DR-001 already reconciles D04 §11; (b) whether "construction" = `template_group_id` or a new lineage unit (B4 GENERATION-MANIFEST-2.0, M-21); (c) grouped stratification not implemented (A005 §6C [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:94–94]); (d) group counts and allocations unapproved (POP, PART) | Open; no counts produced here |

---

## 12. Research decision and identifier inspection

| Identifier family | Where defined | Count | Status evidence |
|---|---|---|---|
| DR01–DR16 | `DECISION_REGISTER.md` V1.0 | 16 | Byte-identical V1.0 (DR17) [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:3–3] |
| DR17–DR117 | `DECISION_REGISTER_AMENDMENTS.md` | 101 | Append-only; "Proposed" awaits approval [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:3–3] |
| CF01–CF06 | P3.0 conflicts | 6 | "recorded, NOT resolved" at P3.0 [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:20–22]; CF01/02/03/06 resolved by A001 (DR26); CF04 resolved by A006 [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:44–44] |
| A001/DR-001…006 | A001 | 6 | Cited as `A001/DR-00x` to avoid collision [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:10–10] |
| **RD-01, RD-02 (P3.1)** | BLOCKERS [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:52–53]; DR27/DR28 [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:45–46] | 2 | RESOLVED via A002/A003 [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:62–63] (VERIFIED_HISTORICAL_DECISION) |
| **RD-01–RD-16 (P4.6)** | B1 digest [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–28]; recovery [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:11–26] | 16 | "approved for planning only" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9]: digest assertion; original text NOT RECOVERED [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–3] (UNVERIFIED as approval) |
| PA01–PA14 | B1 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:32–32] | 14 | "not approved amendments" |
| MCA01–MCA30, MCB01–MCB33, APR01–APR12 | AM03 | 75 | Draft register; APRs PENDING |
| CR01–CR12, BL01–BL16, STOP01–STOP10 | B6 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–35] | 38 | "All open in this review" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:21–21] |

**Collision (confirmed).** RD-01 and RD-02 denote different decisions in P3.1 (semantic scope; composed contract file) and in P4.6 (construction-disjoint evaluation; separate pilot). The recovery record proposes "P4.6-RD-nn" aliases "only, not approved renaming" and keeps P3.1 RD-01/RD-02 and DR27/DR28 unchanged [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28]. This report uses "P4.6 RD-nn" descriptively, without adopting the alias.

---

## 13. RD-01–RD-16 traceability matrix

"Approval evidence" for every row is the same: the digest assertion [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9] and the recovered summary [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:6–6]. The original wording is not recovered (AD-16, M-17).

| P4.6 decision | Existing source requirement | Related historical decision | Alignment status | Required amendment | Remaining dependency |
|---|---|---|---|---|---|
| RD-01 construction-disjoint | D04 §11 family-disjoint [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | A001/DR-001; A004/DS-08; CF01 | Partially aligned with A001 (families cross); CONFLICTING with D04 text | D04 amendment asserted by B1; adequacy of A001 undecided | RQ-01; TPL-GRP; PART |
| RD-02 separate pilot, 24–30 groups | D04 "roughly 100 scenarios" exploratory [docs/research/D04_FORMAL_SPECIFICATION.md:137–137]; D05.2 360 target [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | A004/DS-09 no pilot | PROPOSED_EXTENSION; conflicts with Design A allocation (MCB23) | AM02 or D05 population amendment | POP; PILOT-DEP; PILOT-AUD |
| RD-03 construction diversity | D05.2 parent group, independent parents "where possible" [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] | A005 §6B template independence [docs/implementation/amendments/AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md:93–93] | ALIGNED with A005 finding | None until counts are fixed | TPL-GRP |
| RD-04 S-variants, CPLX, EN/MS 50:50 | D05.1 Malay/English preferences [docs/research/D05_PASS_1_ADVISORY_TASK.md:6–6]; no ratio in D04/D05 | A010 §6 label rule [docs/implementation/amendments/AMENDMENT_010_P4_1_R1_CORRECTIONS.md:119–129] | PROPOSED_EXTENSION (ratio is new) | Population specification | S02-S03; CPLX; POP |
| RD-05 simulated vs delivery clock; PILOT-DEP | D04 Def 5 expiry [docs/research/D04_FORMAL_SPECIFICATION.md:57–57] | A008 §2 SYN-EXPIRY/1, future dataset constraint [docs/implementation/amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md:84–101] | ALIGNED with A008 | None located | PILOT-DEP |
| RD-06 Qwen3 0.6/1.7/4/8B | D04 M1~0.5B, M2~1.5B, M3~3B, M4~7–8B "provisional capacity bands, not model choices" [docs/research/D04_FORMAL_SPECIFICATION.md:139–139] | none | PROPOSED_EXTENSION; M3 4B vs "~3B" (DERIVED_INTERPRETATION, NC-05) | Model register decision | MODEL; BACKEND; HW |
| RD-07 inference settings | D04 κ [docs/research/D04_FORMAL_SPECIFICATION.md:103–103] | none | PROPOSED_EXTENSION | Protocol decision | INF; CTX |
| RD-08 dependency and integrity | P37-D4 INPUT-INTEGRITY [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | A009 manifests | ALIGNED | None | INPUT-INTEGRITY |
| RD-09 warm reset | P37-D5 [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | — | ALIGNED | None | WARM-WORKER |
| RD-10 full public-pipeline isolation | P37-D2 [docs/implementation/PASS_4_READINESS_REGISTER.md:47–47] | A009 A9-01/02 | ALIGNED | None | UR05 |
| RD-11 defer thresholds | D04 §14 "Pending" [docs/research/D04_FORMAL_SPECIFICATION.md:174–175] | — | ALIGNED | None | RES-THR; STAT |
| RD-12 LM-INTENT, OP06 only | OP06 candidate language role [docs/research/D05_PASS_1_ADVISORY_TASK.md:26–26] | A006 §10 "not T3" [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:170–170] | PROPOSED_EXTENSION | Baseline specification | BASE |
| RD-13 20 LM configurations + B0-F | D04 Z frozen before held-out [docs/research/D04_FORMAL_SPECIFICATION.md:103–103] | — | PROPOSED_EXTENSION | Configuration register | MODEL; INV |
| RD-14 separate C1 counterfactual | D05.2 CB_CAUTION diagnostic [docs/research/D05_PASS_2_DATASET_DESIGN.md:22–22] | A008 CFB-1.1 | ALIGNED (as separation) | Protocol unresolved [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:26–26] | P41-PROTO C1 item [docs/implementation/PASS_4_READINESS_REGISTER.md:69–69] |
| RD-15 neutral statistics, inference deferred | D04 §14 Statistics Pending | — | ALIGNED | AM02 §14 validation | STAT |
| RD-16 source recovery | AGENTS.md conflict rule [AGENTS.md:7–7] | — | ALIGNED (C0.1 is this work) | None | M-05 to M-10 |

---

## 14. Readiness authority and blocker crosswalk (AD-08)

"Recorded status" is quoted from `PASS_4_READINESS_REGISTER.md` and is **not changed**. The "Related B6 blocker" column is a proposed mapping (DERIVED_INTERPRETATION); B6 lists blockers by short name only [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:21–21].

| Readiness ID | Original source | Recorded status | Evidence referenced (register) | Related B6 blocker | Outstanding evidence (AM04 proposal) | Approval requirement |
|---|---|---|---|---|---|---|
| UR05 | [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15]; P37-D1/D2 | Infrastructure complete (solver, macOS) / **open** for transformation and verifier | Seatbelt audit | BL08, BL16 | Whole public-pipeline isolation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:21–29] | Researcher and technical review |
| LM-BIND | [docs/implementation/PASS_4_READINESS_REGISTER.md:16–16] | Infrastructure complete | BINDING-1.1, empty registry | BL07 | Approved manifest | Researcher approval of exact manifest (A9-04) |
| T0-SEM | [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17] | Independent review required | T0-SEM-1.0 | BL15 | 44 rule meanings reviewed [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:377–377] | Independent reviewer |
| UR10 | [docs/implementation/PASS_4_READINESS_REGISTER.md:18–18] | Independent review required | — | BL15 | Bilingual reason and rendering review | Independent reviewer |
| IND-REV | [docs/implementation/PASS_4_READINESS_REGISTER.md:19–19] | Independent review required | — | BL15 | Verifier, reference, scoring, CFB review | Independent reviewer |
| MODEL | [docs/implementation/PASS_4_READINESS_REGISTER.md:20–20] | Researcher decision required | register NOT_SELECTED | BL07 | Model and tokenizer artifacts | Researcher |
| BACKEND | [docs/implementation/PASS_4_READINESS_REGISTER.md:21–21] | Researcher decision required | — | BL08 | Backend verification | Researcher |
| HW | [docs/implementation/PASS_4_READINESS_REGISTER.md:22–22] | Researcher decision required | — | BL08 | Hardware profile | Researcher |
| EDGE | [docs/implementation/PASS_4_READINESS_REGISTER.md:23–23] | Researcher decision required | — | BL08 | Edge assumptions | Researcher |
| CTX | [docs/implementation/PASS_4_READINESS_REGISTER.md:24–24] | Experimental work required | — | BL08 | Real tokenizer and context | Authorization for characterization |
| INF | [docs/implementation/PASS_4_READINESS_REGISTER.md:25–25] | Researcher decision required | — | BL08 | Inference settings | Researcher |
| INV | [docs/implementation/PASS_4_READINESS_REGISTER.md:26–26] | Researcher decision required | A007-16 policies | BL09 | Invocation policy | Researcher |
| RES-THR | [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27] | Researcher decision required | — | BL12 | Thresholds | Researcher and supervisor |
| TPL-GRP | [docs/implementation/PASS_4_READINESS_REGISTER.md:28–28] | Researcher decision required | — | BL03 | Construction definition [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:157–157] | Researcher |
| PART | [docs/implementation/PASS_4_READINESS_REGISTER.md:29–29] | Experimental work required | smoke all SMOKE | BL02, BL04 | D04 vs A004 approval; allocations [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167] | Researcher (RQ-01) |
| POP | [docs/implementation/PASS_4_READINESS_REGISTER.md:30–30] | Researcher decision required | — | BL04 | Target population and size [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:177–177] | Researcher and statistical review |
| S02-S03 | [docs/implementation/PASS_4_READINESS_REGISTER.md:31–31] | Researcher decision required | A005 NQ-6 | BL05 | Variants S02a/b, S03a/b | Researcher |
| CPLX | [docs/implementation/PASS_4_READINESS_REGISTER.md:32–32] | Researcher decision required | NQ-5 | BL05 | Complexity variables | Researcher |
| PILOT-DEP | [docs/implementation/PASS_4_READINESS_REGISTER.md:33–33] | Researcher decision required | A008 §2 | BL06 | Departure constraint | Researcher |
| PILOT-AUD | [docs/implementation/PASS_4_READINESS_REGISTER.md:34–34] | Blocked (no pilot) | DELIVERY-AUDIT-1.0 | BL04 | Rerun on pilot | Depends on pilot |
| STAT | [docs/implementation/PASS_4_READINESS_REGISTER.md:35–35] | Researcher decision required | — | BL14 | Validated methods (AM02 §14) | Researcher and statistical reviewer |
| BASE | [docs/implementation/PASS_4_READINESS_REGISTER.md:36–36] | Researcher decision required | B0 0.2.0 only | BL09 | B0-F, LM-INTENT [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:237–237] | Researcher |
| LK10 | [docs/implementation/PASS_4_READINESS_REGISTER.md:37–37] | Blocked (no held-out split) | skipped test "UNTESTED" | BL04 | Genuine held-out control | Depends on split |
| SPATA | [docs/implementation/PASS_4_READINESS_REGISTER.md:38–38] | Not applicable to P3 | — | BL16 | D06 evidence, AG01–AG10 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:257–257] | Researcher and supervisor |
| INPUT-INTEGRITY | P37-D4 [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | Experimental work required | manifest infrastructure | BL01, BL08 | Actual-input hashing [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:267–267] | Authorization |
| WARM-WORKER | P37-D5 [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | Experimental work required | cold measurements | BL11 | Reset, isolation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:277–277] | Authorization |
| REPRO-STALL | P37-D8 [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53] | open observation | P3.7 §3 | — | Recorded disposition [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:287–287] | Researcher disposition |
| R1-RUNREC | [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | New (Pass 4 requirement) | RUN-1.0 literals | BL10 | Versioned run record | Researcher (version) |
| P41-* corrections | [docs/implementation/PASS_4_READINESS_REGISTER.md:79–87] | Corrected (versioned) / clarified / deferred | A010 | BL15 | Human review of 0.2 and 1.1 texts | Independent review |

**Development completion vs scientific readiness.** The register's "Infrastructure complete" is defined as "software exists and is tested; it is not scientifically validated" [docs/implementation/PASS_4_READINESS_REGISTER.md:3–5]. No row is scientifically ready. P2-A changes no status.

---

## 15. Phase naming and authorization reconciliation (AD-09)

| Name | Original meaning | Proposed meaning(s) | Authority | Ambiguity | Naming alternatives (not adopted) |
|---|---|---|---|---|---|
| D05 Pass 4 | "Researcher freezes model/hardware, cost/quality thresholds, statistical design, actual split counts" [IMPLEMENTATION_PLAN.md:49–49] | P4.1–P4.5 audits and planning; P4.6 integration | IMPLEMENTATION_PLAN (original); A010 basis cites "D05 Pass 4.1" | Pass 4 sub-phases undefined in the original plan | "Pass 4 (freeze)" vs "Pass 4.x (preparation)" |
| D05 Pass 5 | "Authorized smoke evaluation and readiness decision" [IMPLEMENTATION_PLAN.md:50–50] | "independent evaluation of approved static, deterministic and hybrid comparisons" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387] | Original vs draft | **Conflict**: smoke-and-readiness vs primary evaluation | "Pass 5 smoke/readiness" vs "primary evaluation" |
| P4.6-A…F | — | A read-only audit; B integration plan; C bounded technical characterization; D dataset and statistical feasibility; E independent review; F scientific freeze [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:355–365] | AM04 draft | "P4.6-C" collides with B6 "P4.6-C0…C6" | e.g. "P4.6-TC" for technical characterization |
| C0–C6, C0.1–C0.7 | — | C0 source reconciliation and contract freeze; C1 integrity; C2 model and runtime; C3 computational contracts; C4 Generator 2.0; C5 statistics; C6 integrated verification [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–30] | B6 draft; current work runs under researcher authorizations | Collides with AM04 P4.6-C and with governance configurations C0–C3 [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5] | Prefix work packages, e.g. "WP-C1" |
| C1 | Governance configuration C1 (FULL in SAFE/CAUTION) [docs/research/D05_PASS_2_DATASET_DESIGN.md:5–5] | C1 integrity work package; C1 counterfactual study [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–29] | D05 (original); B6 (proposal) | Three meanings | Qualify each: "C1-policy", "C1-integrity", "C1-counterfactual" |
| D06 | "will report results and revise/go/no-go" [docs/research/D04_FORMAL_SPECIFICATION.md:185–185] | Outcome categories [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387] | D04 | Aligned | — |
| D07 / SPATA | "conditional" [docs/research/D04_FORMAL_SPECIFICATION.md:185–185]; "NO-GO for a separate SPATA algorithm if …" [docs/research/D04_FORMAL_SPECIFICATION.md:183–183] | AG01–AG10 gates [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:389–389] | D04 | Aligned (conditional) | — |

**Distinctions preserved as separate activities (none merged or renamed):**
- source reconciliation (C0 / C0.1, this work);
- infrastructure implementation (P3.x; B6 C1–C6);
- disposable characterization (AM04 P4.6-C; "not independently reviewed semantic performance estimates" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:359–359]);
- reviewed pilot (AM04 P4.6-D);
- method validation (AM02 §14; STAT);
- final freeze (AM04 P4.6-F; §8 checklist [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:381–383]);
- primary authorization ("Pass 5 only after explicit researcher approval" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:365–365]);
- conditional adaptive development (D07).

---

## 16. H1–H6 and research claim boundaries

### 16.1 Hypotheses

| Hypothesis | Original statement (D04) | Proposed operationalization | Required evidence | Existing evidence category | Unsupported claims |
|---|---|---|---|---|---|
| H1 / RQ1 | "a candidate F satisfies P1–P3 and reduces at least one prespecified residual complexity dimension without violating required utility" [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | "H1 exact preservation audit" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | Exact enumeration on declared domain; counterexample search | Development tests (T2/T3 preservation on smoke and fixtures; A006 §11, A010 v0.2) | "Finite testing does not prove all-domain preservation" [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] |
| H2 / RQ2 | "a preserving representation yields a lower least-cost sufficient tested configuration than T0/T1 under matched requirements" [docs/research/D04_FORMAL_SPECIFICATION.md:145–145] | "absolute sufficient frontier and meaningful resource advantage" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | ΔC_min>0 fixed before testing; thresholds; real models | None (no models, no thresholds) | Any cost-reduction or sufficiency claim |
| H3 / RQ2 | "reference dependency depth and constraint interactions explain held-out performance variation beyond input length" [docs/research/D04_FORMAL_SPECIFICATION.md:147–147] | "incremental structural prediction" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] | Held-out data; identifiable predictors (AM01 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:141–141]) | None | Causal or internal-reasoning claims |
| H4 / RQ2 | "representation effects persist when model weights, candidate generation budget, verifier and stopping policy are held fixed" [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] | Paired representation differences and interaction I [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:107–107] | Matched controls with real solvers | None | "causal component isolation" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:107–107] |
| H5 / RQ3 | "a distinct joint method improves on existing abstraction + routing and finite-grid selection … Not tested or assumed in D04" [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] | "H5 deferred" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | D06 evidence and D07 gates | None | Any SPATA or adaptive advantage |
| H6 / RQ3 | "a meaningful residual language task yields useful quality/availability beyond a deployable deterministic parser/ranker/template under acceptable cost" [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] | "H6 B0 and LM-INTENT residual value" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | Real LM runs vs B0 under matched cost | B0 deterministic baseline exists (development) | "not established merely because a model outputs more fluent text" [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] |

### 16.2 Claim boundaries (source-backed)

| Boundary | Permitted scope | Locator |
|---|---|---|
| Contract-relative compliance | Satisfaction of the specified contract only | [docs/research/D04_FORMAL_SPECIFICATION.md:63–65] |
| Conditional safety | Requires V=valid, X≠∅, x_true∈X, contract valid for θ | [docs/research/D04_FORMAL_SPECIFICATION.md:63–63] |
| Physical maritime safety | Not established; no accident probabilities or safe wave heights | [docs/research/D04_FORMAL_SPECIFICATION.md:11–11] [docs/research/D04_FORMAL_SPECIFICATION.md:65–65] |
| Artificial utility | Weights, anchors and thresholds artificial | [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17] [docs/research/D05_PASS_3_IMPLEMENTATION.md:10–10] |
| Synthetic populations | Synthetic oracle cannot validate real safety; claims restricted | [docs/research/D04_FORMAL_SPECIFICATION.md:123–123] |
| Finite candidates | Plans supplied; no invented routes (A3) | [docs/research/D04_FORMAL_SPECIFICATION.md:17–17] [docs/research/D04_FORMAL_SPECIFICATION.md:155–155] |
| Single-request interpretation | Bounded single-request; clarification usefulness not measured | [docs/research/D04_FORMAL_SPECIFICATION.md:11–11]; P41-CLARIFY [docs/implementation/PASS_4_READINESS_REGISTER.md:86–86] |
| Property preservation | Formal properties per case; finite tests | [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] |
| External operation assignment | Task graph is external, not chain of thought | [docs/research/D04_FORMAL_SPECIFICATION.md:93–93] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:139–139] |
| Computational sufficiency | Least-cost among tested configurations only | [docs/research/D04_FORMAL_SPECIFICATION.md:111–111] |
| Resource feasibility | Observed vs statistically supported; missing measurements → not certified | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] |
| Statistical inference | ≈100-scenario pilot exploratory; seeds are not independent scenarios | [docs/research/D04_FORMAL_SPECIFICATION.md:135–137] |
| Generalization | Corpus-level only for curated cases; unseen-family transfer separate | [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195] |
| Model family and hardware | Bands provisional; field devices need direct evaluation | [docs/research/D04_FORMAL_SPECIFICATION.md:139–139] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:333–333] |
| Conditional adaptive architecture | D07 conditional; no novelty claim | [docs/research/D04_FORMAL_SPECIFICATION.md:181–185] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:313–313] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:335–335] |

**Development tests are not scientific confirmation** [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:209–209] [docs/implementation/amendments/AMENDMENT_009_INTEGRATION_AND_REPRODUCIBILITY_PROTOCOL.md:65–71]. This report claims no novelty. Nothing here assumes SPATA will be implemented.

---

## 17. Unresolved normative conflicts

| ID | Conflict | Evidence | Class | Needed by |
|---|---|---|---|---|
| NC-01 | Partition authority: D04 text (family-disjoint) vs A001/DR-001 interpretation amendment (approved) vs P4.6 RD-01 / AM claim that a D04 amendment is still required. The AM sources do not cite A001/DR-001 or CF01. | [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35] [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:26–26] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–13] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195] | CONFLICTING_REQUIREMENTS | C0.2 |
| NC-02 | RD-01/RD-02 identifier collision (P3.1 vs P4.6) | [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:52–53] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–14] [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28] | CONFLICTING_REQUIREMENTS (identifiers) | C0.2 |
| NC-03 | P4.6 RD-01–RD-16 approval asserted only in a digest and a recovered summary | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9] [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–6] | ORIGINAL_SOURCE_NOT_LOCATED | C0.2 (AD-16) |
| NC-04 | Pilot and population: D04 ≈100 exploratory; D05.2 360 (108/72/180); Design A 60 groups (18/12/30); RD-02 pilot 24–30 groups; MCB23 unresolved | [docs/research/D04_FORMAL_SPECIFICATION.md:137–137] [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:149–151] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455] | CONFLICTING_REQUIREMENTS | C0.5 |
| NC-05 | Model bands: D04 M3 "~3B" vs RD-06 Qwen3 4B (M1 0.6B vs ~0.5B; M2 1.7B vs ~1.5B) | [docs/research/D04_FORMAL_SPECIFICATION.md:139–139] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:18–18] | DERIVED_INTERPRETATION (bands provisional) | C0.4 |
| NC-06 | Phase names: Pass 5 meaning; P4.6-C vs C0–C6; C1 triple meaning | [IMPLEMENTATION_PLAN.md:50–50] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:359–359] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387] [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–30] | TERMINOLOGY | C0.2 |
| NC-07 | T3 definition: D04 delegation **or** abstraction vs A006 static delegation only; LM-INTENT vs T3 | [docs/research/D04_FORMAL_SPECIFICATION.md:99–99] [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:29–29] [docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md:170–170] | CONFLICTING_REQUIREMENTS (CF04 resolved operationally; D04 text unchanged) | C0.4 |
| NC-08 | Statistical "H0/H1" notation collides with research H1 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | TERMINOLOGY | C0.6 |
| NC-09 | "A004 construction-disjoint" attribution: the term is absent from A004 | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167] [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153] | TERMINOLOGY / SOURCE_AUTHORITY_UNCLEAR | C0.2 |
| NC-10 | Family-disjoint optional experiment "to be specified in D05 Pass 4": no such specification located | [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:32–32] | ORIGINAL_SOURCE_NOT_LOCATED | C0.2 / C0.5 |
| NC-11 | Useful-set symbol: D04 C_use, D05 Y, AM01 G_use (G is also the gate state) | [docs/research/D04_FORMAL_SPECIFICATION.md:75–75] [docs/research/D05_PASS_1_ADVISORY_TASK.md:17–17] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:101–101] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:111–111] | TERMINOLOGY (AM03 MCA02 proposes qualification [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:39–45]) | C0.3 |
| NC-12 | Statistics: D04 Hoeffding/δ/K and paired cluster-aware intervals; D05 "Power/paired effect planning in Pass 4"; AM02 NI and bootstrap candidates with reported Hoeffding power 0 (P4.5-C code not recovered) | [docs/research/D04_FORMAL_SPECIFICATION.md:135–137] [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25] [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:153–157] | PROPOSED_REQUIREMENT vs unvalidated evidence | C0.6 |

---

## 18. Requirements for P2-B–P2-E (not executed)

### P2-B — Interfaces and integrity

- **Sources:**
  - A007 §3;
  - A009 §§2–4;
  - A010 §§11–13;
  - `EXPERIMENT_MANIFEST_SPECIFICATION.md`, `LM_BINDING_SPECIFICATION.md`, `RUNTIME_ISOLATION_PROTOCOL.md`;
  - B2 digest lines 13–20;
  - readiness rows UR05, LM-BIND, INPUT-INTEGRITY and R1-RUNREC.
- **Targets:**
  - `verification/records.py` (RUN-1.0);
  - `verification/execution.py` (RUN-1.1, BINDING-1.0);
  - `experiments/lm_binding.py` (BINDING-1.1, MODEL-APPROVAL-1.0);
  - `prompting.py` default `OUTPUT-INSTR-1.0` vs 1.1;
  - the manifest builders.
- **Discrepancies:**
  - version numbering: proposed RUN-1.2 and BINDING-1.2 vs existing RUN-1.1 and BINDING-1.1 (M-19, M-20);
  - INPUT-MANIFEST-1.0 is absent (M-18);
  - R1-RUNREC.
- **Depends on:** RQ-08 (run-record version) and RQ-03 (identifier convention).
- **Answerable:**
  - which contracts carry which version literals;
  - where actual-input hashing is missing.
- **Not yet answerable:** the final RUN and BINDING version semantics, which need researcher approval.

### P2-C — Computational and runtime

- **Sources:**
  - D04 Def 9/10, §11 bands;
  - A006 §§10, 13;
  - A008 §4;
  - A009 A9-01–A9-05;
  - `DELEGATION_OPERATION_REGISTER.md`;
  - B3 digest lines 13–23;
  - AM02 §3 (line 67);
  - readiness rows MODEL, BACKEND, HW, EDGE, CTX, INF, INV, WARM-WORKER and BASE.
- **Targets:**
  - `configs/models/model_register_v0_1.json` (bands `NOT_SELECTED_PASS_4`);
  - `tests/unit/test_dependency_policy.py:24`, which forbids mlx and mlx-lm, against the AM02 MLX-LM candidate;
  - the worker protocol;
  - the allocation table in DELEGATION_OPERATION_REGISTER lines 25–31 against RD-12 (LM-INTENT, OP06 only).
- **Discrepancies:** NC-05, NC-07, and the dependency-policy vs backend-proposal mismatch.
- **Answerable:** current operation allocation, and the adapter and worker interfaces.
- **Not yet answerable:** model, backend and inference selection (RQ-06 and RQ-07).

### P2-D — Generator and lineage

- **Sources:**
  - D05.2 §§Dataset, Complexity, Splits;
  - A004 DS-03, DS-06 and DS-08;
  - A005 §6;
  - A008 §2(3);
  - A010 §6;
  - `SCENARIO_COMPATIBILITY_MATRIX.md`;
  - B4 digest lines 9–26;
  - readiness rows TPL-GRP, PART, POP, S02-S03, CPLX, PILOT-DEP, PILOT-AUD and LK10.
- **Targets:**
  - `generators/synthetic.py:581` (one template group per family);
  - `synthetic.py:432` (uniform en/ms/mixed vs RD-04 50:50);
  - `generators/splitting.py:25–100` (union-find, no stratification);
  - the smoke_v1 manifest (35 cases).
- **Discrepancies:** NC-01, NC-04, NC-09, NC-10, and the language ratio.
- **Answerable:** what the lineage edges and the grouping hierarchy are in code.
- **Not yet answerable:** the definition of "construction", group counts and the allocation (RQ-01, RQ-02, RQ-04).

### P2-E — Evaluation, resources and statistics

- **Sources:**
  - D04 §§9–11;
  - D05.2 splits and size;
  - D05.3 MET01–18;
  - A007-12/14/15;
  - A010 §§3–4;
  - `METRIC_REGISTER.md`, `RESOURCE_MEASUREMENT_PROTOCOL.md`;
  - AM02 §§12–15;
  - B5 digest;
  - R1_C P4.5-C reported evidence;
  - readiness rows STAT, RES-THR and REPRO-STALL.
- **Targets:**
  - the metric implementations (exact rationals, denominators);
  - memory and energy `NOT_MEASURED`;
  - the grouped aggregation;
  - the absence of inferential procedures.
- **Discrepancies:** NC-08, NC-12, and the P4.5-C code not recovered (M-08).
- **Answerable:** which endpoints exist and their populations.
- **Not yet answerable:** the validity of the statistical methods and the thresholds (RQ-09, RQ-10).

---

## 19. Missing-source dependencies

| Missing item | Needed for | ID | Class |
|---|---|---|---|
| Original researcher messages authorizing A001–A010 | Independent approval evidence | M-28 | ORIGINAL_SOURCE_NOT_LOCATED |
| Verbatim P4.6 RD-01–RD-16 approval | RD authority (AD-16) | M-17 | ORIGINAL_SOURCE_NOT_LOCATED |
| D04 amendment records | Partition (NC-01) | M-09 | ORIGINAL_SOURCE_NOT_LOCATED |
| AM02 amendment records (MD06-B1) | Protocol changes | M-10 | ORIGINAL_SOURCE_NOT_LOCATED |
| MD02, MD03, MD06 records | AM provenance | M-05 | Partial |
| P4.2, P4.4 and P4.5 planning artifacts; P4.5-C code, seeds and outputs | STAT, design provenance | M-06–M-08 | Partial / digest |
| D05 Pass 4 specification of the optional family-disjoint experiment | NC-10 | — (newly noted) | ORIGINAL_SOURCE_NOT_LOCATED |
| B1–B6 full conversation text | Design detail | M-11–M-16 | Digest only |
| INPUT-MANIFEST, RUN-1.2, BINDING-1.2, GENERATION-MANIFEST-2.0, LM-INTENT, B0-F specifications | P2-B to P2-D | M-18–M-23 | Digest only |
| Qwen3 manifests; MLX backend | P2-C | M-24, M-25 | Proposal only |

---

## 20. Researcher decision requirements

These requirements are separate from the audit findings. None is decided here.

| ID | Decision | Related | Phase |
|---|---|---|---|
| RQ-01 | Does A001/DR-001 already reconcile D04 §11, or is a formal D04 text-level amendment required? | NC-01, RD-01, PART, APR02 | C0.2 |
| RQ-02 | Define "construction" and relate it to `template_group_id` and `parent_group_id` | NC-09, TPL-GRP, RD-03 | C0.2 / C0.5 |
| RQ-03 | Identifier convention for P4.6 RD-nn (adopt, reject or modify the aliases) | NC-02 | C0.2 |
| RQ-04 | Confirm or reject the RD-01–RD-16 planning approval (AD-16) | NC-03 | C0.2 |
| RQ-05 | Pilot design: RD-02 separate pilot vs Design A allocation | NC-04, MCB23, POP | C0.5 |
| RQ-06 | Model selection and band mapping | NC-05, MODEL | C0.4 |
| RQ-07 | Backend and inference settings (including the dependency-policy conflict) | BACKEND, INF | C0.4 |
| RQ-08 | Run-record and binding version scheme | R1-RUNREC | C0.3 |
| RQ-09 | Statistical methods and validation criteria | NC-12, STAT | C0.6 |
| RQ-10 | Resource and quality thresholds | RES-THR, APR09 | C0.6 |
| RQ-11 | Phase naming scheme (Pass 5; P4.6-C vs C0–C6; C1) | NC-06 | C0.2 |
| RQ-12 | T3 scope vs D04 "or abstraction"; LM-INTENT status as a baseline | NC-07, BASE | C0.4 |
| RQ-13 | Language composition (RD-04 50:50) | RD-04, POP | C0.5 |
| RQ-14 | Whether to specify the family-disjoint optional experiment | NC-10 | C0.5 |
| RQ-15 | Notation qualifications (C_use, Y, G_use; H0/H1) | NC-08, NC-11 | C0.3 |
| RQ-16 | AD-14 and AD-15 administrative clarifications (apply or not) | R1-D | C0.2 |
| RQ-17 | REPRO-STALL disposition | P37-D8 | C0.7 |
| RQ-18 | Independent reviewer appointments (T0-SEM, UR10, IND-REV, statistical) | AM04 §7 | C0.7 |

---

## 21. Acceptance criteria assessment

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| NA-AC01 | Repository state recorded | PASS | §3.1 |
| NA-AC02 | Registered-source integrity verified | PASS | §3.2: 23/6/10/3/4 and 28/28 OK |
| NA-AC03 | R1-D acceptance persisted | PASS | §4; acceptance record created; R1-D unmodified |
| NA-AC04 | Original normative source inventory established | PASS | §5 (46 sources) |
| NA-AC05 | Source authority and applicability distinguished | PASS | §6; no hierarchy invented |
| NA-AC06 | Formal mathematical requirements recovered | PASS | §7 F1–F30 with D04 locators |
| NA-AC07 | General and operational formulations distinguished | PASS | §7 columns; §7.1 |
| NA-AC08 | D05 operational requirements identified | PASS | §8 |
| NA-AC09 | A001–A010 amendment relationships inspected | PASS (scope limitation) | §9 AR-01–AR-20. A002, A003 and A007 inspected at status, basis and relationship-bearing sections, not clause by clause (§22) |
| NA-AC10 | Academic proposals distinguished from approved requirements | PASS | §10 classifications; §6 |
| NA-AC11 | Partitioning conflict evidenced | PASS | §11; NC-01 |
| NA-AC12 | Historical decision identifier collision evidenced | PASS | §12 |
| NA-AC13 | P4.6 decision traceability established within available evidence | PASS (scope limitation) | §13. Approval evidence limited to the digest and recovery summary |
| NA-AC14 | Missing approval evidence explicitly retained | PASS | §§13, 19; NC-03 |
| NA-AC15 | Existing readiness statuses preserved | PASS | §14 quotes; register unmodified (§23) |
| NA-AC16 | Proposed blocker crosswalk established | PASS | §14 B6 column, labelled as proposal |
| NA-AC17 | Phase naming conflicts identified | PASS | §15; NC-06 |
| NA-AC18 | H1–H6 claim boundaries recovered | PASS | §16 |
| NA-AC19 | Conditional SPATA authorization preserved | PASS | §§15–16; F30 |
| NA-AC20 | Subsequent technical inspection requirements identified | PASS | §18 |
| NA-AC21 | Missing-source dependencies documented | PASS | §19 |
| NA-AC22 | Researcher decision requirements separated from audit findings | PASS | §20 separate from §17 |
| NA-AC23 | No unauthorized repository changes | PASS | §23 |
| NA-AC24 | Complete Markdown inspection report created | PASS | This file, §§1–24 |

**Totals:** 24 PASS (two with recorded scope limitations), 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE.

---

## 22. Audit limitations

1. **Read depth.**
   - D04 and D05 were read in full.
   - A001–A010 were read at the cited sections, and not every clause of A002, A003 and A007 was read.
   - D01–D03 were read at header level only. They are preserved evidence records, not requirement sources [AGENTS.md:7–7].
2. **Repository approval records are not independent evidence.**
   - Approval evidence for A001–A010 is the amendments' own recorded statements (DOCUMENT_RECORDED_APPROVAL).
   - The original messages are not archived (M-28).
3. **No code was inspected for behaviour.** Code paths in §18 come from earlier inventory records and are targets for P2-B to P2-E only.
4. **No tests were run, so development evidence is not re-confirmed.** Reported test counts (for example, AM01 line 325) are HISTORICALLY_REPORTED_EVIDENCE.
5. **The B6 blocker mapping in §14 is the inspector's proposal.**
6. **The "construction" term search** covered D04, D05 Pass 2, A001 and A004 only.
7. **The line-number locators** refer to the files as they stood at HEAD 4c58351, together with the registered snapshot hashes.
8. **Locator validation was mechanical, not semantic.**
   - All 299 unique locators were checked: each file exists and each range lies within the file.
   - Semantic correctness was spot-checked, and seven off-by-one or off-by-two locators were corrected before delivery.
   - The report was drafted with short path tokens, then expanded to full repository-relative paths by a substitution run on this new file only.

---

## 23. Final Git state and authorization compliance

Final verification was run after both P2-A files were created.

| Check | Result |
|---|---|
| 1. Both files exist | Yes: `P4_6_C0_1_R1_D_ACCEPTANCE.md` and `P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md` in `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/` |
| 2. Contents complete | Acceptance record §§1–7. This report §§1–24. 299 unique locators valid. |
| 3. Imported manifests unchanged | 23/23, 6/6, 10/10, 3/3 OK; registration 4/4 OK |
| 4. Root manifest unchanged | `MANIFEST.sha256` 28/28 OK; file SHA-256 prefix `36bfac8b772b9f1d` |
| 5. Git status inspected | Branch `main`; HEAD `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`; 22 ahead of `origin/main` |
| 6. Pre-existing vs new | 35 untracked = 33 pre-existing (29 external_sources, Pass 1 report, R1-D report, 2 P4.6-A reports) + **2 new** (the two P2-A files) |
| 7. No other changes | 0 tracked modified; 0 deleted; 0 status entries under `docs/implementation`, `docs/research/D0*`, `IMPLEMENTATION_PLAN.md`, `AGENTS.md`, `src`, `tests`, `schemas`, `configs` |
| 8. Nothing staged or committed | 0 staged; HEAD unchanged |
| 9. No tests run | None run; no simulation, inference, install or generation |

**Existing report hashes are unchanged:**
- Pass 1: `8778e12e6552cd8a`
- R1-D: `3bba541983aff3fe`
- P4.6-A: `e87d84b6229b35d0`
- P4.6-A-R1: `f9e8167078dde657`

**Files outside the repository:** one scratch list of locators (`<SCRATCH>/locs.txt`) was created and then superseded by an in-memory check. No repository file depends on it.

**Deviations:**
- The report was written with path tokens and expanded by `sed` on the new file only. The final content uses the required locator format.
- §23 was completed after the verification run.
- No deviation from the authorization scope.

---

## 24. Final P2-A disposition

**P2-A: COMPLETE — CONDITIONAL GO for researcher review.**

- The normative baseline is recovered with locators.
- The conflicts are evidenced, not resolved.
- There are 12 material conflicts and 18 researcher decisions.
- The disposition is conditional on researcher review of NC-01–NC-12 and RQ-01–RQ-18 in C0.2–C0.7.
- No readiness item is closed.
- No amendment is made.
- P2-B is **not** started and requires separate authorization.
