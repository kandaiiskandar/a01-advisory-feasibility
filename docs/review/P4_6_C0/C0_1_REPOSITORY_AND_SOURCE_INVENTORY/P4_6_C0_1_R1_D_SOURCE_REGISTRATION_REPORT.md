# P4.6-C0.1-R1-D — External Source Registration and Integrity Verification Report

| Field | Value |
|---|---|
| Phase | P4.6-C0 — Source Reconciliation and Implementation Contract Freeze |
| Activity | C0.1-R1-D, External Source Registration and Integrity Verification |
| Repository | `a01-advisory-feasibility` (root sanitized as `<REPO>`) |
| Branch / HEAD | `main` / `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e` (unchanged since Pass 1) |
| Date | 2026-12-16 |
| Supplied archive | `P4_6_C0_R1_CONSOLIDATED_SOURCES.zip`, SHA-256 `adc3daf278076baa5784480ba9dc445423dae19d7358f70d5fb4eb57e5d0ca99` |
| Registration directory | `docs/research/external_sources/P4_6_C0_R1/` |
| Report status | **R1-D COMPLETE: registered external-source custody only.** Not committed. No approval, amendment, contract freeze or readiness closure. |
| Authority | Researcher message "P4.6-C0.1-R1-D — External Source Registration and Integrity Verification" |

---

## 1. Executive summary

1. **Archive.** It was found at `<HOME>/Downloads/P4_6_C0_R1_CONSOLIDATED_SOURCES.zip`: 75,198 bytes, 24 entries, all regular `-rw-r--r--` files under one root (`P4_6_C0_R1_CONSOLIDATED/`). The safety inspection found:
   - no absolute paths, `..` entries, duplicate names, symbolic links or executable files;
   - `unzip -t` reported no errors.
2. **Integrity.** All four package manifests verify, with no failures:
   - root: 23/23;
   - R1_A: 6/6;
   - R1_B: 10/10;
   - R1_C: 3/3.

   Every one of the 24 files is covered by a manifest. The root manifest cannot list itself, so it is anchored by the archive SHA-256.
3. **Registration.** The 24 files were copied with no-overwrite into the new directory `docs/research/external_sources/P4_6_C0_R1/`, keeping the package's internal structure and file names. All 24 are byte-identical to the archive (`cmp`). Five new registration records sit in a separate `registration/` folder, with their own manifest (4/4 OK).
4. **Recovered sources.**

   | Group | Origin | Completeness | Authority |
   |---|---|---|---|
   | AM01–AM04 | Direct exports | COMPLETE_EXPORT | Still working draft / protocol / register |
   | B1–B6 | Design digests | CONDENSED_DIGEST | PROPOSED_DESIGN |
   | RD-01–RD-16 planning approval | Recovered paraphrase | SUMMARY_ONLY | PLANNING_DECISION_SUMMARY |
   | MD and P4.2–P4.5 antecedents | Derived crosswalk and register | PARTIAL_RECOVERY | — |
   | P4.5-C | Reported simulation values | SUMMARY_ONLY | HISTORICAL_EVIDENCE |

   No source carries supervisor approval or scientific authorization.
5. **Pass 1 crosswalk (M-01–M-29):**

   | Disposition | Count |
   |---|---|
   | Complete export | 7 (4 direct, 3 at proposal level) |
   | Digest | 13 |
   | Partial recovery | 4 |
   | Approval summary | 1 |
   | Still missing | 1 |
   | Unchanged | 2 |
   | Not applicable | 1 |

   No missing-artifact entry, blocker or readiness item is closed.
6. **Discrepancies.** Sixteen authority and discrepancy entries (AD-01–AD-16) are registered unresolved: the 13 requested, plus three found during import (AD-14, AD-15, AD-16). AD-15 corrects a wording error in the Pass 1 report's AC-04 without modifying that report.
7. **Pre-existing local copies.** The repository root already held two untracked copies of the package, made before R1-D:
   - `P4_6_C0_R1_CONSOLIDATED/` is identical to the archive;
   - `P4_6_C0_R1_A_ACADEMIC_SOURCES/` is identical to `R1_A`, plus an ignored `.DS_Store` file.

   They were left untouched.
8. **Working tree.** No tracked file changed, nothing was staged or committed, and the root `MANIFEST.sha256` is unchanged (28/28 OK).
9. **Acceptance.** All 20 SR acceptance criteria are PASS (§17).

---

## 2. Authorization and scope

| Authorized and performed | Not performed (prohibited) |
|---|---|
| Inspect the repository, its policies and Git state | Modify specifications, D02–D04, A001–A010, registers or readiness items |
| Locate, inspect and extract the archive into a temporary directory | Modify the root `MANIFEST.sha256` |
| Calculate and verify SHA-256 hashes | Modify P4.6-A, P4.6-A-R1 or the Pass 1 report |
| Create a dedicated registration directory; copy verified files unchanged | Modify source code, schemas, tests or configurations |
| Create separate registration metadata and this report | Install dependencies or models; run tests, simulations or inference; generate data |
| Inspect Git status before and after | Approve amendments; close readiness items; stage, commit or push; start Pass 2 |

**How text inside the package was treated.** The package documents were read as **data**, not as instructions. Statements such as "Pass 2 bounded inspection may proceed if separately approved" (`README.md` line 4) were not acted on.

---

## 3. Repository preflight state

Recorded before any file was copied.

| Item | Value |
|---|---|
| Repository / root | `a01-advisory-feasibility` / `<REPO>` |
| Branch | `main` |
| HEAD | `4c58351b3dc28e4c7c90eaacc72f4db1b1ac468e`. This is the same commit audited in Pass 1, so **no commits since Pass 1**. |
| Remote | `origin/main` = `82c1de6`; local `main` is 22 commits ahead (unchanged) |
| Tracked modifications | 0 (`git diff --stat` empty) |
| Staged changes | 0 (`git diff --cached` empty) |
| Stashes | 0 |
| Root `MANIFEST.sha256` | SHA-256 `36bfac8b772b9f1d36a7dc8d73aa0c00487893ca1908e56451d7653a984e4d76` |
| `docs/research/external_sources/` | Did not exist |

