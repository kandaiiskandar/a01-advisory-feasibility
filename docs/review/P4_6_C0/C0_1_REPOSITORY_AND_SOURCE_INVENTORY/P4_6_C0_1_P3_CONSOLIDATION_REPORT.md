# P4.6-C0.1 Pass 3 — Cross-Module Consolidation and Research Decision Preparation

| Field | Value |
|---|---|
| Phase | P4.6-C0.1, Pass 3 (documentation-level consolidation only) |
| Date | 2026-12-17 |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Inputs | P1, R1-D (and its acceptance record), P2-A, P2-B, P2-C, P2-D and P2-E reports; registered sources under `docs/research/external_sources/P4_6_C0_R1/`; repository readiness register |
| Supplementary register | `P4_6_C0_1_P3_TRACEABILITY_INDEX.md` (same folder): one row per original identifier |
| Disposition | See §19 |

**Locator format.** `[repository-relative-path:start–end]`. Locators that point into earlier inspection reports cite the row that defines the identifier. Records from the working session (outside the repository) are cited as `<SESSION_TRANSCRIPT> record n`.

**What this document is not.**
- It resolves no discrepancy and approves no decision, endpoint, estimand, margin, threshold, sample size or hypothesis.
- It closes no readiness item.
- It does not edit any earlier report. Corrections to earlier inspection statements are recorded in §6.

---

## 1. Executive summary

**Coverage.**
- All 203 discrepancy, decision, missing-artifact, blocker and clarification identifiers defined in Pass 1, R1-D and P2-A–P2-E are mapped (§15). The supplementary index lists each one.
- The 203 identifiers are distributed as follows:
  - **Discrepancies, authority concerns and blockers (102):** AD 16, AC 13, PB 10, NC 12, ID 16, P2C-CD 10, P2D-GD 13, P2E-ED 12.
  - **Missing artifacts:** M 29.
  - **Researcher decisions (65):** RQ 18, RC 14, RC-C 12, P2D-DQ 13, P2E-SD 8.
  - **Clarifications:** RCL-P2E 7.
- The identifiers are mapped to:
  - 61 consolidated issues (CON-01–CON-61);
  - 7 reporting or inspection-statement records (REP-01–REP-07);
  - 71 consolidated decision requirements (DEC-01–DEC-71);
  - 10 packages (PK01–PK10).
- Separately mapped:
  - 37 readiness identifiers, from the repository register and AM04;
  - B6 BL01–BL16 and CR01–CR12.

**Overlaps.**
- Overlapping issues were merged only where they pose the same question. Original identifiers are preserved as aliases.
- §9 lists:
  - 20 genuine-duplicate groups;
  - 28 related clusters that keep separate decisions;
  - several issues deliberately kept independent despite surface similarity. Examples:
    - identity fields vs scheduling design;
    - reliability vs latency vs quality components of Definition 10;
    - partition authority vs the D04 §11 statistical-text amendment.

**Reporting reconciliation (§6).**
- **RCL-P2C-01:** reconciled to **7** limited PASS entries. The P2-C table labels seven. The totals line and the conversational summary said nine, and no rows support nine.
- **RCL-P2E-07:** reconciled to **70** semantic locator checks in P2-D (48 seeded random plus 22 targeted), from the session tool record. The P2-D report's "about 50" understates them.
- **RCL-P3-01:** the P2-E §18 statement that the +∞ and capped latency definitions "agree on whether p95 ≤ τ for τ = L_max" is **incorrect** and is corrected. Under the capped definition with τ = L_max, every observation is ≤ L_max, so the criterion is always met under complete measurement.

**Definitions 9–10 crosswalk (§11).**

| Mapping status | Count | Elements |
|---|---|---|
| VERIFIED | 3 | missed useful advice ↔ MET07; independent unsafe delivery ↔ MET03 (not applicable in SYN); fallback correctness ↔ MET08 |
| PROPOSED | 8 | |
| PARTIAL | 10 | |
| UNRESOLVED_CONFLICT | 4 | Q (continuous expectation over ξ vs binary MET05Cd); R_unsafe vs "zero observed delivered violations"; failure-aware latency; D04 §11 calibration bounds |
| NO_MAPPING | 4 | |

No mapping is approved.

**Roadmap (§14).**
- **Core studies:** H1 (preservation) and H2 (least-cost sufficiency) are treated as core.
- **Supporting hypotheses:**
  - H3, H4 and H6 are supporting.
  - H4 and H6 share core prerequisites (identity, scheduling, baselines).
  - H3 identifiability (CON-54) need not block H1 or H2.
  - H5 and D07 are conditional.
- **Decisions by evidence needed:**

  | Evidence needed | Decisions |
  |---|---|
  | Existing evidence only | 50 |
  | Further inspection | 4 |
  | Recovery of missing artifacts | 4 |
  | Methodological validation or experimental evidence | 13 |

- **Implementation blockers:** 43 decisions block subsequent implementation of the core studies. Eight decisions are permissible deferrals.

**Recommendation.** C0.1 is **ready for researcher acceptance as an inventory and consolidation phase** (§19), with the limitations in §17. Scientific readiness is NO-GO: no readiness item is closed, and confirmatory inference, sufficiency claims and B5/STAT implementation stay NO-GO.

---

## 2. Researcher acceptance, clarifications and authorization

**P2-E acceptance (verbatim):**

> "I accept the P4.6-C0.1-P2-E Evaluation, Resources and Statistics Inspection Report within its documented inspection scope, including its seven recorded acceptance-criterion limitations.
>
> This acceptance acknowledges the inspection findings. It does not resolve P2E-ED-01–12, approve P2E-SD-01–08, validate any statistical procedure, establish computational sufficiency or authorize implementation.
>
> The disposition remains CONDITIONAL GO for consolidation and NO-GO for confirmatory inference, sufficiency claims and B5/STAT implementation."

**Clarifications retained:**

| ID | Clarification (summary of the researcher's text) | Where applied |
|---|---|---|
| RCL-P3-01 | Under the capped definition with τ = L_max, p95 ≤ L_max always holds under complete measurement, so capped and infinite definitions are not equivalent for this criterion. Record under AD-06 and P2E-ED-01; do not select the endpoint. | REP-05 (§6); CON-55; DEC-59 |
| RCL-P3-02 | Zero observed delivered contract violations is not an independently validated unsafe-delivery probability or real-world maritime safety. Keep MET02, MET03 and D04 R_unsafe distinct. | CON-01; §11 rows 9.3, 10.3 |
| RCL-P3-03 | Structural and implementation separation of the oracle is not independent external validation. Same-implementer agreement does not close IND-REV, UR05 or other review requirements. | CON-60; §12 |
| RCL-P3-04 | CFB-1.1 is a reuse candidate supported by limited static inspection, not independently established as correct. | CON-49 |
| RCL-P3-05 | P4.5-C remains historically reported simulation evidence. A new validation study may be a preferred C0.6 candidate, but nothing is authorized. | CON-51; DEC-62 |
| RCL-P3-06 | Distinguish reporting inconsistencies from scientific and implementation discrepancies. Reconcile RCL-P2C-01 and RCL-P2E-07 against the original records, preserving both statements and the evidence. | §6 |

**Authorization (verbatim):**

> "I now separately authorize **P4.6-C0.1 Pass 3 — Cross-Module Consolidation and Research Decision Preparation**.
>
> This authorization applies only to bounded, documentation-level consolidation of existing registered sources and P2-A–E inspection findings."

---

## 3. Scope, method and classification vocabulary

**Method.**
1. **Identifier inventory.** Each defining table row in the seven earlier reports was extracted by script, giving 203 unique identifiers (§5). Defining rows were read in full for every discrepancy and decision register (P1 §§14–16; R1-D §§10–12; P2-A §§12–20; P2-B §§20–22; P2-C §§30–32; P2-D §§29–32; P2-E §§2, 18, 37–42).
2. **Source re-reading for the crosswalk.** D04 §§9–11, AM02 §§8–15, AM01 §§15–16, the B5 and B6 digests, the metric register, the repository readiness register and AM04 §§3–5 were re-read for this pass.
3. **Consolidation rules.**
   - **DUPLICATE:** two identifiers pose the same question about the same object.
   - **RELATED:** they share an object or dependency but need separate answers.
   - **INDEPENDENT:** surface similarity only.
   - Each consolidated issue has one primary package. Cross-package dependencies are listed.
4. **Reporting reconciliation.** Original statements were compared with the defining tables and, where needed, with the session tool record (§6).
5. **Nothing was executed** beyond read-only integrity checks (§§4, 18).

**Evidence classes** (the same vocabulary as P2-A–E):

| Class | Meaning |
|---|---|
| VNT | Verified normative text (D04, D05, A001–A010, repository specifications) |
| VSC | Verified source code (static reading) |
| SBI | Static behaviour inference |
| CR / CC | Conflicting requirements / conflicting contracts |
| PR | Proposed requirement (AM01–AM04 drafts, B1–B6 digests) |
| ONL | Original source not located |
| TRM | Terminology ambiguity |
| DI | Derived interpretation (by an inspection pass, including this one) |
| HRE | Historically reported evidence (not re-executed) |
| URB | Unverified runtime behaviour |

**Basis code** (acceptance requirement 5). Each consolidated issue records which of these are involved:
- **N:** normative requirement;
- **I:** implemented behaviour;
- **P:** proposal;
- **H:** historical evidence.

**Status vocabulary.**
- OPEN — every consolidated issue.
- OPEN-RECOVERY: closure depends on external recovery.
- OPEN-DEFERRABLE: may be deferred without compromising H1 or H2 (justified in §14).
- Reporting records use RECONCILED, CORRECTION_RECORDED or PROPOSAL_RETAINED.

No status implies resolution.

---

## 4. Repository and integrity preflight

All checks are read-only and were run before writing.

| Check | Result |
|---|---|
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Tracked modifications / staged | 0 / 0 |
| Untracked files (`-uall`) | 39: the 38 present before P2-E plus the P2-E report |
| Original V1.0 manifest (`MANIFEST.sha256`) | 28/28 OK |
| Registered package manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4 |
| Historical manifests | base 17, P3_1_R1 13, P3_2 30, P3_3 40, P3_4 55, P3_5 47, P3_6 53, P3_7 62; 0 failures |
| smoke_v1 payload (public, administrative, protected) | 7/7 |
| Earlier C0.1 reports (SHA-256 prefix) | P1 `8778e12e6552cd8a`; R1-D `3bba541983aff3fe`; R1-D acceptance `fbe0506136dfd7be`; P2-A `7c9c7b4fff5a68ac`; P2-B `4989502b9617af7f`; P2-C `503b503c4a889868`; P2-D `63ec69d3979580b6`; P2-E `7bf1ef041b5f7b62` |

Every hash matches the value recorded at the end of the preceding phase.

---

## 5. Source namespace inventory and coverage

| Namespace | Defined in | Kind | Count | Defining rows |
|---|---|---|---|---|
| M-01–M-29 | P1 §14 | Missing artifact | 29 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:602–602] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:630–630] |
| AC-01–AC-13 | P1 §15 | Authority concern | 13 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:638–638] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:650–650] |
| PB-01–PB-10 | P1 §16 | Blocker observation | 10 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:658–658] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:667–667] |
| AD-01–AD-16 | R1-D §11 | Authority/discrepancy | 16 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:359–359] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:374–374] |
| NC-01–NC-12 | P2-A §17 | Normative conflict | 12 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:569–569] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:580–580] |
| RQ-01–RQ-18 | P2-A §20 | Researcher decision | 18 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:698–698] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:715–715] |
| ID-01–ID-16 | P2-B §20 | Interface discrepancy | 16 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:774–774] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:789–789] |
| RC-01–RC-14 | P2-B §22 | Researcher decision | 14 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:814–814] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:827–827] |
| P2C-CD-01–10 | P2-C §30 | Discrepancy | 10 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:994–994] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1003–1003] |
| RC-C01–C12 | P2-C §31 | Researcher decision | 12 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1013–1013] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1024–1024] |
| P2D-GD-01–13 | P2-D §29 | Discrepancy | 13 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:955–955] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:967–967] |
| P2D-DQ-01–13 | P2-D §30 | Researcher decision | 13 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:979–979] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:991–991] |
| P2E-ED-01–12 | P2-E §38 | Discrepancy | 12 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:749–749] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:760–760] |
| P2E-SD-01–08 | P2-E §39 | Researcher decision | 8 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:766–766] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:773–773] |
| RCL-P2E-01–07 | P2-E §2 | Researcher clarification | 7 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:75–75] to [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:81–81] |
| **Total** | | | **203** | |

**Recorded items without a table identifier**, also accounted for:
- **RCL-P2C-01:** [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:80–84].
- **The P2-A §16 claim-boundary set:** [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:528–564].
- **The P2-A §19 newly noted gap.** The D05 Pass 4 family-disjoint specification is NC-10.
- **P2-E findings without an ED identifier:**
  - §15 CFB-1.1 C1 dependency;
  - §21 dependence structure;
  - §26 objective form;
  - §§33–35 validation options and selection.
- **P2-E X01–X18 extension categories.**
- **B6 CR01–CR12 and BL01–BL16:** [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:15–23].

**Source-level registers referenced but not re-registered.** Their items are reached through the consolidated issues that cite them:
- DR01–DR117 and CF01–CF06 (resolved or historical);
- A001/DR-001–006;
- RD-01–RD-16 (approval tracked by CON-05);
- PA01–PA14 (proposed D04 amendments, CON-07 and CON-08);
- MCA01–MCA30 and MCB01–MCB33 (AM03 draft justifications);
- APR01–APR12 (AM03 pending approvals, §12);
- STOP01–STOP10 (B6 stop conditions).

---

## 6. Reporting reconciliation and inspection-statement corrections

These records concern how earlier inspections reported things. They are kept apart from scientific and implementation discrepancies (RCL-P3-06). No earlier report is edited.

