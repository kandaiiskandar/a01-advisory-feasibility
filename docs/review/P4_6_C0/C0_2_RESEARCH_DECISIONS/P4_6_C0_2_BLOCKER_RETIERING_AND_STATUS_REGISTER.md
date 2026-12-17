# P4.6-C0.2 — Blocker Re-tiering and Status Register (supplementary)

Companion to `P4_6_C0_2_REMAINING_DECISIONS_AND_DEPENDENCY_RECONCILIATION_REPORT.md`.

**Status of this register.** It is a **proposal**. It authorizes no implementation and approves no decision.

**Sources for the "Original" columns.** Evidence class (Evid.), core class (Core: B blocking, S supporting, D deferrable) and the Pass 3 dependencies and subphase come from the Pass 3 §10 decision table [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:470–556], parsed by script.

**Tier codes:**

| Code | Tier |
|---|---|
| SF | Specification freeze |
| II | Infrastructure implementation |
| DX | Development and characterization experiments |
| HO | Held-out evaluation |
| CI | Confirmatory inference |
| SC | Scientific claims |

**Cell values.** "Blocks" means the decision blocks that tier. "Partial" means it blocks the tier only for a stated package, path or claim. "—" means it does not block the tier.

---

## A. Re-tiering of the 43 original core blockers

### A.1 Five upstream decisions (reconciled)

| ID | Original (Evid./Core/C0) | Prepared tiers (prep report §11.2) | Approved disposition | Proposed current tiers | Reconciliation |
|---|---|---|---|---|---|
| DEC-01 | E / B / CON-01; C0.2 | SF (C0.6), HO, CI, SC | APPROVED WITH REFINEMENTS | None (resolved) | Resolved. Residual transferred to DEC-57, DEC-61, DEC-68 |
| DEC-02 | E / B / C0.2 | SF (C0.4, C0.6), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | None (resolved) | Resolved. Residual transferred to DEC-26, DEC-61, DEC-72–DEC-74 |
| DEC-04 | REC / B / §13 R-02–R-06; C0.2 | SF (all), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | None (resolved) | Resolved. Residual: DEC-70; per-freeze tier compliance |
| DEC-05 | E / B / C0.2 | SF (p), SC (p) | APPROVED WITH INDIVIDUAL DISPOSITIONS | None (resolved) | Resolved. Deferred RDs transferred to DEC-33, DEC-37, DEC-40 |
| DEC-07 | E / B / CON-34; C0.2 | SF (C0.5), II (p), HO, CI, SC | APPROVED WITH REFINEMENTS | None (resolved) | Resolved. Residual transferred to DEC-42–DEC-47, DEC-55, DEC-60, DEC-61 |

### A.2 Remaining 38 original core blockers

