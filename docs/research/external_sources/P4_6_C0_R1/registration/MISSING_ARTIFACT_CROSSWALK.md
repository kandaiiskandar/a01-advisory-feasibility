# P4.6-C0.1-R1-D — Pass 1 missing-artifact crosswalk

This is registration metadata created by P4.6-C0.1-R1-D on 16 December 2026. It maps the Pass 1 missing-artifact register (M-01–M-29) to the sources registered in `docs/research/external_sources/P4_6_C0_R1/`.

- **Pass 1 source:** `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md` §14. That report is unchanged.
- **Registration is not closure.** No missing-artifact entry, blocker or readiness item is closed by this crosswalk. A disposition records only what is now in repository custody.
- **Paths.** Registered paths below are relative to `docs/research/external_sources/P4_6_C0_R1/`. Line numbers refer to the registered bytes.

## Disposition vocabulary

| Disposition | Meaning |
|---|---|
| `SOURCE_REGISTERED_COMPLETE_EXPORT` | A complete export of the expected source is now in custody. Its authority is still as stated in the source. |
| `SOURCE_REGISTERED_DIGEST` | Only a condensed digest is in custody. The full original is still missing. |
| `SOURCE_REGISTERED_PARTIAL_RECOVERY` | Derived or partial evidence is in custody. The original is still missing. |
| `APPROVAL_SUMMARY_REGISTERED` | A recovered paraphrase of an approval is in custody. The exact approval wording is still missing. |
| `ORIGINAL_STILL_MISSING` | Nothing registered substitutes for the original. |
| `UNCHANGED` | Unaffected by this import. |
| `NOT_APPLICABLE_TO_IMPORT` | Outside the scope of this package. |

## Crosswalk

