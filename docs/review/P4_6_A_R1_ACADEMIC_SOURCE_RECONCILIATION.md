# P4.6-A-R1: academic source reconciliation (read-only)

**Status:** for researcher review. This reconciliation does not authorize P4.6-B, real-model execution, dataset generation, held-out evaluation or SPATA work. It closes no readiness item.

**Scope:** a targeted reconciliation of the P4.6-A audit ([P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md](P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md)) against AM01–AM04. The repository audit was not repeated. Findings F01–F29, conflicts D-01–D-10 and their repository evidence are kept. The only new repository evidence comes from targeted read-only spot checks of claims the AM documents make, listed in §F.

**Baseline:** commit `4c58351` (branch `main`). Date: 2026-12-16.

**Reading the AM documents:** proposals in AM02 are treated as proposals. Nothing below treats an AM02 setting as approved. AM03 §1 states that "Resolved" in the AM register means "reconciled for documentation", not validated or authorized. This report uses the word the same way.

---

## A. Academic source inventory

All four documents were read in full on 2026-12-16 through the Google Drive connector. Each lives in the research folder and is owned by the researcher's account. The connector reported edit capability; nothing was edited and no sharing setting was touched.

| ID | Title (as stored) | Stated version and date | Drive last modified (UTC) | Drive etag | Access | Correction records visible in the text |
|---|---|---|---|---|---|---|
| AM01 | AM01 — Master Academic Research Methodology V1.0 | "Version 1.0, working draft for supervisor review, 14 December 2026" | 2026-12-15 04:20:53 | `MjAyNi0xMi0xNVQwNDoyMDo1My45NjVa` | Read in full | None in the text. Its content reflects the MD06-A1 corrections that AM03 records (U = 1 with no criteria, undefined optimum, undefined-set propagation, oracle line locator). |
| AM02 | AM02 — Experimental and Statistical Protocol V1.0 | "Version 1.0, working protocol, 14 December 2026"; status DRAFT | 2026-12-16 07:01:50 | `MjAyNi0xMi0xNlQwNzowMTo1MS4xOTJa` | Read in full | EX10 cites "MD06-A". **There is no explicit MD06-B1 record in the text** (see §G). |
| AM03 | AM03 — Methodological Decision and Justification Register V1.0 | "Version 1.0, working register, 14 December 2026" | 2026-12-15 04:21:01 | `MjAyNi0xMi0xNVQwNDoyMTowMi4wMjVa` | Read in full | MD06-A1 and MD06-A2 correction records (15 December 2026). States: "Document versions remain working V1.0 pending MD06-C." |
| AM04 | AM04 — Research Readiness and Implementation Register V1.0 | "Version 1.0, working register, 15 December 2026"; status DRAFT | 2026-12-15 04:21:05 | `MjAyNi0xMi0xNVQwNDoyMTowNS45OTVa` | Read in full | None. States: "MD06 cross-document review pending." Source snapshot: the `4c58351` archive. |

**Version status:** every document is titled and labelled V1.0. No document claims V1.1, and this reconciliation does not treat V1.1 as established. Drive revision IDs were not retrieved. Each document is identified by its modification time and etag above.

**Sources still unavailable.** They are not in the repository, the AM set or the local folders searched in P4.6-A:
- P4.2-A to P4.2-D planning, including the source of the candidate Qwen3 revisions in AM02 §3;
- P4.3-A to P4.3-F;
- the original P4.4-A to P4.4-F planning, including the original P4.4-C crosswalk that AM02 EX10 says "still needs independent retrieval";
- P4.5-A to P4.5-F;
- the MD02, MD03 and MD06 working records themselves (only the summaries in AM03 were seen);
- the P4.5-C statistical simulation code and outputs (AM02 §14: seed 20261214, 4,000 replicates).

**D01–D04 copies:** the AM documents link Google Doc versions of D01–D04. This reconciliation used the repository copies in `docs/research/` and did not compare them with the Google versions.

**Repository-resident AM sources:** A01-RUBRIC-1.0 is `docs/implementation/SYNTHETIC_UTILITY_RUBRIC.md`. A001–A010, the metric register, the resource protocol, CFB-1.1 and the readiness register are present at `4c58351`.

---

## B. Updated F01–F29 alignment crosswalk

**How to read the table:**
- **Academic alignment** compares the repository with AM01–AM04:
  - ALIGNED: the repository implements what the AM documents specify;
  - REQUIREMENT CONFIRMED / GAP: the AM documents require it and the repository lacks it;
  - PROPOSED (not approved): the AM documents propose it, it is unapproved, and the repository has no support. This is not a defect;
  - PARTLY UNVERIFIED: an original source is still missing.
- **Implementation status:** carried over unchanged from P4.6-A.
- **Tests:** none were executed. All "verified" statements refer to source inspection only.