| ID | Question (Pass 3) | Original (Evid./Core) | Pass 3 deps; C0 | SF | II | DX | HO | CI | SC | Affected package or claim | Justification | Dependencies (current) | Evidence required | Preliminary development? | Consequence of deferral (Pass 3) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEC-12 | Binding architecture: execution, LM and evaluation bindings; meaning of BINDING-1.2 | INS / B | C0.3 | Blocks | Blocks | Partial | Blocks | Blocks | Blocks | PK03; all LM-based claims (H2, H4, H6) | Bindings define what a run record attests; needed before infrastructure that records scientific runs | RD-08, RD-10; DEC-04 | Inspection of BINDING-1.2 semantics (INS); researcher decision | Yes: disposable characterization may use a provisional, labelled binding; not admissible as scientific runs | No LM execution can be recorded |
| DEC-13 | Run-record successor: new class or extension; reader policy; verification-version selection; frozen-class compatibility | E / B | DEC-12; C0.3 | Blocks | Blocks | Partial | Blocks | Blocks | Blocks | PK03; R1-RUNREC | Run-record successor carries identity and integrity of every scientific run | DEC-12; RD-08 | Existing R1-RUNREC specification; researcher decision | Yes: provisional records only | R1-RUNREC stays open |
| DEC-14 | Separate reset and session evidence from R1-RUNREC? | E / B | C0.3 | Partial | Partial | — | Partial | Partial | — | PK03; warm-execution path only (H2 resource measurements under warm sessions) | RD-09 makes warm execution non-mandatory; blocks only scientific use of warm sessions | RD-09; DEC-13 | Researcher decision; CY-1 reset-behaviour evidence | Yes | Contract scope unclear |
| DEC-15 | Trusted expected-hash source and registration boundary; verification at preflight and resume | E / B | C0.3 | Blocks | Blocks | — | Blocks | Blocks | Blocks | PK03; input integrity for all claims | Trusted expected-hash source defines verifiable inputs (RD-08) | RD-08; DEC-04 | Researcher decision on custody and registration boundary | Yes: provisional manifests | Inputs unverifiable |
| DEC-16 | Normative canonicalization and content-hash scope | INS / B | C0.3 | Blocks | Blocks | — | Blocks | Blocks | — | PK03 | Canonicalization scope determines content-hash meaning | DEC-15 | Inspection of canonicalization implementation (INS); decision | Yes | Hash ambiguity |
| DEC-17 | Execution-manifest typing, incremental writing, overwrite policy | E / B | C0.3 | Blocks | Blocks | — | Blocks | Blocks | — | PK03; scheduled-unit accounting | Manifest typing and overwrite policy prevent vanished units (planned-but-unattempted) | DEC-13, DEC-19 | Researcher decision | Yes | Scheduled units can vanish |
| DEC-19 | Identity fields: session, block, order, repetition, planned-but-unattempted | E / B | DEC-13; C0.3 | Blocks | Blocks | — | Blocks | Blocks | Partial | PK03/PK08; dependence modelling (DEC-07 §1.5, DEC-08) | Identity fields make construction, session, block, order and repetition dependence recoverable | DEC-13; DEC-07; DEC-08 | Researcher decision; DEC-08 outcome | Yes: provisional fields | Dependence unmodellable |
| DEC-20 | Scientific scheduling: blocks, randomization or counterbalancing | VAL / B | DEC-19; C0.3/C0.6 | Partial | Partial | — | Blocks | Blocks | — | PK03/PK08; H2 and H4 contrasts | Scheduling (blocks, randomization) controls order and drift confounding | DEC-19 | CY-2b order and drift evidence; CY-1 (VAL) | Yes: CY-1/CY-2b supply the evidence | H2/H4 contrasts confounded |
| DEC-21 | Evaluation versioning and versioned grouped aggregation | E / B | C0.3 | Blocks | Blocks | — | Blocks | Blocks | — | PK03/PK07 | Versioned evaluation prevents silent replacement of results | DEC-13 | Researcher decision | Yes | Silent replacement |
| DEC-23 | Are in-process configurations admissible for scientific runs; isolation scope for transformation and verifier | E / B | C0.3/C1 | Blocks | Blocks | — | Blocks | — | Partial | PK03; deployable-performance claims (RD-10) | Admissibility of in-process configurations and isolation scope (UR05) | RD-10; DEC-12 | Researcher decision | Yes: development only | UR05 stays open |
| DEC-24 | GENERATION-MANIFEST-2.0 scope; seed custody; environment recording | E / B | DEC-15; C0.3 | Blocks | Blocks | Partial | Blocks | Blocks | Blocks | PK03/PK06; population reproducibility | Generation manifest, seed custody and environment recording make populations reproducible | DEC-15; DEC-42–DEC-44 | Researcher decision | Yes: CY-2a needs at least a provisional manifest | Non-reproducible populations |
| DEC-30 | T3 scope vs D04 "or abstraction"; LM-INTENT status as a baseline | E / B | C0.4 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK04; H2 treatments T0–T3, H4, H6 | T3 scope (delegation vs abstraction) and LM-INTENT status define treatments and comparators | DEC-02; DEC-72; DEC-74 | D04 representation text; researcher decision | Yes: treatment-agnostic characterization | Treatment ambiguity |
| DEC-33 | Model selection and band mapping | VAL / B | DEC-36; C0.4 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK05; configuration space for H2, H4, H6 | Model selection and band mapping define the LM configuration space | DEC-36; RD-06; DEC-74 | CY-1 feasibility characterization (VAL) | Yes, under separate authorization including model acquisition | No LM configuration |
| DEC-34 | Model artifact registration: lineage, conversion, file hashing | E / B | C0.4 | Blocks | Blocks | Partial | Blocks | Blocks | Blocks | PK05; artifact binding | Artifact lineage and hashing bind comparisons to exact models | DEC-33 | Researcher decision | Yes: CY-1 registers artifacts provisionally | Comparisons unbound |
| DEC-35 | Approval-registry persistence and format | E / B | DEC-34; C0.4 | Partial | Blocks | — | Blocks | — | — | PK05 | Approval-registry persistence governs the execution approval gate | DEC-34 | Researcher decision | Yes: development registry | Approval gate refuses all |
| DEC-36 | Backend and dependency-policy amendment | VAL / B | C0.4/C2 | Blocks | Blocks | Blocks | Blocks | Blocks | Blocks | PK05; all LM execution | Without a dependency policy no LM execution, even disposable, can run. Proposed split: (i) development-environment policy (blocks DX); (ii) final backend (VAL; blocks SF, HO, CI, SC). | DEC-04 | (i) researcher decision; (ii) CY-1 evidence | Only after DEC-36 (i) | No backend |
| DEC-37 | Inference settings: thinking flag, stop/EOS, timeout, KV cache | VAL / B | DEC-36; C0.4 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK05; H2 resource and quality comparisons | Inference settings must be fixed before held-out use | DEC-36; RD-07 | CY-1 (thinking flag, stop/EOS, timeout) (VAL) | Yes: RD-07 candidate settings | Settings unbound |
| DEC-38 | Template-argument recording; UNDETERMINED context policy; truncation detection | E / B | C0.4 | Blocks | Blocks | Partial | Blocks | Blocks | — | PK05; output validity | Template recording and truncation detection prevent silent truncation | DEC-37 | Researcher decision; CY-1 findings | Yes: characterization must detect truncation | Silent truncation risk |
| DEC-42 | Definition of a logical construction and its signature | E / B | DEC-07; C0.5 | Blocks | Blocks | Partial | Blocks | Blocks | Blocks | PK06; generalization scope (DEC-07 §1.4) | Construction definition underlies partitions and the held-out claim | DEC-07; DEC-73 (C0.5) | CY-2a evidence; researcher decision | Yes: provisional definition for CY-2a | No partitions |
| DEC-43 | Keep historical TG semantics; define new versioned TG semantics | E / B | DEC-42; C0.5 | Blocks | Blocks | — | Blocks | — | — | PK06 | Versioned TG semantics replace TG = family (CON-34) | DEC-42 | Researcher decision | Yes | Ambiguous TG |
| DEC-44 | Lineage edge types (provenance vs leakage) | E / B | DEC-42; C0.5 | Blocks | Blocks | Partial | Blocks | Blocks | — | PK06/PK08; leakage and dependence | Lineage edge types determine leakage components and dependence | DEC-42; DEC-08 | CY-2a evidence; decision | Yes: provisional edges | Leakage undetected |
| DEC-45 | Allocation algorithm: strata, balance unit, infeasibility, population field | VAL / B | DEC-42/44; C0.5 | Blocks | Partial | — | Blocks | Blocks | — | PK06; partition validity | Allocation algorithm determines audited partitions | DEC-42, DEC-44, DEC-46 | CY-2a allocation feasibility (VAL) | Yes: CY-2a | Unaudited partitions |
| DEC-46 | Pilot design: separate pilot vs Design A allocation | E / B | C0.5 | Partial | — | Blocks | — | — | — | PK06; the development pilot itself | Defines the CY-2 pilot (RD-02); does not directly block held-out evaluation | RD-02; DEC-07 §1.3 | Researcher decision | Not applicable: it defines the pilot | Pilot undefined |
| DEC-51 | Authority of gold interpretations (stipulation vs independent bilingual annotation) | VAL / B | DEC-69; C0.5/C0.7 | Partial | — | — | Blocks | Partial | Blocks | PK06/PK10; contract-relative quality claims, bilingual validity | Authority of gold interpretations (stipulation vs independent annotation) | DEC-69; DEC-01 | Independent bilingual annotation study or explicit stipulation decision (VAL) | Yes: development may use stipulated labels marked provisional | Labels tied to one author |
| DEC-52 | Acceptance policy: reference-undefined cases; retry bound; rejection reporting | E / B | C0.5 | Blocks | Blocks | — | Blocks | Blocks | — | PK06; selection bias | Acceptance and rejection policy prevents hidden selection | DEC-42 | CY-2a rejection evidence; decision | Yes | Hidden selection |
| DEC-54 | Simulated-delivery offset semantics and the PILOT-DEP constraint | E / B | C0.3/C0.5 | Blocks | Blocks | — | Blocks | — | Partial | PK03/PK06; timing semantics (RD-05) | Offset semantics make the PILOT-DEP constraint non-trivial | RD-05 | Researcher decision | Yes | Trivial constraint |
| DEC-56 | Does Q credit verifier-generated fallbacks? | E / B | C0.6 | Blocks | — | — | Partial | Blocks | Blocks | PK07; H2 quality attribution | Whether Q credits fallbacks changes the H2 quality outcome | DEC-01 | Researcher decision | Yes: evaluator can compute both variants descriptively | H2 outcome ambiguous |
| DEC-57 | Definition 9–10 mapping: Q, A_use, Q_C (candidate MET26d), coverage ID, indeterminate handling | E / B | DEC-56; C0.6 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK07; H2 sufficiency endpoint | Definition 9–10 mapping defines the H2 endpoint (COR-01, COR-02 apply) | DEC-56; DEC-01 | Researcher decision | Yes: descriptive candidate metrics (RD-15) | No H2 endpoint |
| DEC-58 | Reliability endpoint selection and IDs | E / B | C0.6 | Blocks | — | — | Blocks | Blocks | Blocks | PK07; H2 reliability component | Reliability endpoint needed for the feasibility conjunction | DEC-57 | Researcher decision | Yes | τ_E unusable |
| DEC-59 | Failure-aware latency definition (REP-05 applies) | E / B | DEC-66; C0.6 | Blocks | — | — | Blocks | Blocks | Blocks | PK09; H2 latency component | Failure-aware latency (REP-05) avoids a vacuous latency pass | DEC-66 | CY-1 latency including failures; decision | Yes | Latency pass possibly vacuous |
| DEC-60 | Primary estimand weighting | E / B | DEC-19; C0.6 | Blocks | — | — | Blocks | Blocks | Blocks | PK08; primary estimand | Estimand weighting must be fixed before test (D04 §11); Pass 3 label "Primary estimand weighting" (§14.4 correction) | DEC-19 | Researcher decision; CY-2b inputs optional | Yes | Ambiguous estimand |
| DEC-61 | Statistical methods and validation criteria | VAL / B | DEC-60, DEC-62; C0.6 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK08; all confirmatory claims | Statistical methods and validation criteria; descriptive infrastructure unblocked (RD-15) | DEC-08, DEC-60, DEC-62, DEC-72, DEC-73 | CY-3 simulation evidence; independent statistical review (VAL) | Yes: CY-3, under separate authorization | No confirmatory claims |
| DEC-62 | Route for P4.5-C evidence: recover originals, reconstruct, or new validation study (P2-E Options 1–3) | REC / B | §13 R-01; C0.6 | Partial | — | — | — | Partial | — | PK08; route to method validation | Proposed narrowing: blocks CI only through DEC-61; a new validation study is available (DEC-04, RD-15) | DEC-04; RD-15 | Route decision | Yes: CY-3 is the new-study route | Methods remain unvalidated |
| DEC-63 | Repetition policy under greedy decoding (D04 Definition 9 ξ) | VAL / B | DEC-19; C0.6 | Blocks | — | — | Blocks | Blocks | — | PK08; D04 Definition 9 expectation over ξ | Repetition policy under greedy decoding | DEC-19; DEC-08 | CY-1 determinism evidence (VAL) | Yes | ξ unaddressed |
| DEC-66 | Measurement boundaries: OP06 component, delivery clock, accelerator memory | VAL / B | DEC-36; C0.4/C0.6 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK09; H2 resource claims | Measurement boundaries define RAM and latency | DEC-36 | CY-1 measurement evidence (VAL) | Yes | RAM and latency undefined |
| DEC-67 | Resource objective: scalar C(z) vs Pareto vector | E / B | DEC-66; C0.6 | Blocks | — | — | Blocks | Blocks | Blocks | PK09; H2 "least-cost" objective (DEC-02 §3) | Scalar vs Pareto resource objective defines H2 | DEC-66; DEC-02 | Researcher decision | Yes | H2 objective undefined |
| DEC-68 | Resource and quality thresholds | VAL / B | DEC-57–59, DEC-67; C0.6 | Blocks | — | — | Blocks | Blocks | Blocks | PK09/PK07; feasibility statement | Thresholds; no held-out outcomes in selection (RD-11) | DEC-57–DEC-59, DEC-67; DEC-01 | CY-1 engineering and CY-2b pilot evidence; methodological justification (VAL) | Yes: CY-1/CY-2b | No feasibility statement |
| DEC-69 | Independent reviewer appointments (T0-SEM, UR10, IND-REV, statistical) | E / B | C0.7 | Partial | — | — | Partial | Partial | Blocks | PK10; independent evidence | Reviewer appointments (T0-SEM, UR10, IND-REV, statistical) | — | Researcher and supervisor appointments | Not applicable | No independent evidence |

