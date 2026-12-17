# P4.6-C0.2 — Researcher Decision Record: DEC-07 (Partition Authority and Generalization Scope)

| Field | Value |
|---|---|
| Decision | DEC-07: partition authority, D04 §11 reconciliation and intended generalization scope |
| Status | **APPROVED WITH REFINEMENTS by the researcher** (2026-12-17) |
| Brief | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` §10 (SHA-256 `9da6ce1d6f0200dc13627bdff3962f27c6b9b56284ec55a72235faede2596e3e`) |
| Alternative selected | A (confirm existing amendment chain), with the documentation clarification principle of D |
| Related decisions | DEC-04 (`P4_6_C0_2_DEC_04_DECISION_RECORD.md`, `0e650160…`); DEC-01 (`P4_6_C0_2_DEC_01_DECISION_RECORD.md`, `ca896ef4…`); DEC-02 (`P4_6_C0_2_DEC_02_DECISION_RECORD.md`, `16a7f89a…`) |
| Recorded by | Claude Code (research software engineer), from the researcher's written decision |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |

This record preserves the researcher's decision verbatim (§1). §§2–4 are explanatory annotations and do not add to, narrow or reinterpret the decision. If they conflict, §1 governs.

**Unchanged by this record:**
- D04 §11, A001, A004, `DECISION_REGISTER_AMENDMENTS.md`, other normative specifications, registered sources and earlier reports.
- No errata or clarification record is created; §1.6 does not authorize one.

---

## 1. Researcher decision (verbatim)

> # DEC-07 — Partition Authority and Generalization Scope
>
> **Decision: APPROVED WITH REFINEMENTS**
>
> I approve Alternative A, with the documentation clarification principle proposed in Alternative D.
>
> ## 1. Governing partition authority
>
> For current research planning, the governing partition requirement is D04 §11 as interpreted through the recorded approved amendment chain:
>
> - A001/DR-001.
> - DR26 and the resolution of CF01.
> - A004/DS-08.
>
> Grouped, stratified and leakage-component-disjoint partitioning is the governing approach.
>
> Broad scenario families may occur across development, calibration and held-out partitions, provided the applicable grouping and leakage constraints are satisfied.
>
> This decision confirms the governing interpretation without claiming independent verification of unrecovered historical approval messages.
>
> ## 2. Intended operationalization
>
> Construction-disjoint evaluation within supported scenario families is the intended primary evaluation design.
>
> The formal meaning of construction, template group, parent group, construction signature, lineage and leakage component remains to be operationalized and approved in C0.5.
>
> Different identifiers, textual paraphrases, language variants, reorderings or superficial parameter changes shall not automatically establish distinct constructions.
>
> Construction diversity must be justified through the approved generation and lineage protocol.
>
> ## 3. Leakage-component integrity
>
> Related cases and constructions linked by the approved grouping or leakage relations shall remain within the same partition.
>
> Partition allocation shall operate on whole leakage components under the approved leakage-control protocol.
>
> Development, calibration and held-out evaluation shall have clearly distinguished roles.
>
> The held-out partition shall not be used to guide generator development, model selection, threshold selection or other adaptive methodological choices.
>
> Where necessary, any pilot-based refinement must use separately identified non-held-out evidence.
>
> ## 4. Generalization scope
>
> The intended primary evaluation scope is performance on unseen constructions within supported scenario families.
>
> This is a target evaluation scope, not an established generalization result.
>
> Any eventual generalization claim must depend on the validity of the approved population, construction-diversity and leakage-control procedures, evaluation reference and experimental evidence.
>
> Do not extend findings automatically to unseen scenario families, arbitrary domains or real-world maritime safety.
>
> Family-disjoint transfer remains a separate optional investigation under DEC-55.
>
> ## 5. Statistical independence
>
> Construction groups and leakage components shall not automatically be treated as statistically independent units.
>
> Construction-level dependence, shared family or evidence dependence, repetitions and execution-session dependence must remain distinguishable.
>
> The existing maximum of twelve leakage components shall not be interpreted as twelve confirmed independent observations.
>
> The statistical unit, dependence assumptions and inferential methods remain open for C0.6.
>
> ## 6. Normative reconciliation and documentation
>
> No new D04-level partition amendment is approved at this stage.
>
> C0.5 shall determine whether the proposed operational definition of construction and the resulting partition protocol are consistent with A001 and A004.
>
> If a substantive departure is required, prepare a proposed amendment for separate researcher approval before its adoption.
>
> A future documentation clarification or errata record should cross-reference D04 §11 to the governing amendment chain without modifying the immutable original D04 text.
>
> No such documentation change is authorized by this decision.
>
> Any material change to the approved research objectives or intended scientific scope must undergo the applicable researcher and supervisor governance process.
>
> ## 7. Deferred decisions
>
> This decision establishes partition authority and the intended generalization scope only.
>
> It does not approve:
>
> - A final construction definition.
> - Construction signatures or lineage rules.
> - Population design or dataset size.
> - Partition allocation ratios.
> - A final number of construction groups.
> - Pilot size or allocation.
> - Statistical independence assumptions.
> - Final inference procedures.
> - Generator implementation or dataset generation.
>
> These remain open in their responsible C0 subphases.
>
> ## 8. Approval boundary
>
> Record DEC-07 as approved with these refinements in a separate decision record.
>
> Preserve the original normative documents, amendment records and historical evidence.
>
> Do not modify specifications, generate datasets, execute experiments, close readiness items or authorize implementation.
>
> All other researcher decisions and existing NO-GO restrictions remain unchanged.
>
> Stop after recording DEC-07 and wait for separate researcher authorization.

---

## 2. Refinements relative to the proposed wording (brief §10.12)

The approved text in §1 supersedes the proposed wording in §10.12 of the brief wherever the two differ. The differences:

| # | Topic | Proposed in brief §10.12 | Approved (§1) |
|---|---|---|---|
| RF-01 | Authority statement | Governing requirement is D04 §11 as interpreted by A001/DR-001, DR26 and A004/DS-08 | Same chain, **for current research planning**. Families may cross partitions **provided grouping and leakage constraints are satisfied**. The decision does **not claim independent verification of unrecovered historical approval messages**. (§1.1) |
| RF-02 | Construction definition | To be defined in C0.5 "consistently with A001 `template_group_id` semantics" | Six terms to be operationalized and approved in C0.5: construction, template group, parent group, construction signature, lineage, leakage component. **Identifiers, paraphrases, language variants, reorderings or superficial parameter changes do not by themselves establish distinct constructions.** Diversity must be justified through the approved generation and lineage protocol. (§1.2) |
| RF-03 | Leakage integrity and partition roles | "leakage-component-disjoint" only | Whole-component allocation; distinct roles for development, calibration and held-out partitions; **held-out data not used for generator development, model selection, threshold selection or other adaptive choices**; pilot refinement only on separately identified non-held-out evidence (§1.3) |
| RF-04 | Generalization scope | "Held-out claims are limited to unseen constructions within supported families" | A **target evaluation scope, not an established result**. Any claim depends on the validity of the population, diversity, leakage-control, reference and evidence. No automatic extension to unseen families, arbitrary domains or real-world maritime safety. (§1.4) |
| RF-05 | Statistical independence | Not stated | Construction groups and leakage components are **not automatically independent units**. Dependence sources stay distinguishable. **The maximum of twelve leakage components is not twelve independent observations.** Unit and methods open for C0.6. (§1.5) |
| RF-06 | Amendment condition | New amendment record "only if that definition departs from A001" | C0.5 determines consistency **with A001 and A004**. A substantive departure requires a **proposed amendment for separate approval before adoption**. (§1.6) |
| RF-07 | Errata (Alternative D) | Offered as optional, requiring separate authorization | Adopted **as a principle**: a future record should cross-reference D04 §11 to the amendment chain without editing D04. **No documentation change authorized now.** (§1.6) |
| RF-08 | Supervisor governance | Described as the researcher's governance choice | Material changes to approved objectives or intended scientific scope **must undergo the applicable researcher and supervisor governance process** (§1.6) |
| RF-09 | Deferred items | Construction definition only | Nine enumerated deferrals, including signatures and lineage, population and size, allocation ratios, group count, pilot, independence assumptions, inference, and generator implementation or generation (§1.7) |

## 3. Effect on other briefs and downstream items (annotation only; nothing decided)

| Item | Bearing of DEC-07 |
|---|---|
| DEC-05 brief §9.7, RD-01 | The proposed RM wording ("under the partition basis decided in DEC-07") is compatible. DEC-07 replaces RD-01's "D04 amendment required" clause with a conditional amendment route (RF-06). RD-01 remains for the researcher's decision under DEC-05. |
| DEC-05 brief §9.7, RD-02 and RD-03 | Consistent with RF-03 (pilot on separately identified non-held-out evidence) and RF-02 (justified construction diversity). The researcher may wish to cross-reference DEC-07 in their wording. |
| DEC-08 (D04 §11 statistics text) | Now reviewable; not resolved. RF-05 bears on its scope. |
| DEC-42–DEC-47, DEC-55 | Stay open in C0.5 (RF-02, RF-09) |
| DEC-60 | Stays open in C0.6 (RF-05) |
| CON-34 / P2D-GD-01 (`template_group_id = TG-{family}`) | Remains an operationalization gap for C0.5. The current generator cannot realize the intended design until construction and lineage are approved and separately implemented. |
| NC-01 and NC-09 (AM sources' amendment and "construction-disjoint" terminology) | Addressed for planning purposes by §1.1 and §1.6. Formal disposition of these inspection items is not performed here. |
| CY-2 (decision-preparation report §11.3, pilot-dependent decisions) | RF-03 constrains any cycle-breaking pilot to non-held-out evidence |
| Readiness items PART and TPL-GRP | Remain open |

## 4. Status after this record

| Item | Status |
|---|---|
| DEC-04 | APPROVED WITH REFINEMENTS |
| DEC-01 | APPROVED WITH REFINEMENTS |
| DEC-02 | APPROVED WITH REFINEMENTS |
| DEC-07 | APPROVED WITH REFINEMENTS (§1) |
| DEC-05 (RD-01–RD-16, individually) | Not decided; awaiting researcher review |
| Other C0.2 decisions | Not started |
| Errata or clarification record | Not authorized |
| Readiness items | None closed |
| Generator changes, dataset generation, experiments, inference, generalization claims, C0.3 | NO-GO (unchanged) |