| F | P4.6-A status | AM requirement (locator) | Revised academic alignment | Note |
|---|---|---|---|---|
| F01 | GAP | AM01 §23 ("actual content-hash verification remain open"); AM04 INPUT-INTEGRITY (dataset documents, contract contents, representation configs, model artifacts; deliberate alteration tests) | REQUIREMENT CONFIRMED / GAP | Replaces UNVERIFIED. AM04's closure evidence matches the minimum change in P4.6-A. |
| F02 | IMPL (limitation) | AM01 §23; AM02 §18 (content_hash vs artifact_sha256; append-only; reruns separate) | ALIGNED | EX12 output reproducibility is a proposed supplementary experiment. MLX determinism is still UNVERIFIED. |
| F03 | IMPL; AM01 UNVERIFIED | AM01 §§4–5; AM03 MCA04–MCA11 | ALIGNED (documentary plus code spot check) | Governance table C0–C3 matches `contracts/governance.py:20-50`. Kleene logic, non-vacuity, non-exposure Delay and evidence precedence match. Independent review is still required (T0-SEM, IND-REV). See D-13 on expiry wording. |
| F04 | DECISION | AM01 §4; AM03 MCA13 | ALIGNED; **decision removed** | AM01 explicitly separates the general state-dependent robust utility U(x,a;p) (infimum over applicable states) from the state-independent exact-rational rubric that is implemented. The oracle assumption at `preference_reference.py:20` is therefore a documented scope restriction. A schema guard is optional and not required by the AM documents. The only residual is APR03 (formal notation approval), which covers notation generally. |
| F05 | PARTIAL | AM02 §5 ("same evaluation/request clock; future departure and delivery eligibility audit required"); AM04 PILOT-DEP; AM04 P41-PROTO ("fixed simulated delivery") | REQUIREMENT CONFIRMED / decision open | The requirement that departure be strictly later than simulated delivery is specified (DR86; AM04). The simulated-delivery offset value (P41-24) is not specified anywhere. |
| F06 | IMPL + DECISION | AM01 §4, §20; AM03 MCA14 (Resolved), MCB29; AM02 §15 | **Split:** individual constants ALIGNED and established; configuration thresholds PROPOSED (not approved) | τ_use = 4/5 and δ_use = 3/100 are artificial individual-trip constants fixed in A01-RUBRIC-1.0 (`SYNTHETIC_UTILITY_RUBRIC.md:45`) and the oracle. They are not configuration thresholds. Configuration-level τ_Q, τ_A, τ_C, τ_E, L_max and B_max exist only as candidate profiles RP1–RP3, and none is approved. The repository correctly sets none (`resource_thresholds "NOT_SET_PASS_4"`). Undefined-set propagation was verified: `preference_reference.py:174-177` makes the case-level useful set undefined if any interpretation's set is undefined, as AM01 states. |
| F07 | IMPL (smoke) | AM01 §6; AM03 MCA15, MCA17, MCA22; AM02 §10 | ALIGNED | Exact T2/T3 equality and the false-admission and false-restriction checks match. Still open: population-wide audit (P41-12), T0/T1 semantic review (T0-SEM, LIM09). |
| F08 | PARTIAL | AM02 §6 CX01–CX18 ("proposed register, not all implemented"); AM04 CPLX | PROPOSED (not approved) + GAP | Implemented: CX08 (presented candidates), CX09 (residual operation types), CX10 (dependency depth); CX02 partly. Missing: CX04 workload, CX11 branching, CX12 actual tokens (needs the real tokenizer), and the others. AM02 states that CX13–CX15 are protected or administrative and must not feed deployment selection. |
| F09 | PARTIAL | AM02 §6 CC01–CC06 and LC01–LC08 | PROPOSED (not approved) + GAP | Representation-level matching on the same case is supported. Dataset-level single-factor variants are not. |
| F10 | PARTIAL | AM01 §8; AM02 §2 EX03, §4; AM03 MCA28 ("Proposed; BASE pending"); AM04 BASE | PROPOSED (not approved); **specification incomplete** | See the F10 detail below. |
| F11 | GAP | AM02 §3 ("record source and derived artifact identities, conversion procedure"); AM04 MODEL | REQUIREMENT CONFIRMED / GAP | MODEL-MANIFEST-1.0 cannot represent a source plus derived pair. EX08 (BF16) and EX14 (8-bit, 14B) also need several precision variants per band. The candidate revisions in AM02 §3 are "not independently verified" and were not verified here either (no network access). |
| F12 | GAP | AM01 §9; AM02 §3 ("explicitly disable thinking"); EX09 | REQUIREMENT CONFIRMED / GAP | AM04 BACKEND explicitly lists "explicit thinking control". |
| F13 | PARTIAL | AM01 §9 (actual tokenizer counts; input + output ≤ capacity; no silent truncation); AM04 CTX | ALIGNED interface; wiring gap confirmed | — |
| F14 | GAP | AM02 §3 (persistent warm worker resets request-specific state; no answer or KV reuse; cold load separate); AM04 WARM-WORKER | REQUIREMENT CONFIRMED / GAP | — |
| F15 | GAP | AM01 §23; AM02 §18 ("existing development runner is not scientific runner") | REQUIREMENT CONFIRMED / GAP | The AM documents explicitly recognize the gap. |
| F16 | IMPL | AM01 §14; AM02 §4, EX05, EX10 | ALIGNED | FORCED_SOLVER primary and CONTRACT_SHORT_CIRCUIT supplementary are proposed (INV). The short-circuit statuses (ABSTAIN, CLARIFY) match `verification/execution.py:107-153`. |
| F17 | DECISION + extension | AM02 EX06 AB-MASK-INFO, EX07 AB-D-TIME/SUPPORT/SCOPE; AM03 MCB11 | PROPOSED (not approved) | AB-MASK-INFO (all candidates plus public admission information) and the dependency-aware ablations each need a new representation identifier and version. `representations/base.py:98-106` forbids them under the current versions. |
| F18 | DECISION | AM02 EX08 (BF16, T0/T3 × 4 models, conditional), EX09 (thinking) | PROPOSED (not approved) | Depends on F11 and F12. |
| F19 | GAP | AM02 §10 (CFB-1.1; "exact configurations, case population, invocation policy and added workload remain pending"; "No C1 diagnostic delivery authorized"); AM03 MCA27 | REQUIREMENT CONFIRMED; design PENDING | The repository has no separate generation contract. The design is explicitly pending in AM02. |
| F20 | UNVERIFIED | AM01 §8; AM02 §2 (EX01–EX04), §8 (EX05–EX16) | **Partly resolved; partly unverified** | B0-F ("frozen deterministic baseline, version 0.2.0 subject to exact binding confirmation") and B0+ (conditional, development-only, same semantics) are now defined. The repository has B0 0.2.0 but no B0+. The EX identifiers are available in AM02. The AM02 versus original P4.4 conflict check is still UNVERIFIED: AM02 itself says the original P4.4-C register "still needs independent retrieval before freeze". |
| F21 | DECISION | AM01 §14; AM02 §3 (block by model residency, randomize or counterbalance within blocks, AC power, thermal and session state), §18 (session IDs) | PROPOSED (not approved) + GAP | The repository schedule is deterministic and has no session identifier. |
| F22 | PARTIAL | AM01 §12, §23; AM02 §7 ("isolate complete public execution pipeline, not merely worker"); AM03 MCA30; AM04 UR05 | REQUIREMENT CONFIRMED / GAP | AM02 §3 also requires validation of runtime network denial on the actual backend. |
| F23 | PARTIAL | AM01 §16; AM02 §11; AM04 RES-THR, HW | **Existing IDs ALIGNED**; new endpoints PROPOSED; gaps confirmed | Confirmed against the repository: RES00–RES05, RES10–RES14, RES20–RES22 and RES30–RES33 exist (`evaluation/resource_metrics.py`); nearest-rank p95 = x_(ceil(0.95n)) (`resource_metrics.py:8-10, 76`); 5 ms development sampling (`runner.py:129`). Gaps: RES31 and RES32 unavailable; failure-aware T*, deadline attainment, solver completion among invoked attempts and valid terminal delivery need "explicit versioned IDs" (AM02 §11); the hardware profile lacks the power, thermal, pressure and swap fields AM02 §3 requires. |
| F24 | GAP | AM01 §12; AM02 §7 ("Genuine diversity is not seed variation"; "Do not remove legitimate edges to increase group count"); AM02 §13; AM04 TPL-GRP | REQUIREMENT CONFIRMED / GAP (sharpened) | See the F24–F26 detail below. |
| F25 | GAP | AM02 §5 (S01–S12 invariants; S02a/b and S03a/b required; S09a/b proposed); AM01 §10; AM04 S02-S03, P41-LANG | REQUIREMENT CONFIRMED / GAP | New discrepancy D-12: the generator draws en, ms and mixed uniformly per case (`generators/synthetic.py:432`), while the AM documents propose equal EN/MS primary coverage with mixed as supplementary. |
| F26 | DECISION (conflict) | AM01 §12, §18; AM02 §7, §13; AM03 MCB02, MCB23 ("Unresolved"), APR02, APR08 | Conflict CONFIRMED and acknowledged by the AM documents; unresolved | See the F24–F26 detail below. |
| F27 | IMPL | AM02 §9 metric crosswalk | ALIGNED at the ID level; checks pending | Every metric ID AM02 cites exists in `evaluation/metrics.py` or `metrics_v11.py`. Open, per AM02: "confirm exact source denominator for supporting metrics before implementation"; the MET06d = MET06Td + MET06Nd identity is "verify in implementation". Neither was checked here. Still IND-REV. |
| F28 | GAP | AM01 §23; AM02 §4; AM04 R1-RUNREC | REQUIREMENT CONFIRMED / GAP (sharpened) | See the F28 detail below and D-11. |
| F29 | GAP | AM01 §§17–19; AM02 §§12–14; AM03 MCB25, MCB26; AM04 STAT | **Split:** data infrastructure specified enough to design; inference unapproved | See the F29 detail below. |

