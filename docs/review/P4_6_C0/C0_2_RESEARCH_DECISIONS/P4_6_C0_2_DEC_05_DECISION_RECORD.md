# P4.6-C0.2 — Researcher Decision Record: DEC-05 (Individual RD-01–RD-16 Planning Decisions)

| Field | Value |
|---|---|
| Decision | DEC-05: individual planning dispositions for P4.6 RD-01–RD-16 |
| Status | **APPROVED WITH INDIVIDUAL DISPOSITIONS by the researcher** (2026-12-17) |
| Nature | Fresh researcher decisions based on the recovered wording and current evidence. **Not** a ratification of the unrecovered historical planning-approval message. |
| Brief | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` §9 (SHA-256 `9da6ce1d6f0200dc13627bdff3962f27c6b9b56284ec55a72235faede2596e3e`) |
| Prior decisions applied | DEC-04 (`P4_6_C0_2_DEC_04_DECISION_RECORD.md`, `0e650160…`); DEC-01 (`P4_6_C0_2_DEC_01_DECISION_RECORD.md`, `ca896ef4…`); DEC-02 (`P4_6_C0_2_DEC_02_DECISION_RECORD.md`, `16a7f89a…`); DEC-07 (`P4_6_C0_2_DEC_07_DECISION_RECORD.md`, `17e4901c…`) |
| Recorded by | Claude Code (research software engineer), from the researcher's written decision |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |

This record preserves the researcher's decision verbatim (§1). §§2–6 are explanatory annotations and proposals: they do not add to, narrow or reinterpret the decision, and §1 governs if they conflict. The §5 gap-coverage items are proposals for researcher confirmation and resolve nothing.

**Identifier note.** "RD-nn" in this record means the P4.6 planning decisions. The P3.1 RD-01/RD-02 and DR27/DR28 identifiers are unrelated and unchanged [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:28–28]. The identifier convention is DEC-06, which remains open.

**Unchanged by this record:**
- Normative documents, the decision register, registered sources (including the B1 digest and the recovery record) and earlier reports.
- **A planning principle approved here does not approve its implementation, quantitative parameters, operational specification or scientific readiness.**

---

## 1. Researcher decision (verbatim)

> # DEC-05 — Individual RD-01–RD-16 Planning Decisions
>
> **Decision: APPROVED WITH INDIVIDUAL DISPOSITIONS**
>
> Having approved DEC-04, DEC-01, DEC-02 and DEC-07, I now provide the following individual decisions for RD-01–RD-16.
>
> These are fresh researcher decisions based on the available recovered wording and current evidence. They do not ratify an unrecovered historical approval message.
>
> ## RD-01 — APPROVED WITH REFINEMENTS
>
> Construction-disjoint evaluation within supported scenario families is accepted as the intended primary evaluation design under DEC-07.
>
> Whole leakage components shall remain together.
>
> The formal construction definition, lineage relations, leakage rules and partition allocation remain open for C0.5.
>
> Any required substantive amendment shall follow the conditional amendment process established in DEC-07.
>
> ## RD-02 — APPROVED WITH REFINEMENTS
>
> A separately identified development pilot, excluded from primary held-out evaluation, is accepted as a planning principle.
>
> The pilot shall use non-held-out evidence and may support approved development and methodological refinement.
>
> The proposed 24–30 construction groups remain a historical planning candidate, not an approved sample size.
>
> Pilot objectives, population, allocation, size and acceptance criteria remain open for C0.5 and C0.6.
>
> ## RD-03 — APPROVED WITH REFINEMENTS
>
> Meaningful logical construction diversity shall be expanded and justified through the approved generation and lineage protocol.
>
> The existing maximum of twelve leakage components and the historical 60-group Design A target do not establish statistical independence, population validity or adequate sample size.
>
> No final construction count is approved.
>
> ## RD-04 — APPROVED WITH REFINEMENTS
>
> S01–S12, applicable approved scenario variations and meaningful complexity variation are retained as the initial population-planning basis.
>
> English and Malay coverage shall be considered in the population design and linguistic evaluation.
>
> The proposed 50:50 language ratio, mixed-language supplementation and unresolved scenario variants, including S09a/b, remain candidates for C0.5.
>
> No final language allocation or scenario distribution is approved.
>
> ## RD-05 — APPROVED AS A PLANNING PRINCIPLE
>
> Maintain explicit separation between the common simulated environmental and decision-time semantics and actual measured execution and delivery timing.
>
> Preserve comparable simulated conditions across treatments under the approved experimental protocol.
>
> The operational timing rules, simulated offsets and measurement boundaries remain open for their responsible subphases.
>
> ## RD-06 — DEFERRED
>
> Retain Qwen3 0.6B, 1.7B, 4B and 8B as recovered model candidates only.
>
> No checkpoint, model family, parameter band, backend or model acquisition is approved.
>
> Model selection remains subject to the C0.4 decisions and separately authorized feasibility characterization.
>
> ## RD-07 — DEFERRED
>
> Retain the recovered quantization, decoding, thinking-mode, context-length, output-length and stopping settings as candidates only.
>
> No inference configuration is frozen.
>
> Preserve transparent accounting of malformed outputs, retries, repairs, failures and timeouts.
>
> No silent correction or exclusion of failed outputs is permitted.
>
> Final execution settings and any explicitly defined retry or repair policy require separate approval in C0.4 and applicable evaluation decisions in C0.6.
>
> ## RD-08 — APPROVED AS A PLANNING PRINCIPLE
>
> Require versioned and content-bound dependencies, trusted input verification, execution preflight checks, run identity and resume integrity.
>
> The exact schemas, mechanisms and acceptance criteria remain to be specified in C0.3 and other applicable subphases.
>
> ## RD-09 — APPROVED WITH REFINEMENTS
>
> Where warm execution sessions are used, require documented session identity, request-state reset, execution order and appropriate evidence of reset behaviour.
>
> Warm execution is not approved as the mandatory experimental condition.
>
> Cold and warm execution requirements, scheduling, session structure, repetitions and characterization procedures remain open.
>
> Session observations shall not automatically be treated as statistically independent.
>
> ## RD-10 — APPROVED AS A PLANNING PRINCIPLE
>
> Preserve full isolation of the public execution pipeline from protected evaluation information.
>
> Protected reference answers, evaluation labels and evaluation-only diagnostics shall not be accessible to deployable comparator or solver paths.
>
> B0-ORACLE-INTENT and other privileged diagnostics shall remain separately identified and shall not be presented as deployable performance.
>
> ## RD-11 — APPROVED AS A PLANNING PRINCIPLE
>
> Evidence-dependent quality, utility, reliability, resource and feasibility thresholds shall remain open until justified through the applicable methodological and engineering evidence.
>
> Threshold selection shall not use held-out evaluation outcomes.
>
> No numerical threshold or acceptance rule is approved.
>
> ## RD-12 — APPROVED WITH REFINEMENTS
>
> Retain LM-INTENT as a candidate comparator in which the language model is restricted to the OP06 interpretation role, with the remaining operations assigned to deterministic components under the proposed architecture.
>
> This is a candidate planning design, not a frozen responsibility allocation or interface.
>
> Its necessity and priority shall follow the governing comparator requirements and intended scientific claims established under DEC-02.
>
> Protected B0-ORACLE-INTENT diagnostics shall remain separate.
>
> The exact operation mapping, interfaces, execution behaviour, comparator requirements and evaluation protocol remain open in C0.4 and C0.6.
>
> ## RD-13 — DEFERRED
>
> Retain the proposed 20 LM configurations plus B0-F as a historical candidate configuration matrix only.
>
> The final matrix shall follow the approved treatments, normative comparator requirements, model feasibility and evaluation protocol.
>
> B0-F remains a candidate competent deterministic comparator under DEC-02.
>
> No configuration count, checkpoint or comparator matrix is approved.
>
> ## RD-14 — APPROVED AS AN OPTIONAL PLANNING INVESTIGATION
>
> Retain the separate C1 counterfactual-binding investigation as a candidate supporting study.
>
> It shall not automatically become a prerequisite for the core H1 and H2 studies.
>
> Its necessity, invocation policy, eligibility, configuration and evaluation requirements remain open for separate consideration.
>
> No counterfactual experiment is authorized.
>
> ## RD-15 — APPROVED WITH REFINEMENTS
>
> A neutral descriptive evaluation and statistical infrastructure is accepted as a planning principle.
>
> Final inferential methodology shall remain subject to approved estimands, endpoint definitions, dependence assumptions, methodological validation and applicable independent review.
>
> Historical P4.5-C evidence and AM02 proposals shall retain their original evidence and authority classifications.
>
> Recovery or reconstruction of P4.5-C is not the exclusive route to statistical-method validation.
>
> A separately approved new validation study remains an available alternative.
>
> No B5/STAT implementation, inferential method or validation experiment is authorized.
>
> ## RD-16 — APPROVED WITH REFINEMENTS
>
> Targeted artifact recovery shall follow DEC-04.
>
> Recovery may be proposed where necessary for historical reproduction, material provenance requirements or reliance on evidence that cannot adequately be replaced.
>
> Otherwise, missing details may be addressed through freshly approved specifications or separately authorized validation studies.
>
> No external recovery is authorized.
>
> ## Additional scope-tracking requirements
>
> Retain the following unresolved requirements identified during DEC-02 recording:
>
> 1. Explicit specification and decision coverage for masking, static abstraction and routing comparators.
> 2. Definition, operationalization and evaluation of H1 structural complexity measures.
> 3. Alignment of all downstream comparator and configuration decisions with DEC-02.
>
> Prepare appropriate subphase assignments and decision coverage for these gaps. Do not resolve them under DEC-05.
>
> ## Recording and approval boundaries
>
> Record all sixteen individual dispositions in a separate DEC-05 researcher decision record.
>
> For each RD, preserve:
>
> - Original recovered wording and provenance.
> - Individual approved or deferred disposition.
> - Governing refinements.
> - Applicable prior researcher decisions.
> - Outstanding downstream requirements.
>
> The approval of a planning principle does not approve its implementation, quantitative parameters, operational specification or scientific readiness.
>
> Do not modify normative documents, existing reports or registered sources.
>
> Do not generate datasets, acquire or execute models, implement experimental infrastructure, perform statistical analysis, close readiness items, stage, commit or push changes.
>
> All existing NO-GO restrictions remain in effect.
>
> Report the decision record path, SHA-256 hash, individual disposition counts and repository integrity checks.
>
> Stop after recording DEC-05. Do not proceed to the remaining C0.2 decisions or C0.3 without separate researcher authorization.

---

## 2. Per-RD record: recovered wording and provenance

**Columns:**
- **Recovered wording:** the condensed B1 digest text, quoted exactly. The original normative wording is **not recovered** for any RD [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9].
- **Recovery summary:** a retrieved-summary paraphrase, "not original exact wording" [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–6].
- **P2-A alignment:** the classification from the C0.1 inspection [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:439–462].

| RD | Recovered wording (B1 digest, verbatim) | Digest locator | Recovery-record summary | P2-A alignment |
|---|---|---|---|---|
| RD-01 | "Construction-disjoint evaluation within scenario families; whole leakage components; D04 amendment required." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:13–13] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:11–11] | Partially aligned with A001; CONFLICTING with D04 text [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:445–445] |
| RD-02 | "Separate A01-SYN-PILOT, 24–30 construction groups as planning target, excluded from primary evaluation." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:14–14] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:12–12] | PROPOSED_EXTENSION; conflicts with Design A allocation (MCB23) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:446–446] |
| RD-03 | "Expand logical construction diversity; historical 12 groups and 60-group Design A target are not final sample-size evidence." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:15–15] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:13–13] | ALIGNED with A005 finding [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:447–447] |
| RD-04 | "Preserve S01–S12, S02a/b, S03a/b, S09a/b and CPLX; target 50% English and 50% Malay; mixed language supplementary." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:16–16] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:14–14] | PROPOSED_EXTENSION (ratio is new) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:448–448] |
| RD-05 | "Common simulated clock and distinct measured delivery clock; recover PILOT-DEP and simulated offset." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:17–17] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:15–15] | ALIGNED with A008 [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:449–449] |
| RD-06 | "Qwen3 M1 0.6B, M2 1.7B, M3 4B, M4 8B." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:18–18] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:16–16] | PROPOSED_EXTENSION; M3 4B vs "~3B" (NC-05) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:450–450] |
| RD-07 | "Candidate 4-bit affine group-64, greedy, thinking disabled, 512 new tokens, 32768 context; no automatic repair or retry. Timeout and stop conditions pending." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:19–19] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:17–17] | PROPOSED_EXTENSION [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:451–451] |
| RD-08 | "Versioned and content-bound dependencies, preflight and resume integrity." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:20–20] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:18–18] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:452–452] |
| RD-09 | "Warm sessions with request-state reset and session evidence; no assumption of independence." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:21–21] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:19–19] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:453–453] |
| RD-10 | "Full public-pipeline isolation from protected evaluation." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:22–22] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:20–20] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:454–454] |
| RD-11 | "Defer evidence-dependent thresholds." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:23–23] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:21–21] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:455–455] |
| RD-12 | "LM-INTENT: LM only OP06; OP01–05 and OP07–11 deterministic/common. Protected B0-ORACLE-INTENT separate." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:24–24] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:22–22] | PROPOSED_EXTENSION [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:456–456] |
| RD-13 | "Prioritize 20 LM configurations plus B0-F; endpoint applicability not necessarily identical." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:25–25] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:23–23] | PROPOSED_EXTENSION [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:457–457] |
| RD-14 | "Separate C1 counterfactual investigation; exact protocol unresolved." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:26–26] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:24–24] | ALIGNED (as separation) [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:458–458] |
| RD-15 | "Neutral descriptive infrastructure; final inference deferred pending P4.5-C, AM02 §14 and independent review." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:27–27] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:25–25] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:459–459] |
| RD-16 | "Targeted recovery of original normative sources." | [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:28–28] | [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:26–26] | ALIGNED [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P2_A_NORMATIVE_INSPECTION.md:460–460] |

**Provenance (common to all RDs):**
- B1 digest status: "RD-01–RD-16 approved for planning only. Original normative wording and formal amendments remain unreconciled" [docs/research/external_sources/P4_6_C0_R1/R1_B/design/P4_6_B1_DIGEST.md:9–9].
- Recovery record: "RECOVERED_SUMMARY; original message text NOT RECOVERED. Not a new approval" [docs/research/external_sources/P4_6_C0_R1/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md:3–3].
- Under DEC-04 the digest is a Tier 3 design proposal: citable for provenance, never the sole normative authority. The normative authority for each disposition below is the researcher's DEC-05 decision (§1).

## 3. Per-RD record: disposition, governing refinements, prior decisions and downstream requirements

"Governing refinements" summarizes §1, which governs. "Downstream" lists the Pass 3 decisions that remain open and their subphase [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:754–760]. None is resolved by DEC-05.

| RD | Disposition | Governing refinements (summary of §1) | Prior decisions applied | Outstanding downstream requirements |
|---|---|---|---|---|
| RD-01 | APPROVED WITH REFINEMENTS | Intended primary design under DEC-07; whole leakage components together. Construction definition, lineage, leakage rules and allocation open. Substantive amendment only via the DEC-07 conditional process. | DEC-07 (§§1.1–1.3, 1.6); DEC-04 | C0.5: DEC-42 construction and signature; DEC-43 TG semantics; DEC-44 lineage edges; DEC-45 allocation; DEC-47 counting unit. Readiness PART and TPL-GRP open. |
| RD-02 | APPROVED WITH REFINEMENTS | Separately identified development pilot, excluded from primary held-out evaluation, on non-held-out evidence. 24–30 groups is a historical candidate, not a sample size. Objectives, population, allocation, size and acceptance open. | DEC-07 §1.3; DEC-04 | C0.5: DEC-46 pilot design; DEC-45 allocation. C0.6: pilot acceptance criteria. Cycle CY-2 (decision-preparation report §11.3). |
| RD-03 | APPROVED WITH REFINEMENTS | Diversity expanded and justified through the approved generation and lineage protocol. The twelve-component maximum and the 60-group Design A target establish neither independence, population validity nor sample adequacy. No construction count approved. | DEC-07 §§1.2, 1.5 | C0.5: DEC-42, DEC-44, DEC-47. C0.6: DEC-60 estimand weighting, DEC-61 methods (statistical unit and dependence). |
| RD-04 | APPROVED WITH REFINEMENTS | S01–S12, applicable approved variations and complexity variation are the initial planning basis. EN/MS coverage considered. 50:50 ratio, mixed language and S09a/b remain candidates. No allocation or distribution approved. | DEC-07; DEC-04 (AM04 S09 proposals Tier 2) | C0.5: DEC-48 language composition; DEC-49 language unit, mixed role, translation lineage; DEC-65 complexity design |
| RD-05 | APPROVED AS A PLANNING PRINCIPLE | Separate simulated environmental and decision-time semantics from measured execution and delivery timing. Comparable simulated conditions across treatments. Timing rules, offsets and boundaries open. | DEC-02 §1.4 (matched conditions) | C0.3/C0.5: DEC-54 offset semantics and PILOT-DEP. C0.4/C0.6: DEC-66 measurement boundaries; DEC-59 failure-aware latency. |
| RD-06 | DEFERRED | Qwen3 0.6B/1.7B/4B/8B are recovered candidates only. No checkpoint, family, band, backend or acquisition approved. Selection follows C0.4 and separately authorized feasibility characterization. | DEC-02 §1.7; DEC-04 | C0.4: DEC-33 model selection and band mapping; DEC-34 artifact registration; DEC-36 backend and dependency policy. Cycle CY-1. |
| RD-07 | DEFERRED | Recovered inference settings are candidates only; nothing frozen. Transparent accounting of malformed outputs, retries, repairs, failures and timeouts. **No silent correction or exclusion.** Any retry or repair policy needs explicit approval. | DEC-02 §1.7; DEC-01 (claim boundaries) | C0.4: DEC-37 inference settings; DEC-38 context and truncation; DEC-28 malformed-outcome mapping. C0.6: DEC-63 repetition policy; failure handling in endpoints (DEC-56, DEC-58). |
| RD-08 | APPROVED AS A PLANNING PRINCIPLE | Versioned, content-bound dependencies; trusted input verification; preflight; run identity; resume integrity. Schemas, mechanisms and acceptance open. | DEC-04 | C0.3: DEC-13 run-record successor; DEC-15 trusted hash source; DEC-16 canonicalization; DEC-17 manifest typing; DEC-18 torn-record policy; DEC-24 generation manifest |
| RD-09 | APPROVED WITH REFINEMENTS | Where warm sessions are used: session identity, request-state reset, order and reset evidence. **Warm execution not mandatory.** Cold/warm requirements, scheduling, session structure, repetitions and characterization open. Session observations not automatically independent. | DEC-07 §1.5 (dependence distinguishable) | C0.3: DEC-14 reset and session evidence; DEC-19 identity fields; DEC-20 scheduling. C0.4: DEC-39 `start_kind`. C0.6: DEC-63. |
| RD-10 | APPROVED AS A PLANNING PRINCIPLE | Full public-pipeline isolation from protected evaluation information. Protected references, labels and evaluation-only diagnostics inaccessible to deployable paths. B0-ORACLE-INTENT and privileged diagnostics separately identified, never presented as deployable performance. | DEC-01 §1.4; DEC-02 | C0.3: DEC-12 binding architecture; DEC-23 isolation scope. C0.4/C0.5: DEC-50 B0 exposure control. |
| RD-11 | APPROVED AS A PLANNING PRINCIPLE | Evidence-dependent thresholds open until justified. **No held-out outcomes in threshold selection.** No threshold or acceptance rule approved. | DEC-01 §1.5; DEC-02 §1.7; DEC-07 §1.3 | C0.6: DEC-68 thresholds; DEC-57 endpoint mapping; DEC-67 resource objective. Cycle CY-2. |
| RD-12 | APPROVED WITH REFINEMENTS | LM-INTENT is a candidate comparator: LM restricted to OP06, the rest deterministic, under the proposed architecture. Not a frozen allocation or interface. Necessity and priority follow DEC-02. B0-ORACLE-INTENT separate. Mapping, interfaces, behaviour, requirements and protocol open. | DEC-02 §§1.4–1.5; RD-10 | C0.4: DEC-27 interpretation schema; DEC-28 outcome mapping; DEC-29 third source; DEC-30 T3 scope and LM-INTENT status. C0.6: claim family. GAP-C02-03. |
| RD-13 | DEFERRED | 20 LM configurations plus B0-F is a historical candidate matrix only. The final matrix follows approved treatments, normative comparator requirements, model feasibility and protocol. B0-F is a candidate competent deterministic comparator. No count, checkpoint or matrix approved. | DEC-02 §1.4 | C0.4: DEC-40 configuration framing; DEC-26 B0-F identity; DEC-33. GAP-C02-01, GAP-C02-03. |
| RD-14 | APPROVED AS AN OPTIONAL PLANNING INVESTIGATION | C1 counterfactual-binding study is a candidate supporting study, not a prerequisite for H1/H2. Necessity, invocation, eligibility, configuration and evaluation open. No experiment authorized. | DEC-02 (secondary/supporting distinction) | C0.6: DEC-71 C1 study design (deferrable) |
| RD-15 | APPROVED WITH REFINEMENTS | Neutral descriptive evaluation and statistical infrastructure is a planning principle. Inference subject to approved estimands, endpoints, dependence assumptions, validation and independent review. P4.5-C and AM02 keep their classifications. P4.5-C recovery is not the exclusive validation route; a new validation study is available. No B5/STAT implementation, method or validation experiment authorized. | DEC-04 (Tiers 2 and 4); DEC-01 §1.3; DEC-07 §1.5 | C0.6: DEC-60, DEC-61, DEC-62 (P4.5-C route), DEC-63. Cycle CY-3. |
| RD-16 | APPROVED WITH REFINEMENTS | Recovery follows DEC-04: proposed only for historical reproduction, material provenance or irreplaceable evidence; otherwise fresh specifications or authorized validation studies. No recovery authorized. | DEC-04 | Pass 3 recovery list R-01–R-14 as refined by COR-05; DEC-62; DEC-11 (archiving, optional) |

## 4. Disposition counts

| Disposition | Count | RDs |
|---|---|---|
| APPROVED WITH REFINEMENTS | 8 | RD-01, RD-02, RD-03, RD-04, RD-09, RD-12, RD-15, RD-16 |
| APPROVED AS A PLANNING PRINCIPLE | 4 | RD-05, RD-08, RD-10, RD-11 |
| APPROVED AS AN OPTIONAL PLANNING INVESTIGATION | 1 | RD-14 |
| DEFERRED | 3 | RD-06, RD-07, RD-13 |
| REJECTED | 0 | — |
| **Total** | **16** | 13 approved in some form; 3 deferred |

**Comparison with the brief's proposed dispositions** (brief §9.7: R 8, RM 5, D 3):
- All three proposed deferrals were adopted (RD-06, RD-07, RD-13).
- All five proposed modifications were approved with refinements (RD-01, RD-02, RD-04, RD-12, RD-16).
- Of the eight proposed as-worded re-confirmations:
  - four were approved as planning principles (RD-05, RD-08, RD-10, RD-11);
  - three were approved with refinements (RD-03, RD-09, RD-15);
  - one was approved as an optional planning investigation (RD-14).

## 5. Scope-tracking gaps: proposed subphase assignments and decision coverage (not resolved)

The researcher asked for subphase assignments and decision coverage to be prepared without resolving the gaps.
- **Tracking IDs** GAP-C02-01 to GAP-C02-03 are introduced here.
- **Candidate decision IDs** DEC-72 to DEC-74 continue the Pass 3 namespace (DEC-01 to DEC-71). They are proposed only: not registered, and subject to the researcher's confirmation.

**Subphase names used below** are those of the Pass 3 roadmap [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:754–760]:
- C0.3 common contracts;
- C0.4 computational treatments;
- C0.5 generator and populations;
- C0.6 endpoints and statistics;
- C0.7 freeze and review.

### GAP-C02-01: masking, static abstraction and routing comparators

**Normative basis.** D04 §15 requires that any advantage "survive strong deterministic, masking, static abstraction and routing comparators" [docs/research/D04_FORMAL_SPECIFICATION.md:181–181]. DEC-02 §4 retains these requirements "where applicable".

**Related evidence:**
- D04 defines T2 as "T1 plus contextual admissible-set masking" and T3 as "T2 plus verified deterministic delegation or established property-preserving abstraction". It notes that "a separate semantic parser control may be needed" [docs/research/D04_FORMAL_SPECIFICATION.md:99–99].
- D04's baseline protocol row reads "B0–B3 first, established abstraction, matched verifier; later routing", with status "Proposed; implement" [docs/research/D04_FORMAL_SPECIFICATION.md:177–177].
- An existing representation module `t2_masked` is specified in D05 Pass 3 [docs/research/D05_PASS_3_IMPLEMENTATION.md:19–19].
- Pass 3 DEC-30 asks about "T3 scope vs D04 'or abstraction'". No Pass 3 decision covers routing, or covers masking and static abstraction as *comparators* as opposed to treatments.

**Open questions (not resolved):**
- (a) Do the T2/T3 treatments satisfy the masking and static-abstraction comparator requirements, or are separate comparators required?
- (b) What is a "strong" comparator in each case?
- (c) Does a routing comparator apply to the initial static study, given D04's "later routing"? Under DEC-02 §4, any modification, exclusion or deferral needs justification and explicit approval.
- (d) Is a semantic-parser control needed?

**Proposed coverage:**

| Item | Proposal |
|---|---|
| Candidate decision | DEC-72: "Masking, static abstraction and routing comparator coverage: identity, applicability to the initial static study, relation to T2/T3, strength criteria" |
| Subphase | Primary C0.4, with dependency on DEC-30. Claim-family linkage in C0.6 (DEC-61). |
| Core status (Pass 3 scheme) | B, since it is a normative H2 control under DEC-02 §4 |
| Blocker tiers (RCL-C02-04) | SF, HO, CI and SC; partial for II (which comparators to build) |

### GAP-C02-02: H1 structural complexity measures

**Normative basis.** H1 requires that F "reduces at least one prespecified residual complexity dimension" [docs/research/D04_FORMAL_SPECIFICATION.md:143–143]. D04 defines K_F = (n_e, n_a, n_o, d, b, c, l), requires counting rules to be fixed before evaluation, and requires reporting of the full vector [docs/research/D04_FORMAL_SPECIFICATION.md:97–97]. DEC-02 §2 retains the reduction component and requires approved measures.

**Related Pass 3 decisions:** DEC-64 (K_F operational definitions sufficient for H3; C0.6; D) and DEC-65 (complexity design; C0.5/C0.6; D). Both are framed for H3 and classed as deferrable [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:548–549]. Under DEC-02 they also bear on the core H1 claim.

**Open questions (not resolved):**
- (a) Operational counting rules for each K_F component, including the branching-measure choice and the declared tokenizer for l.
- (b) Which dimension or dimensions are prespecified for H1.
- (c) The H1 acceptance requirement and evaluation scope.
- (d) Whether DEC-64 should be re-tiered from D because of its H1 dependence.

**Proposed coverage:**

| Item | Proposal |
|---|---|
| Candidate decision | DEC-73: "H1 structural complexity measures: K_F counting rules, prespecified H1 dimension(s), tokenizer declaration, acceptance requirement and scope" |
| Subphase | C0.4 for representation-level counting rules, which the transforms produce. C0.6 for the H1 acceptance requirement. Coordinate with DEC-64 and DEC-65. |
| Core status (Pass 3 scheme) | B (core H1 contribution under DEC-02 §§1–2) |
| Blocker tiers (RCL-C02-04) | SF, HO and SC for H1. Counting-rule implementation is II once specified. |

### GAP-C02-03: alignment of downstream comparator and configuration decisions with DEC-02

**Decisions requiring alignment:**
- DEC-26 (B0-F identity): Pass 3 classed it "S". It is now a candidate competent deterministic comparator within a required H2 control (COR-03).
- DEC-27 to DEC-30 (LM-INTENT and T3 scope).
- DEC-32 (B0+).
- DEC-33 (models; RD-06).
- DEC-37 (inference; RD-07).
- DEC-40 (configuration framing; RD-13).
- DEC-61 (claim family).
- DEC-72 and DEC-73 if confirmed.

**Proposed coverage:**

| Item | Proposal |
|---|---|
| Candidate decision | DEC-74: "Comparator and configuration alignment review against DEC-02 §§1.4–1.5", implemented as an entry checklist for C0.4 preparation and a verification item in the C0.7 freeze review (DEC-69) |
| Additional proposal | When C0.4 is prepared, revisit DEC-26's Pass 3 core status (S → B) |
| Core status (Pass 3 scheme) | B (governance control) |
| Blocker tier (RCL-C02-04) | SF |

## 6. Effects and corrections (annotation only; nothing decided)

**Effects on remaining decisions:**
- **DEC-06** (RD identifier convention) is now reviewable but not resolved.
- **Remaining C0.2 scope** (unchanged):
  - DEC-03, DEC-06, DEC-08, DEC-09, DEC-10, DEC-11 and DEC-70;
  - re-tiering of the remaining "B" decisions (COR-04);
  - cycle-breaking authorizations CY-1 to CY-3;
  - confirmation of the proposed GAP-C02-01 to GAP-C02-03 coverage (§5).

**Correction to the decision-preparation report §10.10** (the report is not modified). It labelled DEC-60 "statistical unit". In Pass 3, DEC-60 is "Primary estimand weighting" [docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P3_CONSOLIDATION_REPORT.md:544–544]. The statistical unit and dependence assumptions fall under DEC-61 (statistical methods), DEC-19 (identity fields) and DEC-60 together. This record uses the Pass 3 labels.

## 7. Status after this record

| Item | Status |
|---|---|
| DEC-04, DEC-01, DEC-02, DEC-07 | APPROVED WITH REFINEMENTS |
| DEC-05 | APPROVED WITH INDIVIDUAL DISPOSITIONS (13 approved in some form, 3 deferred, 0 rejected) |
| GAP-C02-01 to GAP-C02-03; candidate DEC-72 to DEC-74 | Proposed coverage; awaiting researcher confirmation |
| Remaining C0.2 decisions | Not started |
| Readiness items | None closed |
| Dataset generation, model acquisition or execution, infrastructure implementation, statistical analysis, recovery, C0.3 | NO-GO (unchanged) |