**Untracked files at preflight (34)**, compared with Pass 1:

| Path | Files | Present at Pass 1? | Origin |
|---|---|---|---|
| `docs/review/P4_6_A_PROTOCOL_FEASIBILITY_AUDIT.md` | 1 | Yes | P4.6-A |
| `docs/review/P4_6_A_R1_ACADEMIC_SOURCE_RECONCILIATION.md` | 1 | Yes | P4.6-A-R1 |
| `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_P1_DISCOVERY_REPORT.md` | 1 | Created by Pass 1 | Pass 1 |
| `P4_6_C0_R1_CONSOLIDATED/` (repository root) | 24 | **No (new since Pass 1)** | Not created by this agent. Byte-identical to the supplied archive (§5.3). |
| `P4_6_C0_R1_A_ACADEMIC_SOURCES/` (repository root) | 7 (+ `.DS_Store`, ignored) | **No (new since Pass 1)** | Not created by this agent. Identical to `R1_A` (§5.3). |

**Applicable policies checked:**
- `docs/implementation/ARTIFACT_POLICY.md` (DR20, approved A002/SR-06). "Research documentation, amendments, reports" belong in `docs/`, and only data, result and model payloads are kept out of Git. Small Markdown and JSON exports are compatible with `docs/`.
- `CLAUDE.md` line 3: the original Markdown exports are read-only evidence. New exports are placed in a **separate subdirectory**; D01–D05 are not touched.
- `scripts/verify_source_integrity.py` and `tests/integration/test_source_integrity.py` check only the files listed in `MANIFEST.sha256` (an explicit D01–D05 list, test lines 29–35). No test, script or `Makefile` target scans `docs/` recursively (`grep` for `rglob`/`os.walk`/`glob("**")`; matches are limited to `src/` and `scripts/` scans). The new directory therefore cannot change any existing integrity check. This was **inferred from code; tests were not run**.

---

## 4. Supplied archive identity

| Property | Value |
|---|---|
| Located path | `<HOME>/Downloads/P4_6_C0_R1_CONSOLIDATED_SOURCES.zip`. This is the only match for `P4_6_C0_R1_CONSOLIDATED_SOURCES*` under `<HOME>/Downloads`, `<HOME>/Documents`, `<HOME>/Desktop` and the session scratch area (search depth 5). |
| Size | 75,198 bytes |
| SHA-256 | `adc3daf278076baa5784480ba9dc445423dae19d7358f70d5fb4eb57e5d0ca99` |
| File modification time | 2026-12-16T23:14:49+08:00 |
| Format | Zip, deflate, "at least v2.0 to extract" |
| Entries | 24 files, 0 directory entries; 180,959 bytes uncompressed |
| Member timestamps (zip local time, no zone) | 26-Dec-16, between 14:38 and 15:13 |

The archive identity is unique: one file, one hash.

---

## 5. Archive inspection results

### 5.1 Pre-extraction safety checks (`zipinfo -l`, `unzip -t`)

| Check | Result |
|---|---|
| Expected root directory | All 24 entries are under `P4_6_C0_R1_CONSOLIDATED/` (0 outside the root) |
| Duplicate archive paths | 0 |
| Absolute paths | 0 |
| Path traversal (`..`) or backslash entries | 0 |
| Symbolic links / special files | 0. Every entry is a regular `-rw-r--r--` file. After extraction, `find ! -type f ! -type d` returned nothing. |
| Executable files | 0 (no execute bits). Contents are `.md`, `.json` and `.sha256` only. |
| CRC test | `No errors detected in compressed data` |
| Missing manifests | None: root, R1_A, R1_B and R1_C manifests are all present |
| Unregistered files | None (§6) |

### 5.2 Structure compared with the expected layout

| Expected | Actual | Status |
|---|---|---|
| `README.md`, `MANIFEST.sha256` | Present | Match |
| `R1_A/` with `SOURCE_REGISTER.md`, `SOURCE_REGISTER.json`, `MANIFEST.sha256`, `academic/` | Present; `academic/` has AM01–AM04 | Match |
| `R1_B/` with `SOURCE_REGISTER.md`, `.json`, `MANIFEST.sha256`, `design/`, `decisions/` | Present; `design/` has B1–B6 digests; `decisions/` has `PLANNING_APPROVAL_RECOVERY.md` and `RECONCILIATION_NOTES.md` | Match |
| `R1_C/` with `SOURCE_REGISTER.md`, `ANTECEDENT_CROSSWALK.md`, `P4_5_C_REPORTED_SIMULATION_EVIDENCE.md`, `MANIFEST.sha256` | Present (no JSON register, as expected) | Match |
| "Approximately 24 files" | Exactly 24 | Match |

Extraction was done into the new, empty scratch directory `<SCRATCH>/r1d/extract/` with `unzip -q`. Nothing in the archive was executed.

### 5.3 Pre-existing repository-root copies (comparison only; not modified)

| Pre-existing path | Comparison with the extracted archive | Result |
|---|---|---|
| `P4_6_C0_R1_CONSOLIDATED/` (24 files) | Full SHA-256 list `diff` | **Identical** (24/24) |
| `P4_6_C0_R1_A_ACADEMIC_SOURCES/` (7 files + `.DS_Store`) | Per-file hash lookup | 7/7 identical to the corresponding `R1_A/…` files. `.DS_Store` is a Finder file, not in the package, and ignored by Git. |

**Proposed resolution (not performed).** These two folders duplicate the registered sources outside any documentation convention. The researcher may wish to delete or archive them after accepting R1-D. R1-D does not touch them.

---

## 6. Package integrity verification

All checks were run with `shasum -a 256 -c MANIFEST.sha256`, from each manifest's own directory, on the extracted copy.