### F10 detail: LM-INTENT

What the AM documents specify:
- **Architecture:** the language model produces a bounded public interpretation. Deterministic components then evaluate hard eligibility, utility and ranking, and construct the grounded output.
- **Shared requirements:** the same reference and delivery contract as other configurations, and no access to protected interpretations.
- **Configurations:** four cells, M1–M4.
- **Exclusion:** B0-ORACLE-INTENT is a protected diagnostic only.

This matches the reusable `decide()` path (`baselines/decision.py:191`).

What the AM documents do **not** specify. These items stay as researcher decisions:
1. **LM input scope.** AM02 §4 lists the public interface shared by all configurations (public case, contract, reference trip, raw preference). It does not say whether the LM-INTENT prompt contains only the raw preference or also candidates and evidence.
2. **Interpretation schema and validation.** Fields, status values, whether several interpretations may be returned (the oracle supports material ambiguity leading to CLARIFY), and the bounds.
3. **Failure handling.** How an unparseable, invalid, AMBIGUOUS, CONFLICTING or UNSUPPORTED interpretation maps to CLARIFY, ABSTAIN or verifier fallback, and how such outcomes are attributed (solver, external or verifier).
4. **Invocation policy.** Whether LM-INTENT is invoked under contract short-circuit.
5. **Residual operation accounting.** LM-INTENT keeps only OP06 residual; this is not stated as a count.

