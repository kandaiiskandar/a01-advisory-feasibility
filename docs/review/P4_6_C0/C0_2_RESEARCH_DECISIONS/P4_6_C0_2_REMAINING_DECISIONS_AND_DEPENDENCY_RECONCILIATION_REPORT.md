# P4.6-C0.2 — Remaining Decisions and Dependency Reconciliation Report

| Field | Value |
|---|---|
| Phase | P4.6-C0.2: remaining decision preparation and dependency reconciliation (documentation only) |
| Date | 2026-12-17 |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Supplementary register | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_BLOCKER_RETIERING_AND_STATUS_REGISTER.md` |
| Disposition | See §16 |

**Locator format.** `[repository-relative-path:start–end]`.

**What this report is not.**
- The seven briefs (§§5–11), the re-tiering (§12), the development-step proposals (§13) and the coverage analysis are **proposals**.
- None of the seven remaining decisions is approved.
- DEC-72 to DEC-74 are registered at documentation level only (§3). Their substance is unresolved.
- No normative document, existing report, decision record or registered source is modified.
- No readiness item is closed.
- Nothing is implemented, acquired, generated, executed or inferred.

---

## 1. Executive summary

**Briefs.** Seven decision briefs, each with the eight required elements:

| Decision | Subject | Type | Proposed disposition |
|---|---|---|---|
| DEC-03 | Notation qualifications | Terminology with indirect validity relevance | D04 symbols canonical; crosswalk for others; statistical hypotheses never written as bare "H1" |
| DEC-06 | RD identifier convention | Administrative | Adopt "P4.6-RD-nn" |
| DEC-08 | D04 §11 statistical text | **Scientific validity** | Interpretation record; **no** amendment and **no** method selection |
| DEC-09 | Phase naming | Governance | Qualified names in all authorizations |
| DEC-10 | AD-14/AD-15 administrative clarifications | Administrative | Accept as recorded clarifications; edit no file |
| DEC-11 | Historical authorization records | Provenance and governance | Optional; deferrable researcher attestation |
| DEC-70 | Readiness register authority | Governance with closure relevance | Repository register authoritative; AM04 closure evidence and B6 BL mapping as proposals |

**DEC-08 in brief.**
- D04 §11 does not unconditionally prescribe Hoeffding or binomial bounds. It states them for "n independent representative calibration cases" and fixed bounded losses. It excludes exact binomial bounds for "fractional or clustered outcomes without justification". It already requires "cluster-aware uncertainty intervals" and paired comparisons.
- Under DEC-07 §1.5, independence of related constructions, leakage components, sessions and repetitions cannot be assumed. The bounds' preconditions are therefore not established, and they cannot be applied by default.
- The proposed record changes no normative assumption and leaves every replacement method to C0.6.

**Re-tiering (§12 and the register).** All 43 original core blockers are covered:
- The five upstream decisions are reconciled with their approved dispositions.
- The other 38 are classified across the six tiers.
- DEC-26 is proposed for reclassification S → B as a required H2 control.
- DEC-64 is proposed to be split: its H1-essential part is tracked as blocking via DEC-73, and its H3 part stays deferrable.
- DEC-65 stays deferrable, with an H1-linked component tracked under DEC-73.
- **DEC-36 is the only remaining blocker that blocks all LM development and characterization.** A split is proposed: a development-environment policy versus the final backend decision. DEC-46 blocks only the pilot step it defines.
- No decision is proposed as blocking *all* preparatory development.

**Development steps (§13).** Separate proposals for the three circular dependencies:
- **CY-1:** bounded engineering characterization.
- **CY-2:** split into CY-2a, a population-only pilot that needs no models, and CY-2b, an execution pilot.
- **CY-3:** method-validation simulation on synthetic data-generating processes only. It is distinguished from confirmatory inference on evaluation data.

None of these activities is authorized or executed.

**What C0.3 needs (§15).** Decisions on DEC-06, DEC-09 and DEC-70, and acceptance of the C0.3-relevant re-tiering, are proposed as required before C0.3. Everything else may legitimately remain open for later subphases, with stated reasons.

---

## 2. Authorization record

**DEC-05 acceptance (verbatim):**

> "I acknowledge and accept the DEC-05 decision record, including the sixteen individual dispositions.
>
> DEC-04, DEC-01, DEC-02, DEC-07 and DEC-05 are now approved within their respective documented boundaries.
>
> This completes the five upstream researcher decisions but does not complete C0.2.
>
> All existing NO-GO restrictions remain in effect."

**Authorization (verbatim):**

> "I now authorize the remaining C0.2 decision-preparation and dependency-reconciliation activity.
>
> This activity is limited to documentation, evidence review, decision preparation and roadmap clarification.
>
> It does not authorize any substantive decision beyond the explicitly confirmed tracking coverage in Section 2."

**Approved decision records** (`docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/`):

| Record | SHA-256 |
|---|---|
| `P4_6_C0_2_DEC_04_DECISION_RECORD.md` | `0e650160b5692c5f332e91abf0f3167e276d919d83b978732edf91755a6cba0e` |
| `P4_6_C0_2_DEC_01_DECISION_RECORD.md` | `ca896ef4b7b5b2095fa921c8b72b108c285e7e9ef08ee0c2713b0732de473039` |
| `P4_6_C0_2_DEC_02_DECISION_RECORD.md` | `16a7f89a115fe662e9d2d6b82ba7a27d44b4fe2e1e82133c9265cfa9f4152ada` |
| `P4_6_C0_2_DEC_07_DECISION_RECORD.md` | `17e4901c4ba2910a191ad06c4fc21f406dce5dd9272f0a466fa7f92f6774096d` |
| `P4_6_C0_2_DEC_05_DECISION_RECORD.md` | `1dde244a8cd927c3981ad3f1730cdfac51046feefa71149f0c15195558512e76` |

All five are unchanged by this report.

---

## 3. Documentation-level registration of DEC-72, DEC-73 and DEC-74

The researcher confirmed these identifiers and their planning coverage. This section registers them at documentation level only, transparently, and extends the Pass 3 decision namespace (DEC-01 to DEC-71) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:467–556]. The Pass 3 report and the source registers are not modified. Nothing below decides the substance.

| ID | Title | Type | Responsibility (as confirmed) | Coordination | Open questions retained | Status |
|---|---|---|---|---|---|---|
| DEC-72 | Comparator coverage: masking, static abstraction, routing | Open research decision | Primary C0.4; claim-related dependencies in C0.6 | DEC-30, DEC-26, DEC-61; DEC-02 §1.4 | Masking, static abstraction, routing, semantic-parser control, comparator strength, relation to T2/T3 (DEC-05 record §5) | **OPEN.** Applicability not decided; no exclusion or deferral approved. |
| DEC-73 | H1 structural complexity measurement | Open research decision | C0.4: operational definitions and reproducible counting rules. C0.5: population design and meaningful complexity variation. C0.6: prespecified H1 dimensions, evaluation scope, acceptance requirements. | DEC-64, DEC-65, DEC-31; DEC-02 §§1.1–1.2 | H1-essential requirements must be distinguished from optional H3 explanatory extensions | **OPEN.** No measure, counting convention or acceptance requirement selected. |
| DEC-74 | Comparator and configuration alignment with DEC-02 | **Governance and verification requirement** (not a hypothesis or method selection) | Entry review for C0.4; verification requirement for C0.7 | DEC-26–DEC-30, DEC-32, DEC-33, DEC-37, DEC-40, DEC-61, DEC-72, DEC-73; DEC-69 | Scope of the entry review and verification evidence | **OPEN** (tracking) |

**DEC-73: H1-essential vs H3-optional (distinction only, no selection).**

| H1-essential | H3-optional (explanatory extensions) |
|---|---|
| Prespecified residual complexity dimension(s) from K_F [docs/research/D04_FORMAL_SPECIFICATION.md:97–97] used in the H1 reduction claim [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] | Additional identifiable structural features, factorial or bundled complexity design (DEC-65) |
| Counting rules fixed before evaluation | Sufficiency of K_F for explaining held-out variation (DEC-64 H3 part) |
| Full-vector reporting | Predictive-model comparisons [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] |
| Declared tokenizer for l | — |
| An H1 acceptance requirement | — |

---

## 4. Method, evidence base and decision-type classification

**Evidence.** The briefs use:
- Tier 1 sources per DEC-04: D04, D05, A001–A010, repository specifications, approved researcher decisions.
- The C0.1 inspection reports, as inspection evidence.
- Tier 2 and Tier 3 sources cited as proposals only.

All quoted phrases were checked against their cited lines (§18).

**Decision-type classification** (requested distinction):

| Class | Meaning | Decisions |
|---|---|---|
| ADM | Administrative: record accuracy or identifiers. No effect on scientific validity. | DEC-06, DEC-10 |
| GOV | Governance: authority, naming, provenance or closure process. Indirect effect on validity through the authorization and closure discipline. | DEC-09, DEC-11, DEC-70, DEC-74 |
| TERM-V | Terminology with indirect validity relevance: ambiguity could corrupt endpoint or hypothesis interpretation | DEC-03 |
| VAL-S | Materially affects scientific validity | DEC-08, DEC-72, DEC-73 |

**Preflight** (read-only, before drafting):
- HEAD `4c58351…`; tracked modifications 0; staged 0; untracked 47.
- Original manifest 28/28.
- Registered package manifests 23/6/10/3/4.
- Historical manifests: 0 failures.
- smoke_v1 7/7.
- C0.1 and C0.2 report and record hashes unchanged.

---
## 5. DEC-03: Notation qualifications

**Class:** TERM-V. **Origins:** RQ-15 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:712–712]; NC-08 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:576–576]; NC-11 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:579–579]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:487–487].

### 5.1 Exact unresolved question

Which notation is canonical for (a) the useful-set symbol and (b) statistical null and alternative hypotheses?
- **(a)** D04 uses C_use(e), D05 uses Y, and AM01 uses G_use, where G also denotes the gate state.
- **(b)** Statistical "H0/H1" collides with research hypothesis H1.

How should other symbols that collide across sources be qualified?

### 5.2 Applicable approved sources and decisions

- **D04 defines C_use(e)** [docs/research/D04_FORMAL_SPECIFICATION.md:75–75] and the research hypotheses H1–H6 [docs/research/D04_FORMAL_SPECIFICATION.md:143–151].
- **DEC-04:** D04 is Tier 1. AM01 notation is a Tier 2 proposal. AM03 MCA02, "Qualify candidate set A, availability A_use, domain D, delegation D_F, cost c, governance C0–C3, analytical populations AP1–3", is a Tier 2 "Editorial proposal" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:39–45].
- **DEC-02 §1.1:** "Retain the original D04 hypothesis definitions".
- The C1 collision is handled under DEC-09.

### 5.3 Conflicts and limitations

- AM02 writes statistical hypotheses using "H0/H1" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167] (NC-08).
- G_use reuses G, which also denotes the gate state (NC-11).
- MCA02 lists further collisions that P2-A did not individually inspect.

### 5.4 Alternatives

| ID | Alternative |
|---|---|
| A | **D04 canonical, plus a notation crosswalk.** D04 symbols are canonical: C_use and H1–H6. D05 Y and AM01 G_use are recorded as aliases mapped to C_use. Statistical hypotheses are always written with an endpoint-specific subscript and a distinct marker (for example H₀,k / H_A,k), never as bare "H0/H1". The MCA02 qualifications are adopted as a principle, with the exact crosswalk table prepared in C0.3 and applied in later documents. |
| B | A new unified notation replacing the D04 symbols in future documents |
| C | Defer entirely to C0.3/C0.6 |

### 5.5 Recommended disposition (proposal)

**Alternative A.**
- It follows DEC-04 (D04 is Tier 1) and DEC-02 §1.1 (retain D04 hypothesis definitions).
- It removes the H1 ambiguity before the analysis plan is written.
- It defers only the editorial crosswalk table.

Alternative B would multiply notations and conflict with D04 text. Alternative C leaves the H1 collision open into C0.6, where the ambiguity matters most.

### 5.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval | C0.3 contract documents and the C0.6 analysis plan use unambiguous symbols |
| Deferral | Low immediate risk for C0.3. Risk of misreading hypothesis tests in C0.6. |

### 5.7 Required downstream changes

- Notation crosswalk table: C0.3 documentation.
- Use of the convention in the C0.6 analysis plan and the endpoint register.
- No edits to D04, D05, AM01–AM04 or existing reports.

### 5.8 Proposed researcher approval wording

> "DEC-03 (approved): D04 notation is canonical (including C_use and research hypotheses H1–H6). D05 Y and AM01 G_use are recorded as aliases of C_use. Statistical null and alternative hypotheses are always written with an endpoint-specific subscript and a distinct marker and never as bare 'H0/H1'. The AM03 MCA02 qualification principle is adopted; the exact notation crosswalk is prepared in C0.3. No source document is edited."

---

## 6. DEC-06: RD identifier convention

**Class:** ADM. **Origins:** RQ-03 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:700–700]; AD-01 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:359–359]; NC-02 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:570–570]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:490–490].

### 6.1 Exact unresolved question

Which identifier convention distinguishes the sixteen P4.6 planning decisions from the P3.1 RD-01/RD-02 entries in the repository blocker register [docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md:52–53]?

### 6.2 Applicable approved sources and decisions

- **Recovery record:** aliases "P4.6-RD-nn" are "proposed only, not approved renaming. Existing P3.1 RD-01/RD-02 and DR27/DR28 remain unchanged" [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28].
- **DEC-05:** all sixteen dispositions are recorded using "RD-nn", with an identifier note deferring the convention to DEC-06.

### 6.3 Conflicts and limitations

- The bare "RD-01" and "RD-02" are ambiguous across the repository blocker register and the P4.6 records.
- Existing records cannot be edited.

### 6.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Adopt "P4.6-RD-nn"** as the canonical identifier in new documents. Existing P3.1 entries are referred to as "P3.1-RD-nn" in new documents where ambiguity arises. No existing record is renamed. |
| B | Another prefix, for example "PRD-nn" |
| C | Keep descriptive use without a formal convention |

### 6.5 Recommended disposition (proposal)

**Alternative A.** It matches the recovery-record proposal and the DEC-05 record. It needs no renaming of existing files.

### 6.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval | Unambiguous cross-references in C0.3 onwards |
| Deferral | Continued collision. Low scientific impact, but a traceability risk. |

### 6.7 Required downstream changes

New C0.3+ documents use "P4.6-RD-nn" and "P3.1-RD-nn". The DEC-05 record stays valid as written: its identifier note states the meaning.

### 6.8 Proposed researcher approval wording

> "DEC-06 (approved): The sixteen P4.6 planning decisions are identified as 'P4.6-RD-01'–'P4.6-RD-16' in all new documents. The P3.1 blocker-register entries are referred to as 'P3.1-RD-01' and 'P3.1-RD-02' where disambiguation is needed. No existing record is renamed or edited."

---

## 7. DEC-08: D04 §11 statistical-text reconciliation

**Class:** VAL-S. **Origins:** P2E-SD-06 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:771–771]; P2E-ED-08 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:756–756]; CON-08 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:293–293]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:492–492].

### 7.1 Exact unresolved question

How does the D04 §11 statistical text relate to the dependence structure the approved decisions now recognize? The text covers Hoeffding upper confidence bounds, exact binomial bounds, cluster-aware intervals and the treatment of repeated seeds.

Is a formal amendment, an interpretation record, or no action required? This question is separate from the C0.6 choice of a replacement statistical method.

### 7.2 Applicable approved sources and decisions

**D04 §11, partition and analysis sentence** [docs/research/D04_FORMAL_SPECIFICATION.md:135–135]:
- "related variants and repeated runs remain together";
- "Use paired scenario comparisons and cluster-aware uncertainty intervals";
- "Repeated stochastic seeds estimate within-case variation, not new independent scenarios";
- "If test cases are curated rather than sampled from a representative distribution, report corpus-level performance and avoid population-wide guarantees".

**D04 §11, bounds sentence** [docs/research/D04_FORMAL_SPECIFICATION.md:137–137]:
- "For a fixed bounded loss and n independent representative calibration cases, Hoeffding UCB=Rhat+√(ln(1/δ)/(2n)); for K predeclared fixed candidates … use δ/K";
- "Multiple losses/subgroups require appropriate further correction or independent validation";
- "Exact binomial bounds may be used for independent binary losses, not fractional or clustered outcomes without justification";
- "A pilot of roughly 100 scenarios is exploratory, not a rare-event certification plan".

**Approved decisions:**
- **DEC-07 §1.5:** construction groups and leakage components are not automatically independent. Construction-level, shared family or evidence, repetition and execution-session dependence must stay distinguishable. The twelve-component maximum is not twelve independent observations. The statistical unit, dependence assumptions and methods are open for C0.6.
- **DEC-01 §§1.3–1.5:** statistically supported claims need separately approved and validated procedures; zero observed violations is not proof of zero probability; the bound and procedure are deferred to C0.6.
- **DEC-05 RD-09, RD-15:** session observations are not automatically independent; no inferential method is authorized.
- **DEC-04:** AM02 §14 is Tier 2. P4.5-C is Tier 4 historical evidence.

### 7.3 Conflicts and limitations

1. **Independence assumptions.** The Hoeffding and binomial statements are conditional on independent cases. The approved dependence recognition (DEC-07 §1.5) means that precondition is not established for:
   - related constructions within a family;
   - leakage components;
   - shared evidence;
   - sessions;
   - repetitions.

   This is a **failure of the precondition**, not a contradiction of the text. D04 itself excludes clustered outcomes "without justification".
2. **Related constructions and leakage components.** Partition-level grouping (DEC-07 §1.3) prevents leakage across partitions. It does not make the cases within a component, or across components in the same family, independent.
3. **Within-session and crossed dependence.**
   - Warm sessions (RD-09) can induce within-session correlation.
   - Each case is evaluated under every configuration and treatment (paired T0–T3 × M0–M4 design [docs/research/D04_FORMAL_SPECIFICATION.md:139–139]). Outcomes are therefore crossed by case and configuration.
   - D04's "paired scenario comparisons" anticipates pairing, but no D04 sentence addresses crossed random effects explicitly.
4. **Historical Hoeffding and binomial calibration requirements.**
   - D04's bounds apply to "calibration cases" for a fixed bounded loss. They are a calibration-stage certification device, not the primary H2 test.
   - Under the curated-corpus clause, the synthetic population is constructed, not sampled. Population-wide guarantees are already excluded.
   - AM02's reported zero Hoeffding power [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:157–157] and its zero-violation bound "only under independence" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161] come from Tier 4 and Tier 2 sources. P4.5-C is unverified. They are not a basis for amending D04.
5. **Assumption vs method.**
   - Changing the *normative assumption* (for example, declaring D04's bounds superseded) is a C0.2 normative question.
   - Selecting the *replacement method* (for example, a clustered score test, a bootstrap variant or a betting bound) is DEC-61 in C0.6.
   - Pass 3 offered "annotate as superseded by the approved protocol" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:492–492]. No approved protocol exists, so that option would bind D04 to an unvalidated Tier 2 proposal.

### 7.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Interpretation record, no amendment.** D04 §11's bound statements remain normative as conditional statements. They apply only where their stated preconditions are justified: fixed bounded loss, independent representative calibration cases, a predeclared candidate set. Where dependence is present (DEC-07 §1.5), they are not applied by default. C0.6 must define the dependence structure and select and validate a procedure consistent with D04's existing "paired" and "cluster-aware" requirements and the curated-corpus restriction. Any non-use of a D04 bound is documented with its reason. No method, dependence model, bound or sample size is selected. |
| B | **Formal amendment record** (D04 text unchanged) superseding the Hoeffding and binomial sentence with a dependence-aware requirement |
| C | Annotate D04 l.137 as superseded by the AM02 §14 protocol |
| D | Defer the whole question to C0.6 |

### 7.5 Recommended disposition (proposal)

**Alternative A.**
- **No conflict to amend.** D04 already conditions the bounds on independence and requires cluster-aware intervals. An interpretation record resolves the apparent conflict without changing any normative assumption.
- **Method choice stays open.** Every replacement-method choice is preserved for C0.6, as the authorization requires.
- **Against B:** an amendment would pre-empt C0.6 by fixing the form of the replacement requirement.
- **Against C:** it binds D04 to an unvalidated Tier 2 protocol (DEC-04, RD-15).
- **Against D:** deferral leaves CON-08 standing as an apparent normative conflict while C0.3 designs identity fields (DEC-19) that must capture the dependence sources.

### 7.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval (A) | CON-08 is dispositioned as "precondition not established; method deferred". C0.3 identity fields (DEC-19) and C0.6 methods (DEC-61) proceed on a clear normative basis. Hoeffding and binomial bounds remain available wherever their preconditions are later justified. |
| Deferral | An apparent D04 conflict persists. Risk of default use of independence-based bounds, contrary to DEC-07 §1.5 and DEC-01 §1.4. |

### 7.7 Required downstream changes

| Subphase | Change |
|---|---|
| C0.3 | DEC-19 identity fields must make construction, component, family, session, block, order and repetition recoverable (dependence must stay distinguishable) |
| C0.6 | DEC-60 estimand weighting, DEC-61 methods and validation criteria, DEC-63 repetition policy |
| CY-3 | Simulations must include clustered and crossed data-generating processes (§13.3) |
| Normative text | None |

### 7.8 Proposed researcher approval wording

> "DEC-08 (approved): No amendment of D04 §11 is made. The Hoeffding and exact binomial statements in D04 §11 remain normative as conditional statements that apply only where their stated preconditions—fixed bounded loss, independent representative calibration cases and a predeclared candidate set—are justified. Because the approved decisions recognize construction, leakage-component, family or evidence, session and repetition dependence, these bounds are not applied by default. C0.6 shall define the dependence structure and select and validate an inferential procedure consistent with D04's paired-comparison and cluster-aware requirements and its curated-corpus restriction. This decision selects no statistical procedure, dependence model, confidence bound or sample size."

---

## 8. DEC-09: Phase naming

**Class:** GOV. **Origins:** RQ-11 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:708–708]; AD-09 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:367–367]; NC-06 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:574–574]; P2-A §15 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:504–527]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:493–493].

### 8.1 Exact unresolved question

Which naming scheme is used in authorizations and records to prevent the following collisions?
- (a) "D05 Pass 5": the original smoke-and-readiness meaning vs AM04's "independent evaluation".
- (b) AM04 "P4.6-C" characterization vs B6 "P4.6-C0…C6".
- (c) Three meanings of "C1": governance configuration, integrity work package, counterfactual study.
- (d) "Pass 4": freeze vs preparation.

### 8.2 Applicable approved sources and decisions

- **IMPLEMENTATION_PLAN.md (Tier 1):** Pass 4 is the researcher freeze; Pass 5 is "Authorized smoke evaluation and readiness decision" [IMPLEMENTATION_PLAN.md:49–50].
- **D05 Pass 2:** C1 is a governance configuration ("C1 FULL SAFE/CAUTION, ∅ UNSAFE") [docs/research/D05_PASS_2_DATASET_DESIGN.md:6–6]. P2-A cites line 5 for this [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:512–512]; the definition is on line 6. This is a locator discrepancy only, recorded here without editing P2-A.
- **AM04 and B6 names are Tier 2 and Tier 3 proposals** [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:355–365], [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:29–30].
- **Current authorizations** use "P4.6-C0.1", "P4.6-C0.2" and "C0.3".

### 8.3 Conflicts and limitations

- AM04's Pass 5 meaning conflicts with the original plan [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:509–509].
- Bare "C1" appears in DEC-05 RD-14 ("C1 counterfactual-binding investigation"), qualified by context.

### 8.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Qualified naming convention** (P2-A §15 options): "Pass 4 (freeze)" vs "Pass 4.x (preparation)"; "Pass 5" keeps its IMPLEMENTATION_PLAN meaning unless amended; AM04 stages are referred to with a distinct prefix (for example "P4.6-TC" for technical characterization); B6 work packages are prefixed (for example "WP-C1"); "C1" is always qualified ("C1-policy", "C1-integrity", "C1-counterfactual"); the current C0 subphases keep "P4.6-C0.n". |
| B | Rename the current C0 subphases instead |
| C | No convention; rely on context |

### 8.5 Recommended disposition (proposal)

**Alternative A.** It preserves Tier 1 meanings (DEC-04), keeps the current authorization names, and prevents authorization-scope misreading: the risk Pass 3 recorded as "Misread authorizations".

### 8.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval | Unambiguous authorization scope from C0.3 onwards |
| Deferral | Risk that a future authorization naming "P4.6-C" or "C1" is misread |

### 8.7 Required downstream changes

- Use the qualified names in future authorizations, decision records and the CY proposals.
- The §13 proposals already use neutral identifiers (CY-1, CY-2a/b, CY-3).
- No renaming of existing records.

### 8.8 Proposed researcher approval wording

> "DEC-09 (approved): In all new authorizations and records, phase and package names are qualified: 'Pass 4 (freeze)' and 'Pass 4.x (preparation)'; 'Pass 5' retains its IMPLEMENTATION_PLAN meaning unless amended; AM04 stage names and B6 work packages carry distinct prefixes (for example 'P4.6-TC' and 'WP-C1'); 'C1' is always qualified as 'C1-policy', 'C1-integrity' or 'C1-counterfactual'; current subphases remain 'P4.6-C0.n'. Existing records are not renamed."

---

## 9. DEC-10: Administrative clarifications (AD-14, AD-15)

**Class:** ADM. **Origins:** RQ-16 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:713–713]; AD-14 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:372–372]; AD-15 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:373–373]; R1-D acceptance §5 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_ACCEPTANCE.md:65–66]; REP-03 and REP-04 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:232–233]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:494–494].

### 9.1 Exact unresolved question

Should the two retained administrative clarification proposals be applied?
- **AD-14:** the package README states a proposed import location `…/P4_6_C0/`, whereas the authorized and actual location is `…/P4_6_C0_R1/` [docs/research/external_sources/P4_6_C0_R1/README.md:4–4].
- **AD-15:** Pass 1 AC-04 says AM02 changed "after the R1 read". R1-D found the registered AM02 is the revision P4.6-A-R1 read.

### 9.2 Applicable approved sources and decisions

- **R1-D acceptance** retained both as "administrative clarification proposal[s]", not applied [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_ACCEPTANCE.md:65–66].
- **Standing prohibitions:** registered sources (including the package README) and existing reports (including Pass 1) cannot be modified.

### 9.3 Conflicts and limitations

None material. AD-15's correction is already recorded in R1-D [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:373–373] and REP-03.

### 9.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Accept both as recorded clarifications without editing any file.** Their authoritative statement is the R1-D record and this decision. |
| B | Edit the README and Pass 1. Not permissible under the prohibitions. |
| C | Do not apply; leave them as proposals |

### 9.5 Recommended disposition (proposal)

**Alternative A.** It closes the administrative item without touching registered or reported content. Under Alternative C the items stay open indefinitely with no benefit.

### 9.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval | Record accuracy is established by reference |
| Deferral | None material (Pass 3: "None material") |

### 9.7 Required downstream changes

None. Future citations of the README location or of Pass 1 AC-04 should cite the clarification.

### 9.8 Proposed researcher approval wording

> "DEC-10 (approved): AD-14 and AD-15 are accepted as recorded clarifications. The authorized package location is `docs/research/external_sources/P4_6_C0_R1/`, and the registered AM02 is the revision read by P4.6-A-R1. The package README and the Pass 1 report remain unedited; future citations refer to this decision and to the R1-D record."

---

## 10. DEC-11: Historical authorization records

**Class:** GOV (provenance). **Origins:** M-28 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:629–629]; AC-02 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:639–639]; CON-10 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:295–295]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:495–495].

### 10.1 Exact unresolved question

Should the original researcher authorization messages for A001–A010 and the P3/P4 acceptances be archived? They are "NOT_LOCATED as stored messages" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:629–629]. The alternatives are recording them as unavailable, or substituting a researcher attestation.

### 10.2 Applicable approved sources and decisions

- **AC-02:** "Approval evidence for A001–A010 is self-recorded" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:639–639].
- **DEC-04:** recovery is not a blanket prerequisite. It may be proposed for material provenance requirements.
- **DEC-07 §1.1** confirms the partition interpretation "without claiming independent verification of unrecovered historical approval messages".

### 10.3 Conflicts and limitations

- The repository cannot reconstruct the messages.
- Only the researcher holds the originals, if they exist.
- External recovery is not authorized.

### 10.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Record as unavailable.** AC-02 remains a documented limitation. |
| B | **Researcher attestation.** A single new record in which the researcher confirms the approvals recorded in A001–A010 (and the P3/P4 acceptances), with dates as recorded. The record is hashed. No message recovery. |
| C | **Archive the original messages,** supplied by the researcher, as registered records with hashes. Requires separate authorization. |

### 10.5 Recommended disposition (proposal)

**Alternative B, deferrable.** An attestation converts self-recorded approval evidence into researcher-confirmed evidence at minimal cost, without recovery. Alternative C gives stronger provenance but needs the messages and an authorization. Alternative A is acceptable: no current decision depends on more than self-recorded approval.

### 10.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval (B) | AC-02 is mitigated |
| Deferral | Provenance stays secondary. No C0.3–C0.6 work is blocked. |

### 10.7 Required downstream changes

Under B, one attestation record, prepared only on separate authorization. Nothing else.

### 10.8 Proposed researcher approval wording

> "DEC-11 (approved): The original A001–A010 and P3/P4 authorization messages are recorded as not located in the repository. A researcher attestation confirming the approvals as recorded in those amendments may be prepared as a separate hashed record upon separate authorization. No message recovery is authorized, and no subsequent C0 subphase depends on this record."

---

## 11. DEC-70: Readiness register authority

**Class:** GOV (closure relevance). **Origins:** AD-08 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:366–366]; AC-11 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md:648–648]; Pass 3 §12 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:608–700]; Pass 3 row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:554–554].

### 11.1 Exact unresolved question

Which readiness register is authoritative for status and closure? The candidates are the repository `PASS_4_READINESS_REGISTER.md` and AM04 §§3–4. How are B6 BL01–BL16 mapped to it?

### 11.2 Applicable approved sources and decisions

- **The repository register** defines the status vocabulary [docs/implementation/PASS_4_READINESS_REGISTER.md:3–5] and holds the 37 identifiers [docs/implementation/PASS_4_READINESS_REGISTER.md:15–88].
- **AM04** states: "The source readiness register remains authoritative" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:9–9].
- **DEC-04:**
  - Tier 1 includes "applicable approved and version-controlled repository specifications".
  - AM04 is Tier 2.
  - B6 is Tier 3 and may be cited for traceability, but is never the sole authority.
- **Pass 3 §12** found the same 37 identifiers in both registers [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:610–612] and gave a DI mapping of BL01–BL16 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:656–677].

### 11.3 Conflicts and limitations

- Nothing pins the two registers' synchrony (AC-11).
- AM04 "closure evidence" is proposed operational detail, not approved criteria.
- The BL mapping is a derived interpretation.

### 11.4 Alternatives

| ID | Alternative |
|---|---|
| A | **Repository register authoritative.** AM04 closure evidence is treated as Tier 2 proposals adopted per item only by explicit decision. The Pass 3 BL01–BL16 mapping is a Tier 3 traceability crosswalk, not closure criteria. Any citation of AM04 status must first check synchrony with the repository register. |
| B | A merged register: a new document combining both |
| C | AM04 authoritative |

### 11.5 Recommended disposition (proposal)

**Alternative A.** It is consistent with DEC-04 and with AM04's own statement [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:9–9]. Alternative B needs a new normative artifact and duplicates authority. Alternative C inverts DEC-04's tiers.

### 11.6 Consequences of approval or deferral

| Outcome | Consequence |
|---|---|
| Approval | A clear closure authority for the C0.3 targets (R1-RUNREC, INPUT-INTEGRITY, WARM-WORKER) |
| Deferral | Divergence risk; unclear which status governs any future closure |

### 11.7 Required downstream changes

- Future closure proposals cite the repository register and an explicitly approved closure criterion.
- A synchrony check whenever AM04 is cited.
- No status changes now.

### 11.8 Proposed researcher approval wording

> "DEC-70 (approved): The repository `docs/implementation/PASS_4_READINESS_REGISTER.md` is the authoritative readiness register for status and closure. AM04 closure-evidence statements are proposals adopted per item only by explicit researcher decision. The Pass 3 BL01–BL16 mapping is retained as a traceability crosswalk and does not define closure criteria. Any citation of AM04 status requires a synchrony check against the repository register. No readiness item is closed or changed by this decision."

---
## 12. Re-tiering of the 43 original core blockers (proposal)

The full per-decision table is in the supplementary register §A. It records, for every decision:
- original classification;
- proposed tiers with the affected package or claim;
- justification and dependencies;
- evidence required for resolution;
- whether preliminary development can proceed;
- consequences of deferral.

**This classification is not implementation authorization.**

**Tier codes:**

| Code | Tier |
|---|---|
| SF | Specification freeze |
| II | Infrastructure implementation |
| DX | Development and characterization experiments |
| HO | Held-out evaluation |
| CI | Confirmatory inference |
| SC | Scientific claims |

A tier marked "(p)" is blocked only partially: for a particular package, path or claim.

### 12.1 The five upstream decisions: prepared classification vs approved disposition

The prepared classifications come from the decision-preparation report §11.2. They are kept as historical preparation evidence.

| Decision | Prepared tiers | Approved disposition | Reconciliation |
|---|---|---|---|
| DEC-01 | SF (C0.6), HO, CI, SC | APPROVED WITH REFINEMENTS | Resolved at the level of interpretation and claim boundaries. Residual blocking transfers to DEC-57 (endpoint), DEC-61 (procedure) and DEC-68 (tolerance and acceptance rule), which DEC-01 §1.5 explicitly leaves open. |
| DEC-02 | SF (C0.4, C0.6), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | Designation resolved. Residual blocking transfers to DEC-26, DEC-61, DEC-72, DEC-73 and DEC-74 (§12.3). |
| DEC-04 | SF (all freezes), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | Resolved. Residual: DEC-70 (readiness authority) and per-freeze compliance with the tier rules. |
| DEC-05 | SF (p), SC (p) | APPROVED WITH INDIVIDUAL DISPOSITIONS | Resolved. Deferred RD-06, RD-07 and RD-13 transfer to DEC-33, DEC-37 and DEC-40. Approved principles constrain downstream decisions without blocking them. |
| DEC-07 | SF (C0.5), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | Authority resolved. Residual blocking transfers to DEC-42–DEC-47, DEC-55, DEC-60 and DEC-61. |

**None of the five blocks any tier any longer.** Each shows "resolved, residual transferred" in the register.

### 12.2 Summary of the 38 remaining blockers

| Tier | Decisions blocking fully | Decisions blocking partially |
|---|---|---|
| SF | 31: 12, 13, 15, 16, 17, 19, 21, 23, 24, 30, 33, 34, 36, 37, 38, 42, 43, 44, 45, 52, 54, 56, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 7: 14, 20, 35, 46, 51, 62, 69 |
| II | 18: 12, 13, 15, 16, 17, 19, 21, 23, 24, 34, 35, 36, 38, 42, 43, 44, 52, 54 | 9: 14, 20, 30, 33, 37, 45, 57, 61, 66 |
| DX | 2: 36, 46 | 7: 12, 13, 24, 34, 38, 42, 44 |
| HO | 33: 12, 13, 15, 16, 17, 19, 20, 21, 23, 24, 30, 33, 34, 35, 36, 37, 38, 42, 43, 44, 45, 51, 52, 54, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 3: 14, 56, 69 |
| CI | 29: 12, 13, 15, 16, 17, 19, 20, 21, 24, 30, 33, 34, 36, 37, 38, 42, 44, 45, 52, 56, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 4: 14, 51, 62, 69 |
| SC | 21: 12, 13, 15, 24, 30, 33, 34, 36, 37, 42, 51, 56, 57, 58, 59, 60, 61, 66, 67, 68, 69 | 3: 19, 23, 54 |

**Main findings:**
1. **Two decisions block DX fully: DEC-36 and DEC-46.** DEC-36 blocks all LM characterization, because disposable characterization needs at least a development-environment dependency policy. DEC-46 blocks only the pilot step it defines (point 2). Seven others block DX partially, only where provisional artifacts are needed (register §A.3). A scope split is proposed:
   - **DEC-36 (i):** a policy for an isolated, disposable characterization environment. It blocks DX.
   - **DEC-36 (ii):** the final backend and dependency policy. It is VAL, informed by CY-1, and blocks SF, HO, CI and SC.

   This split is a proposal; no new identifier is created.
2. **DEC-46 (pilot design) blocks only the pilot development step CY-2.** It defines that step. It does not directly block the held-out tier.
3. **C0.3 contract decisions block SF and II for their own packages.** These are DEC-12, -13, -15, -16, -17, -19, -21, -23 and -24. Disposable characterization may use provisional, clearly labelled records that are not admissible as scientific runs.
4. **DEC-14 blocks only the warm-execution path,** because RD-09 makes warm execution non-mandatory.
5. **DEC-62 is proposed to narrow** from a recovery-route blocker to "blocks CI only through DEC-61". DEC-04 and RD-15 make a new validation study an available route.
6. **Evidence class.** VAL decisions (DEC-20, -33, -36 (ii), -37, -45, -51, -61, -63, -66, -68) cannot be resolved without evidence from a separately authorized development step (§13), an independent study (DEC-51) or reviewer appointment (DEC-69).

### 12.3 Reassessment of DEC-26, DEC-64 and DEC-65

| Decision | Original | Proposed | Basis |
|---|---|---|---|
| DEC-26 B0-F identity and freeze set | E / S / C0.4 | **B.** Blocks SF (C0.4), HO, CI and SC for H2 and H6; II (p) to build the comparator | DEC-02 §1.4 makes a competent deterministic comparator, with B0-F as a candidate, a required H2 control. COR-03. DEC-74 entry review. |
| DEC-64 K_F sufficiency for H3 | E / D / C0.6 | **Split.** The H1-essential counting rules are tracked under DEC-73 (B: SF, HO and SC for H1). The H3 sufficiency question stays D (SC for H3 only). | DEC-02 §2 keeps H1's reduction component. DEC-73's confirmed responsibility distinguishes H1-essential from H3-optional (§3). |
| DEC-65 complexity design (factorial vs bundles) | VAL / D / C0.5–C0.6 | **D,** with the H1-linked "meaningful complexity variation" tracked under DEC-73 (C0.5) | H3 identifiability is secondary under DEC-02. Population variation needed for H1 is covered by DEC-73 C0.5. |
| DEC-72 (new) | — | **B.** Blocks SF (C0.4), HO, CI and SC for H2; II (p) | A normative H2 comparator requirement [docs/research/D04_FORMAL_SPECIFICATION.md:181–181]; DEC-02 §1.4 |
| DEC-73 (new) | — | **B.** Blocks SF (C0.4–C0.6), HO and SC for H1; II (p) for counting implementation once specified | DEC-02 §§1–2 |
| DEC-74 (new) | — | **GOV.** Blocks SF (C0.4 entry; C0.7 verification) | Governance requirement, not a scientific blocker |

**Proposed core-blocking set after reconciliation:**
- The 38 remaining original blockers.
- Plus DEC-26, the H1 part of DEC-64 (through DEC-73), DEC-72 and DEC-73.

That makes 41 open research blockers plus the governance requirement DEC-74. The five upstream decisions are resolved.

---

## 13. Development-step proposals for the circular dependencies (not authorized, not executed)

**Constraints common to all three proposals:**
- **No held-out data.** No held-out population exists or may be used (DEC-07 §1.3).
- **Non-held-out inputs only.** All inputs are non-held-out, development-only and separately identified.
- **Development lineage recorded.** Any generated case receives a development-only lineage, so DEC-44 can exclude its leakage components from future calibration and held-out allocation.
- **Transparent failure accounting.** No silent correction or exclusion of failures (RD-07).
- **No scientific claims.** Outputs are engineering or method evidence, never scientific claims (DEC-01 §1.3; AM04 calls characterization "not independently reviewed semantic performance estimates" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:359–359]).
- **No model downloads.** None are authorized by any current instruction. CY-1 and CY-2b would each need explicit authorization for model acquisition.
- **Naming** follows DEC-09 once decided. CY identifiers are neutral.

### 13.1 CY-1: Model, backend, inference and measurement characterization

| Element | Proposal |
|---|---|
| Exact cycle | DEC-33 (model selection), DEC-36 (ii) (backend), DEC-37 (inference settings) and DEC-66 (measurement boundaries) are VAL and need characterization evidence. That evidence needs a working backend and model. A backend needs a dependency policy (DEC-36). Model acquisition is not approved (RD-06). |
| Evidence needed | Per candidate model and backend: load feasibility; peak memory; latency distribution including failures and timeouts (REP-05); chat-template and thinking-flag representability (P2C-CD-03); stop/EOS and truncation behaviour; determinism of greedy decoding (DEC-63); request-state reset evidence for warm sessions (RD-09); licence terms |
| Minimum justified activity | (1) Researcher approval of DEC-36 (i), an isolated, disposable environment policy with no system-Python changes. (2) Explicitly authorized acquisition of a bounded subset of the RD-06 candidates. (3) Fixed-prompt engineering runs on smoke_v1 public inputs and/or engineering-only prompts. No quality scoring against protected references. |
| Provisional assumptions | RD-07 candidate settings; provisional run records (DEC-12, DEC-13 not frozen); cold execution as baseline, warm optional |
| Permitted non-held-out inputs | smoke_v1 public payload (SMOKE kept separate per A004 [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153]); synthetic engineering prompts with no gold labels |
| Required outputs | Characterization log; per-run records with model artifact hashes (DEC-34 provisional); environment manifest; memory and latency tables including failures; template and flag findings; failure-accounting table; deviation report |
| Separation from primary evaluation | No protected references, no evaluator quality scoring, no held-out or calibration data; outputs labelled DEVELOPMENT-CHARACTERIZATION |
| Artifact identity and provenance | Content hashes of model files, environment lock, prompts and outputs; a run identity distinct from the future scientific run namespace |
| Stop conditions | Licence incompatibility; memory exceedance; a dependency outside the approved policy; any need for protected or held-out data; any change to normative specifications; unexpected nondeterminism requiring a design decision |
| Decisions informed | DEC-33, DEC-36 (ii), DEC-37, DEC-38, DEC-59, DEC-63, DEC-66; partially DEC-14, DEC-34, DEC-35, DEC-68 (engineering inputs) |
| Authorization requirements | DEC-36 (i) decision; explicit model-acquisition authorization; execution authorization for the bounded activity |
| Limitations on later use | Engineering feasibility only. Not quality, sufficiency or safety evidence. Not admissible as scientific runs. Settings chosen from CY-1 must be frozen in C0.4 before any held-out use. |

### 13.2 CY-2: Development pilot (split into CY-2a and CY-2b)

| Element | CY-2a: population pilot (no models) | CY-2b: execution pilot |
|---|---|---|
| Exact cycle | DEC-42–DEC-45 (construction, TG, lineage, allocation) need evidence about construction diversity, component structure and allocation feasibility. That evidence needs a generator prototype. Generator 2.0 needs those definitions. DEC-46 (pilot design) must define the pilot. | DEC-20 (scheduling), DEC-45 (balance), DEC-68 (thresholds) and variance inputs to CY-3 need execution evidence. Execution needs CY-1 outcomes and a pilot population. |
| Evidence needed | Achievable construction diversity per family; leakage-component sizes; allocation feasibility under candidate strata; acceptance and rejection rates (DEC-52) | Order and drift effects; within-session correlation; outcome-rate ranges (for example p_d) and dependence magnitude (for example ρ) on non-held-out data; failure rates |
| Minimum justified activity | Approve DEC-46 and provisional DEC-42, DEC-44 definitions. A bounded generator prototype producing a pilot population whose size DEC-46 justifies (24–30 groups is a historical candidate only, per RD-02). | Run B0 and the CY-1 provisional configurations on the CY-2a pilot population only, under a provisional schedule |
| Provisional assumptions | Provisional construction definition and lineage edges, labelled PROVISIONAL; provisional generation manifest (DEC-24) | CY-1 settings; provisional endpoints computed descriptively (RD-15); provisional binding and run records |
| Permitted non-held-out inputs | Generator configuration and seeds in a development-only seed namespace | CY-2a pilot population only |
| Required outputs | Pilot population manifest and lineage graph; diversity and component statistics; allocation-feasibility report; rejection log | Execution records; descriptive endpoint tables with failure accounting; dependence and drift diagnostics; deviation report |
| Separation from primary evaluation | Pilot leakage components are permanently excluded from calibration and held-out allocation. Whether they may be reused for development is decided in DEC-46. | Same, plus no threshold may be selected using held-out outcomes (RD-11). Pilot-informed thresholds are documented as such. |
| Artifact identity and provenance | Pilot generation manifest with seeds, code version and hashes; development-only lineage marker | Run records linked to CY-1 artifact hashes and the CY-2a manifest |
| Stop conditions | The definition cannot produce non-superficial constructions (DEC-07 §1.2); a need to change normative documents; leakage cannot be controlled | Any CY-1 stop condition; a need for protected-reference judgements beyond the stipulated synthetic oracle; scope growth beyond DEC-46 |
| Decisions informed | DEC-42–DEC-45, DEC-47, DEC-52, DEC-24; DEC-73 (C0.5 complexity variation) | DEC-20, DEC-45, DEC-60, DEC-63, DEC-68; CY-3 grid ranges |
| Authorization requirements | DEC-46; generator-prototype implementation authorization; generation authorization | CY-1 completed; execution and model-use authorization |
| Limitations on later use | Not a population for primary evaluation. Population statistics do not establish validity or independence (DEC-07 §§1.4–1.5). | Not evidence for any hypothesis. Estimates are exploratory [docs/research/D04_FORMAL_SPECIFICATION.md:137–137] and must not be pooled into held-out analysis. |

### 13.3 CY-3: Statistical method-validation simulation

**Two activities to keep apart:**

| | Preliminary method-validation simulation (CY-3) | Confirmatory inference |
|---|---|---|
| Data | Synthetic data-generating processes only; no evaluation data | Actual held-out evaluation data |
| Purpose | Characterize candidate procedures | Apply the procedure approved in C0.6 to test claims |
| When | Before C0.6 decisions | Once, after the freeze |
| Authorization | This proposal, if separately authorized | Not part of this proposal |

**CY-3 selects no method.**

| Element | Proposal |
|---|---|
| Exact cycle | DEC-61 (methods and validation criteria) needs operating characteristics under plausible dependence. Plausible parameter ranges were expected from pilot data (CY-2b), which depends on CY-1. P4.5-C is Tier 4 and unverified (DEC-62). |
| Evidence needed | Type I error at the boundary, power, coverage and numerical stability of candidate procedures under clustered and crossed dependence, unequal cluster sizes and sparse outcomes |
| Minimum justified activity | (1) Researcher-approved validation criteria **before** any simulation run. Acceptable error-rate tolerances can be set without data, so there is no circularity. (2) A pre-specified grid spanning plausible ranges, independent of the pilot. The AM02 §14 candidate grid [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:159–159] may serve as a Tier 2 starting proposal. (3) Optional later refinement of grid regions using CY-2b non-held-out ranges, documented. |
| Provisional assumptions | Candidate procedures as listed in AM02 (Tier 2); data-generating processes covering construction, component, family, session and repetition dependence and case × configuration crossing (DEC-08 §7.3) |
| Permitted non-held-out inputs | None from evaluation data. Optional CY-2b parameter ranges only. |
| Required outputs | Simulation code with version, seeds and RNG stream allocation; condition grid; replicate counts with Monte Carlo SE; results tables; a comparison against the pre-approved criteria; a deviation report |
| Separation from primary evaluation | No contact with evaluation data; results labelled METHOD-VALIDATION-SIMULATION |
| Artifact identity and provenance | Hashed code, configuration and outputs. Independent of the P4.5-C artifacts, which keep their Tier 4 classification. |
| Stop conditions | Criteria not approved; any need for evaluation data; computational infeasibility that requires grid reduction (report, do not silently reduce) |
| Decisions informed | DEC-61 (candidate shortlist, evidence only), DEC-62 (the new-study route), DEC-63, DEC-60 |
| Authorization requirements | Approved validation criteria; authorization for simulation code (outside B5/STAT production infrastructure, per RD-15) and execution; independent statistical review planning (DEC-69) |
| Limitations on later use | Validates operating characteristics only under the simulated processes. Does not select or validate the final method automatically; the method choice remains a C0.6 decision. Not inference on evaluation data. |

---

## 14. Consolidated C0.2 status and dependency crosswalk

The full crosswalk is in the supplementary register:
- §B: decisions DEC-01 to DEC-74.
- §C: the sixteen RDs.
- §D: CY-1 to CY-3.

The summary follows.

### 14.1 Decision status counts

| Status | Count | Decisions |
|---|---|---|
| Approved (C0.2 upstream) | 5 | DEC-01, DEC-02, DEC-04, DEC-05, DEC-07 |
| Brief prepared, awaiting decision (C0.2) | 7 | DEC-03, DEC-06, DEC-08, DEC-09, DEC-10, DEC-11, DEC-70 |
| Registered open (documentation level) | 3 | DEC-72, DEC-73, DEC-74 |
| Open, later subphases (Pass 3) | 59 | DEC-12–DEC-69 and DEC-71 (includes DEC-22, C0.1 follow-up) |
| **Total** | **74** | |

### 14.2 RD dispositions

| Disposition | RDs |
|---|---|
| Approved with refinements (8) | RD-01, RD-02, RD-03, RD-04, RD-09, RD-12, RD-15, RD-16 |
| Approved as a planning principle (4) | RD-05, RD-08, RD-10, RD-11 |
| Approved as an optional planning investigation (1) | RD-14 |
| Deferred (3) | RD-06, RD-07, RD-13 |

Source: DEC-05 record.

### 14.3 Outstanding source-authority, amendment and readiness requirements

| Area | Requirement | Status |
|---|---|---|
| Source authority | DEC-04 tiers | Approved |
| Source authority | Readiness register authority (DEC-70) | Brief prepared |
| Source authority | AM04 and repository register synchrony check | Proposed under DEC-70 |
| Amendment | No D04 partition amendment (DEC-07 §1.6) | Approved |
| Amendment | Conditional amendment route for the construction definition (C0.5) | Approved route; no amendment drafted |
| Amendment | Errata cross-reference record (DEC-07 §1.6) | Principle approved; **not authorized** |
| Amendment | DEC-08 | Brief proposes no amendment |
| Decision register | The five C0.2 decision records exist as standalone records. `DECISION_REGISTER_AMENDMENTS.md` has not been updated. | Entry requires separate authorization |
| Readiness | 37 identifiers unchanged; none closed; BL01–BL16 mapping is a DI crosswalk | Unchanged |
| Provenance | AC-02 (self-recorded approvals) | DEC-11 brief prepared |

### 14.4 DEC-60 terminology correction (carried forward)

As recorded in the DEC-05 record §6:
- The decision-preparation report §10.10 labelled DEC-60 "statistical unit".
- Pass 3 defines DEC-60 as "Primary estimand weighting" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:544–544].
- The statistical unit and dependence assumptions fall under DEC-61, DEC-19 and DEC-60 together.

The preparation report is not edited. This report and the register use the Pass 3 label.

---

## 15. Requirements for C0.2 acceptance

| # | Requirement | Before C0.3? | Reason |
|---|---|---|---|
| A1 | Decision on DEC-06 (identifiers) | **Yes** | C0.3 documents cite RDs |
| A2 | Decision on DEC-09 (phase naming) | **Yes** | C0.3 authorization and package names |
| A3 | Decision on DEC-70 (readiness authority) | **Yes** | C0.3 targets the readiness items R1-RUNREC, INPUT-INTEGRITY and WARM-WORKER |
| A4 | Acceptance or modification of the re-tiering for the C0.3 decisions (DEC-12–DEC-24 in the register) | **Yes** | Defines what C0.3 must freeze vs what may proceed provisionally |
| A5 | Decision on DEC-08 (statistical text) | Recommended, not strictly required | C0.3 identity fields (DEC-19) should capture dependence sources regardless. DEC-08 governs C0.6. |
| A6 | Decision on DEC-03 (notation) | No (C0.3 prepares the crosswalk) | The H1 collision matters in C0.6. The principle can be decided in C0.2 or deferred to C0.3. |
| A7 | Decision on DEC-10 | No | Administrative; no dependency |
| A8 | Decision on DEC-11 | No | Optional provenance; no dependency |
| A9 | Acceptance or modification of the remaining re-tiering (C0.4–C0.7 decisions; DEC-26, DEC-64, DEC-65; the DEC-36 split) | No: before C0.4 | Governs later subphases |
| A10 | Disposition of the CY-1, CY-2 and CY-3 proposals (authorize later, modify, defer or reject) | No: before the related C0.4–C0.6 decisions | The development steps feed VAL decisions in C0.4–C0.6 |
| A11 | Decision on record-keeping: whether C0.2 decisions are entered into `DECISION_REGISTER_AMENDMENTS.md` | Recommended before C0.3 | Single point of reference for later phases |
| A12 | C0.2 closure review and acceptance by the researcher | Yes | Phase gate |

**May remain open beyond C0.2 (later subphases):**
- the substance of DEC-72, DEC-73 and DEC-74;
- all C0.3–C0.7 decisions;
- DEC-55 and DEC-71 (deferrable);
- independent reviewer appointments (DEC-69, C0.7).

---

## 16. Disposition

- **Delivered for researcher review:** seven decision briefs, the documentation-level registration of DEC-72 to DEC-74, the blocker re-tiering proposal, three development-step proposals and the consolidated crosswalk.
- **Nothing approved by this report.** No decision is approved by it, and DEC-72 to DEC-74 are not substantively resolved.
- **NO-GO restrictions unchanged:** implementation, model acquisition or execution, dataset generation, characterization, pilots, simulations, inference, readiness closure and C0.3.

---

## 17. Audit limitations

1. **Proposals only.** The briefs' recommendations, the tier assignments and the CY designs are judgments by Claude Code (research software engineer). Alternatives are drawn from cited sources and are not exhaustive.
2. **DEC-08 reading.** Brief §7 reads D04 l.137 as conditional on independence. A reader could take D04 to mandate a calibration-bound certification step regardless. That reading is presented as context, not adopted.
3. **Tier assignments** rest on the Pass 3 questions and dependencies, not on fresh inspection of the code each decision concerns. INS-class decisions (DEC-12, DEC-16) need inspection evidence that was not gathered here.
4. **DEC-36 split** introduces a scope distinction, not an identifier. Whether to formalize it is a researcher decision.
5. **CY proposals** depend on hardware, licensing and dependency facts not assessed here: no environment or model inspection was performed.
6. **P2-A locator discrepancy:** P2-A §15 cites D05 Pass 2 line 5 for governance configuration C1, but the text is on line 6 (DEC-09 brief §8.2). P2-A is not edited.
7. **Counts** come from the Pass 3 §10 table as parsed by script (71 rows; 43 "B"). The new IDs bring the total to 74.

## 18. Integrity checks and final repository state

| Check | Result |
|---|---|
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Tracked modifications / staged | 0 / 0 |
| Untracked files (`-uall`) | 49: 47 before this activity, plus this report and the register |
| Original V1.0 manifest | 28/28 OK |
| Registered package manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4 |
| Historical manifests | P3_1_R1 13, P3_2 30, P3_3 40, P3_4 55, P3_5 47, P3_6 53, P3_7 62, base 17; 0 failures |
| smoke_v1 payload | 7/7 |
| C0.1 reports (10) and earlier C0.2 files (6) | SHA-256 unchanged (16 files) |
| Locators | 71 total / 63 unique across report and register; all within file bounds; en-dash ranges only |
| Quoted phrases | 31 key phrases checked against cited lines; 31 match (after correcting one locator, §17 item 6) |
| Execution | No tests, evaluator, oracle, statistical code, simulation, tokenizer or model was run. Only reads, hashes, `git status` and report-building scripts in the session scratch directory. |
| Commit / push | None |

## 19. Artifacts

| Path | Purpose |
|---|---|
| `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_REMAINING_DECISIONS_AND_DEPENDENCY_RECONCILIATION_REPORT.md` | This report |
| `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_BLOCKER_RETIERING_AND_STATUS_REGISTER.md` | Supplementary register: §A re-tiering of 43 blockers plus reassessments; §B decision crosswalk DEC-01 to DEC-74; §C RD crosswalk; §D CY crosswalk |

This activity stops here. It waits for researcher review and separate authorization.