| Manifest | Run from | Entries | OK | FAILED | Missing |
|---|---|---|---|---|---|
| Root `MANIFEST.sha256` | `P4_6_C0_R1_CONSOLIDATED/` | 23 | 23 | 0 | 0 |
| `R1_A/MANIFEST.sha256` | `R1_A/` | 6 | 6 | 0 | 0 |
| `R1_B/MANIFEST.sha256` | `R1_B/` | 10 | 10 | 0 | 0 |
| `R1_C/MANIFEST.sha256` | `R1_C/` | 3 | 3 | 0 | 0 |

**Coverage:**
- The root manifest lists all 23 other files, including the three nested manifests.
- The nested manifests list their own content files (6 + 10 + 3 = 19).
- The only file not listed by any manifest is the root `MANIFEST.sha256` itself. It cannot list itself; its integrity rests on the archive SHA-256 (§4).

**Cross-checks against the package registers:**
- The SHA-256 values and byte counts in `R1_A/SOURCE_REGISTER.json` and `R1_B/SOURCE_REGISTER.json` match the files for all 10 sources (AM01–AM04, B1–B6).
- The Markdown registers state the same values.

**Observations (no integrity effect):**
- The member timestamps of `R1_B/decisions/*` (15:11) are later than `R1_B/MANIFEST.sha256` (14:39), but their hashes verify.
- Zip member times have no zone and are not treated as source dates.

**Result:** no mandatory integrity check failed, so the import proceeded. No manifest was regenerated.

---

## 7. Actual registration location

**Directory:** `docs/research/external_sources/P4_6_C0_R1/`. This is the proposed location, adopted unchanged.

**Why it fits the repository's policies:**
- `docs/research/` holds original research sources, and the new subdirectory keeps the external exports physically separate from the MANIFEST-pinned D01–D05 files.
- No policy forbids new subdirectories in `docs/research/` (§3).

**Location discrepancy:** the package `README.md` (line 4) proposes `docs/research/external_sources/P4_6_C0/`. The R1-D authorization names `…/P4_6_C0_R1/`, and the authorization was followed. This is recorded as AD-14.

**Registered structure:**

```text
docs/research/external_sources/P4_6_C0_R1/
├── README.md                      (imported; unchanged)
├── MANIFEST.sha256                (imported; unchanged)
├── R1_A/                          (imported; 7 files: register .md/.json, manifest, academic/AM01–AM04)
├── R1_B/                          (imported; 11 files: register .md/.json, manifest, design/B1–B6, decisions/2)
├── R1_C/                          (imported; 4 files)
└── registration/                  (new metadata, created by R1-D)
    ├── REGISTERED_SOURCE_INVENTORY.md
    ├── REGISTERED_SOURCE_INVENTORY.json
    ├── MISSING_ARTIFACT_CROSSWALK.md
    ├── AUTHORITY_AND_COMPLETENESS_REGISTER.md
    └── REGISTRATION_MANIFEST.sha256
```

**Copy method:**
- `test ! -e` on the destination, then `mkdir -p`, then `cp -Rpn` (no-clobber, preserving mode).
- The destination did not exist beforehand, so there was nothing to overwrite or conflict with.
- No imported file was edited; metadata lives only in `registration/`.

---

## 8. Registered source inventory

**Full records** (source location, version, dates, document-stated status, related decisions, limitations) are in:
- `registration/REGISTERED_SOURCE_INVENTORY.md`
- `registration/REGISTERED_SOURCE_INVENTORY.json`

Both were generated from the registered bytes (hashes computed, not transcribed). Source IDs have the form `ESR-P46C0R1-nn`, and paths below are relative to the registration directory.