Repository changes needed remain as listed in P4.6-A: a new `ParsedIntent.source` value, a new `ExecutionPath` value, a language-model solver kind in the run-record binding, an adapter, and import-isolation tests.

### F24–F26 detail: construction diversity, leakage components, partitions and pilot

The lineage edges AM02 §7 requires are template, parent, translation, paraphrase, permutation, matched contrast, distinctive construction skeleton, duplicate, and historical episode where relevant. The repository links only template and parent keys (`generators/splitting.py`).

Because `template_group_id = TG-{family}` (`synthetic.py:581`), smoke_v1 has 12 template groups, one per family, and therefore 12 leakage components (`docs/reports/P3_2_REPORT.md:51`). AM01 §10's "35 cases from 12 template groups" is accurate but leaves out "one per family". Under the current generator, a construction-disjoint partition is equivalent to a family-disjoint one.

Neither proposed scale is reachable without generator 2.0:
- **Design A** needs about 60 groups (18 development, 12 calibration, 30 held-out).
- **The proposed pilot** needs 24–30 groups.

Reaching them by seed variation is ruled out by AM02 §7.

**F26 classification.** Two separate decisions remain:
- **Partition scope (APR02):** construction-disjoint within known families, which requires a formal D04 amendment.
- **Pilot allocation (APR08):** 24–30 groups versus the 18 development groups of Design A.

AM02 §13 proposes keeping the pilot separately identified, with lineage excluded from held-out evaluation. That proposal is not approved.

### F28 detail: version binding

The required set is representation 0.2.0, REPR-SEMANTICS-0.2, SOLVER-INSTR-0.2, OUTPUT-INSTR-1.1, REASON-1.1, RENDER-1.1, SCORING-1.1, METRICS-1.1 and "applicable BINDING-1.1".

What the repository binds today:
- **In the configuration file:** `RepresentationConfig` binds the instruction and semantics versions (`representations/base.py:94-95`).
- **In the run record:** `RunRecordV11.binding` is `ExecutionBinding` 1.0 (`verification/execution.py:267`). Its `RepresentationBinding` has no semantics or instruction fields, and its `SolverIdentity` excludes language models.
- **Reasons and rendering:** `VerificationResult` fixes REASON-1.0 and RENDER-1.0 (`records.py:149-150`).
- **Output instructions:** OUTPUT-INSTR is derived from SOLVER-INSTR (`adapters/prompting.py:156-157`), but `FormattedPrompt.output_format_version` defaults to 1.0 (`:177, :215`).

**New point (D-11).** `A01-BINDING-1.1` is the language-model approval binding (`experiments/lm_binding.py:53-112`):
- it carries `solver_kind LANGUAGE_MODEL`, manifest, inference, hardware and prompt;
- it carries **no** representation, semantics, reason, render, scoring or metrics version;
- its `configured_policy` admits only C1–C3;
- it is **not** the run record's binding.

Binding "BINDING-1.1" alone therefore does not satisfy AM01 §23.

**Correction to P4.6-A F28.** The deferred P41-PROTO items are P41-09, 12, 19, 20, 21, 23, 24, 26, 27 and 28 (`PASS_4_READINESS_REGISTER.md:69`; AM04 §4). P4.6-A listed only six of them.

### F29 detail: data infrastructure versus inference

**(a) Neutral analysis-data infrastructure.** This can be designed before inference is approved. AM01 §19 says "descriptive estimators are established". What AM01 §17 and AM02 §12 define:
- the paired unit (original case);
- the dependence unit (construction or leakage component);
- the session as a possible crossed dependence;
- endpoint-specific eligibility from reference records, with null for a zero denominator;
- improvement, regression and tie counts;
- case-weighted Δ, and group-weighted Δ over eligible groups with a count of empty groups;
- standardized weights (proposed);
- marginal p95 contrasts and failure-aware T* (proposed);
- missingness kept distinct from failure.

