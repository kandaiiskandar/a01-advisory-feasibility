# P4.6-C0.2 — Researcher Decision Record: DEC-02 (Core, Supporting and Conditional Research Hypotheses)

| Field | Value |
|---|---|
| Decision | DEC-02: designation of H1–H6 for research planning and the controls required for H2 |
| Status | **APPROVED WITH REFINEMENTS by the researcher** (2026-12-17) |
| Brief | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` §7 (SHA-256 `9da6ce1d6f0200dc13627bdff3962f27c6b9b56284ec55a72235faede2596e3e`) |
| Alternative selected | A (D04-label designation, with a separate H2 control set), for research planning |
| Related decisions | DEC-04 (`P4_6_C0_2_DEC_04_DECISION_RECORD.md`, SHA-256 `0e650160b5692c5f332e91abf0f3167e276d919d83b978732edf91755a6cba0e`); DEC-01 (`P4_6_C0_2_DEC_01_DECISION_RECORD.md`, SHA-256 `ca896ef4b7b5b2095fa921c8b72b108c285e7e9ef08ee0c2713b0732de473039`) |
| Recorded by | Claude Code (research software engineer), from the researcher's written decision |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |

This record preserves the researcher's decision verbatim (§1). §§2–4 are explanatory annotations and do not add to, narrow or reinterpret the decision. If they conflict, §1 governs.

**Unchanged by this record:**
- D04 §12 hypothesis definitions, D04 §15, other normative specifications, registered sources and earlier reports.
- The decision register. A register entry needs separate authorization.

---

## 1. Researcher decision (verbatim)

> # DEC-02 — Core, Supporting and Conditional Research Hypotheses
>
> **Decision: APPROVED WITH REFINEMENTS**
>
> I approve Alternative A for research planning, subject to the following refinements.
>
> ## 1. Hypothesis designation
>
> - H2 is the primary research hypothesis.
> - H1 is a core research contribution and a precondition for the preserving-representation claims of H2.
> - H3, H4 and H6 are secondary research hypotheses.
> - H5 is conditional and shall not be tested in the initial static study.
>
> Retain the original D04 hypothesis definitions unless explicitly amended through an approved decision.
>
> ## 2. Scope of H1
>
> H1 shall retain both components:
>
> - Property preservation under the applicable formal obligations.
> - Structural complexity reduction under explicitly defined and approved complexity measures.
>
> Successful preservation does not by itself establish structural complexity reduction.
>
> The preservation obligations, complexity measures, evaluation scope and acceptance requirements shall be specified in their responsible C0 subphases.
>
> ## 3. Scope of H2
>
> H2 shall investigate computational sufficiency and meaningful resource-cost improvement under explicitly defined, matched requirements.
>
> Any least-cost or smallest-sufficient-configuration claim must be bounded by the declared configuration space, evaluated population and approved measurement protocol.
>
> Do not interpret the least-cost tested configuration as a globally optimal configuration.
>
> All H2 claims must respect the synthetic contract-relative boundaries approved in DEC-01.
>
> ## 4. Required experimental controls
>
> The designation of a hypothesis as secondary shall not remove experimental controls necessary to establish or interpret the primary H2 claims.
>
> Retain the following requirements:
>
> - Matched T0/T1 comparison conditions.
> - A competent deterministic comparator, including B0-F as a candidate to be specified in C0.4.
> - Applicable masking, static abstraction and routing comparator requirements established by D04.
> - Common evidence, evaluation and resource-measurement protocols where applicable.
> - Explicit identification of intentional treatment differences and controlled experimental factors.
>
> Any modification, exclusion or deferral of a normative comparator requirement must be justified and explicitly approved.
>
> ## 5. Secondary hypotheses
>
> H3 shall investigate the explanatory relationship between structural complexity and performance. Predictive or associational evidence shall not automatically be interpreted as establishing causation.
>
> H4 shall support attribution through appropriate matched controls and isolation of treatment differences.
>
> H6 shall investigate the contribution and necessity of language-model participation without assuming that a language model is inherently required.
>
> A finding that a competent deterministic or hybrid approach performs equally well or better shall be reported and treated as a scientifically meaningful outcome.
>
> LM-INTENT shall remain a candidate comparator. Its implementation priority and necessity shall be determined from the governing comparator requirements and intended scientific claims in C0.4 and C0.6.
>
> ## 6. Conditional adaptive investigation
>
> H5 and D07/SPATA shall remain conditional on the findings of the initial static study and separately approved continuation criteria.
>
> No adaptive implementation or experiment is authorized by this decision.
>
> ## 7. Deferred methodological decisions
>
> This decision approves the research-planning designation only.
>
> It does not approve:
>
> - The final confirmatory hypothesis or claim family.
> - The definitive comparator matrix.
> - Model selections or configuration counts.
> - Complexity measures or numerical acceptance thresholds.
> - Resource objectives or sufficiency thresholds.
> - Statistical methods, margins, multiplicity procedures or sample sizes.
>
> These decisions remain open in their responsible C0 subphases.
>
> ## 8. Approval boundary
>
> Record DEC-02 as approved with these refinements in a separate decision record.
>
> Preserve existing normative documents and original hypothesis definitions.
>
> Do not modify specifications, implement comparators, execute experiments, close readiness items or authorize subsequent phases.
>
> All other decisions and existing NO-GO restrictions remain unchanged.
>
> Stop after recording DEC-02 and wait for separate researcher authorization.

---

## 2. Refinements relative to the proposed wording (brief §7.12)

The approved text in §1 supersedes the proposed wording in §7.12 of the brief wherever the two differ. The differences:

| # | Topic | Proposed in brief §7.12 | Approved (§1) |
|---|---|---|---|
| RF-01 | H1 designation and scope | "core precondition and formal claim, assessed by exact preservation audit" | H1 is a **core research contribution** and a precondition for H2's preserving-representation claims. It **keeps both components**, preservation and structural complexity reduction under approved measures. Preservation alone does not establish reduction. (§1.1–1.2) |
| RF-02 | H2 scope | Not stated beyond "primary" | Computational sufficiency and meaningful resource-cost improvement under matched requirements. Least-cost claims are **bounded by the declared configuration space, evaluated population and measurement protocol**, and are **not globally optimal**. DEC-01 boundaries apply. (§1.3) |
| RF-03 | Deterministic comparator | "the M0 deterministic comparator (frozen B0-F, to be specified in C0.4)" | "A **competent** deterministic comparator, including B0-F **as a candidate** to be specified in C0.4" (§1.4) |
| RF-04 | Other D04 comparators | Not in the proposed control set (cited in brief §7.3 only) | **Masking, static abstraction and routing comparator requirements established by D04** are retained where applicable (§1.4) |
| RF-05 | Treatment differences | Not stated | **Explicit identification** of intentional treatment differences and controlled factors. Any modification, exclusion or deferral of a normative comparator requirement **must be justified and explicitly approved**. (§1.4) |
| RF-06 | LM-INTENT | "required only for confirmatory claims that are separately approved in C0.6" | A **candidate comparator**, with priority and necessity determined from **the governing comparator requirements and intended scientific claims in C0.4 and C0.6** (§1.5) |
| RF-07 | Secondary hypotheses | Designation only | H3: association is not causation. H4: attribution via matched controls. H6: no assumption that an LM is required. Competent deterministic or hybrid parity or superiority is a **scientifically meaningful outcome**. (§1.5) |
| RF-08 | H5 and D07/SPATA | "conditional and not tested in the initial static study" | Also conditional on **separately approved continuation criteria**; no adaptive implementation or experiment authorized (§1.6) |
| RF-09 | Deferred items | Confirmatory family left to C0.6 | Six enumerated deferrals: claim family, comparator matrix, models and configuration counts, complexity measures and thresholds, resource objectives and sufficiency thresholds, statistical methods (§1.7) |

## 3. Effect on other briefs and downstream items (annotation only; nothing decided)

| Item | Bearing of DEC-02 |
|---|---|
| COR-03 (decision-preparation report §3.2) | Consistent. B0-F is now a candidate within a required H2 control. DEC-26 (B0-F identity and freeze set) stays open in C0.4, where its Pass 3 "S" core designation should be revisited. |
| D04 masking, static abstraction and routing comparators (RF-04) | The decision-preparation report did not list these as separate C0.4 decisions. Their specification needs to be identified within the C0.4 scope. That identification is not performed here. |
| H1 complexity measures (RF-01) | Approved complexity measures are a prerequisite for the H1 reduction component. The responsible C0 subphase is not yet assigned. |
| DEC-27–DEC-30 (LM-INTENT, T3 scope) | Stay open. Priority is determined in C0.4/C0.6 per RF-06. |
| DEC-05 brief §9.7, RD-12 | The proposed RM wording ("if required by the approved claims (DEC-02)") is narrower than RF-06, which also cites governing comparator requirements. If RD-12 is re-confirmed, the researcher may wish to align its wording with RF-06. |
| DEC-05 brief §9.7, RD-13 | "Inclusion of B0-F follows from DEC-02" should read in light of RF-03: B0-F is a candidate competent deterministic comparator. The matrix stays a C0.4 decision. |
| DEC-03 (notation, including "H0/H1") | Now reviewable; not resolved |
| DEC-07 brief | No direct bearing. RF-02's "evaluated population" bound will include the partition scope DEC-07 decides. |
| DEC-61, DEC-64, DEC-65, DEC-68 | Stay open in C0.6 (RF-09) |

## 4. Status after this record

| Item | Status |
|---|---|
| DEC-04 | APPROVED WITH REFINEMENTS |
| DEC-01 | APPROVED WITH REFINEMENTS |
| DEC-02 | APPROVED WITH REFINEMENTS (§1) |
| DEC-07, DEC-05 | Not decided; awaiting individual researcher review |
| Other C0.2 decisions | Not started |
| Readiness items | None closed |
| Comparator implementation, generation, model execution, inference, claims beyond the DEC-01 boundaries, adaptive work, C0.3 | NO-GO (unchanged) |