| nn | Original artifact ID | Registered path | Bytes | SHA-256 | Origin | Completeness | Authority | Integrity |
|---|---|---|---:|---|---|---|---|---|
| 01 | PKG-README | `README.md` | 903 | `878d6033033ef9510b039c9a29f4138ecf4e8e0d0fd86f6acb9e704ab63c7f3d` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 02 | PKG-MANIFEST | `MANIFEST.sha256` | 2218 | `437af2ac03e1252b04e60fa1bdfbf752a6d323c96a6a3e41d201d172ac118e9d` | REGISTRATION_METADATA | NOT_APPLICABLE | NOT_APPLICABLE | PASS_ARCHIVE_ANCHORED |
| 03 | R1-A-MANIFEST | `R1_A/MANIFEST.sha256` | 582 | `59ff26cf8bd712d81bbf2e70078904a06cdbd4f6fdc6f6f2756ec9dbba98a4ac` | REGISTRATION_METADATA | NOT_APPLICABLE | NOT_APPLICABLE | PASS |
| 04 | R1-A-REGISTER | `R1_A/SOURCE_REGISTER.md` | 2429 | `e773ce651453df6796e940c06ddb16c5fd76155bfa236a133c2ba43805f385ae` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 05 | R1-A-REGISTER-JSON | `R1_A/SOURCE_REGISTER.json` | 2618 | `04ac416b22d96f39d8089904d81de223baf0b7b5788940bc304a4955d89a84bb` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 06 | AM01 | `R1_A/academic/AM01_MASTER_METHODOLOGY.md` | 41041 | `d47c6f579eaac1f76bc172c83c97df1308b751d50e4da142e5aa61499c98c2da` | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_DRAFT | PASS |
| 07 | AM02 | `R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md` | 32118 | `6cc318a0837755f5bf3033fa1016f0cdf79f68948a82b5d602f6dcd175f4afd8` | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_PROTOCOL | PASS |
| 08 | AM03 | `R1_A/academic/AM03_DECISION_REGISTER.md` | 31475 | `8582df43b1557def6d4de33f15888b93d836ddd94703cae0d3798630bc218cff` | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_REGISTER | PASS |
| 09 | AM04 | `R1_A/academic/AM04_READINESS_REGISTER.md` | 26972 | `24459805347b865fd3600fbc9f5d287521ae1986926802382b2b4cdc8ec34d9a` | DIRECT_DOCUMENT_EXPORT | COMPLETE_EXPORT | WORKING_REGISTER | PASS |
| 10 | R1-B-MANIFEST | `R1_B/MANIFEST.sha256` | 924 | `7295d3ff3178513996b632572b9407da575bae9556e64fd0d9edeafdb5f92721` | REGISTRATION_METADATA | NOT_APPLICABLE | NOT_APPLICABLE | PASS |
| 11 | R1-B-REGISTER | `R1_B/SOURCE_REGISTER.md` | 3329 | `3c284d08b0d74863dd62eaaf56a0e1b3e422755db0b9731d511ebd2f5f15a294` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 12 | R1-B-REGISTER-JSON | `R1_B/SOURCE_REGISTER.json` | 3264 | `48098c2a9ec40a50d93f1cf655c4baa354b4b654fa0d8760ef8f7974511b4bce` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 13 | P4.6-B1 | `R1_B/design/P4_6_B1_DIGEST.md` | 3524 | `ff143f0db867a879ffa968c688190986887bf57efc3e8d44635182cee3686ef3` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 14 | P4.6-B2 | `R1_B/design/P4_6_B2_DIGEST.md` | 3292 | `e02d98332eb0c76b3718f3b7c6413ee3d46c0058c4334b83f404544b809e4581` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 15 | P4.6-B3 | `R1_B/design/P4_6_B3_DIGEST.md` | 3456 | `021043d83e2bbad6a70a1f6da00508854a5f00f0639a1f78233153001039c6a4` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 16 | P4.6-B4 | `R1_B/design/P4_6_B4_DIGEST.md` | 3837 | `231760f728e4af3eb2eb59f603ef14264edd4ea4a3a344e1c7253faebe06a463` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 17 | P4.6-B5 | `R1_B/design/P4_6_B5_DIGEST.md` | 3304 | `1cbf9044cde6be9d126aa9fcb93345e69b7e53bae3854b07838b28dc2d39168c` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 18 | P4.6-B6 | `R1_B/design/P4_6_B6_DIGEST.md` | 4025 | `b77c023215b7491d5d7feec825fdf372dcfd6c5974c2ec2fad5487f354695ae3` | CONSOLIDATED_DESIGN_DIGEST | CONDENSED_DIGEST | PROPOSED_DESIGN | PASS |
| 19 | P4.6-RD-APPROVAL | `R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md` | 2504 | `a433562686062c3f6a0b5085cbe87651476a70b0d0cdb657313d59813f08cf5c` | RECOVERED_CONVERSATION_SUMMARY | SUMMARY_ONLY | PLANNING_DECISION_SUMMARY | PASS |
| 20 | R1-B-NOTES | `R1_B/decisions/RECONCILIATION_NOTES.md` | 2428 | `0bfd8e0dd58023cdbaddd35ee222b9ac4094170d931fd311229fcbca531f4736` | DERIVED_METHODOLOGICAL_CROSSWALK | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 21 | R1-C-MANIFEST | `R1_C/MANIFEST.sha256` | 280 | `b71cfcb63febb9b865b9e301204d236fbb72e0ca6494cd19c42c3e48360114d6` | REGISTRATION_METADATA | NOT_APPLICABLE | NOT_APPLICABLE | PASS |
| 22 | R1-C-REGISTER | `R1_C/SOURCE_REGISTER.md` | 2390 | `56e16ab3d2bad7a2036439f61491788c4bc5076a1a5dc79d62a6c5132073f0c5` | REGISTRATION_METADATA | NOT_APPLICABLE | AUTHORITY_UNVERIFIED | PASS |
| 23 | R1-C-CROSSWALK | `R1_C/ANTECEDENT_CROSSWALK.md` | 1693 | `7c2e30be686217859304d1c5b00e09d9fd350323cf728ff87e3801a540893fa4` | DERIVED_METHODOLOGICAL_CROSSWALK | PARTIAL_RECOVERY | AUTHORITY_UNVERIFIED | PASS |
| 24 | P4.5-C | `R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md` | 2353 | `94e19251ed28d70a62b86c7d8fa2931f30934de6a9b6f26075cd23ee4b534183` | HISTORICALLY_REPORTED_EVIDENCE | SUMMARY_ONLY | HISTORICAL_EVIDENCE | PASS |

**Source versions and dates:**

| Source | Version | Drive modified (UTC) | Export / snapshot date |
|---|---|---|---|
| AM01 | 1.0 | 2026-12-15T04:20:53.431Z | 2026-12-16 |
| AM02 | 1.0 | 2026-12-16T07:01:50.672Z | 2026-12-16 |
| AM03 | 1.0 | 2026-12-15T04:21:01.111Z | 2026-12-16 |
| AM04 | 1.0 | 2026-12-15T04:21:05.218Z | 2026-12-16 |
| B1–B6 | V1.0 (digest titles) | 2026-12-16T13:58:13Z – 14:04:46Z | 2026-12-16 |
| Recovery and derived records | `null` (none recorded) | `null` | Dated 2026-12-16 in their text |

All values come from `R1_A/SOURCE_REGISTER.json` and `R1_B/SOURCE_REGISTER.json`. The original Google Docs URLs are recorded in the inventory exactly as the package registers give them. They were not opened in R1-D.

---

## 9. Source authority and completeness assessment

The detailed register is `registration/AUTHORITY_AND_COMPLETENESS_REGISTER.md` §§1–2.

**Counts across the 24 files:**

| Dimension | Count |
|---|---|
| **Completeness** | |
| COMPLETE_EXPORT | 4 (AM01–AM04) |
| CONDENSED_DIGEST | 6 (B1–B6) |
| SUMMARY_ONLY | 2 (planning approval recovery, P4.5-C) |
| PARTIAL_RECOVERY | 1 (antecedent crosswalk) |
| NOT_APPLICABLE | 11 (manifests, registers, README, reconciliation notes) |
| **Origin** | |
| DIRECT_DOCUMENT_EXPORT | 4 |
| CONSOLIDATED_DESIGN_DIGEST | 6 |
| RECOVERED_CONVERSATION_SUMMARY | 1 |
| DERIVED_METHODOLOGICAL_CROSSWALK | 2 |
| HISTORICALLY_REPORTED_EVIDENCE | 1 |
| REGISTRATION_METADATA | 10 |

