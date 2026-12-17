# P4.6-C0.2 — Researcher Decision Record: DEC-04 (Authoritative Source Basis)

| Field | Value |
|---|---|
| Decision | DEC-04: authoritative source basis for C0.3–C0.7 specification preparation and freezes |
| Status | **APPROVED WITH REFINEMENTS by the researcher** (2026-12-17) |
| Brief | `docs/review/P4_6_C0/C0_2_RESEARCH_DECISIONS/P4_6_C0_2_DECISION_PREPARATION_REPORT.md` §8 (SHA-256 `9da6ce1d6f0200dc13627bdff3962f27c6b9b56284ec55a72235faede2596e3e`) |
| Alternative selected | A (tiered source basis), with optional targeted recovery per D |
| Recorded by | Claude Code (research software engineer), from the researcher's written decision |
| Repository HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged) |

This record preserves the researcher's decision verbatim (§1). §§2–4 are explanatory annotations and do not add to, narrow or reinterpret the decision. If they conflict, §1 governs.

**Unchanged by this record:**
- No normative document, registered source, decision register or earlier report is modified.
- The decision is not yet entered in `docs/implementation/DECISION_REGISTER_AMENDMENTS.md`. That entry, or any amendment record, needs separate authorization.

---

## 1. Researcher decision (verbatim)

> # DEC-04 — Authoritative Source Basis
>
> **Decision: APPROVED WITH REFINEMENTS**
>
> I approve Alternative A, with optional targeted recovery as described in Alternative D.
>
> The following source hierarchy governs subsequent C0.3–C0.7 specification preparation and freezes.
>
> **Tier 1 — Normative authority**
>
> D04, D05 Passes 1–3, approved amendments A001–A010, applicable approved and version-controlled repository specifications, and future explicitly approved researcher decisions.
>
> Conflicts between normative sources must be documented and submitted for resolution. No source may silently override another.
>
> **Tier 2 — Academic proposals**
>
> AM01–AM04, as registered, remain proposed research and methodological documents.
>
> Individual elements become normative only through explicit researcher approval recorded through the appropriate decision or amendment mechanism.
>
> **Tier 3 — Design proposals**
>
> The recovered P4.6-B1–B6 digests remain design proposals.
>
> They may be cited for provenance, rationale and traceability, but must not serve as the sole normative authority for a frozen specification.
>
> Missing specification details may be replaced by freshly prepared and explicitly approved specifications.
>
> **Tier 4 — Historical evidence**
>
> Historical experimental, evaluation and simulation evidence, including P4.5-C, must retain its original evidence classification and documented limitations.
>
> Acceptance of historical evidence does not establish independent verification, reproducibility or scientific validity.
>
> **Artifact recovery**
>
> Original artifact recovery is not a blanket prerequisite.
>
> Targeted recovery may be proposed when necessary for historical reproduction, material provenance requirements or reliance on evidence that cannot adequately be replaced.
>
> Otherwise, freshly approved specifications or separately authorized validation studies may substitute.
>
> No external recovery activity is authorized by this decision.
>
> **Approval boundary**
>
> This decision establishes source authority only.
>
> It does not approve the contents of AM01–AM04 or B1–B6, authorize implementation or amend any existing normative document.
>
> Record DEC-04 as approved with these refinements. Preserve all original source records and their provenance.
>
> All other researcher decisions and existing NO-GO restrictions remain unchanged.
>
> Do not proceed with another decision or activity without separate researcher authorization.

---

## 2. Refinements relative to the proposed wording (brief §8.12)

The approved text in §1 supersedes the proposed wording in §8.12 of the brief wherever the two differ. The differences:

| # | Topic | Proposed in brief §8.12 | Approved (§1) |
|---|---|---|---|
| RF-01 | Tier 1 scope | "repository implementation specifications" | "**applicable approved and version-controlled** repository specifications", plus future explicitly approved researcher decisions |
| RF-02 | Conflicts | Not stated | Conflicts between normative sources must be documented and submitted for resolution; **no source may silently override another** |
| RF-03 | Tier 2 adoption mechanism | "a new amendment record" | "the **appropriate decision or amendment mechanism**" |
| RF-04 | Tier 3 citation | Digests "not cited directly by any freeze" | Digests **may be cited for provenance, rationale and traceability**, but **must not serve as the sole normative authority** for a frozen specification |
| RF-05 | Tier 4 | Historical evidence "used only as historical evidence" | Must **retain its original evidence classification and documented limitations**; acceptance does **not** establish independent verification, reproducibility or scientific validity |
| RF-06 | Recovery grounds | Only where historical reproduction is the purpose | Historical reproduction, **material provenance requirements**, or **reliance on evidence that cannot adequately be replaced**; otherwise fresh specifications **or separately authorized validation studies** may substitute |
| RF-07 | Approval boundary | Implicit | Explicit: source authority only; the contents of AM01–AM04 and B1–B6 are not approved; no implementation authorized; no normative document amended |

## 3. Effect on the other decision briefs (annotation only; nothing decided)

The decision-preparation report is unchanged. These notes show how the approved source basis bears on the remaining briefs. They do not decide anything.

| Brief | Bearing of DEC-04 |
|---|---|
| DEC-01 (§6) | Relies on Tier 1 text (D04, AGENTS.md, A007 metric register). AM01/AM02 are cited as Tier 2 proposals. No conflict. |
| DEC-02 (§7) | Hypothesis labels come from D04 (Tier 1). AM proposals are cited as Tier 2. No conflict. |
| DEC-07 (§10) | Rests on A001/DR-001, DR26 and A004/DS-08 (Tier 1). AM01–AM04 partition statements and RD-01 are proposals. Consistent with RF-02: the D04 §11 wording vs A001 relationship is a documented normative interpretation awaiting the researcher's resolution. |
| DEC-05 (§9) | The best available RD wording is the B1 digest (Tier 3). Under RF-04 a digest may be cited for provenance but cannot be the sole authority. The proposed per-RD confirmations would themselves be explicit researcher decisions (Tier 1), which is consistent. The proposed RM wording for RD-16 (brief §9.7) is narrower than the approved recovery grounds (RF-06). If RD-16 is re-confirmed, the researcher may wish to align its wording with RF-06. |

Remaining C0.2 decisions that this decision makes reviewable, but does not resolve:
- **DEC-70:** readiness register authority.
- **DEC-11:** archiving authorization messages (optional).

## 4. Status after this record

| Item | Status |
|---|---|
| DEC-04 | APPROVED WITH REFINEMENTS (§1) |
| DEC-01, DEC-02, DEC-05, DEC-07 | Not decided; awaiting individual researcher review |
| Other C0.2 decisions | Not started |
| AM01–AM04, B1–B6 contents | Not approved (RF-07) |
| External recovery | Not authorized |
| Readiness items | None closed |
| Implementation, generation, model execution, inference, claims, C0.3 | NO-GO (unchanged) |