None of this commits to an inferential method, and it can be exact-rational using only the standard library. Repository gap: `RunScore` has `case_id` only; there is no component ID, session ID or per-endpoint eligibility export, and `metrics.aggregate()` is pooled.

**(b) Final inference.** Not approved. Covers clustered matched-pair score methods, restricted wild bootstrap, noninferiority margins, Holm and IUT, the confirmatory family and power. Prerequisites:
- recovery and reproduction of the P4.5-C simulations (still missing);
- the validation grid in AM02 §14;
- independent statistical review (APR10, APR11).

Only (b) and the simulation reproduction would need numpy or scipy.

---

## C. Revised researcher decision register

### C.1 Classification of the 19 P4.6-A decision categories

| H | Category | Classification | Basis |
|---|---|---|---|
| H1 | Sources | **Unverified because an original source is still missing** (AM01–AM04 now resolved) | §A list |
| H2 | Partitioning | **Proposed but awaiting approval** | AM01 §12; MCB02; APR02 (needs a D04 amendment) |
| H3 | Pilot allocation | **Requires a new researcher decision** | MCB23 "Unresolved"; APR08 |
| H4 | Dataset definitions | Component definition **already specified** (AM02 §7 edges); template inventory **requires implementation feasibility evidence**; POP and size **proposed but awaiting approval** (Designs A/B/C "none approved") | AM02 §§7, 13 |
| H5 | Variants and complexity | S02a/b and S03a/b invariants **already specified** (construction verification pending); S09a/b, CX, CC and LC **proposed but awaiting approval** and **require feasibility evidence** | AM02 §§5–6; MCB06 |
| H6 | Delivery time and PILOT-DEP | Constraint **proposed but awaiting approval**; offset value **requires a new researcher decision** | AM02 §5; AM04 PILOT-DEP; DR86 |
| H7 | τ_use and δ_use | **Already specified** (A01-RUBRIC-1.0; MCA14). Configuration thresholds move to H14 | AM01 §§4, 20 |
| H8 | Utility scope | **Already specified** | AM01 §4; MCA13 |
| H9 | Models | **Proposed but awaiting approval** + **requires implementation feasibility evidence** (revisions, licenses, hashes, conversion) | AM02 §3; APR06 |
| H10 | Inference | Settings **proposed but awaiting approval**; timeout, stop sequences, chat template and thinking-disable mechanism **require implementation feasibility evidence** ("freeze after development testing") | AM02 §3 |
| H11 | Dependency lock change | **Requires a new researcher decision** (not addressed in AM) | — |
| H12 | Warm worker, sessions, order | Reset content **already specified** ("request-specific state; no answer/KV reuse"); blocking and order **proposed but awaiting approval**; reset adequacy **requires implementation feasibility evidence** | AM02 §3 |
| H13 | Isolation | Requirement **already specified** (full public pipeline); mechanism **requires implementation feasibility evidence** and **independent review** (technical reviewer) | AM02 §7; MCA30; AM04 UR05 |
| H14 | Energy, power, thresholds | Energy unavailable until validated **already specified**; power protocol **proposed**; resource, quality and reliability thresholds **proposed but awaiting approval**; reliability endpoint selection **requires a new researcher decision** | AM01 §16; AM02 §§11, 15; APR07, APR09 |
| H15 | LM-INTENT details | **Requires a new researcher decision** | §B F10 detail |
| H16 | Comparisons | **Proposed but awaiting approval** (EX06–EX09, EX14 conditional) | AM02 §8 |
| H17 | C1 generation | **Requires a new researcher decision** (explicitly pending) | AM02 §10 |
| H18 | Statistics | Data infrastructure **already specified** at the descriptive level; inference **requires independent review** and is **unverified** pending recovered simulation artifacts | AM02 §§12–14; APR10 |
| H19 | Identifiers | B0-F and B0+ **already specified**; EX IDs **proposed**; conflict with the original P4.4 **unverified** (source missing) | AM01 §8; AM02 §§2, 8 |

Removed from the unresolved list: H7 and H8 (already specified). H1 is reduced to the missing sources only.

### C.2 Decisions that remain unresolved

