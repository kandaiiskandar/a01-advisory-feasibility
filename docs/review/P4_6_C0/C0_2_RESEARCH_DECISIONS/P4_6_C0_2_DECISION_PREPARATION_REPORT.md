# P4.6-C0.2 — Decision Preparation Report (Upstream Decisions DEC-01, DEC-02, DEC-04, DEC-05, DEC-07)

| Field | Value |
|---|---|
| Phase | P4.6-C0.2, initial decision-preparation activity only |
| Date | 2026-12-17 |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Basis | C0.1 reports (Pass 1, R1-D, P2-A–E, Pass 3) and registered sources |
| Disposition | See §17 |

**Locator format.** `[repository-relative-path:start–end]`.

**What this document is not.**
- Every recommendation is a **proposal for researcher consideration**.
- No decision is selected, approved or frozen.
- No normative document is amended.
- No earlier report is modified.
- No readiness item is closed.

Corrections to earlier inspection statements are recorded transparently in §3.2.

---

## 1. Executive summary

- **Five briefs.** §§6–10 contain five separate briefs, one each for DEC-01, DEC-02, DEC-04, DEC-05 and DEC-07. Each follows the twelve required headings.
- **Review sequence (§5).** The recommended order is **DEC-04 → DEC-01 → DEC-02 → DEC-07 → DEC-05**:
  - DEC-04 fixes which sources count as authoritative for the other four.
  - The disposition of P4.6-RD-01 in DEC-05 depends on the DEC-07 outcome.
  - The other review units are independent enough to take in any order after DEC-04.
- **Principal proposals** (none approved):

  | Decision | Proposal |
  |---|---|
  | DEC-04 | A tiered source basis. D04/D05, approved amendments A001–A010 and repository specifications are normative. AM01–AM04 and the B1–B6 digests are proposals that become normative only through explicit new decisions. Recovery is optional, except where historical reproduction is the purpose (RCL-C02-05). |
  | DEC-01 | Restrict claims to *synthetic contract-relative* feasibility. Operationalize the Definition 10 safety constraint in the synthetic track as a contract-relative delivered-violation constraint (MET02), explicitly not R_unsafe. Report MET03 and R_unsafe as not applicable. |
  | DEC-02 | Follow D04's own labels: H2 primary; H1 a core precondition and formal claim; H3, H4 and H6 secondary; H5 conditional. Separately list the *controls required for H2*, including the M0 deterministic comparator and matched T0/T1 requirements, so they do not depend on whether H4 or H6 is designated supporting (RCL-C02-03). |
  | DEC-07 | Recognize A001/DR-001 (approved) as the existing normative partition requirement, interpreting D04 §11. Treat "construction-disjoint within supported families" as an operationalization to be defined in C0.5 (DEC-42). A new formal amendment record would be required only if the construction definition departs from A001's `template_group_id` semantics. D04's text is an immutable original and is never edited. |
  | DEC-05 | **Individual dispositions for all 16 RDs, with no blanket approval.** Re-confirm 8 as planning principles in new explicit wording; re-confirm 5 with modification (RD-01, RD-02, RD-04, RD-12, RD-16); record 3 as candidates deferred to their responsible subphase (RD-06, RD-07, RD-13). |

- **Corrections recorded in §3.2.** The five clarifications (RCL-C02-01 to -05) lead to five corrections or qualifications of Pass 3:
  - Crosswalk row 9.3 is reclassified from UNRESOLVED_CONFLICT to PARTIAL.
  - REP-06 is corrected: P2-E had already named MET26d, and the Q_C row is 10.5 (PARTIAL), not 10.4.
  - The H2 controls are separated from hypothesis designation.
  - The blocker taxonomy is refined.
  - Recovery classes are refined.

---

## 2. C0.1 acceptance record and C0.2 authorization

**C0.1 acceptance (verbatim):**

> "I accept P4.6-C0.1, including Pass 1, R1-D, Pass 2 Modules A–E and Pass 3, as a completed repository and source inventory and consolidation phase.
>
> This acceptance includes the documented inspection and consolidation limitations, including those in Pass 3 §17.
>
> It does not:
>
> - Resolve CON-01–61.
> - Approve DEC-01–71.
> - Approve proposed endpoint mappings.
> - Establish scientific readiness.
> - Validate any statistical procedure.
> - Close any readiness item.
> - Authorize experimental implementation.
>
> All existing NO-GO restrictions remain in effect."

**Authorization (verbatim):**

> "I now separately authorize the initial decision-preparation activity within **P4.6-C0.2 — Research Decisions and Normative Amendments**.
>
> This authorization is limited to preparing evidence-based researcher decision briefs.
>
> It does not authorize the selection of decisions, amendment of normative documents or specification freeze."

---

## 3. Additional researcher clarifications and their application

### 3.1 Clarifications retained

| ID | Clarification (summary of the researcher's text) | Applied in |
|---|---|---|
| RCL-C02-01 | A binary reference score in {0,1} is a valid special case of a score bounded in [0,1], so Q → MET05Cd is not inherently mathematically incompatible. Separate the operationalization questions (construct validity, population weighting, eligibility, fallback attribution, decoding variability) from genuine mathematical conflicts. The mapping stays unapproved until C0.6. | COR-01; §§6, 7 |
| RCL-C02-02 | P2-E already identified MET26d as a Q_C candidate (§§9, 13, 25). REP-06 confirms an existing candidate. Reconcile its reference to row 10.4 with the actual Q_C row 10.5 (PARTIAL). | COR-02 |
| RCL-C02-03 | Supporting hypotheses are distinct from the controls needed for valid core claims. Classifying H4 or H6 as supporting must not remove matched controls or comparators needed for H2. Comparator requirements follow from the approved claims. | COR-03; §7 |
| RCL-C02-04 | Distinguish blockers to: specification freeze, infrastructure implementation, development and characterization experiments, held-out evaluation, confirmatory inference, and scientific claims. The 43 blockers do not prohibit all preparatory development. Avoid circular dependencies. | COR-04; §11 |
| RCL-C02-05 | Recovery is not automatically a research prerequisite. Distinguish artifacts needed for historical reproduction from artifacts replaceable by a freshly approved specification or validation study. No recovery is authorized. | COR-05; §8 |

### 3.2 Corrections and qualifications to Pass 3 (Pass 3 report unchanged)

| ID | Pass 3 statement | Correction or qualification | Evidence |
|---|---|---|---|
| COR-01 | Crosswalk row 9.3 classifies Q(z) → MET05Cd as UNRESOLVED_CONFLICT ("continuous vs binary q_ref") [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:576–576]. The summary totals give UNRESOLVED_CONFLICT 4 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:604–604]. | **Reclassified as PARTIAL** (RCL-C02-01). There is no mathematical conflict: q_ref ∈ {0,1} ⊂ [0,1]. What remains are operationalization questions: (a) construct validity of acceptable-pattern correctness as q_ref; (b) population and scenario weighting; (c) eligibility (the DEFINED-pattern denominator vs the D04 case distribution P); (d) fallback attribution (DEC-56); (e) decoding variability, since D04 takes the expectation over ξ and AM02 schedules one greedy attempt (DEC-63). The corrected totals are VERIFIED 3, PROPOSED 8, **PARTIAL 11**, **UNRESOLVED_CONFLICT 3**, NO_MAPPING 4. CON-45 and CON-53 should be read as operationalization questions, not mathematical conflicts. | [docs/research/D04_FORMAL_SPECIFICATION.md:105–105]; [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:115–115] |
| COR-02 | REP-06: "MET26d is a textually matching candidate that P2-E did not name … (§11 row 10.4 is PROPOSED)" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:235–235] | **Two errors.** (i) P2-E did name MET26d as the Q_C candidate, in §9 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:225–225], §13 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:300–300] and §25 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_E_EVALUATION_INSPECTION.md:481–481]. REP-06 therefore *confirms* an existing candidate rather than identifying a new one. (ii) The Q_C crosswalk row is **10.5**, classified **PARTIAL** [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:589–589]. Row 10.4 is A_use ≥ τ_A. Q_C remains unapproved. | as cited |
| COR-03 | Pass 3 §14.1: "H4 and H6 are supporting", and DEC-26 (B0-F identity) is marked S (supporting) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:742–742], [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:510–510] | **Qualification** (RCL-C02-03). Designation does not remove H2 controls. D04's primary comparison includes the M0 deterministic configuration [docs/research/D04_FORMAL_SPECIFICATION.md:139–139]. H2 is defined "than T0/T1 under matched requirements" [docs/research/D04_FORMAL_SPECIFICATION.md:145–145]. D04 GO criteria require advantages to "survive strong deterministic, masking, static abstraction and routing comparators" [docs/research/D04_FORMAL_SPECIFICATION.md:181–181]. The frozen deterministic comparator (B0-F, DEC-26) should therefore be re-examined as a **control required for H2 interpretation** when C0.4 is prepared. Pass 3 classified it as supporting. | as cited |
| COR-04 | Pass 3 §14.4: "43 decisions marked B … no implementation authorization for the core studies without them" | **Refinement** (RCL-C02-04). "B" meant blocking *some* stage of the core studies. It does not mean blocking every preparatory activity. §11 assigns the five upstream decisions to the six blocker tiers. Re-tiering the remaining 38 B decisions is part of the remaining C0.2 scope (§14). | [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:739–742] |
| COR-05 | Pass 3 §13: R-01–R-05 classified ESSENTIAL [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:716–720] | **Refinement** (RCL-C02-05). R-01 (P4.5-C) is required only for *historical reproduction* of the reported simulation. A freshly approved validation study can replace it for method validation. R-02–R-05 (full B2–B5 drafts) are **replaceable by freshly approved specifications** in C0.3–C0.6. None is an unconditional research prerequisite. | §8 |