**Assessment by group:**
- **R1-A.** These are direct native Markdown exports, verified for byte count and hash.
  - Each keeps its own status: AM01 "Working draft for supervisor review"; AM02 "Working protocol", "Status: DRAFT — scientific execution not authorized"; AM03 "Working register … draft for researcher and supervisor review"; AM04 "Working register", "Status: DRAFT".
  - The package register's uniform `WORKING_DRAFT` label is preserved in the inventory as a package assertion.
  - A direct export establishes custody of a snapshot. It does not establish supervisor approval.
  - Visual fidelity and revision stability are not verified (`R1_A/SOURCE_REGISTER.md` line 3).
- **R1-B.** Each digest says on line 5 that it is a "condensed transfer of the conversation draft, not its complete verbatim text".
  - `PLANNING_APPROVAL_RECOVERY.md` is `RECOVERED_SUMMARY`: "original message text NOT RECOVERED. Not a new approval" (line 3).
  - The `P4.6-RD-nn` aliases are "proposed only, not approved renaming" (line 28).
  - B1 line 9 states "RD-01–RD-16 approved for planning only", but its only support is that paraphrase (AD-16).
- **R1-C.** These are derived recovery records, not MD02, MD03, MD06 or P4.2–P4.5 originals (`R1_C/SOURCE_REGISTER.md` line 2).
  - P4.5-C is `HISTORICALLY_REPORTED, not independently reproduced` (line 2), and its reproducibility gap is listed (lines 17–18).
  - It is **not** classified as statistical evidence.

---

## 10. Pass 1 missing-artifact crosswalk

The full table, with the columns you specified, is in `registration/MISSING_ARTIFACT_CROSSWALK.md`.

| Missing ID | Artifact | Registration disposition | Remaining gap (short) |
|---|---|---|---|
| M-01 | AM01 | SOURCE_REGISTERED_COMPLETE_EXPORT | No supervisor approval; V1.1 not final |
| M-02 | AM02 | SOURCE_REGISTERED_COMPLETE_EXPORT | DRAFT; nothing approved |
| M-03 | AM03 | SOURCE_REGISTERED_COMPLETE_EXPORT | Working register only |
| M-04 | AM04 | SOURCE_REGISTERED_COMPLETE_EXPORT | DRAFT; defers to the repository register |
| M-05 | MD02/03/06 | SOURCE_REGISTERED_PARTIAL_RECOVERY | Originals missing; MD06-B1/C not located |
| M-06 | P4.2 | SOURCE_REGISTERED_PARTIAL_RECOVERY | Originals missing |
| M-07 | P4.4 | SOURCE_REGISTERED_PARTIAL_RECOVERY | Originals missing; F not confirmed |
| M-08 | P4.5 / P4.5-C | SOURCE_REGISTERED_PARTIAL_RECOVERY (code and outputs still missing) | Script, RNG, outputs, versions |
| M-09 | D04 amendment | UNCHANGED | Amendment not yet drafted (B1 PA01–PA14 proposed only) |
| M-10 | AM02 amendment records / MD06-B1 | ORIGINAL_STILL_MISSING | No change record |
| M-11–M-16 | B1–B6 | SOURCE_REGISTERED_DIGEST | Full drafts missing |
| M-17 | RD-01–RD-16 approval | APPROVAL_SUMMARY_REGISTERED | Verbatim approval missing; aliases unapproved |
| M-18 | INPUT-MANIFEST-1.0 | SOURCE_REGISTERED_DIGEST | Schema and canonicalization pending; no code |
| M-19 | RUN-1.2 | SOURCE_REGISTERED_DIGEST | Illustrative fields only |
| M-20 | BINDING-1.2 | SOURCE_REGISTERED_DIGEST | Compatibility unreconciled |
| M-21 | GENERATION-MANIFEST-2.0 | SOURCE_REGISTERED_DIGEST | Schema pending |
| M-22 | LM-INTENT / OP06 | SOURCE_REGISTERED_DIGEST | Vocabulary, schema and statuses pending |
| M-23 | B0-F | SOURCE_REGISTERED_DIGEST | Identity and binding not formalized |
| M-24 | Qwen3 selection | SOURCE_REGISTERED_DIGEST | No manifests or approval |
| M-25 | MLX / thinking / warm reset | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal only) | Policy conflict; no code |
| M-26 | Design A / pilot / signatures | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal) + DIGEST | No approved allocation |
| M-27 | Statistical constructs | SOURCE_REGISTERED_COMPLETE_EXPORT (proposal) + DIGEST | No approved inference; no code |
| M-28 | A001–A010 authorization messages | UNCHANGED | Out of package scope |
| M-29 | AAI2026 originals; P01 PDF | NOT_APPLICABLE_TO_IMPORT | Out of package scope |

**Totals:** complete export 7, digest 13, partial recovery 4, approval summary 1, still missing 1, unchanged 2, not applicable 1, giving **29**. Registration is not blocker closure, and every Pass 1 blocker observation (PB-01–PB-10) remains open.

---

## 11. Authority and discrepancy register

The full register, with Pass 1 IDs, source line references, affected repository artifacts, the nature of each disagreement, whether amendment is required and the proposed C0 activity, is in `registration/AUTHORITY_AND_COMPLETENESS_REGISTER.md` §3. None of these is resolved here, and no draft is treated as authoritative because it is newer.