### A.3 Tier summary for the 38 remaining blockers (computed from A.2)

| Tier | Blocks (count) | Partial (count) | Decisions (Blocks) | Decisions (Partial) |
|---|---|---|---|---|
| SF | 31 | 7 | 12, 13, 15, 16, 17, 19, 21, 23, 24, 30, 33, 34, 36, 37, 38, 42, 43, 44, 45, 52, 54, 56, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 14, 20, 35, 46, 51, 62, 69 |
| II | 18 | 9 | 12, 13, 15, 16, 17, 19, 21, 23, 24, 34, 35, 36, 38, 42, 43, 44, 52, 54 | 14, 20, 30, 33, 37, 45, 57, 61, 66 |
| DX | 2 | 7 | 36, 46 | 12, 13, 24, 34, 38, 42, 44 |
| HO | 33 | 3 | 12, 13, 15, 16, 17, 19, 20, 21, 23, 24, 30, 33, 34, 35, 36, 37, 38, 42, 43, 44, 45, 51, 52, 54, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 14, 56, 69 |
| CI | 29 | 4 | 12, 13, 15, 16, 17, 19, 20, 21, 24, 30, 33, 34, 36, 37, 38, 42, 44, 45, 52, 56, 57, 58, 59, 60, 61, 63, 66, 67, 68 | 14, 51, 62, 69 |
| SC | 21 | 3 | 12, 13, 15, 24, 30, 33, 34, 36, 37, 42, 51, 56, 57, 58, 59, 60, 61, 66, 67, 68, 69 | 19, 23, 54 |