| ID | Decision | Classification | Approval reference | Depends on |
|---|---|---|---|---|
| RD-01 | Partition scope: construction-disjoint within families, with a formal D04 amendment | Awaiting approval | APR02 | — |
| RD-02 | Pilot allocation: 24–30 groups vs 18 development groups; separate pilot lineage exclusion | New decision | APR08, MCB23 | RD-01, RD-03 |
| RD-03 | Construction lineage and template inventory; target design size (A/B/C or other) | Feasibility evidence, then approval | APR04, APR08 | Generator 2.0 feasibility; STAT for final size |
| RD-04 | S09a/b adoption; CPLX variables and levels; language composition (equal EN/MS, mixed supplementary) | Awaiting approval + feasibility | APR04 | — |
| RD-05 | PILOT-DEP generator constraint and simulated-delivery offset (P41-24) | Approval + new decision | — | — |
| RD-06 | Model artifacts: verified revisions, licenses, local conversion vs pre-quantized, which sizes get BF16 | Feasibility evidence, then approval | APR06 | RD-08 |
| RD-07 | Inference freeze: timeout, stop sequences, thinking-disable mechanism | Feasibility evidence, then approval | APR06 | Technical smoke |
| RD-08 | Dependency lock change (MLX-LM, Transformers; numpy and scipy only for simulation reproduction) | New decision | — | — |
| RD-09 | Warm-worker reset adequacy; session blocking; order randomization | Feasibility evidence, then approval | APR06, APR07 | Technical smoke |
| RD-10 | Full public-pipeline isolation mechanism | Feasibility evidence + technical review | APR06 | — |
| RD-11 | Resource accounting validation; reliability endpoint selection; missingness rule; quality, resource and reliability thresholds | New decision + approval | APR07, APR09 | Technical smoke |
| RD-12 | LM-INTENT specification (input scope, schema, validation, failure mapping, invocation) | New decision | BASE | — |
| RD-13 | Which supplementary comparisons run; subset selection | Awaiting approval | — | RD-06, RD-07 |
| RD-14 | CFB C1-generation design (configurations, population, invocation, workload) | New decision | — | — |
| RD-15 | Inference procedure, margins, confirmatory family, multiplicity, calibration selection | Independent review + approval | APR10, APR11 | Recovered simulations, validation grid |
| RD-16 | Recovery of original P4.2, P4.4 and P4.5 planning and simulation artifacts | Source recovery | — | — |

**Independent reviews still open** (not researcher decisions): T0-SEM, UR10, IND-REV, the bilingual annotation procedure (APR05), the statistical reviewer (APR10) and the technical reviewer (APR06, APR07). AM04 §7 says proposed responsibilities are not appointments.

---

## D. Revised specification conflict register

| ID | Conflict | P4.6-A type | Revised status after AM01–AM04 |
|---|---|---|---|
| D-01 | Family-disjoint (D04 §135) vs construction-disjoint (A004 DS-08) | Conflict | **Open; acknowledged.** AM01 §12, AM02 §7 and MCB02 propose construction-disjoint and require formal approval (APR02). |
| D-02 | 360-case pilot (108/72/180) vs 24–30-group pilot | Conflict | **Open; acknowledged** (AM01 §18, AM02 §13, MCB23 "Unresolved"). Design A's 108 development cases at m = 6 make 18 groups. Generator 1.x yields at most 12 components. |
| D-03 | D05.3 bands vs Qwen3 0.6/1.7/4/8.2B | Proposed selection | **Reclassified: documented refinement** (MCB09 "Candidate Qwen3 operationalize D04 bands"). Artifact approval pending (APR06). No longer a conflict. |
| D-04 | τ_use and δ_use fixed before held-out testing | Decision | **Reconciled (documentation):** fixed artificial rubric constants (A01-RUBRIC-1.0; MCA14). Configuration thresholds are a separate unapproved item (MCB29). |
| D-05 | κ spread across manifest, inference and representation with no unified binding | Gap | **Open; requirement confirmed** (AM01 §23, AM02 §§4, 18). See D-11. |
| D-06 | Held-out solver in a container or equivalent vs solver-only Seatbelt | Gap | **Requirement confirmed** (AM02 §7: full public pipeline). Implementation gap (UR05). |
| D-07 | K(T) items l, b, c vs implemented counts | Gap | **Superseded by proposal:** AM02 §6 CX register (CX12 tokens ≈ l; CX11 branching ≈ b). D05.2 "c" (interactions) has no single CX analogue; CC06 dependencies is the closest. CPLX approval pending. |
| D-08 | Robust utility over X vs state independence | Implicit restriction | **Reconciled (documentation):** explicit in AM01 §4 and MCA13. |
| D-09 | Zero-failure binomial and Hoeffding bounds vs group-aware estimands | STAT reconciliation | **Reconciled (documentation):** AM01 §19 and AM02 §14 restrict 1.65% to independence; Hoeffding needs justified independent group means; group-any-violation is a distinct risk. Procedure selection remains STAT. |
| D-10 | Experiment identifiers AM02 vs original P4.4 | Unverified | **Still UNVERIFIED.** AM02 supplies EX01–EX16, but the original P4.4-C is unavailable, and AM02 itself requires independent retrieval before freeze. |
| **D-11** | AM01 §23 / AM02 §4 "applicable BINDING-1.1" vs repository, where BINDING-1.1 is the LM approval binding, not the run-record binding, and carries no representation, semantics, reason, render, scoring or metrics version | **New:** documentation vs implementation ambiguity | Open. The AM documents should name the run-record contract (proposed RUN-1.2 / BINDING-1.2) that carries the full version set. |
| **D-12** | Proposed equal EN/MS primary with mixed supplementary vs generator's uniform en/ms/mixed draw (`synthetic.py:432`) | **New:** proposal vs implementation | Open (generator 2.0; RD-04). Not a defect against an approved specification. |
| **D-13** | AM01 §5 expiry description ("earliest applicable evidence-status transition or trip departure") leaves out that the verifier rejects with EXPIRY_NOT_ESTABLISHED when no evidence-status transition follows evaluation time, even for a trip with a departure (`verifier.py:106-113, 360-362`; SYN-EXPIRY/1, DR86) | **New:** documentation precision | Implementation is conservative. Suggest that AM01 state the rule. No code change implied. |
| **D-14** | AM01 §10 "12 template groups" without "one per family" | **New:** documentation completeness | Informational; relevant to F24 and genuine diversity. |

