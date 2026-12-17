# P4.6-C0.1-R1-D — Authority, completeness and discrepancy register

This is registration metadata created by P4.6-C0.1-R1-D on 16 December 2026.
- **Recorded, not resolved.** It records authority, completeness and known discrepancies. It resolves none of them, approves nothing, and declares no source authoritative because it is newer.
- **Paths.** Paths without a prefix are relative to `docs/research/external_sources/P4_6_C0_R1/`. Repository paths are relative to the repository root.
- **Line numbers** refer to the registered bytes.

## 1. Classification dimensions

| Dimension | Values used |
|---|---|
| Source origin | DIRECT_DOCUMENT_EXPORT, CONSOLIDATED_DESIGN_DIGEST, RECOVERED_CONVERSATION_SUMMARY, DERIVED_METHODOLOGICAL_CROSSWALK, HISTORICALLY_REPORTED_EVIDENCE, REGISTRATION_METADATA |
| Recovery completeness | COMPLETE_EXPORT, CONDENSED_DIGEST, PARTIAL_RECOVERY, SUMMARY_ONLY, NOT_APPLICABLE (manifests and registers) |
| Authority status | WORKING_DRAFT, WORKING_PROTOCOL, WORKING_REGISTER, PLANNING_DECISION_SUMMARY, PROPOSED_DESIGN, HISTORICAL_EVIDENCE, AUTHORITY_UNVERIFIED, NOT_APPLICABLE |
| Integrity verification | PASS (byte-identical; listed in a verified manifest), PASS_ARCHIVE_ANCHORED (root manifest; not self-listed) |
| Registration status | REGISTERED_R1_D_UNCOMMITTED |

**Principles applied:**
- A successful hash check establishes **byte identity with the supplied archive only**.
- A direct export establishes **custody of a snapshot**, not supervisor approval or scientific authorization.
- A digest or recovered summary never substitutes for its original.

## 2. Authority and completeness by source group

| Group | Files | Origin | Completeness | Authority | Approval evidence located | Normative use permitted by R1-D? |
|---|---|---|---|---|---|---|
| R1-A academic | AM01 | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_DRAFT ("Working draft for supervisor review", AM01 line 3) | None | No |
| | AM02 | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_PROTOCOL; "Status: DRAFT — scientific execution not authorized" (AM02 lines 3, 5) | None | No |
| | AM03 | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_REGISTER; "draft for researcher and supervisor review" (AM03 lines 3, 5) | None | No |
| | AM04 | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_REGISTER; "Status: DRAFT" (AM04 lines 3, 5) | None | No |
| R1-B design | B1–B6 digests | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST (each line 5: "condensed transfer … not its complete verbatim text") | PROPOSED_DESIGN | None (B6 line 39: "B6-AUTH-DRAFT-01 pending explicit approval") | No |
| R1-B decisions | PLANNING_APPROVAL_RECOVERY | RECOVERED_CONVERSATION_SUMMARY | SUMMARY_ONLY | PLANNING_DECISION_SUMMARY; exact wording AUTHORITY_UNVERIFIED | Paraphrase only (line 3) | No; planning-only principles as stated, pending confirmation |
| | RECONCILIATION_NOTES | DERIVED_METHODOLOGICAL_CROSSWALK | NOT_APPLICABLE | AUTHORITY_UNVERIFIED ("proposed review items") | None | No |
| R1-C antecedent | SOURCE_REGISTER, ANTECEDENT_CROSSWALK | REGISTRATION_METADATA / DERIVED_METHODOLOGICAL_CROSSWALK | NOT_APPLICABLE / PARTIAL_RECOVERY | AUTHORITY_UNVERIFIED | None | No |
| | P4_5_C_REPORTED_SIMULATION_EVIDENCE | HISTORICALLY_REPORTED_EVIDENCE | SUMMARY_ONLY | HISTORICAL_EVIDENCE (not reproduced) | Not applicable | No; not reproducible statistical evidence |
| Package metadata | README, 4 manifests, R1-A/R1-B registers | REGISTRATION_METADATA | NOT_APPLICABLE | NOT_APPLICABLE / AUTHORITY_UNVERIFIED | — | — |

**Repository precedence is unchanged by R1-D.** The committed authority order recorded in Pass 1 §5 still governs:
1. D02–D04 exports;
2. the D05 consolidations and the package V1.0 documents;
3. approved amendments A001–A010;
4. phase specifications;
5. the readiness and blocker registers.

The registered external sources sit **outside** that order until a researcher decision places them in it. AM04 line 9 itself states: "The source readiness register remains authoritative."

## 3. Discrepancy and authority concern register

Concerns are listed as found; none is resolved here. The entries under "Proposed future C0 activity" use the C0.1–C0.7 breakdown of B6 (line 30) only as labels. B6 is itself a proposal (see AD-09).