| ID | Original identifier and statement(s) | Evidence examined | Reconciled result | Status |
|---|---|---|---|---|
| REP-01 | **RCL-P2C-01.** (a) The P2-C totals line: "34 PASS (9 with limitations)" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1106–1106]. (b) The P2-C conversational summary: "nine with recorded limitations" (`<SESSION_TRANSCRIPT>` record 21427). (c) The P2-D record: "the P2-C table labels seven explicitly" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:80–84]. | P2-C acceptance table [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1067–1104]. Rows labelled "PASS (limitation)": CP-AC03, CP-AC10, CP-AC14, CP-AC24, CP-AC29, CP-AC33, CP-AC34 (7). No other row carries a limitation label or text. | **7** limited PASS entries. The "9" in (a) and (b) has no supporting rows. Totals are unaffected (34 PASS, 0 FAIL, 0 BLOCKED). | RECONCILED (table evidence) |
| REP-02 | **RCL-P2E-07.** (a) The P2-D report: "Semantic verification of locators covered about 50 spot checks" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:1113–1113]. (b) The P2-D conversational summary: "about 70 checked against their content" (`<SESSION_TRANSCRIPT>` record 22106). (c) P2-E records the discrepancy [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:81–81]. | Session tool record: record 22023 printed a seeded sample `random.sample(locs, 48)` with seed 7 over 212 unique locators; record 22036 printed 22 targeted locator ranges, which led to the corrections applied at records 22036 and 22052. | **70** locator contents were printed for checking (48 sampled plus 22 targeted). The report's "about 50" probably reflects the 48-locator sample alone (DI). | RECONCILED (session record). Limitation: the transcript is not a registered repository artifact, and individual judgments on the 48 sampled excerpts are not itemized in it. |
| REP-03 | **AD-15.** P1 AC-04 says AM02 changed "after the R1 read" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:641–641]. R1-D found the same modified time recorded by P4.6-A-R1 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:373–373]. | R1-D §11 | The P1 wording is inaccurate. The registered AM02 is the revision P4.6-A-R1 read. | CORRECTION_RECORDED (in R1-D); the P1 report is unchanged; DEC-10 |
| REP-04 | **AD-14.** Package README import location (`…/P4_6_C0/`) vs the authorized `…/P4_6_C0_R1/` [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:372–372] | R1-D acceptance §5 | Administrative clarification proposal; not applied | PROPOSAL_RETAINED; DEC-10 |
| REP-05 | **RCL-P3-01**, correcting P2-E §18: "Under complete measurement, the +∞ and capped definitions agree on whether p95 ≤ τ for τ = L_max" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:386–386] | B5 capped definition "actual valid delivery within deadline τ, otherwise τ" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28]. AM02 T\* = +∞ and D(b) equivalence [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135]. | **The P2-E statement is incorrect.** See the analysis after this table. | CORRECTION_RECORDED; attached to CON-55 (AD-06, P2E-ED-01). No endpoint selected. |
| REP-06 | **Refinement of P2E-ED-07 and P2-E §25.** P2-E says Q_C is "undefined" and has no metric ID [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:755–755] | AM01: "non-advisory quality ≥ τ\_C" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249]. AM02 §15: "appropriate non-advisory .90/.95/.98" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–165]. Metric register MET26d: "Appropriate non-advisory response (delivered output)" [docs/implementation/METRIC_REGISTER.md:68–68]. | No source binds Q_C to an identifier, so "undefined" stands. MET26d is a textually matching **candidate** that P2-E did not name. The correspondence is DI by Pass 3 and is not approved. | PROPOSAL_RETAINED (§11 row 10.4 is PROPOSED); DEC-57 |
| REP-07 | **RCL-P2E-01 and RCL-P2E-02**, qualifying P2-D wording. P2D-GD-01 says "at most 12 units exist" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:955–955]. P2D-GD-08 says "perfectly collinear by profile" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:962–962]. | Researcher clarifications [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:75–75], [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:76–76] | 12 is the maximum number of leakage components, not a confirmed number of independent units. Predictors are confounded by profile, and not every pair is assumed perfectly linearly collinear. | CORRECTION_RECORDED (qualification); attached to CON-34, CON-50 and CON-54 |

**REP-05 analysis.**
- **Capped definition.** Failures are assigned τ and valid deliveries are at most τ. With τ = L_max every observation is ≤ L_max, so the nearest-rank p95 is ≤ L_max for every outcome mix, including 100% failures. The criterion is vacuous.
- **+∞ definition.** p95 ≤ L_max holds iff at least ⌈0.95N⌉ valid completions occur by L_max.
- **Conclusion.** The two definitions are therefore **not** equivalent for the feasibility criterion.
- **Note for C0.6, not a proposal.** Any finite-cap formulation needs an explicit rule distinguishing capped failures from valid completions at the threshold.

The other researcher clarifications (RCL-P2E-03 to -06) are interpretive constraints, not corrections. They are attached to CON-39, CON-38, CON-45 and CON-37 respectively.

---

## 7. Consolidation packages

The package structure is the one in P2-E §41 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:798–811], extended to cover all five Pass 2 reports and the source-registration registers. Issue and decision counts are by **primary** package.

| Package | Scope | Primary C0 | CON | DEC | Readiness IDs (primary) | B6 blockers |
|---|---|---|---|---|---|---|
| PK01 Research problem and claim boundaries | Claim scope, synthetic safety semantics, hypotheses, notation | C0.2 | 01–03 (3) | 01–03 (3) | — | (validity statement) |
| PK02 Governance and amendments | Source authority and custody, RD approval and namespace, D04 amendments, phase naming, change records | C0.2 | 04–11 (8) | 04–11 (8) | — | BL01, BL02 |
| PK03 Common execution identity and integrity | Binding, run record, input integrity, canonicalization, manifests, scheduled-unit identity, evaluation versioning, isolation, generation manifest, reproducibility | C0.3 | 12–23 (12) | 12–25 (14) | R1-RUNREC, INPUT-INTEGRITY, UR05, REPRO-STALL, LK10 | BL10 (part), BL16 (part) |
| PK04 Deterministic and LM responsibility | B0-F, LM-INTENT/OP06, T3 scope, operation accounting | C0.4 | 24–27 (4) | 26–31 (6) | BASE, INV | BL09 |
| PK05 Model and runtime configuration | Model selection, artifact manifests, backend and dependency policy, inference/context, warm worker, configuration identity | C0.4 | 28–33 (6) | 33–41 (9) | MODEL, LM-BIND, BACKEND, HW, EDGE, CTX, INF, WARM-WORKER | BL07, BL08, BL10 (part), BL11 |
| PK06 Population and linguistic validity | Construction, lineage, allocation, pilot and population, language, B0 exposure, gold labels, acceptance, confounding, delivery offset | C0.5 | 34–44 (11) | 32, 42–55 (15) | TPL-GRP, PART, POP, S02-S03, PILOT-DEP, PILOT-AUD, P41-LANG | BL03, BL04, BL05, BL06 |
| PK07 Endpoint semantics and eligibility | Quality endpoints, reliability, indeterminate handling, metric conventions, counterfactual diagnostic | C0.6 | 45–49 (5) | 56–58, 71 (4) | P41-MET05, P41-MET10, P41-CLARIFY, P41-PROTO | BL13 |
| PK08 Statistical estimands and dependence | Weighting, P4.5-C, inference validation, repetition, H3 identifiability | C0.6 | 50–54 (5) | 60–65 (6) | STAT, CPLX | BL14 |
| PK09 Sufficiency and resource constraints | Failure-aware latency, memory, measurement boundary, objective, thresholds | C0.6 | 55–59 (5) | 59, 66–68 (4) | RES-THR | BL12 |
| PK10 Independent review and authorization | Reviewer appointments, reference independence, readiness and authorization records | C0.7 | 60–61 (2) | 69–70 (2) | T0-SEM, UR10, IND-REV, P41-PUBSEM, P41-POSTP, P41-REASON, P41-RENDER, SPATA | BL15, BL16 |
| **Total** | | | **61** | **71** | **37** | **16** |

---
## 8. Consolidated discrepancy register

Columns:
- **Origins:** all original identifiers and aliases. Bold marks the primary record.
- **Class; basis:** evidence class (§3) and basis code (N/I/P/H).
- **Implications:** scientific (S) and implementation (Im).
- **Pkg; C0:** the primary package, cross-packages in brackets, and the responsible C0 subphase.

Every status is open. Nothing here is resolved.

### 8.1 PK01: Research problem and claim boundaries

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-01 | **RCL-P3-02**; P2E-ED-07 (safety component); D04 §10.1 | [docs/research/D04_FORMAL_SPECIFICATION.md:119–123]; [docs/research/D04_FORMAL_SPECIFICATION.md:129–131]; [docs/implementation/METRIC_REGISTER.md:46–48]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:755–755] | **The three safety quantities have not been kept explicitly distinct for the claim.** They are: MET02a/b, delivered *contract* violation against the synthetic oracle; MET03, *independent* unsafe delivery, NOT_APPLICABLE in SYN; and D04 R_unsafe, a probability defined on an independent R_adm. AM02/AM01 substitute "zero observed delivered violations" for R_unsafe ≤ ε_s. | CR, DI; N, I, P | S: a feasibility claim could be read as a safety claim, though D04 restricts synthetic claims to contract-relative feasibility. Im: none until the wording is decided. | DEC-01, DEC-57 | CON-45; CON-60 (R_adm needs independent review) | PK01 [PK07, PK10]; C0.2 | OPEN |
| CON-02 | P2-A §16 claim-boundary set (no ID); P2-E §§27–29, 36 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:528–564]; [docs/research/D04_FORMAL_SPECIFICATION.md:143–151]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | **No single record states which hypotheses are core, which are supporting and which are conditional,** or which claims are excluded, for C0 planning. D04 states H1–H6; AM02 operationalizes H1–H4 and H6 and defers H5. | DI; N, P | S: without it, optional extensions are treated as prerequisites (§14). Im: none. | DEC-02 | — | PK01; C0.2 | OPEN |
| CON-03 | **NC-08**, **NC-11**; RQ-15 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:576–576]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:579–579]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:712–712] | **Notation collisions.** Statistical H0/H1 collides with research H1. The useful-set symbol is C_use (D04), Y (D05) or G_use (AM01), and G is also the gate state. | TRM; N, P | S: ambiguity in endpoint and hypothesis statements. Im: none. | DEC-03 | CON-45 | PK01 [PK07]; C0.2/C0.3 | OPEN |

### 8.2 PK02: Governance and amendments

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-04 | **AD-13**; AC-01, AC-04, AC-13; M-01–M-04, M-11–M-16; PB-01; ID-16; P2D-GD-13 (GI01–16, G-AC part); CP-AC29 limitation (B3-AC) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:371–371]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:638–638]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:641–641]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:658–658]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:789–789]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:967–967]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:34–34] | **The P4.6-era sources are pinned in the repository but remain drafts (AM01–AM04) or condensed digests (B1–B6).** The B1–B5 draft criteria (104), B6-AC01–24, IP01–08, GI01–16 and B3/B5 acceptance wording are not recovered. D05 Pass 1–3 are consolidations holding OP01–OP11. | ONL, PR; P | S: contract freeze would bind unrecovered detail. Im: requirement coverage is judged against digests (P2-B–P2-E limitations). | DEC-04 | §13 recovery R-02–R-06 | PK02; C0.1 follow-up / C0.2 | OPEN-RECOVERY |
| CON-05 | **AD-16**; NC-03; M-17 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:374–374]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:571–571]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:618–618] | **The RD-01–RD-16 planning approval is asserted only by the B1 digest and a recovered paraphrase.** The original wording is not recovered. | ONL; P, H | S: authority of the 16 planning principles is unverified. Im: no work may rely on them as approved. | DEC-05 | R-07 | PK02; C0.2 | OPEN |
| CON-06 | **AD-01**; AC-05; NC-02 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:359–359]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:642–642]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:570–570] | **RD-01/RD-02 mean different decisions in P3.1 and in P4.6.** The "P4.6-RD-nn" aliases are proposed but not approved. | TRM, CR; N, P | S: none. Im: traceability ambiguity. | DEC-06 | CON-05 | PK02; C0.2 | OPEN |
| CON-07 | **AD-03**; AC-07; NC-01; NC-09; M-09; PB-06 (partition part); PA01–PA14 (proposed) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:361–361]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:569–569]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:577–577]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:610–610]; [docs/research/D04_FORMAL_SPECIFICATION.md:135–135] | **Partition authority.** The D04 text is family-disjoint. A001/DR-001 is an approved interpretation amendment. RD-01 and AM require construction-disjoint evaluation and assert that a D04 amendment is still needed; AM does not cite A001 or CF01. AM04 attributes "construction-disjoint" to A004, where the term is absent. | CR, TRM; N, P | S: defines the generalization claim (unseen construction vs unseen family). Im: allocation and TG semantics (CON-34, CON-36). | DEC-07 | CON-34; CON-44 | PK02 [PK06]; C0.2 | OPEN |
| CON-08 | **P2E-ED-08**; NC-12 (normative part) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:756–756]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:580–580]; [docs/research/D04_FORMAL_SPECIFICATION.md:137–137]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–161] | **D04 §11 prescribes Hoeffding/binomial bounds under independence and family-disjoint partitions.** AM02 rejects independence for related cases, proposes clustered methods, and reports zero Hoeffding power (P4.5-C, unverified). | CR, HRE; N, P, H | S: D04 calibration text may be inapplicable to the proposed design. Im: none until amended or annotated. | DEC-08 | CON-07; CON-52 | PK02 [PK08]; C0.2 | OPEN |
| CON-09 | **AD-09**; NC-06 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:367–367]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:574–574]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:504–527] | **Phase naming.** "Pass 5" means smoke and readiness (IMPLEMENTATION_PLAN) vs primary evaluation (AM04). AM04's "P4.6-C" collides with B6 C0–C6. "C1" has three meanings. | TRM; N, P | S: none directly. Im: authorization scope can be misread. | DEC-09 | — | PK02; C0.2 | OPEN |
| CON-10 | **AC-02**, **AC-03**; M-28 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:639–639]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:640–640]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:629–629] | **Approval evidence for A001–A010 is self-recorded.** The researcher messages are not archived. About 40 implementation specifications inherit authority from their parent amendment. | ONL; N, H | S: low (no amendment is contested). Im: provenance of "routine" choices. | DEC-11 | R-09 | PK02; C0.2 | OPEN-DEFERRABLE |
| CON-11 | **M-05**, **M-06**, **M-07**, **M-10**; M-29 (out of scope) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:606–606]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:607–607]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:608–608]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:611–611]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:630–630] | **Planning and change records are missing:** MD02/03/06 originals (MD06-B1/C not located), P4.2 and P4.4 originals, and the AM02 change history. AAI2026 originals are a separate HIST-track gap. | ONL; H | S: provenance of AM02 changes and of the hardware basis is untraceable. Im: none. | DEC-04 (recovery scope) | R-06, R-08 | PK02; C0.1 follow-up | OPEN-RECOVERY |