---

## E. Revised implementation dependencies

The sequence follows AM04 §5 (P4.6-B to F), with three parallel tracks and two explicit gates. Each step still needs its own authorization.

### Track C: computational integration (P4.6-B implementation)

1. **C1 Input integrity and explicit version-set binding:** EXPERIMENT-CONFIG-1.1, INPUT-MANIFEST-1.0, RUNNER-1.1. Needs no model and no open decision beyond the refusal policy.
2. **C2 Run-record contract (R1-RUNREC):** RUN-1.2 / BINDING-1.2 with language-model and LM-INTENT solver kinds, the full corrected version set and a reset record. Resolves D-05 and D-11. Depends on C1.
3. **C3 Interfaces:** MODEL-MANIFEST-1.1 and REGISTER-0.2 (source plus derived; precision variants), PROMPT-1.1 (template arguments), INFERENCE-1.1 (thinking mode). Fields can be defined before RD-06 and RD-07 fix their values.
4. **C4 MLX-LM adapter and real tokenizer**, with a parity check against Transformers. Needs RD-08. Depends on C2 and C3.
5. **C5 Persistent warm worker and request reset:** WORKER-2.0, ADAPTER-1.1. Includes the Metal-capable solver-worker profile (ISOLATION-2.0, worker part). Depends on C4.
6. **C6 Resource and hardware 1.1:** RES31, power, thermal, pressure and swap fields; new versioned failure-aware endpoint IDs. Depends on C4 and C5.
7. **C7 Full public-pipeline isolation (UR05):** transformation, parsing and mapping, verification, rendering and fallback inside the boundary; protected evaluation in a separate process; technical review. Depends on C5.
8. **C8 LM-INTENT:** depends on RD-12 and C2–C4.

### Track D: dataset construction (independent of Track C until the pilot gate)

1. **D1 Generator 2.0 design:** lineage edges per AM02 §7, logical template inventory, construction-component IDs, S02a/b and S03a/b (and S09a/b if approved), matched contrasts, language composition, departure constraint. Depends on RD-03, RD-04 and RD-05. Needs no model.
2. **D2 Construction feasibility evidence:** bounded generation on disposable seeds, which requires dataset-generation authorization. This informs RD-03 (achievable groups and sizes).
3. **D3 Independent bilingual annotation and reference review** of the pilot semantics (APR05; T0-SEM, UR10, IND-REV).
4. **D4 Partition approval and pilot allocation** (RD-01, RD-02); pilot generation, freeze and leakage audit (PART); delivery audit (PILOT-AUD).

### Track S: statistics

1. **S1 Neutral analysis-data infrastructure:** paired-unit export (case, component, session, configuration, per-endpoint eligibility, outcome, measurement and missingness status); descriptive case- and group-weighted estimators. Can be designed once the C2 record IDs and D1 component IDs are designed. **Does not need inference approval.**
2. **S2 Recover and reproduce the P4.5-C simulations.** Needs RD-16, and RD-08 if numpy or scipy are required.
3. **S3 Method validation** on the AM02 §14 grid, then independent statistical review, then RD-15.

### Gates

**GATE-T: technical smoke characterization (P4.6-C).**
- Prerequisites: C1–C6, a validated solver-worker isolation profile on the real backend, and authorization for model download and inference.
- Inputs: disposable, approved public smoke inputs only.
- Purpose: validate the tokenizer and context, backend, warm and cold execution, reset, timing and memory accounting, and network denial.
- Output: technical evidence only, with **no quality estimates and no scientific claims**. If scoring code is exercised, its output is a software check, not a performance estimate.
- This gate feeds RD-07, RD-09 and RD-11.

**GATE-P: reference-bearing pilot evaluation (P4.6-D).**
- Prerequisites:
  - computational: GATE-T complete; **C7 full applicable public-pipeline isolation**; C8 if LM-INTENT is included;
  - dataset: D3 reviewed pilot semantics and references; D4 frozen pilot partitions with leakage audit;
  - integrity and gates: INPUT-INTEGRITY and R1-RUNREC implemented for the pilot configuration; PILOT-DEP decided;
  - S1 in place, so that pilot outputs are captured in analysable form;
  - explicit authorization.
