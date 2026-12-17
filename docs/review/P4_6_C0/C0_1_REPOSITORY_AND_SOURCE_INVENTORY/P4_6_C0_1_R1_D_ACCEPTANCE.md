# P4.6-C0.1-R1-D — Researcher Acceptance Record

| Field | Value |
|---|---|
| Record type | Persistence of a researcher acceptance decision (documentation only) |
| Accepted deliverable | P4.6-C0.1-R1-D External Source Registration and Integrity Verification Report |
| Report path | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md` (559 lines; SHA-256 prefix `3bba541983aff3fe` at the time this record was created) |
| Accepted registration location | `docs/research/external_sources/P4_6_C0_R1/` |
| Acceptance date (researcher-stated) | 16 December 2026 |
| Recorded by | Claude Code (research software engineer), during P4.6-C0.1-P2-A, from the researcher's written authorization message |
| Repository commit at recording | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (branch `main`; no new commit) |

The R1-D report itself is **not modified** by this record.

---

## 1. Researcher acceptance wording (preserved verbatim)

> I formally accept the P4.6-C0.1-R1-D External Source Registration and Integrity Verification Report within its documented registration scope.
>
> Acceptance date: 16 December 2026.
>
> All imported sources retain their original working-draft, proposed-design, recovered-summary or historical-evidence authority classifications. All original-source gaps and unresolved authority concerns remain open. AD-14 and AD-15 are retained as administrative clarification proposals. AD-16 remains subject to explicit researcher confirmation during C0.2. This acceptance does not authorize normative specification changes, protocol amendments, implementation, experimental execution or readiness closure. I now separately authorize P4.6-C0.1-P2-A — Normative Specifications and Governance Inspection. This authorization applies only to Module A of Pass 2.

The accepted registration location is stated in the same authorization message: `docs/research/external_sources/P4_6_C0_R1/`.

## 2. What was accepted, and what was not

**Accepted (registration scope only):**
- the import of 24 files, byte-identical to the archive with SHA-256 `adc3daf278076baa5784480ba9dc445423dae19d7358f70d5fb4eb57e5d0ca99`;
- the five registration records under `docs/research/external_sources/P4_6_C0_R1/registration/`;
- the integrity verification described in the R1-D report.

**Not accepted, confirmed or changed by this acceptance:**
- the substantive content of any imported source;
- any normative specification (D01–D05), amendment (A001–A010) or decision record (DR01–DR117);
- any readiness status in `docs/implementation/PASS_4_READINESS_REGISTER.md`.

## 3. Source authority limitations (unchanged)

Each imported source keeps the classification recorded in R1-D:

| Imported group | Authority classification retained |
|---|---|
| `R1_A/academic/AM01`–`AM04` | Working drafts. AM01 line 5: "proposed methodology; not scientific execution authorization". AM02 line 5: "DRAFT — scientific execution not authorized". AM03 line 5: "draft for researcher and supervisor review". AM04 line 5: "DRAFT". |
| `R1_B/design/P4_6_B1`–`B6` digests | Proposed design and condensed digests, not verbatim conversation text (for example, B1 line 5). |
| `R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md` | Recovered summary. Line 3: "RECOVERED_SUMMARY; original message text NOT RECOVERED. Not a new approval." |
| `R1_C/` | Historical or reported evidence (for example, the P4.5-C simulation figures were reported, not rerun). |

**The historical RD-01–RD-16 planning approval is not newly confirmed by this record.** Its only available evidence is the B1 digest assertion "RD-01–RD-16 approved for planning only" (B1 line 9) and the recovered summary above. Neither contains the original researcher wording. That gap is tracked as AD-16.

## 4. Outstanding original-source gaps (remain open)

The original-source gaps registered in R1-D stay open, in particular:
- **M-10:** still missing;
- **M-09 and M-28:** unchanged by R1-D;
- the 13 artifacts available only as digests and the 4 available only in partial form, as listed in `registration/MISSING_ARTIFACT_CROSSWALK.md`;
- the original researcher messages that authorized A001–A010, which are not archived in the repository;
- the verbatim text of the P4.6 planning approval (RD-01–RD-16).

## 5. Disposition of AD-14, AD-15 and AD-16

| ID | Subject (from R1-D `AUTHORITY_AND_COMPLETENESS_REGISTER.md`) | Disposition recorded here |
|---|---|---|
| AD-14 | Location wording for the package README (`…/P4_6_C0/`) | Retained as an **administrative clarification proposal**. Not applied. No file changed. |
| AD-15 | Correction of the Pass 1 AC-04 wording ("AM02 was modified on 2026-12-16 after the R1 read") | Retained as an **administrative clarification proposal**. The Pass 1 report is not edited. |
| AD-16 | B1 digest assertion that RD-01–RD-16 were "approved for planning only" | **Subject to explicit researcher confirmation during C0.2.** Not confirmed here. |

## 6. Authorization boundaries

This acceptance does **not** authorize:
- normative specification changes;
- protocol amendments;
- implementation;
- experimental execution;
- readiness closure.

The only authorization accompanying it is **P4.6-C0.1-P2-A (Module A of Pass 2)**. P2-B, P2-C, P2-D, P2-E and Pass 3 are not authorized.

## 7. Post-R1-D repository event disclosed for completeness

After R1-D was delivered, and before this acceptance, the researcher asked for the two duplicate root folders `P4_6_C0_R1_A_ACADEMIC_SOURCES/` and `P4_6_C0_R1_CONSOLIDATED/` to be re-verified and deleted. Both were untracked. They were verified byte-identical to the registered copies (31/31 files) immediately before deletion. The registered copies under `docs/research/external_sources/P4_6_C0_R1/` were not affected. The P2-A report, §3, reconciles the effect of this deletion on the untracked-file count.