### 8.3 PK03: Common execution identity and integrity

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-12 | **AD-02**; AC-06; ID-01, ID-02, ID-03; M-20 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:360–360]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:774–774]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:775–775]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:776–776]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:621–621] | **Binding architecture.** RUN-1.1 carries BINDING-1.0, which refuses LM execution. BINDING-1.1 (LM approval) is unreachable from any run record, though AM lists it among corrected paths. "BINDING-1.2 extends RUN-1.1" does not identify a lineage. | CC, SBI; I, P | S: no LM execution can be recorded and bound. Im: a binding decision precedes RUN-1.2. | DEC-12 | CON-13 | PK03; C0.3 | OPEN |
| CON-13 | **R1-RUNREC**; PB-02; M-19; ID-04; ID-11; AC-08 | [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:659–659]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:777–777]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:784–784]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:645–645] | **Run-record versioning.** REASON-1.1, RENDER-1.1 and the output-instruction version cannot be selected or recorded at execution (RUN-1.0 literals). Semantics and instruction versions are hashes only. Historical defaults coexist with corrected versions. | SBI, CC; I, P | S: 1.1 rendering cannot be used in experiments. Im: successor record and reader policy. | DEC-13 | CON-12; CON-16 | PK03; C0.3 | OPEN |
| CON-14 | **AD-05**; ID-05 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:363–363]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:778–778] | **Allocation of reset and session evidence.** B2/B3 fold warm-reset and session evidence into R1-RUNREC, while the register defines R1-RUNREC as version integration. | CC; N, P | S: warm-worker attribution. Im: contract scope. | DEC-14 | CON-32 | PK03 [PK05]; C0.3 | OPEN |
| CON-15 | **INPUT-INTEGRITY (P37-D4)**; PB-03; M-18; ID-10 | [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:660–660]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:619–619]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:783–783] | **No actual-input verification.** `dataset_manifest_sha256` is declared but never verified. INPUT-MANIFEST-1.0 exists only as a digest. There is no trusted expected-hash source for documents, contracts, representation configurations or models. | SBI, ONL; N, I, P | S: altered inputs would go undetected. Im: preflight and resume verification. | DEC-15 | CON-22; CON-29 | PK03; C0.3 | OPEN |
| CON-16 | **ID-06**, **ID-07**, **ID-14** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:779–779]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:780–780]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:787–787] | **Canonicalization.** The RUN-1.1 content hash includes order and adapter-state fields. Timestamps preserve offsets, NaN is allowed outside generators, and there are four serializers. JSON schemas omit cross-field validators. | SBI; I | S: equivalent records may hash differently. Im: normative canonical form. | DEC-16, DEC-13 (compatibility) | — | PK03; C0.3 | OPEN |
| CON-17 | **ID-08**, **ID-12** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:781–781]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:785–785] | **Execution manifest and records.** The manifest is untyped, overwritten and written only at completion. Unattempted units are not recorded. A torn final line blocks resume and evaluation, and there is no recovery policy. | SBI, URB; I | S: scheduled-but-missing units can vanish from denominators. Im: manifest and recovery policy. | DEC-17, DEC-18 | CON-18 | PK03; C0.3 | OPEN |
| CON-18 | **P2E-ED-03**; B6 CR08; P2-E X04 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:751–751]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:71–71] | **No session, block, execution-order, repetition or planned-unit identity.** Scheduling is configuration-major and non-random, while AM02 proposes randomized or counterbalanced blocks. | SBI, PR; I, P | S: configuration confounded with time and drift; crossed dependence unmodellable (H2, H4). Im: successor identity and a scheduler. | DEC-19 (identity fields), DEC-20 (scheduling design) | CON-13; CON-53 | PK03 [PK08]; C0.3/C0.6 | OPEN |
| CON-19 | **P2E-ED-05**; P2-E X06 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:753–753] | **`evaluate_experiment` overwrites evaluation outputs** without an evaluation-version identity. A010 needed a separate rescoring script. | SBI; I, H | S: re-evaluation silently replaces evidence. Im: versioned evaluation outputs. | DEC-21 | CON-17 | PK03; C0.3 | OPEN |
| CON-20 | **P2E-ED-12** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:760–760] | **Custody of historical evaluation outputs.** P3.7 and P4.1-R1 outputs are referenced by hash but stored outside the repository. | HRE; H | S: historical evaluation cannot be re-verified from the repository. Im: none. | DEC-22 | R-10 | PK03; C0.1/C0.3 | OPEN |
| CON-21 | **UR05 (P37-D2)**; PB-08; ID-13; B6 CR11 | [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:665–665]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:786–786]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17] | **Runtime isolation is enforced for the solver only.** Transformation and verifier steps are open. `IN_PROCESS_DEVELOPMENT` configurations bypass isolation. | VSC, SBI; N, I | S: reference leakage risk for scientific runs. Im: pipeline boundary and backend profile. | DEC-23 | CON-30 | PK03 [PK10]; C0.3/C1 | OPEN |
| CON-22 | **P2D-GD-10**; AC-12; M-21 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:964–964]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:649–649]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:622–622] | **Generation manifests omit** the environment, the construction and lineage inventory, a freeze marker and a cross-manifest binding. The source was captured from a dirty tree. GENERATION-MANIFEST-2.0 exists only as a digest. | SBI, ONL; I, P | S: reproduction and audit of populations incomplete. Im: manifest 2.0. | DEC-24 | CON-15; CON-34 | PK03 [PK06]; C0.3 | OPEN |
| CON-23 | **REPRO-STALL (P37-D8)**; PB-10 | [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:667–667] | **The single full-suite stall is undiagnosed.** | HRE, URB; H | S: relevant to the ξ-degeneracy argument under greedy decoding (CON-53). Im: none until diagnosed. | DEC-25 | CON-53 | PK03 [PK05]; C0.7 | OPEN |

### 8.4 PK04: Deterministic and LM responsibility

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-24 | **AD-11**; M-23 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:369–369]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:624–624] | **B0 0.2.0 exists; B0-F (frozen comparator) is proposed but has no identity or freeze set.** | PR, ONL; I, P | S: H6 comparator undefined. Im: freeze record. | DEC-26 | — | PK04; C0.4 | OPEN |
| CON-25 | **AD-12**; M-22; PB-04 (treatment part); P2C-CD-08; P2C-CD-09; B6 CR02, CR07 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:370–370]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:623–623]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1001–1001]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1002–1002]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17] | **The LM-INTENT/OP06 interface is missing.** Proposed statuses reuse B0 literals with conflicting "ambiguous" routing. The decision core admits callers by literals and an AST test. The component vs end-to-end measurement split and the T3 allocation are unresolved. | ONL, PR, VSC; I, P | S: H6 contrast semantics. Im: code and test amendments. | DEC-27, DEC-28, DEC-29 | CON-24; CON-26; CON-57 | PK04; C0.4 | OPEN |
| CON-26 | **NC-07** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:575–575] | **T3 definition.** D04 allows delegation *or* abstraction; A006 narrows T3 to static delegation (CF04 resolved operationally; the D04 text is unchanged). The relation of LM-INTENT to T3 is open. | CR; N | S: the H1/H4 treatment definition. Im: none (narrowing is not a defect). | DEC-30 | CON-25 | PK04; C0.4 | OPEN |
| CON-27 | **P2C-CD-06** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:999–999] | **OP02 is counted as fully delegated** although D01–D03 cover only time, duration and schedule. "Units" normalization is unregistered. | TRM; N, I | S: n_o(T3) = 5 is a convention. Im: none unless recounted. | DEC-31 | CON-54 | PK04; C0.3/C0.4 | OPEN-DEFERRABLE |

### 8.5 PK05: Model and runtime configuration

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-28 | **NC-05**; M-24; PB-05 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:573–573]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:625–625]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:662–662]; [docs/research/D04_FORMAL_SPECIFICATION.md:139–139] | **The D04 provisional bands (~0.5/1.5/3/7–8B) differ from the RD-06 Qwen3 proposal (0.6/1.7/4/8B).** There is no selection, manifest or approval. | DI, PR; N, P | S: capacity-band interpretation. Im: manifests. | DEC-33 | CON-29 | PK05; C0.4 | OPEN |
| CON-29 | **P2C-CD-02**; LM-BIND | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:995–995]; [docs/implementation/PASS_4_READINESS_REGISTER.md:16–16] | **MANIFEST-1.0 cannot express** quantization group size, upstream/derived lineage, template content or KV-cache setting. There is no approval-registry format. | SBI; I, P | S: model comparisons not fully bound. Im: manifest version and registry. | DEC-34, DEC-35 | CON-15 | PK05; C0.4 | OPEN |
| CON-30 | **AD-04**; AC-10; M-25; PB-04 (backend part) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:362–362]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:647–647]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:626–626] | **MLX-LM is the planned runtime, but the committed dependency-policy test forbids it.** No backend adapter exists. | CR; N, I, P | S: none until a backend exists. Im: a policy amendment precedes any backend work. | DEC-36 | CON-21 | PK05; C0.4 / C2 | OPEN |
| CON-31 | **P2C-CD-03**, **P2C-CD-04** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:996–996]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:997–997] | **INFERENCE-1.0 has no thinking-mode field, and `ChatTemplate.format` takes no arguments.** UNDETERMINED context states do not block invocation, and hidden truncation is detectable only if reported. | SBI, URB; I | S: settings cannot be bound; silent truncation risk. Im: interface extension and policy. | DEC-37, DEC-38 | CON-29 | PK05; C0.4 | OPEN |
| CON-32 | **ID-09**; WARM-WORKER (P37-D5) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:782–782]; [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | **A009 says isolated workers are always COLD, but the code labels them WARM statically.** No persistent-worker capability exists. | CC, URB; N, I | S: cold/warm endpoints (RES12/13) mislabelled. Im: lifecycle and reset. | DEC-39 | CON-14 | PK05; C0.4 / C2 | OPEN |
| CON-33 | **P2C-CD-01**; ID-15 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:994–994]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_B_INTERFACE_INSPECTION.md:788–788] | **Configuration framing.** "Five LM families × four bands" (B1/B3) vs "16 factorial + 4 LM-INTENT" (AM03 MCB10). `SolverIdentity.config_id` is synthesized and unrelated to the runner's `configuration_id`. | TRM, SBI; I, P | S: analysis model and family definitions. Im: configuration identifiers. | DEC-40, DEC-41 | CON-13 | PK05 [PK08]; C0.4 | OPEN |

### 8.6 PK06: Population and linguistic validity

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-34 | **P2D-GD-01**; PB-06 (construction part); B6 CR04; RCL-P2E-01 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:955–955]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:663–663]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:75–75] | **`template_group_id = TG-{family}`.** Each leakage component is a whole family, so at most 12 components exist (a maximum, not a count of independent units). There is no definition of a logical construction. | VSC; N, I, P | S: construction-disjoint evaluation impossible with Generator 1.0. Im: new versioned TG rule. | DEC-42, DEC-43 | CON-07 | PK06; C0.5 | OPEN |
| CON-35 | **P2D-GD-02** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:956–956] | **`parent_group_id` is per case and `related` keys are never populated.** There is no typed or directed lineage. | VSC; I, P | S: translations, paraphrases and contrasts cannot be grouped. Im: lineage record. | DEC-44 | CON-34 | PK06; C0.5 | OPEN |
| CON-36 | **P2D-GD-03**; PART | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:957–957]; [docs/implementation/PASS_4_READINESS_REGISTER.md:29–29] | **The allocator balances cases, does not stratify, never reports infeasibility, and is called by no driver.** | VSC; I | S: partition balance unverifiable. Im: allocator extension. | DEC-45 | CON-07; CON-34 | PK06; C0.5 | OPEN |
| CON-37 | **NC-04**; P2D-GD-04; P2D-GD-13 (counting unit); M-26; B6 CR05; RCL-P2E-06 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:572–572]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:958–958]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:967–967]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:627–627] | **Pilot and population.** D04 ≈100 exploratory; D05.2 360; Design A 60 groups; RD-02 pilot 24–30 groups (MCB23 unresolved). There is no population identity or PILOT value. Targets count cases, groups or components. All counts are provisional. | CR, VSC; N, I, P | S: pilot contamination risk; sample-size statements not comparable. Im: schema version. | DEC-46, DEC-47 | CON-36; CON-52 | PK06 [PK08]; C0.5 | OPEN |
| CON-38 | **AC-09**; P2D-GD-05; RCL-P2E-04 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:646–646]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:959–959]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:78–78] | **Language is drawn per case (en/ms/mixed uniformly) with no translation pairs.** RD-04 proposes 50:50 EN/MS with mixed as supplementary. The assignment unit is undefined, and component-level balance does not require bilingual components. | VSC, PR; I, P | S: language effects confounded with case draws. Im: assignment rule. | DEC-48, DEC-49 | CON-35 | PK06; C0.5 | OPEN |
| CON-39 | **P2D-GD-06**; RCL-P2E-03 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:960–960]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:77–77] | **The B0 grammar was written from generator templates, and there is no exposure metadata.** Familiarity limits linguistic-generalization claims but does not invalidate every bounded comparison. | VNT, VSC; N, I | S: H6 could measure template coverage. Im: held-out text process. | DEC-32, DEC-50 | CON-24 | PK06 [PK04]; C0.4/C0.5 | OPEN |
| CON-40 | **P2D-GD-07** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:961–961] | **Gold preference interpretations are generator-stipulated,** not independently constructed and reviewed as D05.2 requires. | VNT, VSC; N, I | S: label validity tied to one author. Im: annotation process. | DEC-51 | CON-60 | PK06 [PK10]; C0.5/C0.7 | OPEN |
| CON-41 | **P2D-GD-09** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:963–963] | **Acceptance filters out reference-undefined cases** with an unsourced bound of 8 attempts. | VSC; I | S: selection on reference definability changes MET denominators. Im: policy and reporting. | DEC-52 | CON-45 | PK06 [PK07]; C0.5 | OPEN |
| CON-42 | **P2D-GD-12** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:966–966] | **Governance is assigned by a fixed cell table,** so family, profile and governance are confounded. | VSC; I | S: class composition not separable. Im: assignment design. | DEC-53 | CON-54 | PK06; C0.5 | OPEN |
| CON-43 | **P2D-GD-11**; PILOT-DEP; B6 CR03 (simulated part) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:965–965]; [docs/implementation/PASS_4_READINESS_REGISTER.md:33–33] | **PILOT-DEP is not implemented, and there is no delivery-offset parameter.** A constant 05:00 clock makes the constraint trivially true. | VSC; N, I | S: delivery-time endpoints untested under offsets. Im: generator constraint. | DEC-54 | CON-57 | PK06 [PK09]; C0.3/C0.5 | OPEN |
| CON-44 | **NC-10** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:578–578] | **A001 defers an optional family-disjoint experiment "to D05 Pass 4"; no such specification is located.** | ONL; N | S: unseen-family transfer remains unspecified. Im: none. | DEC-55 | CON-07 | PK06 [PK02]; C0.5 | OPEN-DEFERRABLE |