Decision numbers are given without the "DEC-" prefix.

### A.4 Reassessed and newly registered decisions

| ID | Original (Evid./Core/C0) | SF | II | DX | HO | CI | SC | Affected package or claim | Justification | Dependencies | Evidence required | Preliminary development? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEC-26 | E / S / C0.4 | Blocks | Partial | — | Blocks | Blocks | Blocks | PK04; required H2 control; H6 | Reassessed S → B: DEC-02 §1.4 competent deterministic comparator (B0-F candidate); COR-03 | DEC-02; DEC-50; DEC-72; DEC-74 | Researcher decision; DEC-50 exposure control | Yes: B0 development on development data only |
| DEC-64 | E / D / C0.6 | Partial | — | — | Partial | — | Partial | H1 part via DEC-73 (B); H3 part D | Reassessed: split H1-essential counting rules (DEC-73) from H3 sufficiency (stays D) | DEC-73; DEC-31 | Researcher decision; DEC-73 | Yes |
| DEC-65 | VAL / D / DEC-64; C0.5/C0.6 | — | — | — | — | — | Partial | H3 identifiability (D); H1-linked variation via DEC-73 (C0.5) | Reassessed: remains D; H1-linked complexity variation tracked under DEC-73 | DEC-64; DEC-73 | CY-2a evidence; decision | Yes |
| DEC-72 | — (registered C0.2) | Blocks | Partial | — | Blocks | Blocks | Blocks | PK04; H2 comparator requirements | New: normative masking, static abstraction and routing comparators (D04 l.181; DEC-02 §1.4) | DEC-30; DEC-26; DEC-61; DEC-74 | Researcher decision; D04 text | Yes |
| DEC-73 | — (registered C0.2) | Blocks | Partial | — | Blocks | — | Blocks | H1 structural reduction claim | New: H1 complexity measures (C0.4 counting rules; C0.5 variation; C0.6 acceptance) | DEC-64; DEC-65; DEC-31 | Researcher decision | Yes |
| DEC-74 | — (registered C0.2) | Blocks | — | — | — | — | — | Governance: C0.4 entry review; C0.7 verification | New: alignment of comparator and configuration decisions with DEC-02 | DEC-26–DEC-30, DEC-32, DEC-33, DEC-37, DEC-40, DEC-61, DEC-72, DEC-73 | Entry review checklist | Not applicable |