| ID | Concern | Pass 1 | Amendment / decision needed | Proposed C0 activity |
|---|---|---|---|---|
| AD-01 | RD identifier collision (P3.1 RD-01/02 vs P4.6 RD-01–16) | AC-05 | Researcher decision on namespace and wording | C0.2 |
| AD-02 | RUN-1.1 carries BINDING-1.0 vs AM's "BINDING-1.1"; BINDING-1.2 proposed | AC-06 | Contract decision after inspection | C0.3 |
| AD-03 | D04 family-disjoint vs construction-disjoint evaluation | AC-07 | **Formal D04 amendment** | C0.2 / C0.5 |
| AD-04 | MLX-LM candidate vs committed dependency-policy prohibition | AC-10 | **Dependency-policy amendment** | C0.4; C2 authorization |
| AD-05 | R1-RUNREC (version binding) vs warm-worker reset evidence folded into R1-RUNREC by B2/B3 | new | Contract decision | C0.3 |
| AD-06 | Failure-aware +∞ p95 (AM01/AM02/AM03 MCB21) vs capped deadline duration (B5) | new | Methodological decision | C0.6 |
| AD-07 | Case-weighted primary vs group-weighted supporting estimand; B5 "neutrality" | new | Decision on the primary estimand | C0.6 |
| AD-08 | Repository readiness register vs AM04; B6 BL01–BL16 unmapped | AC-11 | ID mapping; no closure | C0.2 |
| AD-09 | AM04 "P4.6-C characterization" vs B6 "C0–C6 implementation"; triple use of "C1" | new | Naming decision | C0.2 |
| AD-10 | P4.5-C executable evidence missing | M-08 | Recovery, or a separately authorized replacement study | C0.6 |
| AD-11 | B0 0.2.0 vs proposed B0-F | M-23 | Contract decision | C0.4 |
| AD-12 | LM-INTENT / OP06 interface missing; OP09/OP10 roles vs D05-P1 | M-22 | Specification | C0.4 |
| AD-13 | Full B1–B6 drafts vs condensed digests | M-11–M-16 | Recovery | C0.1 follow-up |
| AD-14 | Package README import location (`…/P4_6_C0/`) vs authorized `…/P4_6_C0_R1/` | — | None (authorization followed) | — |
| AD-15 | Pass 1 AC-04 says AM02 changed "after the R1 read". P4.6-A-R1 recorded the same modified time (07:01:50Z), so the registered AM02 is the revision P4.6-A-R1 read. | AC-04 | Correction recorded here; the Pass 1 report is unchanged | — |
| AD-16 | B1 digest asserts the planning approval; only a recovered paraphrase supports it | AC-05 | Researcher confirmation | C0.2 |

**Remaining Pass 1 authority concerns:**
- **Unaffected by R1-D:** AC-02, AC-03, AC-08, AC-09, AC-12 and AC-13 (AC-09, the language population, appears inside AD-03/RD-04 topics but is not resolved).
- **Narrowed but not resolved:** AC-01 and AC-04. The sources are now pinned in the repository, but they remain drafts.

---

## 12. Remaining original-source gaps

These are not closed by registration:

1. Full P4.6-B1–B6 design drafts: diagrams, illustrative schemas, expanded rationale, B1–B5 acceptance wording (104 draft criteria), and B6-AC01–24.
2. The verbatim RD-01–RD-16 planning-approval message, and approval of the alias namespace.
3. Original MD02-A–E, MD03-A–C and MD06-A/A1/A2/B1/C records.
4. Original P4.2-A–E, P4.3-A–F, P4.4-A–F and P4.5-A–F planning artifacts.
5. P4.5-C script or notebook, condition grid, RNG and stream allocation, outcome generator, dependency versions, raw outputs, logs and hashes.
6. A D04 amendment (not yet drafted) and an AM02 change record.
7. Supervisor approval evidence for AM01–AM04.
8. Revision stability of the Drive originals after the 2026-12-16 export (not checked).
9. From Pass 1, unchanged: the researcher authorization messages for A001–A010 (M-28) and the AAI2026 raw originals (M-29).

---

## 13. Post-import integrity verification

| # | Check | Method | Result |
|---|---|---|---|
| 1 | Recompute the hashes of the imported files | `find … \| xargs shasum -a 256`, compared with the extracted hash list | 24 files, hash list **identical** |
| 2 | Exact byte equality | `cmp -s` for each of the 24 files (extracted vs registered) | 24 identical, 0 differing |
| 3 | Copied manifests | `shasum -a 256 -c` in the registered root, R1_A, R1_B and R1_C | 23/23, 6/6, 10/10, 3/3 OK; 0 failed |
| 4 | Registration manifest | `shasum -a 256 -c REGISTRATION_MANIFEST.sha256` in `registration/` | 4/4 OK |
| 4a | Files uncovered by any manifest | Union of root, registration and self entries compared with `find` | None |
| 4b | JSON validity | `json.load` on `REGISTERED_SOURCE_INVENTORY.json` | Valid; 24 records |
| 5 | No original source overwritten | Destination absent beforehand; `cp -n`; `git ls-files -m` / `-d` | 0 modified, 0 deleted tracked files |
| 6 | Root `MANIFEST.sha256` unchanged | SHA-256 before and after; `git diff -- MANIFEST.sha256`; `shasum -c` | `36bfac8b…4d76` before and after; no diff; 28/28 OK |
| 7 | Final Git status | `git status --porcelain --untracked-files=all` | 63 untracked entries: 34 pre-existing + 29 new. Detail in §14. |
| 8 | Pre-existing vs new | Path comparison with preflight | New paths: only `docs/research/external_sources/P4_6_C0_R1/**` (29 files) and this report |
| 9 | No code, tests, schemas or configs changed | `git ls-files -m` = 0; `git diff --stat` empty | Confirmed |
| 10 | Nothing staged, committed or pushed | `git diff --cached` empty; HEAD `4c58351`; `origin/main..main` = 22 (unchanged) | Confirmed |

**Earlier review reports, hashed after import.** These are unchanged by R1-D: their modification times (15:17, 15:30, 22:24) predate the archive (23:14) and this activity.

| Report | SHA-256 |
|---|---|
| Pass 1 report | `8778e12e6552cd8a5b8c31256deed7c82b6160cfa0db632a24903f8e7a8c3621` |
| P4.6-A | `e87d84b6229b35d0dea46fd1a0d3b2c49d8ca8df2d51b6c1285728d18c520eed` |
| P4.6-A-R1 | `f9e8167078dde65777c6fe04978ccef9c3d8cb43ff7383e56bf47ade1e971d17` |