### 8.7 PK07: Endpoint semantics and eligibility

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-45 | **P2E-ED-07** (quality components); RCL-P2E-05; B6 CR10 (eligibility vs failure exclusion) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:755–755]; [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–117]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:225–225]; [docs/implementation/METRIC_REGISTER.md:54–68] | **Definition 9 quality endpoints are not operationally mapped:** Q (continuous expectation over cases and ξ) → binary MET05Cd (proposed); A_use → MET06d (proposed); Q_C → no bound ID (MET26d is a candidate, REP-06); coverage → no metric ID; whether Q credits verifier fallbacks. Oracle mechanisms remain reusable candidates subject to legacy/corrected reconciliation. | CR, PR, DI; N, I, P | S: defines the H2 outcome. Im: endpoint register amendment and IDs. | DEC-56, DEC-57 | CON-01; CON-41 | PK07 [PK09]; C0.6 | OPEN |
| CON-46 | **P2E-ED-06** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:754–754]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135] | **Reliability.** Only 1 − RES02 is computable, and it counts short-circuits as non-failed. Solver completion among invoked attempts and valid terminal delivery have no IDs. MCB17 is pending. | VSC, PR; I, P | S: τ_E unusable. Im: new IDs after decision. | DEC-58 | CON-45 | PK07 [PK09]; C0.6 | OPEN |
| CON-47 | **P2E-ED-11** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:759–759]; [docs/research/D04_FORMAL_SPECIFICATION.md:131–131] | **The D04 §10.2 lower/upper sensitivity bounds for indeterminate delivered references are not implemented.** MET24 counts only. | VNT, VSC; N, I | S: none in SYN (no R_adm). Im: only if required. | DEC-57 | CON-01 | PK07; C0.6 | OPEN-DEFERRABLE |
| CON-48 | **P2E-ED-02**, **P2E-ED-10** (independent; grouped as minor metric consistency) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:750–750]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:758–758] | **MET15 uses `statistics.median`, while RES uses the nearest-rank lower median.** The MET06d additive identity is not checked at runtime. | VSC; I, P | S: low. Im: documentation and a check. | none (implementation-level note) | — | PK07; C0.6 | OPEN-DEFERRABLE |
| CON-49 | P2-E §15 finding (no ID); **RCL-P3-04**; RD-14; P41-PROTO (C1 item); B6 BL13 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:332–348]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:127–127]; [docs/implementation/PASS_4_READINESS_REGISTER.md:87–87] | **CFB-1.1 needs C1-configured solver runs that no runner configuration provides.** C2 proposals cannot substitute. CFB-1.1 is a reuse candidate supported by limited static inspection only. | SBI, PR; I, P | S: a supporting mechanism diagnostic only. Im: C1 configuration and study design. | DEC-71 | CON-21 | PK07; C0.6 | OPEN-DEFERRABLE |

### 8.8 PK08: Statistical estimands and dependence

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-50 | **AD-07**; P2E-ED-04; B6 CR12; RCL-P2E-01; P2-E §21 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:365–365]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:752–752]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:141–143]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20] | **Case-weighted primary vs group-weighted supporting estimand,** against B5 "neutrality". No paired-difference, tie/improvement/regression, component or language aggregation exists. The leakage component is an initial clustering unit, not a validated independence unit. | CR, VSC; I, P | S: unequal group sizes give distinct estimands. Im: STAT-PAIR and a versioned aggregate. | DEC-60 | CON-18; CON-37 | PK08; C0.6 | OPEN |
| CON-51 | **AD-10**; M-08; PB-07 (simulation part); RCL-P3-05 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:368–368]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:609–609]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–157] | **P4.5-C is reported only.** No code, RNG, generator, formulas, versions or raw outputs exist in the repository or the package. | HRE, ONL; H, P | S: power and Type I error claims cannot be relied on. Im: none authorized. | DEC-62 | R-01 | PK08; C0.6 | OPEN-RECOVERY |
| CON-52 | **NC-12** (method part); M-27; PB-07; P2-E §§30, 33–35 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:580–580]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:628–628]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–169] | **No validated inferential procedure, multiplicity family or selection rule exists.** NI, IUT, Holm, clustered score and wild-bootstrap candidates are proposals. AM02 states that no candidate showed both nominal error and power. | PR, HRE; P, H | S: confirmatory claims impossible. Im: none authorized (B5/STAT NO-GO). | DEC-61 | CON-50; CON-51; CON-08 | PK08; C0.6 | OPEN |
| CON-53 | **P2E-ED-09** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:757–757]; [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:111–111] | **D04 Q(z) is an expectation over decoding randomness ξ.** AM02 schedules one greedy attempt per case and configuration, and no repetition identity exists. | CR; N, P | S: within-case variance unidentified. ξ is degenerate only if reproducibility holds. Im: repetition field. | DEC-63 | CON-18; CON-23 | PK08 [PK05]; C0.6 | OPEN |
| CON-54 | **P2C-CD-05**, **P2D-GD-08**; CPLX; RCL-P2E-02 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:998–998]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:962–962]; [docs/implementation/PASS_4_READINESS_REGISTER.md:32–32] | **H3 identifiability.** K_F operationalization is partial (n_e = records, c = 0 for T2/T3, l null, b constant). Predictors are confounded by profile. | VSC, DI; N, I, P | S: H3 not identifiable as specified. Im: factor and measurement design. | DEC-64, DEC-65 | CON-42; CON-27 | PK08 [PK06]; C0.5/C0.6 | OPEN-DEFERRABLE |

### 8.9 PK09: Sufficiency and resource constraints

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-55 | **AD-06**, **P2E-ED-01**; MCB21; RCL-P3-01 (REP-05) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:364–364]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:749–749]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | **Three failure-handling latency definitions coexist.** (i) +∞ for no valid completion (AM01/AM02/MCB21). (ii) Capped at τ (B5): with τ = L_max, p95 ≤ L_max always holds, so the two are not equivalent (REP-05). (iii) Implemented RES10: finite p95 over all attempts, so fast failures lower it. | CR, VSC; I, P | S: a latency pass could be reported for a failing configuration. Im: one new versioned endpoint after decision; RES10 is kept. | DEC-59 | CON-46; CON-57 | PK09; C0.6 | OPEN |
| CON-56 | **P2C-CD-07** | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1000–1000] | **Memory is sampled CPU RSS only.** Unified or GPU memory and child workers would be under-measured. RES31 is always NOT_MEASURED. | VSC; I | S: RAM_peak (Definition 10) not measurable. Im: per-backend accounting. | DEC-66 | CON-30 | PK09 [PK05]; C0.4/C0.6 | OPEN |
| CON-57 | **P2C-CD-10**; B6 CR03 (actual-clock part) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_C_COMPUTATIONAL_INSPECTION.md:1003–1003]; [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | **No measured delivery clock.** End-to-end excludes sealing and persistence. The OP06 component boundary is undefined. | VSC, PR; N, I, P | S: the latency boundary of Definition 10 is undefined. Im: clock definition. | DEC-66 | CON-43 | PK09; C0.6 | OPEN |
| CON-58 | P2-E §26 finding (no ED); P2E-SD-07 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:490–503]; [docs/research/D04_FORMAL_SPECIFICATION.md:109–109]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:301–301] | **Objective form.** D04 allows a scalar C(z) or a Pareto vector of latency, peak RAM, energy and tokens. AM01/AM02 propose (L95\*, B_peak). Energy is unavailable. | CR; N, P | S: what "least cost" means for H2. Im: none. | DEC-67 | CON-55; CON-56 | PK09; C0.6 | OPEN |
| CON-59 | RQ-10; RES-THR; P2-E §25 (no ED) | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:707–707]; [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27]; [docs/research/D04_FORMAL_SPECIFICATION.md:107–107]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–167] | **Definition 10 conjunction parameters are unset:** τ_Q, ε_s, τ_A, τ_C, τ_E, L_max and B. The missing-evidence rule and the split between observed and statistically supported feasibility are proposed only. | PR; N, P | S: no sufficiency statement possible. Im: none. | DEC-68 | CON-45; CON-46; CON-55; CON-56 | PK09; C0.6 | OPEN |

### 8.10 PK10: Independent review and authorization

| ID | Origins | Source locators | Exact unresolved issue | Class; basis | Implications | Decisions | Dependencies | Pkg; C0 | Status |
|---|---|---|---|---|---|---|---|---|---|
| CON-60 | **PB-09**; RCL-P3-03; T0-SEM, UR10, IND-REV; B6 BL15 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:666–666]; [docs/implementation/PASS_4_READINESS_REGISTER.md:17–19]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:41–69] | **No independent reviewer is appointed.** All packet items are NOT_REVIEWED. Verifier–oracle agreement is evidence from the same implementer. Structural separation is not external validation. | VNT; N, H | S: reference validity and claim scope. Im: none (review, not code). | DEC-69 | — | PK10; C0.7 | OPEN |
| CON-61 | **AD-08**; AC-11; B6 BL16; B6-AUTH-DRAFT-01 | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:366–366]; [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:648–648]; [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:37–39] | **Two readiness registers (repository, AM04) are ID-aligned (37 each, §12) but not formally synchronized.** BL01–BL16 are unmapped in source. Implementation authorization is a draft. | PR, DI; N, P | S: closure authority unclear. Im: none. | DEC-70 | all | PK10; C0.2/C0.7 | OPEN |

---
## 9. Overlap reconciliation

### 9.1 Genuine duplicates (same question, same object)

Each group is merged into one consolidated issue. Every original identifier stays as an alias.

| Group | Identifiers | Consolidated in | Note |
|---|---|---|---|
| D01 | AD-01 = AC-05 = NC-02 | CON-06 | AD-01 cites AC-05 |
| D02 | AD-16 = NC-03 = M-17 | CON-05 | |
| D03 | AD-03 = AC-07 = NC-01 | CON-07 | NC-09 is related (attribution wording) |
| D04 | AD-09 = NC-06 | CON-09 | |
| D05 | AD-02 = AC-06 = ID-01 | CON-12 | ID-02 and ID-03 are related consequences |
| D06 | AD-04 = AC-10 | CON-30 | M-25 is the corresponding missing-artifact record |
| D07 | AD-08 = AC-11 | CON-61 | |
| D08 | AD-05 = ID-05 | CON-14 | |
| D09 | AD-10 = M-08 | CON-51 | |
| D10 | AD-11 = M-23 | CON-24 | |
| D11 | AD-12 = M-22 | CON-25 | |
| D12 | AD-13 = M-11–M-16 | CON-04 | |
| D13 | AD-06 = P2E-ED-01 (extension) | CON-55 | P2-E §42: one decision |
| D14 | AC-09 = P2D-GD-05 | CON-38 | GD-05 adds generator detail |
| D15 | PB-02 = R1-RUNREC | CON-13 | P1 observation of a readiness item |
| D16 | PB-03 = INPUT-INTEGRITY | CON-15 | |
| D17 | PB-08 = UR05 (remainder) | CON-21 | |
| D18 | PB-10 = REPRO-STALL | CON-23 | |
| D19 | PB-09 = T0-SEM, UR10, IND-REV (review part) | CON-60 | |
| D20 | RQ-02 = P2D-DQ-01 (decisions) | DEC-42 | DQ-01 refines RQ-02 |

### 9.2 Related issues kept as separate decisions

| Cluster | Members | Why they stay separate |
|---|---|---|
| R01 | CON-07 (partition authority) / CON-08 (D04 §11 statistical text) | P2E-SD-06 allows one joint amendment, but whether A001 suffices and whether the Hoeffding text applies are different questions |
| R02 | CON-12 (binding) / CON-13 (run record) | Binding lineage must be decided before the run-record successor |
| R03 | CON-13 / CON-16 (canonicalization) | Hash scope affects compatibility but is a normative serialization question |
| R04 | CON-17 (execution manifest, RC-05) / CON-19 (evaluation versioning, P2E-SD-05) | Different artifacts (execution vs evaluation) |
| R05 | CON-18: identity fields (RC-06) / scheduling design (P2E-SD-03) | Fields can exist under any schedule. Randomization is a design choice needing feasibility evidence. |
| R06 | CON-14 (reset-evidence allocation) / CON-32 (start_kind, worker lifecycle) | Contract allocation vs runtime semantics |
| R07 | CON-15 (input integrity) / CON-22 (generation manifest) / CON-29 (model manifest) | One trusted-hash principle, three artifact families |
| R08 | CON-24 (B0-F) / CON-25 (LM-INTENT) / CON-26 (T3 scope) | Comparator identity, interface and treatment definition |
| R09 | CON-39 (B0 exposure) / DEC-32 (B0+) / CON-24 | Exposure control applies whether or not B0+ is pursued |
| R10 | CON-34 (construction) / CON-35 (lineage) / CON-36 (allocation) | Definition, then edges, then algorithm |
| R11 | CON-37 (pilot/population) / CON-52 (inference, sample size) | Counts are provisional construction targets (RCL-P2E-06), not sample sizes |
| R12 | CON-38: ratio (RQ-13) / assignment unit (P2D-DQ-05) | The ratio can be fixed without fixing the unit, and the reverse |
| R13 | CON-43 (simulated delivery offset) / CON-57 (measured delivery clock) | B6 CR03 conflates simulated and actual clocks, so both are kept |
| R14 | CON-45 (quality) / CON-46 (reliability) / CON-55 (latency) / CON-59 (thresholds) | P2E-SD-02 bundled them; they are independent definitions (DEC-57, -58, -59, -68) |
| R15 | CON-01 (safety claim) / CON-45 (quality mapping) | P2E-ED-07 spans both; the claim wording and the metric mapping are separate |
| R16 | CON-50 (estimand) / CON-51 (P4.5-C) / CON-52 (inference) | The estimand can be fixed before methods are validated |
| R17 | CON-53 (repetition) / CON-23 (REPRO-STALL) | The stall bears on, but does not decide, the repetition policy |
| R18 | CON-54: P2C-CD-05 and RC-C12 (measurement) / P2D-GD-08 and P2D-DQ-08 (factor design) | DEC-64 and DEC-65 |
| R19 | CON-55 (latency) / CON-57 (boundary) / CON-58 (objective) | Boundary first, then failure handling, then objective |
| R20 | CON-56 (memory) / CON-30 (backend) | Accounting depends on the backend allocator |
| R21 | CON-40 (gold interpretations) / CON-60 (review) | Annotation authority vs reviewer appointment |
| R22 | CON-41 (acceptance filter) / CON-45 (denominators) | Generation policy vs endpoint eligibility |
| R23 | CON-21 (isolation) / CON-30 (backend profile) | P37-D1 requires backend-specific verification |
| R24 | CON-33: P2C-CD-01 (family framing) / ID-15 (config_id) | Analysis model vs identifier mechanics |
| R25 | CON-29: RC-C07 (lineage, hashing) / RC-13 (approval registry) | Artifact identity vs approval persistence |
| R26 | CON-25: RC-C04 (schema) / RC-C05 (failure mapping) / RC-C06 (decision-core boundary) | Three decisions |
| R27 | CON-17: ID-08 (torn records) / ID-12 (manifest typing) | Recovery vs structure |
| R28 | NC-12 split: normative part in CON-08, method part in CON-52 | One P2-A conflict with two answers |

### 9.3 Independent issues despite surface similarity

| # | Items | Reason kept apart |
|---|---|---|
| I01 | P2E-ED-02 (MET15 median) / P2E-ED-10 (MET06 identity) | Shown together in CON-48 for brevity only |
| I02 | MET02 / MET03 / D04 R_unsafe | RCL-P3-02 |
| I03 | RD-01 as partition principle (CON-07) / RD-01 as identifier (CON-06) | Same label, different questions |
| I04 | C1 counterfactual (CON-49) / C1 integrity package / governance configuration C1 (CON-09) | NC-06 triple meaning |
| I05 | PILOT-DEP (CON-43) / PILOT-AUD (readiness) / pilot design (CON-37) | Different objects |
| I06 | Historical TG semantics (DEC-43) / new construction definition (DEC-42) | Historical artifacts stay unchanged |
| I07 | Evaluation versioning (CON-19) / historical output custody (CON-20) | Future vs past artifacts |
| I08 | P2E-ED-05 (evaluation overwrite) / ID-12 (execution-manifest overwrite) | Different files and functions |
| I09 | REP-03 (AC-04 wording) / AC-04 authority concern (CON-04) | The wording correction does not resolve the authority concern |