| Missing ID | Original missing artifact | Registered evidence | Recovery completeness | Remaining gap | Registration disposition | Future action |
|---|---|---|---|---|---|---|
| M-01 | AM01 Master Academic Research Methodology | `R1_A/academic/AM01_MASTER_METHODOLOGY.md` (41,041 B; Drive modified 2026-12-15T04:20:53.431Z) | COMPLETE_EXPORT (native Markdown; fidelity and revision stability not verified) | Self-described "Working draft for supervisor review" (line 3); no supervisor approval evidence; V1.1 not finalized | SOURCE_REGISTERED_COMPLETE_EXPORT | Researcher or supervisor approval record before any normative use |
| M-02 | AM02 Experimental and Statistical Protocol | `R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md` (32,118 B; modified 2026-12-16T07:01:50.672Z) | COMPLETE_EXPORT | "Status: DRAFT — scientific execution not authorized" (line 5); no setting, threshold or method approved | SOURCE_REGISTERED_COMPLETE_EXPORT | Approval and version freeze; amendment tracking (see M-10) |
| M-03 | AM03 Decision and Justification Register | `R1_A/academic/AM03_DECISION_REGISTER.md` (31,475 B) | COMPLETE_EXPORT | Working register; records the MD03 audit, not approvals (line 5) | SOURCE_REGISTERED_COMPLETE_EXPORT | Review and approval of MCA/MCB entries case by case |
| M-04 | AM04 Readiness and Implementation Register | `R1_A/academic/AM04_READINESS_REGISTER.md` (26,972 B) | COMPLETE_EXPORT | DRAFT; "The source readiness register remains authoritative" (line 9); historical snapshot at 4c58351 | SOURCE_REGISTERED_COMPLETE_EXPORT | Map AM04 to `PASS_4_READINESS_REGISTER.md`; no closure |
| M-05 | MD02, MD03, MD06 records (MD06-A1/A2/B1) | `R1_C/SOURCE_REGISTER.md` lines 8–11; AM01 preamble (line 5); AM03 §§3–5, 9 | PARTIAL_RECOVERY (derived consolidations; MD06-A1/A2 correction summaries only) | Original MD02-A–E, MD03-A–C, MD06-A/A1/A2 entries missing; MD06-B1/C "Not located as original" | SOURCE_REGISTERED_PARTIAL_RECOVERY | Recover the original MD records and locators |
| M-06 | P4.2 (A–E) planning artifacts | `R1_C/SOURCE_REGISTER.md` line 12 (via AM01 §9; AM02 §§2–4, 11; AM04 MODEL/BACKEND/HW/CTX/INF/WARM-WORKER) | PARTIAL_RECOVERY | Original planning, host inspection and exact settings missing | SOURCE_REGISTERED_PARTIAL_RECOVERY | Recover originals |
| M-07 | P4.4 (including P4.4-C) | `R1_C/SOURCE_REGISTER.md` line 14 (AM01 §§13–16; AM02 §§8–11; AM03 MCB10–22) | PARTIAL_RECOVERY ("F not confirmed complete") | Original matrix, ablations, resource protocol missing | SOURCE_REGISTERED_PARTIAL_RECOVERY | Recover originals |
| M-08 | P4.5 and P4.5-C simulation code, seeds and outputs | `R1_C/SOURCE_REGISTER.md` lines 15–16; `R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md` | PARTIAL_RECOVERY (P4.5); SUMMARY_ONLY (P4.5-C, "HISTORICALLY_REPORTED, not independently reproduced") | Script/notebook, RNG, parameterization, dependency versions, raw outputs and hashes missing (P4.5-C lines 17–18) | SOURCE_REGISTERED_PARTIAL_RECOVERY (code and outputs: ORIGINAL_STILL_MISSING) | Recover code and outputs, or authorize a separately identified replacement study |
| M-09 | D04 amendment records | `R1_B/design/P4_6_B1_DIGEST.md` line 32 (D04 construction-disjoint amendment needed; "Proposed PA01–PA14 … not approved amendments") | None; no amendment record exists | A D04 amendment is still to be drafted and approved | UNCHANGED | Draft a D04 amendment for researcher approval (C0.2) |
| M-10 | AM02 amendment records (including MD06-B1) | `R1_C/SOURCE_REGISTER.md` line 11; B1 line 32 (AM02 amendment topics, proposed) | None | No AM02 change log; MD06-B1 not located | ORIGINAL_STILL_MISSING | Recover the change record or Drive revision history (with the owner's permission) |
| M-11 | P4.6-B1 Research Decisions and Protocol Amendments | `R1_B/design/P4_6_B1_DIGEST.md` (3,524 B) | CONDENSED_DIGEST ("not its complete verbatim text", line 5) | Full draft, exact RD wording, PA01–PA14 detail, B1-AC01–20 text | SOURCE_REGISTERED_DIGEST | Recover the full draft |
| M-12 | P4.6-B2 Common Versioned Interfaces and Integrity Design | `R1_B/design/P4_6_B2_DIGEST.md` (3,292 B) | CONDENSED_DIGEST | Exact schemas and canonicalization; field names "illustrative" (line 19) | SOURCE_REGISTERED_DIGEST | Recover the full draft; C0.3 contract inventory |
| M-13 | P4.6-B3 Computational Integration and LM-INTENT Design | `R1_B/design/P4_6_B3_DIGEST.md` (3,456 B) | CONDENSED_DIGEST | Prompts, T2 enforcement, T3 allocation, LM-INTENT schema, timeout and stop conditions (line 36) | SOURCE_REGISTERED_DIGEST | Recover the full draft; C0.4 |
| M-14 | P4.6-B4 Generator 2.0 and Construction-Lineage Design | `R1_B/design/P4_6_B4_DIGEST.md` (3,837 B) | CONDENSED_DIGEST | Signature fields, edge mapping, manifest schema, allocation | SOURCE_REGISTERED_DIGEST | Recover the full draft; C0.5 |
| M-15 | P4.6-B5 Neutral Statistical Data Infrastructure Design | `R1_B/design/P4_6_B5_DIGEST.md` (3,304 B) | CONDENSED_DIGEST | Exact STAT-* schemas; failure-aware duration conflict | SOURCE_REGISTERED_DIGEST | Recover the full draft; C0.6 |
| M-16 | P4.6-B6 Consolidated Review and Implementation Authorization | `R1_B/design/P4_6_B6_DIGEST.md` (4,025 B) | CONDENSED_DIGEST | B6-AUTH-DRAFT-01 "pending explicit approval" (line 39); no implementation authorization | SOURCE_REGISTERED_DIGEST | Recover the full draft; explicit authorization decision |
| M-17 | RD-01–RD-16 approval record | `R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md` (2,504 B) | SUMMARY_ONLY ("original message text NOT RECOVERED", line 3) | Verbatim approval; approval of the proposed `P4.6-RD-xx` aliases (line 28) | APPROVAL_SUMMARY_REGISTERED | Researcher to confirm the summary and the alias namespace in a decision register (C0.2) |
| M-18 | INPUT-MANIFEST-1.0 | B2 digest lines 13–15 (verification predicate; content hashes) | CONDENSED_DIGEST (design description) | No exact schema; no implementation; INPUT-INTEGRITY open | SOURCE_REGISTERED_DIGEST | C0.3 contract specification; implementation needs separate authorization |
| M-19 | RUN-1.2 | B2 digest lines 19–20 | CONDENSED_DIGEST | Field names illustrative; R1-RUNREC open | SOURCE_REGISTERED_DIGEST | C0.3 |
| M-20 | BINDING-1.2 | B2 digest line 19; `R1_B/decisions/RECONCILIATION_NOTES.md` line 8 ("Do not implement proposed BINDING-1.2 until exact compatibility reconciled") | CONDENSED_DIGEST | Compatibility with BINDING-1.0 and 1.1 unreconciled | SOURCE_REGISTERED_DIGEST | C0.3 |
| M-21 | GENERATION-MANIFEST-2.0 | B4 digest line 26 | CONDENSED_DIGEST | "Exact schema pending" | SOURCE_REGISTERED_DIGEST | C0.5 |
| M-22 | LM-INTENT specification and OP06 contract | B3 digest lines 13, 19; B1 line 24 (RD-12); AM02 §2 (line 53 ff.) | CONDENSED_DIGEST + COMPLETE_EXPORT (AM02 proposal) | Vocabulary, schema, status handling pending (B3 line 19) | SOURCE_REGISTERED_DIGEST | C0.4 |
| M-23 | B0-F specification | B3 digest line 13 ("frozen deterministic baseline"); RECONCILIATION_NOTES line 10 ("proposed freeze of B0 0.2.0") | CONDENSED_DIGEST | Relation to B0 0.2.0 and binding not formalized | SOURCE_REGISTERED_DIGEST | C0.4 |
| M-24 | Qwen3 model selection and manifests | B1 line 18 (RD-06); B3 line 14; AM02 §3 (line 63 ff.) | Candidate selection only | No manifests, hashes, register entries or approval; MODEL open | SOURCE_REGISTERED_DIGEST | Researcher model decision; C2 authorization |
| M-25 | MLX backend, thinking mode, warm reset | AM02 line 67 (candidate MLX-LM, thinking disabled); B3 line 23; B1 lines 19, 21 | Proposal-level, in a complete export and digests | Conflicts with the committed dependency policy; no implementation | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal only) | Dependency-policy amendment; C2 |
| M-26 | Design A / A01-SYN-PILOT / construction signatures | AM02 §13 (line 147 ff.); B4 digest lines 9, 13; B1 line 14 (RD-02) | Proposal-level | No approved allocation or signature fields; no data | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal) + DIGEST | C0.5 |
| M-27 | Session IDs, group-weighted estimators, clustered bootstrap, Holm, IUT, non-inferiority | AM02 §§12–15 (lines 139–170); B5 digest lines 13–33; P4.5-C record | Proposal-level; no approved method | No approved inference; no code | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal) + DIGEST | C0.6; validation study needs authorization |
| M-28 | Original researcher authorization messages for A001–A010 | — | — | Not in package scope | UNCHANGED | Optional archival (researcher decision) |
| M-29 | AAI2026 raw originals; P01 PDF | — | — | Not in package scope | NOT_APPLICABLE_TO_IMPORT | Unchanged; previously recorded in `SOURCE_REGISTER.md` |

## Counts

| Disposition | Missing IDs | Count |
|---|---|---|
| SOURCE_REGISTERED_COMPLETE_EXPORT | M-01–M-04 (plus M-25–M-27 at proposal level) | 7 |
| SOURCE_REGISTERED_DIGEST | M-11–M-16, M-18–M-24 | 13 |
| SOURCE_REGISTERED_PARTIAL_RECOVERY | M-05–M-08 | 4 |
| APPROVAL_SUMMARY_REGISTERED | M-17 | 1 |
| ORIGINAL_STILL_MISSING | M-10 | 1 |
| UNCHANGED | M-09, M-28 | 2 |
| NOT_APPLICABLE_TO_IMPORT | M-29 | 1 |
| **Total** | | **29** |