**Registration manifest entries:**

| SHA-256 | File |
|---|---|
| `c0314796908bbcabd8d5e7ef9119fbd8ea5b584509e1b3827d80017e836d1d53` | `AUTHORITY_AND_COMPLETENESS_REGISTER.md` |
| `0f32b8984d8e2a37bb9090a153c276d9969b92f3d9b88fb988bece32f58446a6` | `MISSING_ARTIFACT_CROSSWALK.md` |
| `68c811a3f28b18df66d7f0751b3fe71044a58230e53b2ebcc445359646c9f688` | `REGISTERED_SOURCE_INVENTORY.json` |
| `a6b6ccf168579f8f5c8e0ac1d339da4a3d52243210e7506d8db6d5c378522e97` | `REGISTERED_SOURCE_INVENTORY.md` |

This report is not covered by the registration manifest. It is a review document in `docs/review/`, and its creation is recorded in §14.

---

## 14. Repository working-tree changes

| Category | Paths | Files | Created by |
|---|---|---|---|
| **New: imported sources** | `docs/research/external_sources/P4_6_C0_R1/{README.md, MANIFEST.sha256, R1_A/**, R1_B/**, R1_C/**}` | 24 | R1-D |
| **New: registration metadata** | `docs/research/external_sources/P4_6_C0_R1/registration/*` | 5 | R1-D |
| **New: report** | `docs/review/P4_6_C0/C0_1_REPOSITORY_AND_SOURCE_INVENTORY/P4_6_C0_1_R1_D_SOURCE_REGISTRATION_REPORT.md` | 1 | R1-D |
| Pre-existing untracked (unchanged) | `P4_6_C0_R1_CONSOLIDATED/` (24), `P4_6_C0_R1_A_ACADEMIC_SOURCES/` (7), two P4.6-A reports, the Pass 1 report | 34 | Before R1-D |
| Tracked modifications / deletions / staged | — | 0 | — |

**Total created by R1-D:** 30 files (24 + 5 + 1) and the directories `docs/research/external_sources/`, `…/P4_6_C0_R1/` and `…/registration/`.

**Outside the repository:**
- The scratch extraction `<SCRATCH>/r1d/extract/` and the scratch script `<SCRATCH>/r1d/make_inventory.py`.
- The script reads the registered files, computes their hashes and writes only the two inventory files, refusing to overwrite. It was run with the repository's existing virtual environment interpreter, in isolated mode (`-I`); no repository code was imported.

---

## 15. Audit limitations

1. **Content fidelity.** The Google Docs originals were not reopened in R1-D. Whether the Markdown exports faithfully match the live documents (formatting, embedded objects, revisions after export) is unverified, as the package registers themselves state. The modified times for AM01–AM04 match those recorded in P4.6-A-R1.
2. **Package content was not checked against the full originals.** The B1–B6 digests and recovery records were classified from their own statements. Their faithfulness to the full conversation drafts cannot be checked, because those drafts are missing.
3. **Repository effect inferred, not tested.** That the new directory affects no repository check is inferred from reading the code. No test was run.
4. **Line references** inside the registration metadata point to the registered bytes. They were checked against the extracted files, but substantive cross-checks against repository code are limited to the locators recorded in Pass 1.
5. **Archive search scope.** Only standard user folders, to depth 5, and the scratch area were searched for the archive. A second copy elsewhere would not change the result, because the identity is defined by the SHA-256.
6. **Classification.** Origin, completeness and authority classes are this registration's judgments, based on the documents' own wording. They are recorded for researcher review, not as decisions.

---

## 16. Recommended Pass 2 inspection targets

These are recommendations only. Pass 2 is not authorized by R1-D. They narrow the Pass 1 §17 list now that the sources are in custody.

| Priority | Target | Reason |
|---|---|---|
| P1 | `docs/research/D04_FORMAL_SPECIFICATION.md` §§5, 10–11 with `…/R1_A/academic/AM01_MASTER_METHODOLOGY.md` §§3–8, 12, 16, 23 and `…/R1_B/design/P4_6_B1_DIGEST.md` | AD-03 partition basis; AD-06 timing |
| P1 | `…/R1_A/academic/AM02_EXPERIMENTAL_PROTOCOL.md` §§2–4, 7, 11–14 with `…/R1_B/design/P4_6_B2_DIGEST.md`, `P4_6_B3_DIGEST.md`, `P4_6_B5_DIGEST.md` | AD-02, AD-04, AD-05, AD-06, AD-07, AD-11, AD-12 |
| P1 | `…/R1_A/academic/AM04_READINESS_REGISTER.md` §§3–5 with `docs/implementation/PASS_4_READINESS_REGISTER.md` and `…/R1_B/design/P4_6_B6_DIGEST.md` | AD-08, AD-09 |
| P1 | `…/R1_B/decisions/PLANNING_APPROVAL_RECOVERY.md` with `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md` and `DECISION_REGISTER_AMENDMENTS.md` (DR27–DR28) | AD-01, AD-16 |
| P2 | `src/a01/verification/execution.py`, `verification/binding.py`, `experiments/lm_binding.py`, `schemas/run_record_v1_1.schema.json`, `execution_binding.schema.json`, `lm_execution_binding.schema.json` | AD-02, AD-05 |
| P2 | `src/a01/experiments/runner.py`, `artifacts.py`, `worker_adapter.py`, `isolation.py` | INPUT-MANIFEST predecessors; warm worker |
| P2 | `src/a01/representations/operations.py`, `t2_masked.py`, `t3_delegated.py`; `docs/implementation/DELEGATION_OPERATION_REGISTER.md`; `docs/research/D05_PASS_1_ADVISORY_TASK.md` | AD-12 |
| P2 | `src/a01/baselines/*`; `configs/baselines/b0_v0_1.json` | AD-11 |
| P2 | `src/a01/generators/synthetic.py`, `splitting.py`, `manifests.py` with `…/R1_B/design/P4_6_B4_DIGEST.md` | GENERATION-MANIFEST-2.0; lineage |
| P2 | `src/a01/evaluation/metrics.py`, `resource_metrics.py`; `docs/implementation/METRIC_REGISTER.md` | AD-06, AD-07 |
| P2 | `tests/unit/test_dependency_policy.py` | AD-04 |
| P3 | `…/R1_C/P4_5_C_REPORTED_SIMULATION_EVIDENCE.md`, `ANTECEDENT_CROSSWALK.md`, `SOURCE_REGISTER.md` | AD-10; antecedent gaps |
| P4 | `…/R1_B/decisions/RECONCILIATION_NOTES.md` | Index of proposed review items |