---

## B. Decision status crosswalk, DEC-01 to DEC-74

| ID | Question (short) | Evid. | Core (Pass 3) | Proposed core | Subphase (Pass 3) | Status |
|---|---|---|---|---|---|---|
| DEC-01 | How are R_unsafe and the safety constraint stated for the synthetic track, given | E | B | — (resolved) | CON-01; C0.2 | APPROVED (C0.2 record) |
| DEC-02 | Which hypotheses are core, supporting or conditional for C0 planning? | E | B | — (resolved) | C0.2 | APPROVED (C0.2 record) |
| DEC-03 | Notation qualifications (C_use/Y/G_use; H0/H1) | E | S | S | C0.2/C0.3 | BRIEF PREPARED, awaiting decision |
| DEC-04 | Basis for the C0 contract freeze given digest-only B1–B6: recover the full draft | REC | B | — (resolved) | §13 R-02–R-06; C0.2 | APPROVED (C0.2 record) |
| DEC-05 | Confirm or reject the RD-01–RD-16 planning approval | E | B | — (resolved) | C0.2 | APPROVED (C0.2 record) |
| DEC-06 | Identifier convention for P4.6 RD-nn | E | S | S | C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-07 | Does A001/DR-001 reconcile D04 §11, or is a formal D04 text amendment required? | E | B | — (resolved) | CON-34; C0.2 | APPROVED (C0.2 record) |
| DEC-08 | Scope of a D04 §11 statistical-text amendment | E | S | S | DEC-07; C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-09 | Phase naming scheme | E | S | S | C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-10 | Apply the administrative clarifications or not | E | D | D | C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-11 | Archive the original A001–A010 authorization messages? | REC | D | D | C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-12 | Binding architecture: execution, LM and evaluation bindings; meaning of BINDING- | INS | B | B | C0.3 | OPEN (later subphase) |
| DEC-13 | Run-record successor: new class or extension; reader policy; verification-versio | E | B | B | DEC-12; C0.3 | OPEN (later subphase) |
| DEC-14 | Separate reset and session evidence from R1-RUNREC? | E | B | B | C0.3 | OPEN (later subphase) |
| DEC-15 | Trusted expected-hash source and registration boundary; verification at prefligh | E | B | B | C0.3 | OPEN (later subphase) |
| DEC-16 | Normative canonicalization and content-hash scope | INS | B | B | C0.3 | OPEN (later subphase) |
| DEC-17 | Execution-manifest typing, incremental writing, overwrite policy | E | B | B | C0.3 | OPEN (later subphase) |
| DEC-18 | Torn-record recovery or quarantine policy | INS | S | S | C0.3 | OPEN (later subphase) |
| DEC-19 | Identity fields: session, block, order, repetition, planned-but-unattempted | E | B | B | DEC-13; C0.3 | OPEN (later subphase) |
| DEC-20 | Scientific scheduling: blocks, randomization or counterbalancing | VAL | B | B | DEC-19; C0.3/C0.6 | OPEN (later subphase) |
| DEC-21 | Evaluation versioning and versioned grouped aggregation | E | B | B | C0.3 | OPEN (later subphase) |
| DEC-22 | Custody of historical evaluation outputs | REC | D | D | C0.1/C0.3 | OPEN (later subphase) |
| DEC-23 | Are in-process configurations admissible for scientific runs; isolation scope fo | E | B | B | C0.3/C1 | OPEN (later subphase) |
| DEC-24 | GENERATION-MANIFEST-2.0 scope; seed custody; environment recording | E | B | B | DEC-15; C0.3 | OPEN (later subphase) |
| DEC-25 | REPRO-STALL disposition | VAL | S | S | C0.7 | OPEN (later subphase) |
| DEC-26 | B0-F identity and freeze set | E | S | B | C0.4 | OPEN (later subphase) |
| DEC-27 | LM-INTENT interpretation schema and status semantics | E | S | S | DEC-30; C0.4 | OPEN (later subphase) |
| DEC-28 | Mapping of malformed, timeout and overflow LM-INTENT outcomes | E | S | S | DEC-27; C0.4 | OPEN (later subphase) |
| DEC-29 | Admit a third source to the decision core? | E | S | S | C0.4 | OPEN (later subphase) |
| DEC-30 | T3 scope vs D04 "or abstraction"; LM-INTENT status as a baseline | E | B | B | C0.4 | OPEN (later subphase) |
| DEC-31 | Operation-accounting conventions | E | D | D | C0.3/C0.4 | OPEN (later subphase) |
| DEC-32 | Pursue B0+, and with what development and calibration permissions? | E | S | S | DEC-50; C0.4 | OPEN (later subphase) |
| DEC-33 | Model selection and band mapping | VAL | B | B | DEC-36; C0.4 | OPEN (later subphase) |
| DEC-34 | Model artifact registration: lineage, conversion, file hashing | E | B | B | C0.4 | OPEN (later subphase) |
| DEC-35 | Approval-registry persistence and format | E | B | B | DEC-34; C0.4 | OPEN (later subphase) |
| DEC-36 | Backend and dependency-policy amendment | VAL | B | B | C0.4/C2 | OPEN (later subphase) |
| DEC-37 | Inference settings: thinking flag, stop/EOS, timeout, KV cache | VAL | B | B | DEC-36; C0.4 | OPEN (later subphase) |
| DEC-38 | Template-argument recording; UNDETERMINED context policy; truncation detection | E | B | B | C0.4 | OPEN (later subphase) |
| DEC-39 | Meaning of `start_kind` for isolated and warm workers | INS | S | S | DEC-14; C0.4 | OPEN (later subphase) |
| DEC-40 | Configuration family framing and identifiers | E | S | S | C0.4/C0.6 | OPEN (later subphase) |
| DEC-41 | `SolverIdentity.config_id` vs runner `configuration_id` | E | S | S | DEC-13; C0.3 | OPEN (later subphase) |
| DEC-42 | Definition of a logical construction and its signature | E | B | B | DEC-07; C0.5 | OPEN (later subphase) |
| DEC-43 | Keep historical TG semantics; define new versioned TG semantics | E | B | B | DEC-42; C0.5 | OPEN (later subphase) |
| DEC-44 | Lineage edge types (provenance vs leakage) | E | B | B | DEC-42; C0.5 | OPEN (later subphase) |
| DEC-45 | Allocation algorithm: strata, balance unit, infeasibility, population field | VAL | B | B | DEC-42/44; C0.5 | OPEN (later subphase) |
| DEC-46 | Pilot design: separate pilot vs Design A allocation | E | B | B | C0.5 | OPEN (later subphase) |
| DEC-47 | Counting unit for population targets | E | S | S | DEC-42; C0.5 | OPEN (later subphase) |
| DEC-48 | Language composition (RD-04 50:50) | E | S | S | C0.5 | OPEN (later subphase) |
| DEC-49 | Language assignment unit; role of mixed; translation lineage | E | S | S | DEC-44; C0.5 | OPEN (later subphase) |
| DEC-50 | B0 exposure control: held-out phrase authorship; exposure records | E | S | S | C0.4/C0.5 | OPEN (later subphase) |
| DEC-51 | Authority of gold interpretations (stipulation vs independent bilingual annotati | VAL | B | B | DEC-69; C0.5/C0.7 | OPEN (later subphase) |
| DEC-52 | Acceptance policy: reference-undefined cases; retry bound; rejection reporting | E | B | B | C0.5 | OPEN (later subphase) |
| DEC-53 | Decouple governance assignment from family and profile? | E | S | S | C0.5 | OPEN (later subphase) |
| DEC-54 | Simulated-delivery offset semantics and the PILOT-DEP constraint | E | B | B | C0.3/C0.5 | OPEN (later subphase) |
| DEC-55 | Specify the family-disjoint optional experiment? | E | D | D | DEC-07; C0.5 | OPEN (later subphase) |
| DEC-56 | Does Q credit verifier-generated fallbacks? | E | B | B | C0.6 | OPEN (later subphase) |
| DEC-57 | Definition 9–10 mapping: Q, A_use, Q_C (candidate MET26d), coverage ID, indeterm | E | B | B | DEC-56; C0.6 | OPEN (later subphase) |
| DEC-58 | Reliability endpoint selection and IDs | E | B | B | C0.6 | OPEN (later subphase) |
| DEC-59 | Failure-aware latency definition (REP-05 applies) | E | B | B | DEC-66; C0.6 | OPEN (later subphase) |
| DEC-60 | Primary estimand weighting | E | B | B | DEC-19; C0.6 | OPEN (later subphase) |
| DEC-61 | Statistical methods and validation criteria | VAL | B | B | DEC-60, DEC-62; C0.6 | OPEN (later subphase) |
| DEC-62 | Route for P4.5-C evidence: recover originals, reconstruct, or new validation stu | REC | B | B (narrowed: CI via DEC-61) | §13 R-01; C0.6 | OPEN (later subphase) |
| DEC-63 | Repetition policy under greedy decoding (D04 Definition 9 ξ) | VAL | B | B | DEC-19; C0.6 | OPEN (later subphase) |
| DEC-64 | K_F operational definitions sufficient for H3 | E | D | B (H1 part via DEC-73) / D (H3) | C0.6 | OPEN (later subphase) |
| DEC-65 | Complexity design: independent factors vs profile bundles | VAL | D | D (H1 link via DEC-73) | DEC-64; C0.5/C0.6 | OPEN (later subphase) |
| DEC-66 | Measurement boundaries: OP06 component, delivery clock, accelerator memory | VAL | B | B | DEC-36; C0.4/C0.6 | OPEN (later subphase) |
| DEC-67 | Resource objective: scalar C(z) vs Pareto vector | E | B | B | DEC-66; C0.6 | OPEN (later subphase) |
| DEC-68 | Resource and quality thresholds | VAL | B | B | DEC-57–59, DEC-67; C0.6 | OPEN (later subphase) |
| DEC-69 | Independent reviewer appointments (T0-SEM, UR10, IND-REV, statistical) | E | B | B | C0.7 | OPEN (later subphase) |
| DEC-70 | Readiness register authority and ID mapping (repository vs AM04; BL01–BL16) | E | S | S | C0.2 | BRIEF PREPARED, awaiting decision |
| DEC-71 | C1 counterfactual study design: configurations, population, invocation policy | VAL | D | D | C0.6 | OPEN (later subphase) |
| DEC-72 | normative masking, static abstraction and routing comparators (D04 l.181; DEC-02 | — | — | B | C0.4 (C0.6 deps) | REGISTERED OPEN (documentation level) |
| DEC-73 | H1 complexity measures (C0.4 counting rules; C0.5 variation; C0.6 acceptance) | — | — | B | C0.4 / C0.5 / C0.6 | REGISTERED OPEN (documentation level) |
| DEC-74 | alignment of comparator and configuration decisions with DEC-02 | — | — | GOV | C0.4 entry / C0.7 verification | REGISTERED OPEN (documentation level) |

**Totals:** approved 5; brief prepared 7; open in later subphases 59; registered open 3; total 74.

---

## C. RD crosswalk (P4.6-RD-01 to P4.6-RD-16)

| RD | Disposition (DEC-05) | Prior decisions applied | Downstream decisions and development steps |
|---|---|---|---|
| RD-01 | APPROVED WITH REFINEMENTS | DEC-07 | DEC-42–DEC-45, DEC-47 |
| RD-02 | APPROVED WITH REFINEMENTS | DEC-07 | DEC-45, DEC-46; CY-2 |
| RD-03 | APPROVED WITH REFINEMENTS | DEC-07 | DEC-42, DEC-44, DEC-47, DEC-60, DEC-61 |
| RD-04 | APPROVED WITH REFINEMENTS | DEC-07, DEC-04 | DEC-48, DEC-49, DEC-65, DEC-73 |
| RD-05 | APPROVED AS A PLANNING PRINCIPLE | DEC-02 | DEC-54, DEC-59, DEC-66 |
| RD-06 | DEFERRED | DEC-02, DEC-04 | DEC-33, DEC-34, DEC-36; CY-1 |
| RD-07 | DEFERRED | DEC-02, DEC-01 | DEC-28, DEC-37, DEC-38, DEC-56, DEC-58, DEC-63; CY-1 |
| RD-08 | APPROVED AS A PLANNING PRINCIPLE | DEC-04 | DEC-13, DEC-15–DEC-18, DEC-24 |
| RD-09 | APPROVED WITH REFINEMENTS | DEC-07 | DEC-14, DEC-19, DEC-20, DEC-39, DEC-63 |
| RD-10 | APPROVED AS A PLANNING PRINCIPLE | DEC-01, DEC-02 | DEC-12, DEC-23, DEC-50 |
| RD-11 | APPROVED AS A PLANNING PRINCIPLE | DEC-01, DEC-02, DEC-07 | DEC-57, DEC-67, DEC-68; CY-2 |
| RD-12 | APPROVED WITH REFINEMENTS | DEC-02 | DEC-27–DEC-30, DEC-72, DEC-74 |
| RD-13 | DEFERRED | DEC-02 | DEC-26, DEC-33, DEC-40, DEC-72, DEC-74 |
| RD-14 | APPROVED AS AN OPTIONAL PLANNING INVESTIGATION | DEC-02 | DEC-71 |
| RD-15 | APPROVED WITH REFINEMENTS | DEC-04, DEC-01, DEC-07 | DEC-60–DEC-63; CY-3 |
| RD-16 | APPROVED WITH REFINEMENTS | DEC-04 | DEC-11, DEC-62; R-01–R-14 |

---

## D. Circular-dependency crosswalk

| ID | Cycle | Breaking step (report §13) | Decisions informed | Prerequisite decisions or authorizations |
|---|---|---|---|---|
| CY-1 | DEC-33/36/37/66 need characterization, which needs a backend, which needs DEC-36 | Bounded engineering characterization | DEC-33, DEC-36 (ii), DEC-37, DEC-38, DEC-59, DEC-63, DEC-66 | DEC-36 (i); model-acquisition and execution authorization |
| CY-2a | DEC-42–DEC-45 need population evidence, which needs a generator prototype, which needs the definitions | Population-only pilot (no models) | DEC-42–DEC-45, DEC-47, DEC-52, DEC-24, DEC-73 | DEC-46; provisional DEC-42/DEC-44; prototype and generation authorization |
| CY-2b | DEC-20/45/68 and CY-3 ranges need execution evidence | Execution pilot on the CY-2a population | DEC-20, DEC-45, DEC-60, DEC-63, DEC-68 | CY-1 and CY-2a completed; execution authorization |
| CY-3 | DEC-61 needs operating characteristics under plausible dependence; ranges were expected from the pilot | Method-validation simulation on synthetic data-generating processes only | DEC-61 (evidence only), DEC-62, DEC-63, DEC-60 | Approved validation criteria; simulation authorization |