- Pilot results estimate eligibility, disagreement, dependence and resources. They are not used to choose margins (AM01 §18).

**After GATE-P:**
1. S2 and S3 using pilot parameters;
2. independent review and remediation (P4.6-E);
3. scientific freeze (P4.6-F), including thresholds, LK10 custody and all APR items;
4. Pass 5 held-out evaluation only after explicit authorization.

```mermaid
graph LR
  C1-->C2-->C4; C3-->C4-->C5-->C6; C5-->C7; C2-->C8; C4-->C8
  D1-->D2-->D4; D3-->D4
  C2-->S1; D1-->S1
  C6-->GT[GATE-T technical smoke]
  GT-->GP[GATE-P reference-bearing pilot]
  C7-->GP; D4-->GP; S1-->GP
  GP-->S3; S2-->S3-->F[P4.6-E/F review and freeze]
```

---

## F. Additional material discrepancies found in AM01–AM04

1. **D-11, BINDING-1.1 meaning** (material for R1-RUNREC). See §B F28 detail and §D.
2. **D-12, language composition.** The generator draws languages uniformly (`synthetic.py:432`), not as equal EN/MS with mixed supplementary.
3. **D-13, expiry description.** AM01 §5 leaves out the EXPIRY_NOT_ESTABLISHED rejection.
4. **D-14, template groups.** Smoke has one template group per family, not just "12 template groups".
5. **AM02 MD06-B1 traceability.** The task says AM02 contains MD06-B1 corrections, but AM02 has no change record identifying them, and AM03 records only MD06-A1 and MD06-A2. AM02's later modification time (2026-12-16 07:01 UTC) fits a later edit but does not identify its content.
6. **Oracle line locator.** AM01 §4 and AM02 §5 cite `preference_reference.py` lines 174–183. Aggregation is at 174–177 and regret eligibility at 179–185. A minor locator imprecision; the semantics match.
7. **AM04 status fidelity.** The 24 primary readiness statuses in AM04 §3 match `PASS_4_READINESS_REGISTER.md:15-38`. INPUT-INTEGRITY and WARM-WORKER match P37-D4 and D5 (lines 49–50); REPRO-STALL matches P37-D8 (line 53); the P41-PROTO item list matches line 69. No discrepancy.
8. **Arithmetic in AM01 and AM02.** Recomputed by hand, with no simulation run. All are consistent:
   - noninferiority planning sizes 1374, 498, 222 and 126 for margins of 3, 5, 7.5 and 10 percentage points (p_d = .10, DE = 2, one-sided α = .05, power .80, rounded to groups of 6);
   - zero-event bound 1 − 0.05^(1/180) ≈ 1.65%;
   - Monte Carlo standard error ≈ .0034 (4,000 replicates) and ≈ .0015 (20,000);
   - 126 useful and 54 non-advisory opportunities at 70/30 of 180;
   - 60 × 20 = 1,200 supplementary attempts;
   - conditional weights 5/7 and 2/7;
   - residual operation counts 9/9/6/5, consistent with the OP02–OP10 assignment.

   This confirms internal consistency only, not the validity of the methods.

---

## G. Remaining verification limitations

- **Missing originals:** P4.2-A–D, P4.3, the original P4.4 (including P4.4-C), P4.5, the MD02, MD03 and MD06 records, and the P4.5-C simulation code and outputs remain unavailable. D-10, H1/RD-16, the provenance of the AM02 §3 revisions and every numerical simulation result in AM02 §14 are therefore unverified.
- **MD06-B1 content in AM02** cannot be identified (§F item 5). Drive revision history was not retrieved.
- **D01–D04:** the Google Doc versions were not compared with the repository copies.
- **Tests and checks:** no test, simulation, generation or model execution was run. Repository confirmations in this report come from source inspection at `4c58351`. AM-reported results (2,882 passed, 41/0 oracle comparison, 333 rescored) were not rerun.
- **External identifiers:** the candidate Qwen3 revisions, licenses and file hashes were not verified, because no network access was used.
- **Deferred implementation checks:** the MET06 additive identity and the exact denominators of the supporting metrics are open AM02 checks.
- **Not independent review:** this reconciliation is documentary. Statuses such as ALIGNED and "already specified" mean consistent with the AM text and the inspected code. They are not independent validation, and no readiness item is closed.

---

## Compliance

- **Changes:** no source code, configuration, dependency, model, dataset, sandbox profile, approval record, sharing permission or remote repository was modified. Nothing was installed, downloaded, generated, executed or committed.
- **Access:** Google Drive was used read-only (metadata and content reads of the four supplied documents). Repository access was read-only (`git`, `grep`, `sed`, `ls`).
- **Files:** the only file created is this report, `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md`, written at the researcher's stated preference for Markdown reports. It is untracked and uncommitted, alongside the earlier untracked P4.6-A report. HEAD remains `4c58351`.

P4.6-A-R1 is complete for researcher review. No further work has started.