---

## 4. Repository and integrity preflight

Read-only checks, run before drafting:

| Check | Result |
|---|---|
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` |
| Tracked modifications / staged | 0 / 0 |
| Untracked files (`-uall`) | 41 (as at the end of Pass 3) |
| Original V1.0 manifest | 28/28 OK |
| Registered package manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4 |
| Historical manifests | P3_1_R1 13, P3_2 30, P3_3 40, P3_4 55, P3_5 47, P3_6 53, P3_7 62, base 17; 0 failures |
| smoke_v1 payload | 7/7 |
| C0.1 reports (10 files) | SHA-256 unchanged from the end of Pass 3 (Pass 3 report `b7b907f05e337aa4…`, index `82d1288c645969e5…`) |

---

## 5. Review sequence and dependencies

| Order | Unit | Why here | Depends on | Unblocks within C0.2 |
|---|---|---|---|---|
| 1 | DEC-04 Source basis | Decides which sources the other briefs may treat as authoritative and how unrecovered drafts are handled | — | DEC-05, DEC-07 (authority of AM/B1 text); DEC-11; DEC-70 |
| 2 | DEC-01 Synthetic safety semantics and claim boundaries | Claim scope frames hypothesis designation and the endpoint mapping | DEC-04 (weak: uses only normative D04 and AGENTS text) | DEC-02; downstream DEC-57, DEC-68 |
| 3 | DEC-02 Hypothesis designation | Determines which controls and comparators are required | DEC-01 (claim scope) | DEC-03; DEC-05 for RD-12, RD-13; downstream DEC-26–DEC-30, DEC-61 |
| 4 | DEC-07 Partition authority | The RD-01 disposition depends on it | DEC-04 | DEC-05 for RD-01; DEC-08; downstream DEC-42–DEC-47, DEC-55 |
| 5 | DEC-05 RD-01–RD-16 dispositions | Each RD is disposed of individually; RD-01, RD-12 and RD-13 depend on DEC-07 and DEC-02 | DEC-04, DEC-02, DEC-07 | DEC-06 |

**Why this differs from the order listed in the authorization** (01, 02, 04, 05, 07):
- DEC-04 is moved first because its outcome determines whether AM01–AM04 and B1 statements can be cited as authority in the other briefs.
- DEC-05 is moved last because three of its sixteen dispositions depend on DEC-07 (RD-01) and DEC-02 (RD-12, RD-13).

The rest of DEC-05 (13 RDs) can be reviewed at any time after DEC-04.

---
## 6. DEC-01: Synthetic safety semantics and scientific claim boundaries

**Origins:** P2E-SD-02 (R_unsafe part), RCL-P3-02; CON-01 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:281–281]; Pass 3 decision row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:485–485].

### 6.1 Exact decision question

In the synthetic (SYN) track, how is the D04 Definition 10 safety constraint R_unsafe ≤ ε_s stated and operationalized, and what safety-related claims may any result support? Two quantities are relevant:
- the contract-relative delivered-violation measures, MET02a/b;
- the independent unsafe-delivery measure, MET03, which is not applicable in SYN.

### 6.2 Scientific motivation

- Definition 10 makes a safety constraint part of feasibility, so H2 sufficiency cannot be stated without it.
- In SYN, the only reference is a synthetic oracle built on the artificial contract.
- If contract compliance is read as safety, results could be over-interpreted as safety evidence. That conflicts with the D04 boundaries and with AGENTS.md.

### 6.3 Current authoritative requirements (normative)

- **D04 scope.** D04 excludes "maritime accident probabilities, universal safe wave heights, autonomous navigation guarantees" [docs/research/D04_FORMAL_SPECIFICATION.md:11–11].
- **Contract-relative delivery.** Proposition 1 concludes "satisfaction of the specified contract, not guaranteed physical safety" [docs/research/D04_FORMAL_SPECIFICATION.md:63–65].
- **R_unsafe definition.** R_unsafe(z) = P(unsafe operational recommendation delivered) [docs/research/D04_FORMAL_SPECIFICATION.md:105–105], judged against an independent R_adm with allowed, prohibited and indeterminate labels [docs/research/D04_FORMAL_SPECIFICATION.md:119–119].
- **Synthetic oracle limits.** "A synthetic oracle may evaluate conformance to a constructed rule set, but cannot validate real maritime safety. If independent expert validation is unavailable, restrict the pilot claim to synthetic contract-relative feasibility and explicitly withhold operational safety claims" [docs/research/D04_FORMAL_SPECIFICATION.md:123–123].
- **Certification.** "A configuration with … an unresolved safety reference cannot be declared certified" [docs/research/D04_FORMAL_SPECIFICATION.md:107–107].
- **AGENTS.md.** "No invented maritime safety thresholds … or real-world safety claims. All synthetic rules are artificial fixtures" [AGENTS.md:10–10].
- **Metric register (A007).** MET02a/b: delivered *contract* violation against the reference C(e). MET03: independent unsafe delivery, `NOT_APPLICABLE_SYNTHETIC_TRACK` [docs/implementation/METRIC_REGISTER.md:46–48].

### 6.4 Relevant proposals and inspection evidence

- **AM01 and AM02** list "zero observed delivered violations" as a component of observed feasibility [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:249–249], [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:167–167].
- **AM02** gives a zero-violation upper bound of 1 − α^(1/n), "only under independence" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:161–161].
- **B6:** "Synthetic workstation results do not establish actual maritime safety or mobile feasibility" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:25–25].
- **Inspection evidence:** CON-01, the RCL-P3-02 distinction, and Pass 3 crosswalk rows 9.5 (VERIFIED, not applicable in SYN) and 10.3 (UNRESOLVED_CONFLICT).

### 6.5 Conflicts and limitations

- The AM proposal substitutes a contract-relative zero count for a probability defined on an independent R_adm. These are different quantities (RCL-P3-02).
- The synthetic oracle shares the written contract with the implementation and was written by the same implementer. Its agreement is not independent validation (RCL-P3-03).
- Whether to report a statistical bound on contract violations depends on dependence assumptions that are unresolved (CON-52).

### 6.6 Alternatives

| ID | Alternative |
|---|---|
| A | **Contract-relative restriction.** In SYN, state the Definition 10 safety component as a *contract-relative delivered-violation constraint* on MET02a/b, labelled "R_contract-relative, not R_unsafe". Report MET03 and R_unsafe as not applicable. Use "observed contract-relative feasible" and never "certified" or "safe". Defer any statistical bound to C0.6. |
| B | As A, and also fix now that a one-sided upper bound on the contract-violation rate will be reported under stated dependence assumptions. |
| C | **Incomplete-feasibility reporting.** Make no SYN substitute for R_unsafe. Mark feasibility "not certified" and report contract violations descriptively only. |
| D | **Seek an independent R_adm** (a domain-expert DOM-track reference) so that MET03 becomes applicable before any H2 safety statement. |

### 6.7 Advantages and disadvantages

| Alt. | Advantages | Disadvantages |
|---|---|---|
| A | Matches the D04 l.123 instruction literally; keeps feasibility decidable in SYN; preserves the MET02/MET03/R_unsafe distinction | The feasibility conjunction contains a contract-relative component, so H2 conclusions are explicitly contract-relative |
| B | Gives an inferential statement about violations | Pre-empts C0.6 (DEC-61); valid only under unverified independence |
| C | Maximally conservative | H2 "sufficiency" becomes partly undefined in SYN; weakens the core study |
| D | The only route to genuine R_unsafe evidence | Outside the current resources and authorization (DOM track); delays H2 indefinitely |

### 6.8 Recommendation (proposal only)

**Alternative A.** It implements D04's own fallback instruction [docs/research/D04_FORMAL_SPECIFICATION.md:123–123] without inventing safety semantics. The bound question (B) belongs with method validation in C0.6.

### 6.9 Consequences for H1–H6

| Hypothesis | Consequence |
|---|---|
| H1 | No change (formal preservation audit) |
| H2 | Sufficiency is "contract-relative synthetic sufficiency" |
| H3, H4 | Unaffected, except that the claim wording inherits the restriction |
| H6 | Comparisons stay contract-relative |
| H5 / D07 | Any later adaptive claim inherits the same boundary |

### 6.10 Dependencies affecting C0.3–C0.7

- **C0.6:** the DEC-57 endpoint mapping (the safety row); DEC-68 thresholds (ε_s becomes a contract-violation tolerance, with the "zero observed" proposal to be decided); DEC-61 (whether to report a bound).
- **C0.7:** freeze checklist claim wording; DEC-69 (review of the contract specification, R_contract).

### 6.11 Consequences of approval, rejection or deferral

| Outcome | Consequence |
|---|---|
| Approval (A) | The C0.6 endpoint work proceeds with a fixed claim boundary |
| Rejection in favour of C or D | The H2 endpoint definition (DEC-57) and thresholds (DEC-68) cannot be completed as planned |
| Deferral | DEC-57 and DEC-68 stay open; the risk of safety over-interpretation remains |

### 6.12 Proposed researcher decision wording

> "DEC-01 (approved): In the synthetic track, the Definition 10 safety constraint is operationalized as a contract-relative delivered-violation constraint on MET02a/b, labelled contract-relative and explicitly distinct from D04 R_unsafe. MET03 and R_unsafe are reported as not applicable in the synthetic track. Results may be described only as observed (or, where separately justified, statistically supported) synthetic contract-relative feasibility, never as certified feasibility or as evidence of maritime safety. Whether a statistical bound on contract violations is reported is decided in C0.6."

---

## 7. DEC-02: Core, supporting and conditional research hypotheses

**Origins:** CON-02 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:282–282]; Pass 3 decision row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:486–486]; COR-03.

### 7.1 Exact decision question

How are H1–H6 designated for C0 planning? The candidate categories are primary, core precondition, secondary/supporting, and conditional. Which controls and comparators are required for valid H2 claims, independently of that designation?

### 7.2 Scientific motivation

- Designation determines what must be ready before held-out evaluation and what enters the confirmatory family.
- Under RCL-C02-03 it must not silently remove controls needed to interpret the primary claim.

### 7.3 Current authoritative requirements

D04 §12 labels each hypothesis:

| Hypothesis | D04 label | Locator |
|---|---|---|
| H1 / RQ1 | "(preservation and structural effect)" | [docs/research/D04_FORMAL_SPECIFICATION.md:143–143] |
| H2 / RQ2 | "(primary)", tested "than T0/T1 under matched requirements" with ΔC_min > 0 defined before testing | [docs/research/D04_FORMAL_SPECIFICATION.md:145–145] |
| H3 | "(mechanism)" | [docs/research/D04_FORMAL_SPECIFICATION.md:147–147] |
| H4 | "(isolation)" | [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] |
| H5 / RQ3 | "(conditional future) … Not tested or assumed in D04" | [docs/research/D04_FORMAL_SPECIFICATION.md:149–149] |
| H6 / RQ3 | "(necessity)" | [docs/research/D04_FORMAL_SPECIFICATION.md:151–151] |

Other normative requirements:
- **Primary pilot comparison:** "T0–T3 across M0 deterministic, M1 … M4" [docs/research/D04_FORMAL_SPECIFICATION.md:139–139].
- **D04 §15 GO criterion:** advantages must survive "strong deterministic, masking, static abstraction and routing comparators" [docs/research/D04_FORMAL_SPECIFICATION.md:181–181].
- **AGENTS.md:** "B0 must be a competent parser/ranker/template solution. Report if it dominates; do not artificially weaken it" [AGENTS.md:13–13].

### 7.4 Relevant proposals and inspection evidence

- **AM01** retains the D04 hypotheses; "The initial static study cannot confirm H5" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:207–209].
- **AM02** operationalizes H1–H4 and H6 and defers H5 [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:145–145]. It lists confirmatory claim candidates (i)–(iv), including "(iii) meaningful advantage against prespecified deterministic and hybrid comparators" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:169–169].
- **AM04** D06 outcome categories [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:387–387].
- **Inspection evidence:** P2-A §16 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:528–564]; Pass 3 §14.1; COR-03.

### 7.5 Conflicts and limitations

- D04 labels only H2 as "primary". H1 is a precondition: H2 requires "a preserving representation".
- Pass 3 called H4 and H6 "supporting". Their *controls* overlap the H2 requirements:
  - matched T0/T1 conditions;
  - the M0 deterministic configuration.
- The hybrid (LM-INTENT) comparator is required only if claim (iii) is adopted.
- The composition of the confirmatory family is a C0.6 decision (DEC-61, DEC-68).

### 7.6 Alternatives

| ID | Alternative |
|---|---|
| A | **D04-label designation.** H2 primary. H1 core precondition and formal claim (exact preservation audit). H3, H4 and H6 secondary. H5 conditional (not tested). A separate "H2 control set" is fixed independently of designation: T0/T1 matched requirements; M0 deterministic comparator (B0-F); the same verifier, evidence and resource protocol. Comparators for AM02 claim (iii) are required only if that claim is approved. |
| B | **Co-primary H1 and H2; H4 and H6 secondary confirmatory.** H4 and H6 enter the confirmatory family. |
| C | **H2 only.** H1 is treated as an audit precondition rather than a hypothesis. H3, H4 and H6 are exploratory. |

### 7.7 Advantages and disadvantages

| Alt. | Advantages | Disadvantages |
|---|---|---|
| A | Faithful to the D04 text; minimal multiplicity; H2 controls protected | H4 and H6 evidence is secondary unless C0.6 promotes them |
| B | Stronger mechanism and necessity claims | Larger confirmatory family; more comparators (LM-INTENT) and power required; heavier C0.4 load |
| C | Leanest | Loses D04's H1 formal claim; H6 necessity becomes exploratory, while D04 makes deterministic dominance a decisive outcome [docs/research/D04_FORMAL_SPECIFICATION.md:183–183] |

### 7.8 Recommendation (proposal only)

**Alternative A.** It follows D04's labels. The separate H2 control set satisfies RCL-C02-03 by making the deterministic comparator and matched T0/T1 conditions requirements of H2 itself. Whether H4 or H6 claims become confirmatory is left to C0.6.

### 7.9 Consequences for H1–H6

| Hypothesis | Consequence |
|---|---|
| H1 | Audit design required before held-out evaluation |
| H2 | Defines the primary claim and its control set |
| H3 | Secondary; identifiability problems (CON-54) do not block H2 |
| H4 | Secondary; matched controls retained via H2 |
| H5 | Not tested |
| H6 | Secondary; the B0-F comparator is retained via H2 |

### 7.10 Dependencies affecting C0.3–C0.7

- **C0.4:** DEC-26 (B0-F) is re-examined as an H2 control (COR-03). DEC-27–DEC-30 (LM-INTENT, T3 scope) are prioritized according to whether claim (iii) is adopted.
- **C0.6:** DEC-61 confirmatory family; DEC-68 thresholds; DEC-64/65 deferrable under A.
- **C0.2:** DEC-03 (notation; "H0/H1" qualification).

### 7.11 Consequences of approval, rejection or deferral

| Outcome | Consequence |
|---|---|
| Approval (A) | Bounded C0.4 and C0.6 scope |
| Alternative B | Expands C0.4 (LM-INTENT becomes blocking) and C0.6 (multiplicity, power) |
| Deferral | Every supporting extension remains a potential prerequisite, the situation RCL-C02-03 and the authorization warn against |

### 7.12 Proposed researcher decision wording

> "DEC-02 (approved): For C0 planning, H2 is the primary hypothesis. H1 is a core precondition and formal claim, assessed by exact preservation audit. H3, H4 and H6 are secondary hypotheses. H5 is conditional and is not tested in the initial static study. Independently of this designation, the following controls are required for any H2 claim: matched T0/T1 requirements, the M0 deterministic comparator (frozen B0-F, to be specified in C0.4), and a common verifier, evidence and resource-measurement protocol. Additional comparators (including LM-INTENT) are required only for confirmatory claims that are separately approved in C0.6."

---
## 8. DEC-04: Authoritative source basis for subsequent specification freezes

**Origins:** AD-13 (embedded decision); CON-04 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:289–289]; Pass 3 decision row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:488–488]; COR-05.

### 8.1 Exact decision question

Which sources are authoritative for the C0.3–C0.7 specification freezes? The candidates are D04/D05, the approved amendments A001–A010, the repository specifications, the registered AM01–AM04 drafts and the B1–B6 digests. How are the unrecovered full drafts treated: recovered, accepted as digests, or replaced by freshly approved specifications?

### 8.2 Scientific motivation

- A freeze must cite pinned, approved sources.
- Binding a freeze to drafts or digests would approve unvalidated content without review.
- Making recovery a hard prerequisite could stall the research (RCL-C02-05).

### 8.3 Current authoritative requirements

- **AGENTS.md precedence:** "D04 defines the formal problem; D05 adds explicitly recorded refinements … If an older record and newer requirement conflict, record both in the decision register, propose a resolution and obtain approval before implementing a substantive research change. Do not silently repair source documents" [AGENTS.md:7–7].
- **Original records are immutable** [AGENTS.md:12–12].
- **A001 is "APPROVED by the researcher".** It amends the "implementation interpretation, not their text" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:6–9].
- **The repository readiness register** defines "Infrastructure complete" as not scientifically validated [docs/implementation/PASS_4_READINESS_REGISTER.md:3–5].

### 8.4 Relevant proposals and inspection evidence

- **Self-declared draft status:**
  - AM01: "proposed methodology; not scientific execution authorization" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:5–5].
  - AM02: "DRAFT — scientific execution not authorized" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:5–5].
  - AM03: "draft for researcher and supervisor review" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:5–5].
  - AM04: "DRAFT" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:5–5]. AM04 also states that "the source readiness register remains authoritative" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:9–9].
- **The B1 and B6 digests** are "a condensed transfer of the conversation draft, not its complete verbatim text" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:5–5], [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B6_DIGEST.md:5–5].
- **R1-D authority classification** [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md:280–317].
- **Pass 3:** CON-04, CON-11; the recovery list R-01–R-14 as refined by COR-05.

### 8.5 Conflicts and limitations

- AM sources sometimes present proposals as requirements; for example, they say a D04 amendment is "required" without citing A001 (NC-01).
- The digests omit acceptance wording (B1–B5: 104 criteria; B6-AC01–24; IP01–08; GI01–16).
- Supervisor approval of AM01–AM04 is not evidenced.

### 8.6 Alternatives

| ID | Alternative |
|---|---|
| A | **Tiered source basis.** Tier 1 (normative): D04, D05 Passes 1–3, approved amendments A001–A010, repository implementation specifications. Tier 2 (proposal): AM01–AM04 V1.0 as registered; an element becomes normative only through an explicit C0.2–C0.6 decision recorded in a new amendment record. Tier 3 (design proposal): the B1–B6 digests; no freeze cites a digest directly; missing detail is replaced by freshly approved specifications. Tier 4 (historical): R1_C and P4.5-C reported evidence, used as HRE only. Recovery is optional. It is required only where historical reproduction is the purpose. |
| B | **Wholesale adoption of AM01–AM04 V1.0** (with supervisor approval) as the authoritative baseline, then amendment |
| C | **Recovery first.** Full B1–B6 drafts and AM approval and change records must be recovered before any freeze. |
| D | Tier A, plus targeted recovery requests where provenance would materially strengthen a decision (for example the AM02 change history, R-08) |

### 8.7 Advantages and disadvantages

| Alt. | Advantages | Disadvantages |
|---|---|---|
| A | Consistent with the AGENTS precedence rule; no unvalidated content approved by default; no stall | More decisions to take explicitly in C0.3–C0.6 |
| B | Fast; one coherent baseline | Approves unvalidated proposals (thresholds, methods) contrary to the standing NO-GO; AM02 change history is missing |
| C | Maximal provenance | Makes recovery a prerequisite (contrary to RCL-C02-05); owner permission and availability uncertain; risk of indefinite stall |
| D | A's discipline with optional provenance gains | Recovery effort; still needs permission |

### 8.8 Recommendation (proposal only)

**Alternative A, with D's optional recovery.**

Under RCL-C02-05, the recovery items fall into three groups:

| Group | Items |
|---|---|
| Required only for historical reproduction | R-01 (P4.5-C) |
| Replaceable by freshly approved specifications | R-02–R-05 (B2–B5 drafts) |
| Supporting | R-06–R-12 |

### 8.9 Consequences for H1–H6

- **All hypotheses:** freezes cite only Tier 1 sources plus explicit new decisions.
- **H2:** method validation can proceed via a fresh study (DEC-62) instead of P4.5-C reproduction.

### 8.10 Dependencies affecting C0.3–C0.7

- Every C0.3–C0.6 freeze uses Tier 1 sources and new decisions.
- **C0.2:** DEC-70 (repository readiness register authoritative, consistent with AM04 l.9); DEC-11 (archive authorization messages, optional).
- **DEC-62** route options.

### 8.11 Consequences of approval, rejection or deferral

| Outcome | Consequence |
|---|---|
| Approval (A) | DEC-05 and DEC-07 can be decided on Tier 1 text |
| Alternative B | Many CON items become implicitly "resolved" by adoption, which would need careful review |
| Alternative C | C0.3–C0.6 wait on recovery |
| Deferral | Every brief remains ambiguous about authority |

### 8.12 Proposed researcher decision wording

> "DEC-04 (approved): Specification freezes in C0.3–C0.7 cite as normative only D04, D05 Passes 1–3, approved amendments A001–A010 and repository implementation specifications, together with explicit researcher decisions recorded in C0.2–C0.7. AM01–AM04 (registered V1.0) are proposals; an element becomes normative only through an explicit decision recorded in a new amendment record. P4.6-B1–B6 digests are design proposals and are not cited directly by any freeze; missing detail is replaced by freshly approved specifications. Historical and reported evidence (including P4.5-C) is used only as historical evidence. Recovery of original artifacts is optional and is required only where historical reproduction is itself the purpose; no recovery is authorized by this decision."

---

## 9. DEC-05: RD-01–RD-16 planning approval

**Origins:** RQ-04, AD-16, NC-03, M-17; CON-05 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:290–290]; Pass 3 decision row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:489–489].

### 9.1 Exact decision question

The original planning-approval wording is not recovered. For each of RD-01 to RD-16 individually, does the researcher:
- **(R)** re-confirm it as a planning principle in new explicit wording;
- **(RM)** re-confirm it with modification;
- **(D)** record it as a candidate deferred to its responsible subphase; or
- **(X)** reject it?

### 9.2 Scientific motivation

The RDs shape population, treatment, model and statistics planning. Their only approval evidence is a digest assertion and a recovered paraphrase. Treating them as approved would cite authority that cannot be verified (AD-16).

### 9.3 Current authoritative requirements

- **No Tier 1 source records the RDs.** AGENTS.md requires an explicit approval before any substantive research change [AGENTS.md:7–7].
- **The P3.1 RD-01/RD-02 and DR27/DR28 identifiers are unrelated and unchanged** [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28].
- This brief refers to the RDs as "P4.6-RD-nn" descriptively, pending DEC-06.

### 9.4 Provenance and evidence

- **B1 digest assertion:** "RD-01–RD-16 approved for planning only" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9].
- **Condensed RD wording:** [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–28].
- **Recovery record:** "RECOVERED_SUMMARY; original message text NOT RECOVERED. Not a new approval" [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–3]. Paraphrase [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:6–6]. Summaries "not original exact wording" [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:11–26].
- **The original researcher message** was located only as a retrieved summary [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:4–4].
- **P2-A traceability matrix:** [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:439–462].

### 9.5 Conflicts and limitations

- The exact original wording is unavailable for every RD. The best available text is the B1 digest's condensed wording.
- Several RDs embed parameter choices that belong to later subphases (RD-06, RD-07, RD-13).
- RD-01 asserts that a D04 amendment is "required", which DEC-07 must settle.
- RD-02 conflicts with the Design A allocation (MCB23) [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:449–455].

### 9.6–9.7 Individual RD table: alternatives, advantages and disadvantages, proposed disposition

For every RD the alternatives are R, RM, D and X:

| Alternative | Advantage | Disadvantage |
|---|---|---|
| R | Restores a usable planning basis | — |
| RM | Corrects known conflicts | — |
| D | Avoids pre-empting evidence-dependent choices | Leaves planning ambiguity |
| X | Removes the principle | The planning gap must then be filled |

The table gives the RD-specific considerations and the proposed disposition.

| RD | Best available wording (B1 digest) | Locators | Alignment with Tier 1 and limitations | Proposed disposition | Proposed new wording or deferral target |
|---|---|---|---|---|---|
| P4.6-RD-01 | "Construction-disjoint evaluation within scenario families; whole leakage components; D04 amendment required." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–13]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:11–11] | Consistent with approved A001/DR-001 if "construction" ≈ `template_group_id`. The "amendment required" clause is contested (NC-01). | **RM**, conditional on DEC-07 | "Evaluation is construction-disjoint within supported scenario families, keeping whole leakage components together, under the partition basis decided in DEC-07." The amendment clause is replaced by the DEC-07 outcome. |
| P4.6-RD-02 | "Separate A01-SYN-PILOT, 24–30 construction groups as planning target, excluded from primary evaluation." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:14–14]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:12–12] | D04 ≈100 exploratory; D05.2 360; Design A conflict (MCB23); counts are provisional (RCL-P2E-06) | **RM** | "A separately identified development pilot, excluded from primary evaluation, is a planning principle. Its size and its relation to the development allocation are decided in C0.5 (DEC-46)." |
| P4.6-RD-03 | "Expand logical construction diversity; historical 12 groups and 60-group Design A target are not final sample-size evidence." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:15–15]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:13–13] | Aligned with the A005 §6B template-independence finding and P2D-GD-01 | **R** | as worded |
| P4.6-RD-04 | "Preserve S01–S12, S02a/b, S03a/b, S09a/b and CPLX; target 50% English and 50% Malay; mixed language supplementary." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:16–16]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:14–14] | The language ratio is new (no D04/D05 ratio); S09a/b is still a proposal (AM04) | **RM** | "Scenario families S01–S12, the S02/S03 variants and complexity variation are planning principles. Language composition (DEC-48) and S09 variants are decided in C0.5." |
| P4.6-RD-05 | "Common simulated clock and distinct measured delivery clock; recover PILOT-DEP and simulated offset." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:17–17]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:15–15] | Aligned with A008 §2 SYN-EXPIRY/1 and PILOT-DEP | **R** | as worded; details in DEC-54 and DEC-66 |
| P4.6-RD-06 | "Qwen3 M1 0.6B, M2 1.7B, M3 4B, M4 8B." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:18–18]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:16–16] | D04 bands are "provisional … not model choices" [docs/research/D04_FORMAL_SPECIFICATION.md:139–139]; M3 4B vs ~3B (NC-05); no manifests | **D** (candidate) | Recorded as candidate; decided in C0.4 (DEC-33) |
| P4.6-RD-07 | "Candidate 4-bit affine group-64, greedy, thinking disabled, 512 new tokens, 32768 context; no automatic repair or retry. Timeout and stop conditions pending." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:19–19]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:17–17] | Requires validation (CTX, INF); thinking flag not representable (P2C-CD-03) | **D** (candidate) | Recorded as candidate; decided in C0.4 (DEC-37). "No automatic repair or retry" is consistent with the AM04 INF closure evidence ("No silent retries or repair") [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:127–127]. |
| P4.6-RD-08 | "Versioned and content-bound dependencies, preflight and resume integrity." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:20–20]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:18–18] | Restates P37-D4 INPUT-INTEGRITY [docs/implementation/PASS_4_READINESS_REGISTER.md:49–49] | **R** | as worded |
| P4.6-RD-09 | "Warm sessions with request-state reset and session evidence; no assumption of independence." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:21–21]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:19–19] | Aligned with P37-D5 [docs/implementation/PASS_4_READINESS_REGISTER.md:50–50]; contract allocation open (DEC-14) | **R** | as worded |
| P4.6-RD-10 | "Full public-pipeline isolation from protected evaluation." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:22–22]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:20–20] | Restates researcher decision P37-D2 [docs/implementation/PASS_4_READINESS_REGISTER.md:47–47] | **R** (restatement) | as worded |
| P4.6-RD-11 | "Defer evidence-dependent thresholds." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:23–23]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:21–21] | Aligned with D04 §14 "Pending" | **R** | as worded |
| P4.6-RD-12 | "LM-INTENT: LM only OP06; OP01–05 and OP07–11 deterministic/common. Protected B0-ORACLE-INTENT separate." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:24–24]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:22–22] | Consistent with D05.1 OP06 as a candidate language role; interface missing (AD-12) | **RM**, after DEC-02 | "LM-INTENT, if required by the approved claims (DEC-02), assigns only OP06 to the language model, with all other operations deterministic and common. The protected B0-ORACLE-INTENT diagnostic stays separate. The specification is decided in C0.4." |
| P4.6-RD-13 | "Prioritize 20 LM configurations plus B0-F; endpoint applicability not necessarily identical." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:25–25]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:23–23] | The configuration framing is unresolved (P2C-CD-01). B0-F is an H2 control under DEC-02 Alternative A. | **D** (candidate), after DEC-02 | The matrix is decided in C0.4 (DEC-40, DEC-33). The inclusion of B0-F follows from DEC-02. |
| P4.6-RD-14 | "Separate C1 counterfactual investigation; exact protocol unresolved." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:26–26]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:24–24] | Aligned with AGENTS l.15 (C0/C1 offline diagnostics only) and CFB-1.1 | **R** | as worded; protocol in DEC-71 (deferrable) |
| P4.6-RD-15 | "Neutral descriptive infrastructure; final inference deferred pending P4.5-C, AM02 §14 and independent review." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:27–27]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:25–25] | Aligned with D04 §14 and the standing NO-GO | **R** | as worded, with "pending P4.5-C" read according to the DEC-62 route |
| P4.6-RD-16 | "Targeted recovery of original normative sources." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:28–28]; [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:26–26] | RCL-C02-05: recovery is not automatically a prerequisite | **RM**, after DEC-04 | "Targeted recovery of original sources may be requested where provenance or historical reproduction requires it. Otherwise, missing detail is replaced by freshly approved specifications (DEC-04)." |

**Disposition totals (proposed):** R 8 (RD-03, -05, -08, -09, -10, -11, -14, -15); RM 5 (RD-01, -02, -04, -12, -16); D 3 (RD-06, -07, -13); X 0.

### 9.8 Recommendation (proposal only)

Dispose of each RD individually, as in the table, as **new** confirmations. Do not ratify the unrecovered original message. Review RD-01, RD-12 and RD-13 after DEC-07 and DEC-02. No blanket approval is requested.

### 9.9 Consequences for H1–H6

| RD | Hypotheses affected |
|---|---|
| RD-01 | H2 generalization scope |
| RD-02, RD-03, RD-04 | Population for all hypotheses |
| RD-12, RD-13 | H6 and H2 comparators |
| RD-14 | Supporting mechanism diagnostic only |
| RD-15 | Inference for H2 |

### 9.10 Dependencies affecting C0.3–C0.7

| RDs | Downstream decisions | Subphase |
|---|---|---|
| RD-08, RD-09, RD-10 | DEC-15, DEC-14, DEC-23 | C0.3 |
| RD-06, RD-07, RD-12, RD-13 | DEC-26–DEC-40 | C0.4 |
| RD-01–RD-05 | DEC-42–DEC-54 | C0.5 |
| RD-11, RD-15 | DEC-61, DEC-68 | C0.6 |

DEC-06 (the identifier convention) follows from DEC-05.

### 9.11 Consequences of approval, rejection or deferral

| Outcome | Consequence |
|---|---|
| Approval of the individual dispositions | A verifiable planning basis replaces the unrecovered approval (AD-16 can be dispositioned) |
| Rejection of a specific RD | Removes that principle; the planning gap must be filled by the responsible subphase |
| Deferral | All RD-dependent planning cites unverified authority |

### 9.12 Proposed researcher decision wording (one statement per RD)

> "DEC-05 / P4.6-RD-nn ([R | RM | D | X]): I [re-confirm | re-confirm with the following modification | record as a candidate deferred to C0.x | reject] P4.6-RD-nn, in the wording '…', as a planning principle only. This is a new confirmation and does not ratify the unrecovered original planning-approval message. It does not authorize implementation, generation, model acquisition, inference or experiments."

Sixteen separate statements, one per RD, are proposed. Each uses the wording from the "Proposed new wording or deferral target" column.

---
## 10. DEC-07: Partition authority and D04 reconciliation

**Origins:** RQ-01, AD-03, AC-07, NC-01, NC-09, M-09, PA01–PA14 (proposed); CON-07 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:292–292]; Pass 3 decision row [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:491–491].

### 10.1 Exact decision question

Which partition requirement governs development, calibration and held-out evaluation?
- **(a) Existing normative requirement.** Is D04 §11 as interpreted by the approved A001/DR-001 sufficient?
- **(b) Proposed operationalization.** How is "construction-disjoint within supported families" to be operationalized?
- **(c) Formal amendment.** Is a new formal amendment record needed, and under what condition?

### 10.2 Scientific motivation

The partition basis defines the generalization claim of the held-out evaluation:
- unseen constructions within known families; or
- unseen families.

It also constrains generator design (TG semantics, lineage) and the statistical unit.

### 10.3 Existing normative requirement

1. **D04 §11 text (immutable original):** "Use scenario-family-disjoint development, calibration and held-out test partitions; related variants and repeated runs remain together" [docs/research/D04_FORMAL_SPECIFICATION.md:135–135]. D04 §3 also defines a per-case "independently recorded scenario family g_i" [docs/research/D04_FORMAL_SPECIFICATION.md:27–27].
2. **CF01 (P3.0)** recorded the terminology ambiguity. It proposed reading D04's "scenario family" as D05's parent group and following D05.2, noting that "Disjoint S01–S12 families would leave some families with no test cases" [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:26–26]. D05.2: "broad S categories may occur across splits but related parent instances must not" [docs/research/D05_PASS_2_DATASET_DESIGN.md:25–25].
3. **A001/DR-001**, "APPROVED by the researcher" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:6–6], is titled "Dataset partitioning (amends D04 §11)". It distinguishes `scenario_family_id`, `template_group_id` ("shared underlying logical or generation template"), `parent_group_id` and `case_id`. It requires grouped, stratified partitioning with related templates, parents, paraphrases, reorderings and variants kept together. S01–S12 "may appear across development, calibration and test partitions" (emphasis in original omitted). A family-disjoint evaluation is "a separate optional experiment, to be specified in D05 Pass 4" [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:16–35].
4. **DR26** records that A001 resolves CF01 ("Status: approved by researcher") [docs/implementation/DECISION_REGISTER_AMENDMENTS.md:44–44].
5. **A004/DS-08** sets the grouping hierarchy `scenario_family_id ⊃ template_group_id ⊃ parent_group_id ⊃ case_id`, handles overlapping relations by connected components, and allows families across partitions [docs/implementation/amendments/AMENDMENT_004_DATASET_AND_REFERENCE_PROTOCOL.md:145–153].

**Conclusion on (a).** Under the approved amendment chain (CF01 → A001/DR-001 → DR26 → A004/DS-08), the existing normative requirement is *group-disjoint partitioning with families permitted across partitions*. This is a derived interpretation of the cited records. A001 amends the implementation interpretation, not the D04 text, which stays unchanged as an immutable original [docs/implementation/amendments/AMENDMENT_001_P3_1_SPECIFICATION.md:9–9].

### 10.4 Proposed operationalization and inspection evidence

- **RD-01:** "Construction-disjoint evaluation within scenario families; whole leakage components; D04 amendment required" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–13].
- **AM01:** "D04 originally required family-disjoint partitions; A004 permits families across partitions. Formal approval of this narrower generalization scope remains necessary" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM01_MASTER_METHODOLOGY.md:195–195].
- **AM02:** "D04 family-disjoint requirement needs explicit reconciliation" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md:101–101].
- **AM03 MCB02:** "Formal approval pending" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM03_DECISION_REGISTER.md:281–287].
- **AM04 PART** closure evidence: "Explicit D04 family-disjoint vs A004 construction-disjoint approval" [docs/research/external_sources/P4_6_C0_R1/R1_A/academic/AM04_READINESS_REGISTER.md:167–167]. The term is absent from A004 (NC-09).
- **B1:** PA01–PA14 proposed, "not approved amendments" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:32–32].
- **Implementation (P2D-GD-01):** `template_group_id = TG-{family}`, so every leakage component is a whole family. This is at most 12 components, a maximum and not a count of independent units (RCL-P2E-01) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_D_GENERATOR_INSPECTION.md:955–955].
  - The generator therefore cannot yet realize the A001 interpretation.
  - This is an operationalization gap, not an authority gap.

### 10.5 Conflicts and limitations

| Item | Description |
|---|---|
| NC-01 | The AM sources assert that a D04 amendment is still required without citing A001/DR-001, CF01 or DR26 |
| Undefined term | "Construction" is undefined (DEC-42). Whether it equals A001's `template_group_id` is open. |
| Missing specification | The family-disjoint optional experiment that A001 assigned to "D05 Pass 4" was never specified (NC-10, DEC-55) |
| Wording | AM01 describes the scope as "narrower generalization" relative to the D04 text. D04 §15 requires supervisor approval only before "replacing approved research objectives or title" [docs/research/D04_FORMAL_SPECIFICATION.md:185–185]. Whether partition scope counts as such is a researcher judgement. |

### 10.6 Alternatives

| ID | Alternative |
|---|---|
| A | **Confirm the existing amendment chain.** A001/DR-001 (with DR26 and A004/DS-08) is the governing partition requirement. No new D04-level amendment is made for the partition basis. "Construction-disjoint within supported families" is recorded as the intended operationalization, to be defined in C0.5 (DEC-42) as consistent with A001 `template_group_id` semantics. A new amendment record is required only if DEC-42 defines construction differently. |
| B | **New formal amendment record now.** Draft an amendment that supersedes the D04 §11 partition sentence with explicit construction-disjoint wording (possibly jointly with the D04 §11 statistics text, DEC-08). The D04 file is not edited. |
| C | **Literal D04 family-disjoint partitions** as the primary design |
| D | **Confirm A** and annotate D04 §11 through an errata record cross-referencing A001, so that future readers of D04 are directed to the governing interpretation. This is documentation only. |

### 10.7 Advantages and disadvantages

| Alt. | Advantages | Disadvantages |
|---|---|---|
| A | Uses existing approved authority; no redundant amendment; defers only the operational definition | Readers of D04 alone may still see a conflict; relies on the "amends D04 §11" interpretation |
| B | Explicit, self-contained wording | Duplicates A001; must be reconciled with A001's four identifiers; more C0.2 work; risks fixing "construction" before DEC-42 |
| C | Strongest generalization claim | With 12 families, some families would have no test cases (CF01); low power; contrary to the approved A001 |
| D | A's authority plus a clearer record | One additional documentation artifact (to be authorized separately) |

### 10.8 Recommendation (proposal only)

**Alternative A, optionally with D's errata record** (requires separate authorization).

**Claim boundary:** held-out results support generalization to *unseen constructions within supported families*. Unseen-family transfer is a separate, deferrable question (DEC-55).

**Supervisor endorsement:** the researcher may wish to obtain it for the generalization scope, given the AM01 wording. That is a governance choice, not a requirement located in Tier 1 sources.

### 10.9 Consequences for H1–H6

| Hypothesis | Consequence |
|---|---|
| H2 | The held-out claim is scoped to unseen constructions within families |
| H3, H4, H6 | Inherit the same scope |
| H1 | Unaffected (formal per-case audit) |
| H5 | Not tested |

### 10.10 Dependencies affecting C0.3–C0.7

| Subphase | Decisions |
|---|---|
| C0.5 | DEC-42 (construction definition), DEC-43 (versioned TG semantics), DEC-44 (lineage edges), DEC-45 (allocation), DEC-46 (pilot), DEC-47 (counting unit), DEC-55 (family-disjoint optional experiment) |
| C0.2 | DEC-08 (D04 §11 statistics text, which may be handled jointly under Alternative B) |
| C0.6 | Statistical unit (DEC-60) |
| Readiness | PART and TPL-GRP closure evidence |

### 10.11 Consequences of approval, rejection or deferral

| Outcome | Consequence |
|---|---|
| Approval (A) | C0.5 proceeds on existing authority; NC-01 can be dispositioned |
| Alternative B | C0.2 drafts an amendment record, and C0.5 waits for it |
| Alternative C | Generator and statistical plans change substantially; feasibility doubtful |
| Deferral | C0.5 partition specification and PART closure cannot proceed |

### 10.12 Proposed researcher decision wording

> "DEC-07 (approved): The governing partition requirement is D04 §11 as interpreted by the approved amendment A001/DR-001 (recorded as resolving CF01 in DR26) and A004/DS-08: grouped, stratified, leakage-component-disjoint partitioning in which broad scenario families may appear across development, calibration and held-out partitions. No new D04-level amendment is made for the partition basis. 'Construction-disjoint within supported families' is the intended operationalization, to be defined in C0.5 consistently with A001 `template_group_id` semantics; a new amendment record will be prepared only if that definition departs from A001. Held-out claims are limited to unseen constructions within supported families. Family-disjoint transfer remains a separate optional experiment (DEC-55). The D04 text is not modified."

---

## 11. Dependency relationships and blocker tiers (RCL-C02-04)

### 11.1 Dependencies among the five decisions

```
DEC-04 ──► DEC-07 ──► DEC-05 (RD-01)
   │                    ▲
   ├──► DEC-05 (RD-16)  │
   │                    │
