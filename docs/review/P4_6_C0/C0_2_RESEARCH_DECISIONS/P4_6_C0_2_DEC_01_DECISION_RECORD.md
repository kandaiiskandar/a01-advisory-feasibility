# P4.6-C0.2 — Researcher Decision Record: DEC-01 (Synthetic Safety Semantics and Scientific Claim Boundaries)

| Field | Value |
|---|---|
| Decision | DEC-01: synthetic safety semantics and scientific claim boundaries |
| Status | **APPROVED WITH REFINEMENTS by the researcher** (2026-12-17) |
| Brief | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` §6 (SHA-256 `9da6ce1d6f0200dc13627bdff3962f27c6b9b56284ec55a72235faede2596e3e`) |
| Alternative selected | A (contract-relative restriction), for the synthetic research track |
| Source basis | Tier 1 and tier rules per DEC-04 (`P4_6_C0_2_DEC_04_DECISION_RECORD.md`, SHA-256 `0e650160b5692c5f332e91abf0f3167e276d919d83b978732edf91755a6cba0e`) |
| Recorded by | Claude Code (research software engineer), from the researcher's written decision |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |

This record preserves the researcher's decision verbatim (§1). §§2–4 are explanatory annotations and do not add to, narrow or reinterpret the decision. If they conflict, §1 governs.

**Unchanged by this record:**
- D04 (including Definitions 9–10 and §10.1), the metric register, other normative specifications, registered sources and earlier reports.
- The decision register. A register entry needs separate authorization.

---

## 1. Researcher decision (verbatim)

> # DEC-01 — Synthetic Safety Semantics and Scientific Claim Boundaries
>
> **Decision: APPROVED WITH REFINEMENTS**
>
> I approve Alternative A for the synthetic research track.
>
> ## 1. Synthetic contract-relative evaluation
>
> The synthetic study shall evaluate contract-relative feasibility using delivered contract-violation measures as a candidate component of the feasibility requirements.
>
> MET02a and MET02b shall retain their respective metric definitions, eligibility conditions and denominators.
>
> Their interpretation must remain explicitly contract-relative.
>
> ## 2. Preservation of independent safety semantics
>
> D04's R_unsafe shall retain its original meaning as the probability of delivering an unsafe operational recommendation, assessed using an independently justified admissibility reference.
>
> R_unsafe shall not be redefined as a delivered contract-violation rate.
>
> MET03 and estimates of R_unsafe shall be reported as not applicable in the synthetic track where the required independent admissibility reference is absent.
>
> ## 3. Scientific claim boundaries
>
> Synthetic experimental results may support claims about:
>
> - Conformance to the specified synthetic contract.
> - Property preservation within the declared evaluation scope.
> - Contract-relative advisory quality.
> - Observed synthetic contract-relative feasibility.
> - Computational sufficiency under explicitly defined requirements.
>
> Statistically supported claims require separately approved and validated inferential procedures.
>
> Synthetic results shall not be presented as evidence of real-world maritime safety, operational safety certification, accident prevention or universally valid environmental safety thresholds.
>
> ## 4. Observed violations and uncertainty
>
> Zero observed delivered contract violations shall not be interpreted as proof of a zero underlying violation probability.
>
> Structural separation of the reference oracle from the production pipeline shall not be represented as independent external validation.
>
> ## 5. Deferred methodological decisions
>
> This decision establishes the interpretation and claim boundaries only.
>
> It does not approve:
>
> - The final contract-violation endpoint.
> - The choice of feasibility denominator.
> - A numerical violation tolerance.
> - Zero observed violations as the final acceptance rule.
> - A confidence bound or inferential procedure.
> - The complete Definition 10 operational mapping.
>
> These decisions remain open for C0.6.
>
> ## 6. Approval boundary
>
> Record DEC-01 as approved with these refinements in a separate decision record.
>
> Preserve the original D04 definitions and existing source documents.
>
> Do not modify normative specifications, close readiness items, execute experiments or authorize implementation.
>
> All other decisions and existing NO-GO restrictions remain unchanged.
>
> Stop after recording DEC-01 and wait for separate researcher authorization.

---

## 2. Refinements relative to the proposed wording (brief §6.12)

The approved text in §1 supersedes the proposed wording in §6.12 of the brief wherever the two differ. The differences:

| # | Topic | Proposed in brief §6.12 | Approved (§1) |
|---|---|---|---|
| RF-01 | Role of MET02a/b | The Definition 10 safety constraint "is operationalized as" a contract-relative delivered-violation constraint on MET02a/b | Delivered contract-violation measures are a **candidate component** of the feasibility requirements. MET02a/b **keep their own definitions, eligibility conditions and denominators**. Interpretation stays explicitly contract-relative. (§1.1) |
| RF-02 | R_unsafe | "explicitly distinct from D04 R_unsafe" | R_unsafe **keeps its original D04 meaning**, assessed against an independently justified admissibility reference, and **shall not be redefined** as a delivered contract-violation rate. MET03 and R_unsafe estimates are not applicable **where the required independent admissibility reference is absent**. (§1.2) |
| RF-03 | Permitted claims | Only "observed (or, where separately justified, statistically supported) synthetic contract-relative feasibility" | Five enumerated claim categories. Statistically supported claims require **separately approved and validated inferential procedures**. (§1.3) |
| RF-04 | Excluded claims | "never as certified feasibility or as evidence of maritime safety" | Also excludes operational safety certification, **accident prevention** and **universally valid environmental safety thresholds**. (§1.3) |
| RF-05 | Uncertainty and validation | Not stated | Zero observed violations are **not proof of zero underlying probability**. Oracle–pipeline structural separation is **not independent external validation**. (§1.4) |
| RF-06 | Deferred items | Only the statistical-bound question deferred to C0.6 | Six items deferred to C0.6: endpoint, feasibility denominator, numerical tolerance, zero-observed acceptance rule, confidence bound or inferential procedure, and the complete Definition 10 operational mapping. (§1.5) |

## 3. Effect on other briefs and downstream items (annotation only; nothing decided)

**Other briefs**

| Item | Bearing of DEC-01 |
|---|---|
| DEC-02 brief (§7) | The proposed H2 wording ("sufficient", "least-cost sufficient") falls under the approved claim category "computational sufficiency under explicitly defined requirements". The H2 control set is unaffected. |
| DEC-07 brief (§10) | No direct bearing |
| DEC-05 brief (§9) | RD-11 (defer evidence-dependent thresholds) and RD-15 (inference deferred) are consistent with §1.5 |

**Downstream items in C0.6 and Pass 3**
- **DEC-57** (endpoint mapping), **DEC-61** (inferential procedure) and **DEC-68** (thresholds) stay open in C0.6. Their scope now explicitly includes the six items in §1.5.
- **Pass 3 crosswalk row 10.3** (R_unsafe vs zero violations; UNRESOLVED_CONFLICT) is unchanged. DEC-01 settles that R_unsafe is not redefined, but the contract-violation endpoint and acceptance rule are still open (§1.5). The row is not reclassified here.
- **RCL-P3-02 and RCL-P3-03** (MET02 vs MET03; oracle independence) are reflected in §§1.2 and 1.4.

## 4. Status after this record

| Item | Status |
|---|---|
| DEC-04 | APPROVED WITH REFINEMENTS |
| DEC-01 | APPROVED WITH REFINEMENTS (§1) |
| DEC-02, DEC-05, DEC-07 | Not decided; awaiting individual researcher review |
| Other C0.2 decisions | Not started |
| Readiness items | None closed |
| Implementation, generation, model execution, inference, safety or sufficiency claims beyond §1.3, C0.3 | NO-GO (unchanged) |