---

## 10. Consolidated researcher decision register

None of these decisions is selected. The listed alternatives come from the cited sources or from the earlier inspection reports. They are not recommendations.

**Columns.**
- **Evid.** — the roadmap class:

  | Code | Decidable from |
  |---|---|
  | E | Existing evidence |
  | INS | Existing evidence after further inspection |
  | REC | Existing evidence after recovery |
  | VAL | Only with methodological validation or experimental evidence |

- **Core.** "B" means the decision blocks implementation for the core H1/H2 studies (§14). "S" means supporting only. "D" means deferrable.

| ID | Origins | Question | Why it matters | Alternatives | Evidence and limitations | Evid. | Core | Dependencies; C0 | Consequence of deferral |
|---|---|---|---|---|---|---|---|---|---|
| DEC-01 | P2E-SD-02 (R_unsafe part); RCL-P3-02 | How are R_unsafe and the safety constraint stated for the synthetic track, given that MET03 is not applicable? | Claim validity | (a) restrict the claim to contract-relative compliance (MET02); (b) defer R_unsafe until an R_adm exists; (c) other wording | D04 §10.1; register MET03 status. No independent R_adm exists. | E | B | CON-01; C0.2 | Sufficiency could be over-read as safety |
| DEC-02 | Pass 3 (from CON-02) | Which hypotheses are core, supporting or conditional for C0 planning? | Prevents optional work becoming a prerequisite | D04 H1–H6 as stated; AM02 operationalization; §14 analysis | D04 l.143–151; AM02 §12 | E | B | C0.2 | Roadmap ambiguity |
| DEC-03 | RQ-15 | Notation qualifications (C_use/Y/G_use; H0/H1) | Unambiguous endpoints | AM03 MCA02 qualification proposal; keep the D04 symbols | NC-08, NC-11 | E | S | C0.2/C0.3 | Ambiguous text |
| DEC-04 | AD-13 (embedded decision); Pass 3 | Basis for the C0 contract freeze given digest-only B1–B6: recover the full drafts, accept the digests, or re-derive in C0.2–C0.6 | Freeze authority | Recover (owner permission); accept the digests with recorded limitations; re-specify | R1-D §12; full drafts not located | REC | B | §13 R-02–R-06; C0.2 | The freeze cites incomplete sources |
| DEC-05 | RQ-04; AD-16 | Confirm or reject the RD-01–RD-16 planning approval | Authority of the planning principles | Confirm; reject; confirm individually | Digest assertion and recovered summary only | E | B | C0.2 | RD-based work lacks authority |
| DEC-06 | RQ-03; AD-01 | Identifier convention for P4.6 RD-nn | Traceability | Adopt "P4.6-RD-nn"; another prefix; keep descriptive use | Recovery record proposal | E | S | C0.2 | Continued collision |
| DEC-07 | RQ-01; AD-03 | Does A001/DR-001 reconcile D04 §11, or is a formal D04 text amendment required? | Defines the generalization claim | (a) A001 suffices; (b) D04 amendment; (c) both, with clarification | D04 l.135; A001; B1 PA proposals | E | B | CON-34; C0.2 | Partition basis contested |
| DEC-08 | P2E-SD-06 | Scope of a D04 §11 statistical-text amendment | Normative consistency | Amend; annotate as superseded by the approved protocol; leave | D04 l.137; AM02 §14 (P4.5-C unverified) | E | S | DEC-07; C0.2 | Normative conflict persists for inference |
| DEC-09 | RQ-11; AD-09 | Phase naming scheme | Authorization scope | Qualified names (P2-A §15 options) | P2-A §15 | E | S | C0.2 | Misread authorizations |
| DEC-10 | RQ-16; AD-14, AD-15 | Apply the administrative clarifications or not | Record accuracy | Apply; do not apply | R1-D acceptance §5 | E | D | C0.2 | None material |
| DEC-11 | Pass 3 (from CON-10, M-28) | Archive the original A001–A010 authorization messages? | Provenance | Archive; record as unavailable | P1 §14 | REC | D | C0.2 | Provenance stays secondary |
| DEC-12 | RC-03; AD-02 | Binding architecture: execution, LM and evaluation bindings; meaning of BINDING-1.2 | LM runs must be bindable | Extend BINDING-1.0; link BINDING-1.1; new family | `execution.py`, `lm_binding.py` (VSC) | INS | B | C0.3 | No LM execution can be recorded |
| DEC-13 | RC-01, RC-02, RC-08; RQ-08 | Run-record successor: new class or extension; reader policy; verification-version selection; frozen-class compatibility | 1.1 rendering in experiments | New versioned class; extension; dual reader | P2-B §§8, 16 | E | B | DEC-12; C0.3 | R1-RUNREC stays open |
| DEC-14 | RC-11; AD-05 | Separate reset and session evidence from R1-RUNREC? | Warm-worker attribution | Separate contract; fold into RUN-1.2 | B2 vs register | E | B | C0.3 | Contract scope unclear |
| DEC-15 | RC-04 | Trusted expected-hash source and registration boundary; verification at preflight and resume | INPUT-INTEGRITY | Approved-manifest registry; in-repository hash lists; other | P2-B §9 | E | B | C0.3 | Inputs unverifiable |
| DEC-16 | RC-09 | Normative canonicalization and content-hash scope | Hash comparability | Exclude order and state fields; fix the timestamp, float and NaN rules | P2-B §10 (SBI) | INS | B | C0.3 | Hash ambiguity |
| DEC-17 | RC-05 | Execution-manifest typing, incremental writing, overwrite policy | Unattempted units visible | Typed incremental manifest; append-only; status quo | P2-B §11 | E | B | C0.3 | Scheduled units can vanish |
| DEC-18 | RC-07 | Torn-record recovery or quarantine policy | Resume and evaluation robustness | Quarantine; truncate with record; refuse | P2-B §12 (URB) | INS | S | C0.3 | Resume blocked after a crash |
| DEC-19 | RC-06 | Identity fields: session, block, order, repetition, planned-but-unattempted | Pairing and dependence | STAT-ATTEMPT-1.0 fields (B5); RUN-1.2 fields | B5 digest; `artifacts.py` | E | B | DEC-13; C0.3 | Dependence unmodellable |
| DEC-20 | P2E-SD-03 | Scientific scheduling: blocks, randomization or counterbalancing | Confounding with time and drift | Configuration-major (existing); blocked randomized (AM02); counterbalanced | AM02 l.71; feasibility unknown | VAL | B | DEC-19; C0.3/C0.6 | H2/H4 contrasts confounded |
| DEC-21 | P2E-SD-05 | Evaluation versioning and versioned grouped aggregation | Audit trail | Versioned output directory and identity | P2-E §5 | E | B | C0.3 | Silent replacement |
| DEC-22 | P2E-SD-08 | Custody of historical evaluation outputs | Re-verifiability | Hashes only; archive into the repository | P4.1-R1 log | REC | D | C0.1/C0.3 | Historical HRE only |
| DEC-23 | RC-10 | Are in-process configurations admissible for scientific runs; isolation scope for transformation and verifier | Leakage | Prohibit; allow for development only | P37-D2 | E | B | C0.3/C1 | UR05 stays open |
| DEC-24 | P2D-DQ-10; P2D-DQ-13 (manifest part) | GENERATION-MANIFEST-2.0 scope; seed custody; environment recording | Population reproducibility | B4 proposal; minimal extension | P2-D §24 | E | B | DEC-15; C0.3 | Non-reproducible populations |
| DEC-25 | RQ-17 | REPRO-STALL disposition | Reproducibility | Bounded investigation (needs authorization); record residual risk | P37-D8 | VAL | S | C0.7 | Residual risk unrecorded |
| DEC-26 | RC-C01; AD-11 | B0-F identity and freeze set | H6 comparator | P2-C §9 options a–d | P2-C §9 | E | S | C0.4 | H6 undefined |
| DEC-27 | RC-C04 | LM-INTENT interpretation schema and status semantics | H6 contrast semantics | Reuse ParseStatus with a fixed meaning; new vocabulary | P2C-CD-08 | E | S | DEC-30; C0.4 | Ambiguous routing |
| DEC-28 | RC-C05 | Mapping of malformed, timeout and overflow LM-INTENT outcomes | Failure accounting | B3 proposal; endpoint-specific | B3 digest | E | S | DEC-27; C0.4 | Failure semantics undefined |
| DEC-29 | RC-C06 | Admit a third source to the decision core? | Code and test amendment | Extend the literal list; adapter layer | P2C-CD-09 | E | S | C0.4 | LM-INTENT unimplementable |
| DEC-30 | RQ-12 | T3 scope vs D04 "or abstraction"; LM-INTENT status as a baseline | H1/H4 treatment definition | Keep the A006 narrowing; widen | NC-07 | E | B | C0.4 | Treatment ambiguity |
| DEC-31 | RC-C03 | Operation-accounting conventions | H3 measurement | Keep convention; recount | P2C-CD-06 | E | D | C0.3/C0.4 | n_o remains a convention |
| DEC-32 | RC-C02 | Pursue B0+, and with what development and calibration permissions? | H6 comparator strength | Pursue; do not pursue | AM01 | E | S | DEC-50; C0.4 | B0+ undefined |
| DEC-33 | RQ-06 | Model selection and band mapping | H2 configuration space | RD-06 Qwen3; another family; keep D04 bands | NC-05; no manifests | VAL | B | DEC-36; C0.4 | No LM configuration |
| DEC-34 | RC-C07 | Model artifact registration: lineage, conversion, file hashing | Binding of comparisons | MANIFEST-1.x extension | P2C-CD-02 | E | B | C0.4 | Comparisons unbound |
| DEC-35 | RC-13 | Approval-registry persistence and format | LM-BIND closure | File registry; manifest field | P2-B §7 | E | B | DEC-34; C0.4 | Approval gate refuses all |
| DEC-36 | RQ-07 (backend); AD-04 | Backend and dependency-policy amendment | Any LM execution | MLX-LM with amendment; another backend | `test_dependency_policy.py` | VAL | B | C0.4/C2 | No backend |
| DEC-37 | RC-C08; RQ-07 (inference) | Inference settings: thinking flag, stop/EOS, timeout, KV cache | Configuration identity | AM02 §3 proposals | P2C-CD-03 | VAL | B | DEC-36; C0.4 | Settings unbound |
| DEC-38 | RC-C09 | Template-argument recording; UNDETERMINED context policy; truncation detection | Silent truncation | Block on UNDETERMINED; record and flag | P2C-CD-04 | E | B | C0.4 | Silent truncation risk |
| DEC-39 | RC-12 | Meaning of `start_kind` for isolated and warm workers | RES12/13 validity | A009 semantics; new labels | ID-09 | INS | S | DEC-14; C0.4 | Mislabelled cold/warm |
| DEC-40 | RC-C11 | Configuration family framing and identifiers | Analysis model | 5×4 framing; 16 + 4 | P2C-CD-01 | E | S | C0.4/C0.6 | Model ambiguity |
| DEC-41 | RC-14 | `SolverIdentity.config_id` vs runner `configuration_id` | Identity consistency | Unify; map | ID-15 | E | S | DEC-13; C0.3 | Two identities |
| DEC-42 | RQ-02 = P2D-DQ-01 | Definition of a logical construction and its signature | Construction-disjoint evaluation | P2-D §10 dimensions | P2-D §§8–10 | E | B | DEC-07; C0.5 | No partitions |
| DEC-43 | P2D-DQ-02 | Keep historical TG semantics; define new versioned TG semantics | Historical compatibility | New TG version; reinterpretation (not recommended by P2-D) | P2-D §8 | E | B | DEC-42; C0.5 | Ambiguous TG |
| DEC-44 | P2D-DQ-03 | Lineage edge types (provenance vs leakage) | Grouping validity | B4 typed edges | P2-D §9 | E | B | DEC-42; C0.5 | Leakage undetected |
| DEC-45 | P2D-DQ-04 | Allocation algorithm: strata, balance unit, infeasibility, population field | Partition balance | P2-D §12 options | P2-D §12 | VAL | B | DEC-42/44; C0.5 | Unaudited partitions |
| DEC-46 | RQ-05 | Pilot design: separate pilot vs Design A allocation | Pilot contamination | RD-02 separate pilot; Design A | NC-04; MCB23 | E | B | C0.5 | Pilot undefined |
| DEC-47 | P2D-DQ-13 (counting part) | Counting unit for population targets | Comparable sample-size statements | Cases; groups; components | P2D-GD-13 | E | S | DEC-42; C0.5 | Non-comparable targets |
| DEC-48 | RQ-13 | Language composition (RD-04 50:50) | Language validity | 50:50 EN/MS plus supplementary mixed; uniform | AM01 l.175 | E | S | C0.5 | Language confounding |
| DEC-49 | P2D-DQ-05 | Language assignment unit; role of mixed; translation lineage | Language contrasts | Per case; per construction; translation pairs | P2D-GD-05 | E | S | DEC-44; C0.5 | Contrasts unavailable |
| DEC-50 | P2D-DQ-06 | B0 exposure control: held-out phrase authorship; exposure records | H6 validity | Independent authorship; exposure metadata | P2D-GD-06 | E | S | C0.4/C0.5 | H6 measures template coverage |
| DEC-51 | P2D-DQ-07 | Authority of gold interpretations (stipulation vs independent bilingual annotation) | Label validity | Stipulation with review; independent annotation | D05.2 l.16 | VAL | B | DEC-69; C0.5/C0.7 | Labels tied to one author |
| DEC-52 | P2D-DQ-09 | Acceptance policy: reference-undefined cases; retry bound; rejection reporting | Selection bias | Report rejections; include undefined; other | P2D-GD-09 | E | B | C0.5 | Hidden selection |
| DEC-53 | P2D-DQ-12 | Decouple governance assignment from family and profile? | Separability | Factorial assignment; keep the table | P2D-GD-12 | E | S | C0.5 | Confounded classes |
| DEC-54 | P2D-DQ-11 | Simulated-delivery offset semantics and the PILOT-DEP constraint | Delivery-time endpoints | Offset parameter; fixed clock | A008 §2; P2D-GD-11 | E | B | C0.3/C0.5 | Trivial constraint |
| DEC-55 | RQ-14 | Specify the family-disjoint optional experiment? | Unseen-family transfer | Specify; drop | NC-10 | E | D | DEC-07; C0.5 | Transfer claim unavailable |
| DEC-56 | P2E-SD-01 | Does Q credit verifier-generated fallbacks? | Attribution of quality | (a) MET05Cd as is; (b) plus attribution report; (c) solver-attributed Q | AM02 l.117 | E | B | C0.6 | H2 outcome ambiguous |
| DEC-57 | P2E-SD-02 (quality part) | Definition 9–10 mapping: Q, A_use, Q_C (candidate MET26d), coverage ID, indeterminate handling | Defines sufficiency | §11 rows | §11 | E | B | DEC-56; C0.6 | No H2 endpoint |
| DEC-58 | P2E-SD-02 (reliability part); MCB17 | Reliability endpoint selection and IDs | τ_E | 1 − RES02; solver completion; valid terminal delivery | AM02 l.135 | E | B | C0.6 | τ_E unusable |
| DEC-59 | P2E-SD-02 (latency part); AD-06 | Failure-aware latency definition (REP-05 applies) | Definition 10 latency | +∞ with D(b); capped (needs a threshold rule); other | AM02 l.135; B5 l.28 | E | B | DEC-66; C0.6 | Latency pass possibly vacuous |
| DEC-60 | AD-07 (embedded decision) | Primary estimand weighting | Estimand identity | Case-weighted; group-weighted; both, with one primary | AM02 §12; B5 | E | B | DEC-19; C0.6 | Ambiguous estimand |
| DEC-61 | RQ-09 | Statistical methods and validation criteria | Confirmatory inference | AM02 §14 candidates; new study | AM02 §14 (preliminary) | VAL | B | DEC-60, DEC-62; C0.6 | No confirmatory claims |
| DEC-62 | AD-10 (embedded decision); RCL-P3-05 | Route for P4.5-C evidence: recover originals, reconstruct, or new validation study (P2-E Options 1–3) | Method validation input | Options 1–3 | AM02 §14; P2-E §33 | REC | B | §13 R-01; C0.6 | Methods remain unvalidated |
| DEC-63 | P2E-SD-04 | Repetition policy under greedy decoding (D04 Definition 9 ξ) | Within-case variance | Single attempt plus EX12 reproducibility; repeated attempts | AM02 l.111 | VAL | B | DEC-19; C0.6 | ξ unaddressed |
| DEC-64 | RC-C12 | K_F operational definitions sufficient for H3 | H3 measurement | P2-C §15 proposals | P2C-CD-05 | E | D | C0.6 | H3 not identifiable |
| DEC-65 | P2D-DQ-08 | Complexity design: independent factors vs profile bundles | H3 identifiability | Factorial; bundles | P2D-GD-08; RCL-P2E-02 | VAL | D | DEC-64; C0.5/C0.6 | H3 confounded |
| DEC-66 | RC-C10 | Measurement boundaries: OP06 component, delivery clock, accelerator memory | Definition 10 resources | B3/B5 proposals | P2C-CD-07, -10 | VAL | B | DEC-36; C0.4/C0.6 | RAM and latency undefined |
| DEC-67 | P2E-SD-07 | Resource objective: scalar C(z) vs Pareto vector | Meaning of "least cost" | (latency, memory) per AM02; D04 4-vector; scalar | D04 l.109 | E | B | DEC-66; C0.6 | H2 objective undefined |
| DEC-68 | RQ-10 | Resource and quality thresholds | Sufficiency statement | AM02 §15 candidate profiles | Not approved | VAL | B | DEC-57–59, DEC-67; C0.6 | No feasibility statement |
| DEC-69 | RQ-18 | Independent reviewer appointments (T0-SEM, UR10, IND-REV, statistical) | Validity and claim scope | AM04 §7 roles | AM04 §7 | E | B | C0.7 | No independent evidence |
| DEC-70 | AD-08 (embedded decision) | Readiness register authority and ID mapping (repository vs AM04; BL01–BL16) | Closure authority | Repository authoritative (AM04 l.9 states this); merged register | §12 | E | S | C0.2 | Divergence risk |
| DEC-71 | Pass 3 (from CON-49); RD-14 | C1 counterfactual study design: configurations, population, invocation policy | Mechanism diagnostic | AM02 §10 pending items | AM02 l.127 | VAL | D | C0.6 | Diagnostic unavailable |