**Recommended recovery activity alongside Pass 2:** recover the full B1–B6 drafts and the verbatim RD approval, because AD-13 and AD-16 limit what C0.2–C0.7 can freeze.

---

## 17. Acceptance criteria assessment

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| SR-AC01 | Repository preflight recorded | PASS | §3 |
| SR-AC02 | Supplied archive uniquely identified | PASS | §4: one path, 75,198 B, SHA-256 `adc3daf2…ca99` |
| SR-AC03 | Archive extraction safety inspected | PASS | §5.1: zero absolute, traversal, duplicate, symlink or executable entries; CRC OK |
| SR-AC04 | Root and nested manifests verified | PASS | §6: 23/23, 6/6, 10/10, 3/3 |
| SR-AC05 | Actual package inventory recorded | PASS | §5.2, §8: 24 files with bytes and hashes |
| SR-AC06 | Original exported bytes preserved | PASS | §13 #1–#2: 24/24 `cmp` identical; package registers cross-checked (10/10) |
| SR-AC07 | No existing repository files overwritten | PASS | §13 #5: new destination; `cp -n`; 0 modified/deleted tracked; pre-existing untracked unchanged (§5.3, §13) |
| SR-AC08 | Registered source inventory complete within import scope | PASS | `registration/REGISTERED_SOURCE_INVENTORY.{md,json}`: 24/24 records; the generator refuses on mismatch |
| SR-AC09 | Authority and completeness classifications preserved | PASS | §9; document-stated status quoted per record; package labels retained |
| SR-AC10 | Recovered summaries distinguished from original sources | PASS | §9; origin classes; P4.5-C as HISTORICAL_EVIDENCE |
| SR-AC11 | Pass 1 missing-artifact crosswalk completed | PASS | §10; `registration/MISSING_ARTIFACT_CROSSWALK.md`: M-01–M-29, 29 rows |
| SR-AC12 | Remaining source gaps explicitly recorded | PASS | §12; the authority register §4 |
| SR-AC13 | Authority concerns retained without premature resolution | PASS | §11: AD-01–AD-16 unresolved; no draft declared authoritative |
| SR-AC14 | Original repository root manifest preserved | PASS | §13 #6: hash unchanged; no diff; 28/28 OK |
| SR-AC15 | Registered files pass post-import integrity verification | PASS | §13 #1–#4 |
| SR-AC16 | Registration metadata has separate integrity coverage | PASS | `registration/REGISTRATION_MANIFEST.sha256`: 4/4 OK; separate from the package manifests |
| SR-AC17 | Working-tree changes are within authorized scope | PASS | §14: new files only in the authorized directory and the report path |
| SR-AC18 | No implementation or experimental execution performed | PASS | §§2, 18; only the hash and inventory scripting described in §14 |
| SR-AC19 | No unsupported readiness closure entered | PASS | §10, §11; no register edited |
| SR-AC20 | Complete Markdown registration report created | PASS | This document, §§1–19 |

**Result: 20 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_APPLICABLE.** These criteria concern source registration only. They do not establish scientific or implementation readiness.

---

## 18. Authorization compliance declaration

- **Created:** 30 files inside the authorized locations (§14) and three directories.
- **Not modified, moved or deleted:**
  - existing specifications, D01–D05, the root `MANIFEST.sha256`, A001–A010, decision and readiness registers;
  - the P4.6-A, P4.6-A-R1 and Pass 1 reports;
  - source code, schemas, tests and configurations;
  - the pre-existing untracked package copies.
- **Not done:** no dependency or model installed; no test, simulation, inference or experiment run; no dataset generated; no protocol amendment approved or implemented; no readiness item closed.
- **No Git mutation:** no stage, commit or push.
- **No external service contacted.** The Google Docs URLs were copied from the package registers, not opened.
- **Not started:** Pass 2.

**Deviations from the authorized activity:** none.
- **Location.** The registration location followed the R1-D instruction rather than the package README's alternative (AD-14).
- **Correction during the work.** A typing error in a newly created registration file (`MISSING_ARTIFACT_CROSSWALK.md`, row M-04 disposition) was corrected before the registration manifest was generated. No imported or pre-existing file was involved.

---

## 19. Final R1-D disposition

**R1-D COMPLETE: external-source custody established.**

The P4.6-era academic and design sources are now in the repository as pinned, verified, provenance-labelled snapshots:
- AM01–AM04 as direct exports;
- B1–B6 as condensed digests;
- the RD planning approval as a recovered summary;
- antecedent and P4.5-C material as partial or reported evidence.

**What custody does not change:**
- Every source keeps its draft, proposed or historical authority status.
- Twenty-five of the 29 Pass 1 missing-artifact entries are now partially or fully evidenced in custody (all except M-09, M-10, M-28 and M-29). Original-source gaps remain for M-05–M-08, M-10 and the full B1–B6 drafts.
- AD-01–AD-16 are open.
- No contract is frozen and no readiness item is closed.

**Recommended next action, for the researcher:**
1. Review and, if acceptable, accept the registration (and decide whether to commit it).
2. Decide what to do with the duplicate root-level package copies.
3. Confirm or replace the recovered RD planning-approval summary and the alias namespace (AD-01, AD-16).
4. Separately decide whether to authorize the bounded P4.6-C0.1 Pass 2 using the targets in §16.

This report does not start Pass 2.