| ID | Concern | Pass 1 ID | Imported source reference | Affected repository artifacts | Nature of disagreement | Further inspection / formal amendment required | Proposed future C0 activity |
|---|---|---|---|---|---|---|---|
| AD-01 | RD identifier collision (P3.1 vs P4.6) | AC-05; M-17 | `R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md` lines 8–28; `R1_B/design/P4_6_B1_DIGEST.md` lines 11–28 | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md` lines 52–53, 62–63; `DECISION_REGISTER_AMENDMENTS.md` DR27–DR28 | The same IDs RD-01/RD-02 name different decisions. The aliases `P4.6-RD-01`… are "proposed only, not approved renaming". | Formal researcher decision on namespace and wording | C0.2 decision reconciliation |
| AD-02 | Execution binding vs language-model approval binding | AC-06 | `R1_B/decisions/RECONCILIATION_NOTES.md` line 8; `R1_B/design/P4_6_B2_DIGEST.md` lines 19–20; AM02 §4 (line 73 ff.) | `src/a01/verification/execution.py` 263–267; `src/a01/experiments/lm_binding.py`; `schemas/lm_execution_binding.schema.json` | AM wording treats "BINDING-1.1" as the run binding. In the code, RUN-1.1 carries BINDING-1.0 and BINDING-1.1 is LM approval. BINDING-1.2 is proposed. | Pass 2 inspection, then a contract decision | C0.3 common contracts |
| AD-03 | D04 family-disjoint vs proposed construction-disjoint evaluation | AC-07; M-09 | RECONCILIATION_NOTES line 7; B1 lines 13, 32; B4 lines 15–17; AM01 §12 (line 191); AM02 §7 (line 97); AM03 MCB02 (line 281) | `docs/research/D04_FORMAL_SPECIFICATION.md` line 135; `src/a01/generators/splitting.py` | The partition basis differs from D04. A changed generalization claim needs delimitation. | Formal D04 amendment required | C0.2, C0.5 |
| AD-04 | MLX dependency-policy prohibition | AC-10; M-25 | RECONCILIATION_NOTES line 11; AM02 line 67; B3 line 23 | `tests/unit/test_dependency_policy.py` line 24; `pyproject.toml` | The candidate runtime is forbidden by a committed policy test. | Explicit dependency-policy amendment | C0.4; C2 package authorization |
| AD-05 | R1-RUNREC vs warm-worker reset semantics | — (new; Pass 1 §7 R1-RUNREC) | B2 line 20 ("R1-RUNREC records reset policy, session, attempt and observed reset outcome"); B3 line 23; RECONCILIATION_NOTES line 9; ANTECEDENT_CROSSWALK line 11; AM04 R1-RUNREC (line 347) and WARM-WORKER (line 271) | `docs/implementation/PASS_4_READINESS_REGISTER.md` line 88 (R1-RUNREC = corrected version binding); P37-D5 | The B2/B3 digests fold reset evidence into R1-RUNREC. The repository, AM04 and the notes define R1-RUNREC as a version-binding requirement, with WARM-WORKER separate. | Inspection and a contract decision | C0.3 |
| AD-06 | Failure-aware +∞ latency vs capped deadline penalty | — (new) | AM01 line 245 (Tᵢ\* = +∞ if no valid completion); AM02 §11 (line 129 ff.); AM03 MCB21 (line 433); B5 line 28 (T\* capped at τ); RECONCILIATION_NOTES line 12; ANTECEDENT_CROSSWALK line 9 | `docs/implementation/METRIC_REGISTER.md` RES10/RES11; `src/a01/evaluation/resource_metrics.py` | These are different estimands. The notes state that capped time "cannot silently replace failure-aware p95". | Researcher methodological decision | C0.6 endpoints and statistics |
| AD-07 | Statistical estimand weighting | — (new) | AM02 §§9, 12 (lines 113, 139); AM03 MCB25 (line 465); B5 line 20; RECONCILIATION_NOTES line 13 | `src/a01/evaluation/metrics.py` (case-level aggregation) | AM02/AM03 propose case-weighted primary with group-weighted supporting estimates. B5 claims "neutral" infrastructure but describes both. Final inference is unapproved. | Decision on the primary estimand | C0.6 |
| AD-08 | Repository readiness register vs AM04 authority | AC-11 | AM04 line 9; RECONCILIATION_NOTES line 14; B6 line 21 (BL01–BL16) | `docs/implementation/PASS_4_READINESS_REGISTER.md` | AM04 defers to the repository register. B6 introduces separate BL IDs not mapped to repository IDs. | Mapping exercise; no closure by documentation | C0.2 |
| AD-09 | AM04 vs B6 phase naming and sequencing | — (new) | AM04 §5 (lines 353–365: P4.6-C "technical development characterization" … P4.6-F freeze); B6 lines 29–30 (C0–C6 implementation, C0.1–C0.7); RECONCILIATION_NOTES line 15; ANTECEDENT_CROSSWALK line 12 | Phase naming in reports; governance policy `C1` in `src/a01/contracts/governance.py` | "P4.6-C" means characterization in AM04 but implementation in B6. "C1" means an integrity package, the counterfactual study, and also the repository governance policy. | Researcher naming decision | C0.2 |
| AD-10 | Missing P4.5-C executable simulation evidence | M-08 | `R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md` lines 2, 17–18; AM02 §14 (line 155 ff.) | None (no statistics code in the repository) | Only reported values exist. A replacement study "requires distinct identifier, approved specification and separate authorization". | Recovery, or a separately authorized replacement | C0.6 |
| AD-11 | B0 0.2.0 vs proposed B0-F | — (Pass 1 M-23) | B3 line 13; RECONCILIATION_NOTES line 10; AM02 §2 (line 53 ff.) | `src/a01/baselines/`; `configs/baselines/b0_v0_1.json`; `docs/implementation/B0_RANKING_SPECIFICATION.md` | B0-F is described as a "frozen" B0 0.2.0 subject to binding. Its identity and binding are not formalized. | Inspection and a contract decision | C0.4 |
| AD-12 | LM-INTENT and the missing OP06 executable interface | Pass 1 §8; M-22 | B1 line 24 (RD-12); B3 lines 13, 19; AM02 §2 | `docs/implementation/DELEGATION_OPERATION_REGISTER.md` (OP06, line 14); `docs/research/D05_PASS_1_ADVISORY_TASK.md` line 26 (OP06/09/10 "candidate language roles") | The interface schema and statuses are pending. Assigning OP09/OP10 to deterministic components under LM-INTENT needs reconciliation against D05-P1's candidate language roles (observation only). | Inspection and specification | C0.4 |
| AD-13 | Complete B1–B6 drafts vs condensed exports | M-11–M-16 | Each B digest line 5; `R1_B/SOURCE_REGISTER.md` "Open recovery"; B6 line 34 (104 draft criteria) | — | The digests omit diagrams, schemas, rationale and full acceptance wording. | Recovery of the full drafts | C0.1 follow-up recovery |
| AD-14 | Import-location wording in the package README | — | `README.md` line 4 ("Proposed import location docs/research/external_sources/P4_6_C0/") | This registration | The R1-D authorization names `…/P4_6_C0_R1/`. The R1-D authorization was followed. | None (informational) | — |
| AD-15 | Pass 1 wording about AM02 timing | Pass 1 AC-04 | AM02 Drive modified time 2026-12-16T07:01:50.672Z (`R1_A/SOURCE_REGISTER.md`) | `docs/review/…/P4_6_C0_1_P1_DISCOVERY_REPORT.md` §15 AC-04 (unchanged) | Pass 1 says AM02 "was modified on 2026-12-16 after the R1 read". The P4.6-A-R1 report recorded the same modified time (07:01:50Z), so the registered AM02 is the revision P4.6-A-R1 read. The "after" wording was inaccurate. | Correction noted here only; the Pass 1 report is unchanged | — |
| AD-16 | Planning approval stated inside a digest | AC-05 | B1 line 9 ("RD-01–RD-16 approved for planning only") | — | The digest asserts approval. Its only supporting evidence is the recovered paraphrase. | Confirmation by the researcher | C0.2 |

## 4. Remaining original-source gaps (not closed by registration)

| Gap | Evidence of absence |
|---|---|
| Full B1–B6 design drafts (diagrams, illustrative schemas, rationale, acceptance wording) | Each B digest line 5; `R1_B/SOURCE_REGISTER.md` "Open recovery" |
| Verbatim RD-01–RD-16 approval message | `PLANNING_APPROVAL_RECOVERY.md` line 3 |
| MD02-A–E, MD03-A–C, MD06-A/A1/A2/B1/C originals | `R1_C/SOURCE_REGISTER.md` lines 8–11 |
| P4.2-A–E, P4.3-A–F, P4.4-A–F, P4.5-A–F originals | `R1_C/SOURCE_REGISTER.md` lines 12–15 |
| P4.5-C code, environment, RNG, raw outputs and hashes | `P4_5_C_REPORTED_SIMULATION_EVIDENCE.md` lines 17–18 |
| D04 amendment; AM02 change record | B1 line 32; Pass 1 M-09/M-10 |
| Supervisor approval of AM01–AM04 | Not located in any registered file |
| Revision stability of the Drive sources after export | `R1_A/SOURCE_REGISTER.md` line 3; `R1_B/SOURCE_REGISTER.md` line 2 |