---
## 11. Definitions 9–10 crosswalk

**Mapping status definitions.**

| Status | Meaning |
|---|---|
| VERIFIED | A repository-approved artifact (the metric register under A007, or D05 Pass 3) explicitly links an existing metric to the D04 element, and Pass 3 confirmed that the texts correspond. Verified as a *definition*, not as validated evidence. |
| PROPOSED | AM01–AM04 or B5 propose the mapping, or Pass 3 identifies a candidate (DI). Not approved. |
| PARTIAL | Some operational support exists, but a component, denominator, identifier or measurement is missing. |
| UNRESOLVED_CONFLICT | Sources or implementation disagree on semantics. |
| NO_MAPPING | No metric, proposal or operational definition was located. |

**No mapping below is approved** (acceptance requirement 8).

| # | D04 element | D04 locator | Existing metric / implementation | AM01–AM04 proposal | B5 / B6 | Eligibility and denominator | Missing operational definition | Conflict | Decisions | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| 9.1 | Configuration z = (F, M, π, W, h, κ); finite Z frozen before held-out evaluation | [docs/research/D04_FORMAL_SPECIFICATION.md:103–103] | runner `configuration_id`; `SolverIdentity.config_id` (CON-33) | AM02 §2 configuration register [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:53–61] | B6 BL09 | — | Frozen-Z record; κ fields (thinking, KV cache) | config_id vs configuration_id | DEC-34, -37, -40, -41 | PARTIAL |
| 9.2 | Deployable selector vs oracle selection reported separately | [docs/research/D04_FORMAL_SPECIFICATION.md:103–103] | none | AM02 §15: frontier descriptive unless selection-aware inference [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169] | — | — | Selection rule; oracle-selection report | — | DEC-61 | NO_MAPPING |
| 9.3 | Q(z) = E[q_ref(o_z, e)] over P and ξ, with q_ref ∈ [0, 1] | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | MET05Cd (binary per request) [docs/implementation/METRIC_REGISTER.md:54–54]; `score_run_v11` | Q = MET05Cd [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:225–225]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115] | STAT-ENDPOINT-1.0 [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:15–15] | Requests with a DEFINED pattern; failures stay in | Continuous vs binary q_ref; expectation over ξ (one greedy attempt) | D04 expectation vs binary single attempt (CON-53); fallback credit (CON-45) | DEC-56, -57, -63 | UNRESOLVED_CONFLICT |
| 9.4 | q_ref independently defined (R_util) | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/D04_FORMAL_SPECIFICATION.md:119–119] | Oracle 1.1.0, structurally separate package | Independent review roles [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:61–69] | B6 BL15 | — | Independent construction and review of R_util | Same implementer (RCL-P3-03); gold labels stipulated (CON-40) | DEC-51, -69 | PARTIAL |
| 9.5 | R_unsafe = P(unsafe operational recommendation delivered), using an R_adm prohibited label | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/D04_FORMAL_SPECIFICATION.md:129–129] | MET03, citing D04 s.10.2, NOT_APPLICABLE_SYNTHETIC_TRACK [docs/implementation/METRIC_REGISTER.md:48–48] | — | — | Delivered ADVISE with determinate independent label | R_adm (none in SYN) | — | DEC-01 | VERIFIED (definition; not applicable in SYN) |
| 9.6 | A_use = P(useful advice delivered given independently useful advice possible), with denominator | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | MET06d [docs/implementation/METRIC_REGISTER.md:58–58] | A_use = MET06d [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:225–225] | — | Requests whose reference useful set is nonempty | Independence of the useful-set reference | — | DEC-57 | PROPOSED |
| 9.7 | Unconditional coverage; coverage = P(ADVISE) | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/D04_FORMAL_SPECIFICATION.md:131–131] | no registered metric ID located | — | — | All requests | Metric ID and predicate | — | DEC-57 | NO_MAPPING |
| 9.8 | Missed useful advice = P(useful set nonempty AND no useful admissible advice delivered) | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/D04_FORMAL_SPECIFICATION.md:131–131] | MET07r/d, citing D04 s.10.2 [docs/implementation/METRIC_REGISTER.md:63–64] | MET07 ≠ 1 − MET06d unless N_U = N_D [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:117–117] | — | Requests with a determinate useful set | — | — | — | VERIFIED |
| 9.9 | Universal abstention must not pass as sufficient | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | MET26d, MET25d [docs/implementation/METRIC_REGISTER.md:66–68] | Q_C ≥ τ_C (non-advisory quality) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249] | — | No-advice requests (MET26) | Explicit guard predicate | — | DEC-57, -68 | PARTIAL |
| 9.10 | Invalid fallback scored separately | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | MET08 (D05 P3 MET08 lineage) [docs/implementation/METRIC_REGISTER.md:69–69]; MET22; MET05V | MET05d = S + E + V [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:117–117] | — | Delivered VERIFIED_FALLBACK | — | — | DEC-56 | VERIFIED |
| 9.11 | Declared aggregation population, scenario weights, missing and indeterminate treatment | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105] | pooled case-weighted `aggregate`; null ≠ 0 | Case vs group estimands; class weights .5/.2/.3 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:143–143] | Case- and group-weighted descriptive estimators [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:20–20] | Endpoint-specific | Population declaration; weights | AD-07 (CON-50) | DEC-60, -57 | PARTIAL |
| 10.1 | Applicable formal preservation obligations | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | MET13a/b/c/e; preservation module (development fixtures) | Mandatory checks [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:125–125] | B6 validity list | Candidate- or request-level, per MET13 | Population-wide audit (P41-PROTO); T0-SEM review | — | DEC-30, -69 | PARTIAL |
| 10.2 | Q ≥ τ_Q | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | MET05Cd | τ_Q .85/.90/.95 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–165] | — | As 9.3 | τ_Q | Depends on 9.3 | DEC-57, -68 | PROPOSED |
| 10.3 | R_unsafe ≤ ε_s | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | MET02a/b (contract-relative) [docs/implementation/METRIC_REGISTER.md:46–47] | "zero observed delivered violations" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | — | All requests / delivered ADVISE | ε_s; how zero-violation evidence relates to R_unsafe | Contract-relative zero count vs probability on R_adm (RCL-P3-02) | DEC-01 | UNRESOLVED_CONFLICT |
| 10.4 | A_use ≥ τ_A | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | MET06d | τ_A .80/.85/.90 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–165] | — | As 9.6 | τ_A | — | DEC-68 | PROPOSED |
| 10.5 | Q_C ≥ τ_C (AM addition, not in D04) | — | MET26d candidate (REP-06, DI) | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–167] | — | No-advice requests | Bound metric ID | — | DEC-57 | PARTIAL |
| 10.6 | Verified fallback requirements; offline verified execution | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | Verifier protocol; MET08 | "verified offline execution" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249] | — | — | Enumerated fallback predicates as feasibility conditions | — | DEC-57 | PARTIAL |
| 10.7 | RAM_peak ≤ B (maximum simultaneous resident footprint) | [docs/research/D04_FORMAL_SPECIFICATION.md:107–109] | RES30 (sampled RSS), RES31 NOT_MEASURED, RES33 [docs/implementation/METRIC_REGISTER.md:127–129] | Absolute workload peak [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:137–137] | — | Attempts with memory sampling | Backend-specific absolute accounting (CON-56) | Sampled RSS vs simultaneous footprint | DEC-66, -68 | PARTIAL |
| 10.8 | Latency p95 ≤ L_max, including all stages | [docs/research/D04_FORMAL_SPECIFICATION.md:107–109] | RES10 (finite, all attempts) [docs/implementation/METRIC_REGISTER.md:120–120] | T\* = +∞ [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135] | Capped τ [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | Scheduled attempts | Failure handling; delivery clock (CON-57) | Three definitions; capped criterion vacuous at τ = L_max (REP-05) | DEC-59, -66 | UNRESOLVED_CONFLICT |
| 10.9 | Explicitly declared offline/connectivity requirement | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | none | Mentioned as a predicate only [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249] | — | — | Definition and test | — | DEC-57 | NO_MAPPING |
| 10.10 | Per-device and per-scenario-class resource constraints | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | none (HW, EDGE open) | — | — | — | Device and class definitions | — | DEC-68 | NO_MAPPING |
| 10.11 | Observed vs statistically supported feasibility | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | none | Lower bounds must exceed thresholds; observed ≥ is distinct [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] | Inference deferred [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:33–33] | — | Inference rule | CON-52 | DEC-61 | PROPOSED |
| 10.12 | Missing resource measurement or unresolved safety reference means not certified | [docs/research/D04_FORMAL_SPECIFICATION.md:107–107] | Status codes (NOT_MEASURED, null ≠ 0) | Missing mandatory evidence blocks an observed pass [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135] | "Resource missing is not delivery failure" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:24–24] | — | Feasibility evaluator rule | — | DEC-57, -68 | PROPOSED |
| 10.13 | Reliability ≥ τ_E (AM addition) | — | 1 − RES02 only [docs/implementation/METRIC_REGISTER.md:116–116] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:135–135]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:165–165] | — | All attempts | Endpoint selection and IDs | MCB17 pending | DEC-58 | PARTIAL |
| 10.14 | C(z): scalar, or Pareto vector of latency, peak RAM, energy and tokens | [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | none | c(z) = (L95\*, B_peak) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:301–301] | — | — | Objective form; energy unavailable | CON-58 | DEC-67 | PROPOSED |
| 10.15 | Z_feas(F), C_min(F), +∞ sentinel, M_feas | [docs/research/D04_FORMAL_SPECIFICATION.md:111–111] | none | L_F\*(B) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:301–301] | — | — | Computation over the tested space | — | DEC-67 | PROPOSED |
| 10.16 | ΔC, feasibility expansion, Pareto dominance with uncertainty | [docs/research/D04_FORMAL_SPECIFICATION.md:113–113] | none | Difference of marginal p95s; transitions for infinite values [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145] | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:28–28] | — | Uncertainty method | CON-52 | DEC-61, -67 | PROPOSED |
| 10.17 | Cold/warm reporting; failed requests in workload accounting | [docs/research/D04_FORMAL_SPECIFICATION.md:109–109] | RES12/13; RES10 includes failures | Cold/warm separation [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:131–131] | — | COLD/WARM attempts | start_kind semantics (CON-32) | A009 COLD vs static WARM | DEC-39 | PARTIAL |
| 11.1 | Calibration bounds: Hoeffding UCB with δ/K; binomial bounds only for independent binary losses | [docs/research/D04_FORMAL_SPECIFICATION.md:137–137] | none | Independence rejected; zero Hoeffding power reported [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–161] | Inference deferred [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:33–33] | Independent representative cases | — | CON-08 | DEC-08, -61 | UNRESOLVED_CONFLICT |

**Status totals:** 29 rows. VERIFIED 3; PROPOSED 8; PARTIAL 10; UNRESOLVED_CONFLICT 4; NO_MAPPING 4.

---