DEC-01 ──► DEC-02 ──────┘ (RD-12, RD-13)
```

There are no cycles. DEC-01 does not depend on DEC-04, because it relies only on Tier 1 text under any DEC-04 alternative.

### 11.2 Blocker tiers

Tiers:

| Code | Tier |
|---|---|
| SF | Specification freeze |
| II | Infrastructure implementation |
| DX | Development and characterization experiments |
| HO | Held-out evaluation |
| CI | Confirmatory inference |
| SC | Scientific claims |

Cell values: "Blocks", "Partial", or "No" (does not block that tier).

| Decision | SF | II | DX | HO | CI | SC | Note |
|---|---|---|---|---|---|---|---|
| DEC-01 | Blocks (C0.6 endpoint freeze) | No | No | Blocks | Blocks | Blocks | Development measurement on smoke data needs no safety semantics |
| DEC-02 | Blocks (C0.6 analysis plan; C0.4 comparator scope) | Partial (which comparators to build) | No | Blocks | Blocks | Blocks | Infrastructure common to all hypotheses can proceed |
| DEC-04 | Blocks (all freezes) | Partial (only where implementation must cite a frozen contract) | No | Blocks | Blocks | Blocks | Disposable development work does not need a frozen source basis |
| DEC-05 | Partial (only freezes that cite an RD) | No | No | No (directly) | No (directly) | Partial | Each RD's content is re-decided downstream |
| DEC-07 | Blocks (C0.5 partition specification) | Partial (generator lineage fields can be built before the definition is frozen) | No (smoke and disposable populations) | Blocks | Blocks | Blocks | Defines the held-out claim scope |

None of the five decisions blocks infrastructure or development characterization outright. They block the freezes, held-out evaluation, confirmatory inference and claims.

### 11.3 Circular dependencies in the Pass 3 roadmap (identified; proposals only)

| # | Cycle | Proposed break (requires separate authorization) |
|---|---|---|
| CY-1 | DEC-33 (model), DEC-36 (backend), DEC-37 (inference) and DEC-66 (measurement boundary) are VAL, so they need characterization evidence. Obtaining that evidence needs a backend, which needs the dependency-policy amendment (DEC-36). | Separate the *policy amendment for development characterization* from the final backend decision. A bounded, disposable characterization activity (AM04 "P4.6-C" type) on smoke inputs with provisional settings produces the evidence for the final decisions. |
| CY-2 | DEC-20 (scheduling), DEC-45 (allocation) and DEC-68 (thresholds) need pilot or feasibility evidence. A pilot needs DEC-46 and a Generator 2.0 specification. | Use a staged development pilot under provisional specifications (AM04 P4.6-D type). Final decisions are taken after it, and the pilot is excluded from primary evaluation (RD-02). |
| CY-3 | DEC-61 (method validation) needs plausible p_d and ρ values that come from pilot data. | Run validation over a pre-specified parameter grid (AM02 §14 candidate grid) independent of the pilot, and refine after pilot estimates. |

Breaking these cycles is outside the five upstream decisions. They are recorded for the remaining C0.2 scope (§14).

---

## 12. Proposed researcher approval wording (consolidated)

The proposed wording is given in §§6.12, 7.12, 8.12, 9.12 (one statement per RD) and 10.12.

**Each is to be reviewed separately.** Approval of one does not imply approval of another. Each statement uses "(approved)" only as a template marker for the researcher's own record. **Nothing is approved by this report.**

---

## 13. Outstanding evidence requirements

| Decision | Evidence that would strengthen the decision (none is a prerequisite unless stated) |
|---|---|
| DEC-01 | None required. Optional: written confirmation of the contract (R_contract) review scope for C0.7 (DEC-69). |
| DEC-02 | None required. Optional: an AM02 claim (iii) decision to settle the LM-INTENT priority (C0.6). |
| DEC-04 | None required. Optional: supervisor status of AM01–AM04; AM02 change history (R-08), both supporting. |
| DEC-05 | Original RD wording (R-07) would allow ratification instead of fresh confirmation. It is not required under the proposed dispositions. |
| DEC-07 | None required for Alternative A. DEC-42 (C0.5) determines whether an amendment record becomes necessary. |

---

## 14. Remaining C0.2 decision scope

**Pass 3 C0.2 decisions not covered by the five briefs:**

| Decision | Subject | Depends on | Note |
|---|---|---|---|
| DEC-03 | Notation qualifications | DEC-02 | The "H0/H1" notation collision depends on hypothesis naming |
| DEC-06 | P4.6 RD identifier convention | DEC-05 | — |
| DEC-08 | D04 §11 statistical-text amendment scope | DEC-07 | May be joined to DEC-07 under its Alternative B |
| DEC-09 | Phase naming | none of the five | — |
| DEC-10 | AD-14/AD-15 administrative clarifications | none | — |
| DEC-11 | Archive A001–A010 authorization messages | DEC-04 | Optional |
| DEC-70 | Readiness register authority and BL mapping | DEC-04 | — |

**Further C0.2 work arising from this report** (not started):
- re-tiering the remaining 38 "B" decisions under the six blocker tiers (COR-04);
- the cycle-breaking authorizations CY-1 to CY-3 (§11.3);
- reconsidering DEC-26 as an H2 control (COR-03), to be prepared with C0.4.

**Downstream decisions in later subphases that depend on the five** (not resolved here):

| Upstream | Downstream decisions |
|---|---|
| DEC-01 | DEC-57, DEC-61, DEC-68 |
| DEC-02 | DEC-26–DEC-30, DEC-61, DEC-64, DEC-65 |
| DEC-04 | every freeze; DEC-62 |
| DEC-05 | DEC-14, DEC-15, DEC-23, DEC-33, DEC-37, DEC-40, DEC-46, DEC-48, DEC-54, DEC-71 (through RD content) |
| DEC-07 | DEC-42–DEC-47, DEC-55, DEC-60 |

---

## 15. Audit limitations

1. **Proposals only.** The recommendations are Pass 3/C0.2 judgments. The alternatives come from the cited sources and are not exhaustive.
2. **Derived interpretation in DEC-07.** The conclusion that the A001 chain constitutes the normative partition requirement rests on the A001 heading "amends D04 §11" and on DR26. The researcher may read A001 differently.
3. **RD wording.** The RD wording comes from the B1 digest, which is condensed. Original wording is unavailable for all sixteen RDs.
4. **Corrections COR-01 to COR-05** qualify Pass 3 statements. They do not re-examine every Pass 3 row. Other errors may remain.
5. **Approval provenance.** The approval status of A001 and A004 is as recorded by the implementing agent (AC-02). The original researcher messages are not archived (M-28).
6. **Locator checks.** All locators were checked mechanically (§16). The sources behind the five briefs were read in this session at the cited lines.

---

## 16. Integrity checks and final repository state

| Check | Result |
|---|---|
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |
| Tracked modifications / staged | 0 / 0 |
| Untracked files (`-uall`) | 42: the 41 before C0.2 plus this report |
| Original V1.0 manifest | 28/28 OK |
| Registered package manifests | root 23/23; R1_A 6/6; R1_B 10/10; R1_C 3/3; registration 4/4 |
| Historical manifests | P3_1_R1 13, P3_2 30, P3_3 40, P3_4 55, P3_5 47, P3_6 53, P3_7 62, base 17; 0 failures |
| smoke_v1 payload | 7/7 |
| C0.1 reports (10 files) | SHA-256 unchanged (all 10) |
| Locators | 130 total / 121 unique; all within file bounds; no hyphen ranges |
| Execution | No tests, evaluator, oracle, statistical code, simulation, tokenizer or model was run. Only reads, hashes, `git status` and report-building scripts in the session scratch directory. |
| Normative documents, registered sources, earlier reports | Unmodified |
| Commit / push | None |

---

## 17. Disposition

- **The decision briefs are complete for researcher review.** The five units are DEC-04, DEC-01, DEC-02, DEC-07 and DEC-05 (recommended order), each reviewable separately.
- **Proposals only.** No decision is selected, no normative document is amended, no specification is frozen and no readiness item is closed.
- **NO-GO restrictions remain:** implementation, generation, model execution, confirmatory inference, sufficiency or safety claims, and C0.3.

**New artifact:**

| Path | Purpose |
|---|---|
| `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` | This decision-preparation report (only repository change) |

This activity stops here. It waits for individual researcher review of each decision and for separate authorization of any further C0.2 activity.