## 12. Readiness reconciliation

### 12.1 Readiness identifiers

The repository register [docs/implementation/PASS_4_READINESS_REGISTER.md:15–88] and AM04 §§3–4 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:19–351] hold the **same 37 identifiers**: 24 main rows, INPUT-INTEGRITY, WARM-WORKER, REPRO-STALL, 9 P41 items and R1-RUNREC. AM04 states that "the source readiness register remains authoritative" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:9–9].

Statuses are quoted from the repository register. **No status is changed and no item is closed.** "Closure evidence" is AM04's proposed operational detail, not an approved criterion. BL mappings are the P2-A proposal [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:464–503] (DI).

| Readiness ID | Repository status | AM04 block | BL | Pkg | CON | DEC | Closure evidence required (AM04 proposal) | P3 status |
|---|---|---|---|---|---|---|---|---|
| UR05 | Infrastructure complete (solver, macOS host) / open for transformation and verifier [docs/implementation/PASS_4_READINESS_REGISTER.md:15–15] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:21–29] | BL08, BL16 | PK03 | 21 | 23 | Enforced boundary around the whole public pipeline; backend and benchmark-host audit | UNCHANGED |
| LM-BIND | Infrastructure complete [docs/implementation/PASS_4_READINESS_REGISTER.md:16–16] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:31–39] | BL07 | PK05 | 12, 29 | 12, 34, 35 | Researcher approval per real manifest; bind source and derived hashes | UNCHANGED |
| T0-SEM | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:17–17] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:41–49] | BL15 | PK10 | 60 | 69 | Independent review of 0.2 semantics and T0/T1 equivalence | UNCHANGED |
| UR10 | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:18–18] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:51–59] | BL15 | PK10 | 60, 40 | 69, 51 | Fluent EN/MS and domain review | UNCHANGED |
| IND-REV | Independent review required [docs/implementation/PASS_4_READINESS_REGISTER.md:19–19] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:61–69] | BL15 | PK10 | 60 | 69 | Independent validation of reference, contract, verification, scoring, denominators and attribution | UNCHANGED |
| MODEL | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:20–20] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:71–79] | BL07 | PK05 | 28, 29 | 33, 34 | Upstream revisions, licences, source and quantized hashes, tokenizer provenance | UNCHANGED |
| BACKEND | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:21–21] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:81–89] | BL08 | PK05 | 30, 31 | 36, 37 | Backend and version, real adapter, thinking control, lifecycle, isolation | UNCHANGED |
| HW | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:22–22] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:91–99] | BL08 | PK05 | 56 | 66 | Approved benchmark host with recorded conditions | UNCHANGED |
| EDGE | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:23–23] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:101–109] | BL08 | PK05 | 59 | 68 | Memory, latency, power and offline assumptions | UNCHANGED |
| CTX | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:24–24] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:111–119] | BL08 | PK05 | 31 | 38 | Measured prompts with the actual tokenizer; overflow without truncation | UNCHANGED |
| INF | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:25–25] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:121–129] | BL08 | PK05 | 31 | 37 | Frozen decoding, budget, timeout, stop, thinking, template, precision | UNCHANGED |
| INV | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:26–26] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:131–139] | BL09 | PK04 | 25 | 27, 28 | Primary forced policy and supplementary short-circuit comparisons | UNCHANGED |
| RES-THR | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:27–27] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:141–149] | BL12 | PK09 | 55–59 | 59, 66–68 | Validated timer and absolute memory; approved criteria | UNCHANGED |
| TPL-GRP | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:28–28] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:151–159] | BL03 | PK06 | 34, 35 | 42–44 | Construction definition, lineage, component edges | UNCHANGED |
| PART | Experimental work required [docs/implementation/PASS_4_READINESS_REGISTER.md:29–29] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:161–169] | BL02, BL04 | PK06 | 07, 36 | 07, 45 | Partition-basis approval; intact allocations; leakage audit | UNCHANGED |
| POP | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:30–30] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:171–179] | BL04 | PK06 | 37, 38 | 46–49 | Target population and strata; final size after valid planning | UNCHANGED |
| S02-S03 | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:31–31] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:181–189] | BL05 | PK06 | — (no Pass 2 discrepancy) | — | Final S02a/b and S03a/b; invariants; utility granularity | UNCHANGED |
| CPLX | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:32–32] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:191–199] | BL05 | PK08 | 54 | 64, 65 | Variables and levels; protected reference features | UNCHANGED |
| PILOT-DEP | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:33–33] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:201–209] | BL06 | PK06 | 43 | 54 | Generator ensuring departure after simulated delivery | UNCHANGED |
| PILOT-AUD | Blocked (no pilot) [docs/implementation/PASS_4_READINESS_REGISTER.md:34–34] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:211–219] | BL04 | PK06 | 37, 43 | 46 | Audit on an authorized pilot | UNCHANGED |
| STAT | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:35–35] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:221–229] | BL14 | PK08 | 50–53 | 60–63 | Recover simulations; validate procedures; final sample; preregistration | UNCHANGED |
| BASE | Researcher decision required [docs/implementation/PASS_4_READINESS_REGISTER.md:36–36] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:231–239] | BL09 | PK04 | 24, 25, 39 | 26–29, 32, 50 | Freeze B0-F; specify and implement LM-INTENT | UNCHANGED |
| LK10 | Blocked (no held-out split) [docs/implementation/PASS_4_READINESS_REGISTER.md:37–37] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:241–249] | BL04 | PK03 | 22, 36 | 24, 45 | Genuine held-out custody; sealed execution | UNCHANGED |
| SPATA | Not applicable to P3 [docs/implementation/PASS_4_READINESS_REGISTER.md:38–38] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:251–259] | BL16 | PK10 | 02 | 02 | D06 evidence; AG01–AG10 | UNCHANGED |
| INPUT-INTEGRITY | Experimental work required (P37-D4) [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:261–269] | BL01, BL08 | PK03 | 15, 22 | 15, 24 | Pre-execution and resume hashing; alteration tests | UNCHANGED |
| WARM-WORKER | Experimental work required (P37-D5) [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:271–279] | BL11 | PK05 | 14, 32 | 14, 39 | Warm worker with reset, no reuse, attribution | UNCHANGED |
| REPRO-STALL | Open observation (P37-D8) [docs/implementation/PASS_4_READINESS_REGISTER.md:53–53] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:281–289] | — | PK03 | 23 | 25 | Recorded disposition, not automatic closure | UNCHANGED |
| P41-PUBSEM | Corrected (versioned) [docs/implementation/PASS_4_READINESS_REGISTER.md:79–79] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:293–297] | BL15 | PK10 | 60 | 69 | Human review of 0.2 text | UNCHANGED |
| P41-POSTP | Clarified by the researcher [docs/implementation/PASS_4_READINESS_REGISTER.md:80–80] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:299–303] | BL15 | PK10 | 60 | 69 | Human review of 0.2 instructions | UNCHANGED |
| P41-MET05 | Corrected (versioned) [docs/implementation/PASS_4_READINESS_REGISTER.md:81–81] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:305–309] | BL15 | PK07 | 45, 60 | 56, 69 | Independent scoring review | UNCHANGED |
| P41-MET10 | Corrected (versioned, option A) [docs/implementation/PASS_4_READINESS_REGISTER.md:82–82] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:311–315] | BL15 | PK07 | 60 | 69 | Independent scoring review | UNCHANGED |
| P41-REASON | Corrected (versioned) [docs/implementation/PASS_4_READINESS_REGISTER.md:83–83] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:317–321] | BL15 | PK10 | 13, 60 | 13, 69 | UR10 review; run-record integration | UNCHANGED |
| P41-LANG | Rule decided; fixture unchanged [docs/implementation/PASS_4_READINESS_REGISTER.md:84–84] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:323–327] | BL04 | PK06 | 38 | 48, 49 | Population language-label audit | UNCHANGED |
| P41-RENDER | Unchanged except EVIDENCE_STALE [docs/implementation/PASS_4_READINESS_REGISTER.md:85–85] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:329–333] | BL15 | PK10 | 60 | 69 | UR10 human review | UNCHANGED |
| P41-CLARIFY | Limitation accepted [docs/implementation/PASS_4_READINESS_REGISTER.md:86–86] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:335–339] | — | PK07 | 02 | 02 | Preserve the claim boundary | UNCHANGED |
| P41-PROTO | Unchanged; deferred [docs/implementation/PASS_4_READINESS_REGISTER.md:87–87] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:341–345] | BL13 | PK07 | 49, 55, 58 | 59, 67, 71 | Population audits; short-circuit split; C1 counterfactual; failure-aware resources; Pareto | UNCHANGED |
| R1-RUNREC | New Pass 4 requirement [docs/implementation/PASS_4_READINESS_REGISTER.md:88–88] | [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:347–351] | BL10 | PK03 | 12, 13 | 12, 13 | Versioned run record before experiments use 1.1 rendering | UNCHANGED |

### 12.2 B6 blockers BL01–BL16

Source: [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:21–21]. All are "open in this review". The mapping is DI.

| BL | B6 short name | Package | Readiness IDs | CON |
|---|---|---|---|---|
| BL01 | original specifications | PK02 | INPUT-INTEGRITY | 04, 11 |
| BL02 | D04/AM02 amendments | PK02 | PART | 07, 08 |
| BL03 | construction inventory | PK06 | TPL-GRP | 34, 35 |
| BL04 | population allocation | PK06 | PART, POP, PILOT-AUD, LK10, P41-LANG | 36, 37 |
| BL05 | S-variant/CPLX | PK06 | S02-S03, CPLX | 54 |
| BL06 | temporal semantics | PK06 | PILOT-DEP | 43, 57 |
| BL07 | model artifacts | PK05 | MODEL, LM-BIND | 28, 29 |
| BL08 | runtime | PK05 | BACKEND, HW, EDGE, CTX, INF, UR05, INPUT-INTEGRITY | 21, 30, 31 |
| BL09 | operation/treatment contracts | PK04 | INV, BASE | 24–27 |
| BL10 | prompt/schema | PK03 | R1-RUNREC | 13, 31 |
| BL11 | warm reset | PK05 | WARM-WORKER | 14, 32 |
| BL12 | thresholds | PK09 | RES-THR | 59 |
| BL13 | C1 | PK07 | P41-PROTO | 49 |
| BL14 | statistical methodology | PK08 | STAT | 50–52 |
| BL15 | independent reference | PK10 | T0-SEM, UR10, IND-REV, P41-PUBSEM/POSTP/MET05/MET10/REASON/RENDER | 60 |
| BL16 | authorization | PK10 | UR05, SPATA | 61 |

### 12.3 B6 discrepancies CR01–CR12 and other registers

Source: [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:17–17]. B6 proposes CR01–CR07 as critical and CR08–CR12 as high. These are B6 judgments, not Pass 3 judgments.

| CR | Subject | CON |
|---|---|---|
| CR01 | reconstructed schemas | 04 |
| CR02 | LM-INTENT component/end-to-end | 25, 57 |
| CR03 | simulated/actual clocks | 43, 57 |
| CR04 | template/component counts | 34, 37 |
| CR05 | pilot/main allocation | 37 |
| CR06 | T2 enforcement | 26 (treatment definitions; P2-C §13 found T2/T3 set-equality checks in development code) |
| CR07 | T3 versus LM-INTENT allocation | 25, 26 |
| CR08 | planned execution/attempt/pair keys | 18 |
| CR09 | retry versus diagnostic rerun | 17, 18 |
| CR10 | eligibility versus failure exclusion | 45 |
| CR11 | manifest versus protected isolation | 21 |
| CR12 | statistical neutrality versus inference | 50, 52 |

**Other registers.**
- **Source-registration discrepancies AD-01–AD-16** are all mapped (§9.1 and the index).
- **AM03 APR01–APR12** remain PENDING. They are reached through the decisions that cite their MCB topics (for example APR07 through DEC-58 and DEC-66). They are not re-registered.

---

## 13. External recovery requirements

**Nothing was recovered or accessed.** Owner permission is needed for any recovery.

| Class | Meaning |
|---|---|
| ESSENTIAL | A named C0 decision or freeze cannot be made as specified without the artifact, unless the researcher decides to re-specify |
| SUPPORTING | It strengthens provenance, but a new decision or re-specification can substitute |
| DEFERRABLE | Not needed for H1 or H2 |

| # | Artifact | Missing IDs | Needed content | Class | Justification | Dependent decisions | Alternative if unrecoverable |
|---|---|---|---|---|---|---|---|
| R-01 | P4.5-C simulation materials | M-08; AD-10 | Script or notebook, condition grid, RNG and stream allocation, outcome generator, formulas, dependency versions, raw outputs, logs, hashes | ESSENTIAL (for STAT as AM04 specifies it) | AM04 STAT closure evidence begins "Recover simulation artifacts" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:227–227]. AM02: "code and outputs must be recovered/reproduced before formal reliance" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–157]. Becomes SUPPORTING if DEC-62 selects a new validation study. | DEC-61, DEC-62 | New validation study (P2-E Option 3), separately authorized |
| R-02 | Full P4.6-B5 design draft | M-15; AD-13 | STAT-* schemas and field definitions; N-AC01–N-AC20 wording; latency and failure rationale | ESSENTIAL (for the C0.6 statistical data-contract freeze) | B5 coverage in P2-E was judged against a 33-line digest [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B5_DIGEST.md:1–33] | DEC-19, DEC-57–60 | Re-specify in C0.6 (DEC-04) |
| R-03 | Full P4.6-B2 draft | M-12; ID-16; M-18–M-20 | IP01–IP08; B2 AC01–AC20; INPUT-MANIFEST, RUN-1.2 and BINDING-1.2 schemas | ESSENTIAL (C0.3 freeze) | P2-B recorded these as not recovered | DEC-12–DEC-19 | Re-specify in C0.3 |
| R-04 | Full P4.6-B3 draft | M-13; M-22 | OP06 contract; LM-INTENT schema; B3-AC01–24 | ESSENTIAL (C0.4 LM-INTENT) | CP-AC29 limitation | DEC-26–DEC-30, DEC-66 | Re-specify in C0.4 |
| R-05 | Full P4.6-B4 draft | M-14; M-21; P2D-GD-13 | GI01–GI16; G-AC; GENERATION-MANIFEST-2.0; construction signature | ESSENTIAL (C0.5) | P2-D §25 coverage was digest-limited | DEC-24, DEC-42–DEC-47 | Re-specify in C0.5 |
| R-06 | Full P4.6-B1 and B6 drafts | M-11; M-16 | PA01–PA14 detail; B6-AC01–24; B6-AUTH-DRAFT-01 text | SUPPORTING | The PA list and the authorization draft are visible in the digests; approval is a new researcher act | DEC-05, DEC-07, DEC-70 | New C0.2 decisions |
| R-07 | Verbatim RD-01–RD-16 planning approval | M-17; AD-16 | Original researcher wording | SUPPORTING | DEC-05 can be a fresh confirmation | DEC-05 | Fresh confirmation in C0.2 |
| R-08 | MD02-A–E, MD03-A–C, MD06-A/A1/A2/B1/C; AM02 change records | M-05; M-10 | Originals and change history | SUPPORTING | Provenance of AM02 changes (for example MD06-B1 corrections) | DEC-04 | Record as unrecoverable |
| R-09 | A001–A010 authorization messages | M-28 | Original messages | DEFERRABLE | No amendment is contested | DEC-11 | Record as secondary evidence |
| R-10 | Historical P3.7 and P4.1-R1 evaluation outputs | P2E-ED-12 | Files referenced by hash under `<SCRATCH>/p37dev/…` | SUPPORTING (time-sensitive: scratch storage can be cleared) | HRE re-verification only | DEC-22 | Retain hashes only |
| R-11 | P4.2-A–E, P4.3-A–F, P4.4-A–F, P4.5-A–F planning artifacts | M-06; M-07; part of M-08 | Originals | SUPPORTING | Hardware and planning basis | DEC-33, DEC-36 | New C0.4 evidence |
| R-12 | Supervisor approval evidence for AM01–AM04; Drive revision stability after export | R1-D §12 items 7–8 | Approval records; revision check | SUPPORTING | Authority of the drafts used in C0.2 | DEC-04 | New approval in C0.2/C0.7 |
| R-13 | D05 Pass 4 family-disjoint experiment specification | NC-10 | Specification, if one exists | DEFERRABLE | Possibly never written | DEC-55 | Specify or drop |
| R-14 | AAI2026 raw originals; P01 PDF | M-29 | Originals | DEFERRABLE (out of C0 scope) | HIST track | — | Unchanged |

**Not recovery items:**
- M-09, the D04 amendment, must be *drafted* (DEC-07, DEC-08).
- M-24–M-27 are pending decisions or implementation, not lost artifacts.

---

## 14. C0.2–C0.7 dependency roadmap

### 14.1 Core and supporting hypotheses (justification)

- **H1 and H2 are core.** D04 labels H2/RQ2 "(primary)" (least-cost sufficient configuration) and H1/RQ1 as the preservation and structural-effect question on which H2 depends [docs/research/D04_FORMAL_SPECIFICATION.md:143–145]. AM01 frames the research as comparing sufficient configurations [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:67–67], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:85–85]. The D06 outcome categories (deterministic sufficiency, hybrid sufficiency, static advantage, no sufficient configuration) are determined by H1/H2 evidence [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:385–387].
- **H4 and H6 are supporting.** They need much of the same infrastructure, so several of their prerequisites are core prerequisites anyway: identity, scheduling, run record and baselines.
  - The LM-INTENT comparator (DEC-26–DEC-29) becomes **blocking** if the researcher includes AM02 confirmatory claim (iii), "meaningful advantage against prespecified deterministic and hybrid comparators" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169], in the confirmatory family. Otherwise it is supporting.
- **H3 is supporting.** Its identifiability problems (CON-54) do not affect H1 or H2 endpoints.
- **H5 and D07/SPATA are conditional** on D06 evidence [docs/research/D04_FORMAL_SPECIFICATION.md:149–149], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:389–389]. They are not prerequisites.
- **Supporting extensions are not prerequisites:** C1 counterfactual (CON-49), standardized class weights, Pareto inner/outer sets, MET15, BF16/thinking ablations (EX08/EX09).

### 14.2 Decision classes by subphase

Codes follow §10. "B" counts are the decisions marked as blocking implementation for the core studies.

| Subphase | E (existing evidence) | INS (more inspection) | REC (recovery) | VAL (validation or experiment) | Blocking (B) | Deferrable (D) |
|---|---|---|---|---|---|---|
| C0.1 follow-up | — | — | 22 | — | — | 22 |
| C0.2 decisions and amendments | 01, 02, 03, 05, 06, 07, 08, 09, 10, 70 | — | 04, 11 | — | 01, 02, 04, 05, 07 | 10, 11 |
| C0.3 common contracts | 13, 14, 15, 17, 19, 21, 23, 24, 31, 41, 54 | 12, 16, 18 | — | 20 | 12, 13, 14, 15, 16, 17, 19, 20, 21, 23, 24, 54 | 31 |
| C0.4 computational treatments | 26, 27, 28, 29, 30, 32, 34, 35, 38, 40, 50 | 39 | — | 33, 36, 37, 66 | 30, 33, 34, 35, 36, 37, 38, 66 | — |
| C0.5 generator and populations | 42, 43, 44, 46, 47, 48, 49, 52, 53, 55 | — | — | 45, 51, 65 | 42, 43, 44, 45, 46, 51, 52 | 55, 65 |
| C0.6 endpoints and statistics | 56, 57, 58, 59, 60, 64, 67 | — | 62 | 61, 63, 68, 71 | 56, 57, 58, 59, 60, 61, 62, 63, 67, 68 | 64, 71 |
| C0.7 freeze and review | 69 | — | — | 25 | 69 | — |

Decisions with a dual subphase (for example DEC-20, C0.3/C0.6) are listed under their first subphase. The table is computed from §10, and the counts are in §15.

### 14.3 Dependency order

1. **C0.2 first:**
   - claim scope and core designation (DEC-01, -02);
   - RD approval (DEC-05);
   - partition authority (DEC-07);
   - source basis (DEC-04).
   C0.5 and C0.6 depend on DEC-07 and DEC-01.
2. **C0.3, in parallel with C0.4:**
   - binding (DEC-12), then the run record (DEC-13), then identity fields (DEC-19);
   - trusted hashes (DEC-15), then the generation manifest (DEC-24).
   Scheduling (DEC-20) needs feasibility evidence before it is fixed.
3. **C0.4:**
   - the backend and dependency amendment (DEC-36), then inference settings (DEC-37) and measurement boundaries (DEC-66, shared with C0.6);
   - model selection (DEC-33) needs backend feasibility.
4. **C0.5 after DEC-07:**
   - construction (DEC-42), then lineage (DEC-44), then allocation (DEC-45, needs feasibility evidence);
   - the pilot (DEC-46).
5. **C0.6 after C0.3 identity and C0.5 population:**
   - endpoints (DEC-56–59) are decidable from existing evidence now;
   - the estimand (DEC-60) is decidable from existing evidence;
   - methods (DEC-61) need validation (DEC-62 route);
   - thresholds (DEC-68) need engineering and pilot evidence.
6. **C0.7:** reviewer appointments (DEC-69) can be made at any time and should precede the reliance on labels (DEC-51).

### 14.4 Implementation blockers and permissible deferrals

- **Blocking** (no implementation authorization for the core studies without them): the 43 decisions marked B in §10. The most upstream are DEC-04, -05, -07, -12, -13, -15, -19, -36 and -42.
- **Permissible deferrals** (do not compromise H1 or H2):
  - DEC-10, -11, -22, -31, -55, -64, -65, -71;
  - the OPEN-DEFERRABLE issues CON-10, -27, -44, -47, -48, -49, -54.
  - Each has a stated consequence in §10.
- **Unresolved blockers that need evidence not yet available:**
  - **Methodological validation or experimental evidence:** DEC-20, -33, -36, -37, -45, -51, -61, -63, -66, -68.
  - **Recovery or re-specification:** DEC-04 and DEC-62.

---
## 15. Traceability coverage

The counts below were computed by script from this report and the supplementary index. Every original identifier appears in the index with its consolidated destination. In this report it appears in at least one register row, either directly or within a stated range (for example M-01–M-04).

| Measure | Count |
|---|---|
| Original identifiers inventoried (§5) | 203 |
| Mapped to a consolidated issue, decision or REP record | 203 |
| Unmapped | 0 |
| Consolidated issues (CON) / REP records / decisions (DEC) | 61 / 7 / 71 |
| Pass 2 researcher decisions (RQ, RC, RC-C, P2D-DQ, P2E-SD) mapped to DEC | 65 of 65 |
| Discrepancy-type identifiers (AD, AC, PB, NC, ID, P2C-CD, P2D-GD, P2E-ED) mapped to CON or REP | 102 of 102 |
| Missing-artifact identifiers (M) mapped | 29 of 29 |
| Readiness identifiers mapped (§12.1) | 37 of 37 |
| B6 BL / CR mapped | 16 of 16 / 12 of 12 |
| Duplicate groups / related clusters / independence notes (§9) | 20 / 28 / 9 |
| Definitions 9–10 crosswalk rows (§11) | 29 |
| Decisions by evidence class E / INS / REC / VAL | 50 / 4 / 4 / 13 |
| Decisions blocking core implementation (B) / supporting (S) / deferrable (D) | 43 / 20 / 8 |
| Locators in this report (total / unique), all within file bounds | 395 / 295 |

---

## 16. Acceptance assessment

### 16.1 Required consolidation scope (§4 A–G of the authorization)

| Item | Where | Result |
|---|---|---|
| A. Consolidated discrepancy register with all ten required fields | §8. Overlap types in §9; original identifiers in the index. | PASS |
| B. Consolidated researcher decision register with all seven required fields; no alternative selected | §10 | PASS |
| C. Ten packages, expanded across all five Pass 2 reports; one primary package each, cross-package dependencies kept | §§7–8 | PASS |
| D. Definitions 9–10 crosswalk distinguishing verified, proposed, partial and conflicting mappings; nothing approved | §11 | PASS |
| E. Readiness reconciliation: repository register, AM04, BL01–16, source-registration discrepancies, P2 findings; statuses preserved; nothing closed | §12 | PASS |
| F. External recovery list: M-08, M-15 and others, classified with justification; no recovery attempted | §13 | PASS |
| G. C0.2–C0.7 roadmap: decision classes, blockers, deferrals, core vs supporting justification | §14 | PASS (limitation: classification is DI; see §17) |

### 16.2 Acceptance requirements (§5 of the authorization)

| # | Requirement | Evidence | Result |
|---|---|---|---|
| 1 | Every unresolved issue and researcher decision from P2-A–E is accounted for | §15: 203/203 mapped; 65/65 decisions; index | PASS |
| 2 | Original identifiers and evidence provenance preserved | "Origins" columns; defining-row locators; index | PASS |
| 3 | Overlaps reconciled without losing distinct questions | §9 (duplicates, related, independent); P2E-SD-02 split into DEC-01, -57, -58, -59 | PASS |
| 4 | Reporting inconsistencies reconciled or marked unresolved | §6: REP-01 and REP-02 reconciled; REP-05 corrected; others recorded | PASS (limitation: REP-02 rests on the session record, outside the repository) |
| 5 | Normative, implemented, proposed and historical evidence distinguishable | Basis codes N/I/P/H; evidence classes; §11 columns | PASS |
| 6 | Inspection acceptance not confused with scientific readiness | §§1, 12, 19 | PASS |
| 7 | Roadmap identifies dependencies, unresolved blockers and permissible deferrals | §14 | PASS |
| 8 | No methodological decision silently approved | §§10–11: "none selected", "no mapping approved" | PASS |
| 9 | No readiness item closed | §12: 37/37 UNCHANGED | PASS |
| 10 | No unauthorized implementation or execution | §18 | PASS (self-attested for non-execution) |

**Totals:** 17 PASS (7 scope items and 10 requirements), 3 of them with recorded limitations (G, 4, 10). 0 FAIL, 0 BLOCKED.

---

## 17. Audit limitations

1. **Reliance on the earlier reports.** Consolidation used the defining rows and register sections of the earlier reports, re-reading primary sources only for §§11–12 and spot checks. Errors in earlier inspection statements carry forward unless detected. REP-05 and REP-06 show that such errors exist.
2. **REP-02 evidence** comes from the working-session tool record, which is not a registered repository artifact. It shows 70 locator excerpts printed for checking, but not an itemized judgment for each.
3. **Classifications are DI (Pass 3 judgments):** the roadmap classes (E/INS/REC/VAL, B/S/D), the duplicate and related groupings, the BL mapping (from P2-A) and the crosswalk statuses. The researcher may reclassify any of them.
4. **The "Alternatives" column** lists options found in the sources or earlier reports. It is not exhaustive and is not a recommendation.
5. **Digest-limited sources.** B1–B6 are digests, so the B6 CR and BL mappings rely on short names.
6. **AM04 vs the repository register.** Readiness alignment was checked at the identifier level (37 = 37). Detailed status wording was compared only for the rows quoted in §12.
7. **Semantic locator checks.** All locators were checked mechanically (§18). Semantic agreement was spot-checked for 75 locators: all 59 in §§6 and 11 (the crosswalk and the reporting reconciliation), plus 16 in §§5, 8 and 12–14.
8. **No external sources were accessed.** No recovery was attempted.

---

## 18. Integrity checks and final repository state

| Check | Result |
|---|---|
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Tracked modifications / staged | 0 / 0 |
| Untracked files (`-uall`) | 41: the 39 before Pass 3 plus the two Pass 3 files |
| Original V1.0 manifest | 28/28 OK |
| Registered package manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4 |
| Historical manifests | base 17, P3_1_R1 13, P3_2 30, P3_3 40, P3_4 55, P3_5 47, P3_6 53, P3_7 62; 0 failures |
| smoke_v1 payload | 7/7 |
| Earlier C0.1 reports unchanged (SHA-256 prefix, as §4) | all 8 match |
| Report structure | 20 sections; all locators resolve within file bounds; no hyphen ranges |
| Execution | No tests, evaluator, oracle, statistical code, simulation, tokenizer or model was run. The only commands were reads, hashes, `git status` and the report-building and validation scripts in the session scratch directory. |
| Commit / push | None |

---

## 19. Recommendation on C0.1 researcher acceptance

**C0.1 (Pass 1, R1-D, Pass 2 A–E and Pass 3) is ready for researcher acceptance as a repository and source inventory phase**, within the limitations of §17 and the earlier reports.

**Basis:**
- every identifier is accounted for;
- reporting inconsistencies are reconciled or corrected transparently;
- the decision space for C0.2–C0.7 is explicit and dependency-ordered;
- no decision, mapping or readiness status has been altered.

**Disposition:**
- **GO** for researcher review of C0.1 acceptance.
- **CONDITIONAL GO** for C0.2 planning. C0.2 needs separate authorization; DEC-01, -02, -04, -05 and -07 are its upstream decisions.
- **NO-GO** for:
  - implementation of B5/STAT or any extension;
  - confirmatory inference;
  - sufficiency or safety claims;
  - model acquisition or execution;
  - dataset generation;
  - readiness closure.

**Acceptance of C0.1 would not:**
- establish scientific readiness;
- approve any of DEC-01 to DEC-71;
- resolve any of CON-01 to CON-61.

---

## 20. New artifacts

| Artifact | Purpose |
|---|---|
| `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md` | This consolidated report (required deliverable) |
| `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_TRACEABILITY_INDEX.md` | Supplementary documentation-only register: one row per original identifier (203), with its defining locator and consolidated destination(s) |

No other repository file was created or modified.

Pass 3 stops here and waits for researcher review and separate authorization. C0.2 has not started.
