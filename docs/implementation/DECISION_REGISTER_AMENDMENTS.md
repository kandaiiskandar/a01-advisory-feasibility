# Decision register — amendments (append-only)

Supplements `DECISION_REGISTER.md` V1.0, which remains byte-identical (DR17). Entries are appended per phase; earlier rows are never edited. Use a new row to change a status. "Proposed" means awaiting researcher review; nothing here is a domain or scientific approval.

## P3.0 — repository initialization (11 December 2026)

| ID | Decision / status | Basis and consequence |
|---|---|---|
| DR09-A1 | DR09 adopted with locked versions: CPython 3.12.16 (uv-managed), uv 0.13.14, pydantic 2.14.4, psutil 7.2.2; dev: pytest 9.2.0, hypothesis 6.170.44, ruff 0.17.7, mypy 2.4.1, types-psutil 7.2.2.20261206. 22 packages in `uv.lock`; build backend hatchling. | D05.3, DR09. `uv.lock` is the version authority; `pyproject.toml` declares lower bounds (pydantic `<3`). pandas/NumPy and jsonschema deliberately deferred until a phase needs them. Status: implemented, review. |
| DR17 | All 28 V1.0 manifest files (including the three implementation registers) are immutable. Phase updates go to companion files: this file, `TRACEABILITY_LOG.md`, `BLOCKERS_AND_MISSING_INPUTS.md`. Enforced by `scripts/verify_source_integrity.py` and `tests/integration/test_source_integrity.py`. | Reconciles AGENTS.md / DR13 ("do not overwrite originals") with the P3.0 instruction to update registers, while keeping README's `shasum -a 256 -c MANIFEST.sha256` check valid. An in-place append-only design was prototyped and rejected because it would make the documented manifest check fail. Status: proposed. |
| DR18 | Project interpreter is a uv-managed, self-contained CPython 3.12.16 (`python-preference = "only-managed"`, `python-downloads = "manual"`); `.python-version` pins `3.12.16`. | Host Homebrew Python 3.12.15 and 3.14 are broken: `pyexpat` needs `_XML_SetAllocTrackerActivationThreshold`, which `/usr/lib/libexpat.1.dylib` lacks, so `xml`, `plistlib` and `platform.mac_ver()` fail and uv refuses the interpreter. Apple's `/usr/bin/python3` is 3.9.6 (below the plan's 3.11/3.12). Repairing the system Python is out of scope. The interpreter download (24.1 MiB) is not a language model. The global `~/.local/bin/python3.12` shim that uv created was removed, so the host PATH is unchanged. Status: implemented, review. |
| DR19 | Research sources set to read-only file mode: `docs/research/*.md`, `docs/prior_research/*.md`, all reference PDFs and `MANIFEST.sha256`. | Defence in depth for AGENTS.md immutability; bytes unchanged. Reversible with `chmod u+w`. Status: implemented, review. |
| DR20 | Version-control policy for `data/` (raw AAI2026 CSVs, generated datasets) and `results/` | **OPEN**: researcher decision, needed before P3.2. Nothing is git-ignored under these paths yet. |
| DR21 | A git repository was initialized (branch `main`); **no commit was made**. | The report template asks for a commit if present, and manifests will need a git commit (D05.3). The initial commit awaits researcher approval. Status: open. |
| DR22 | No `a01` console entry point yet. | `cli.py` is P3.7 scope; declaring an entry point to a non-existent module would break installs. The planned `uv run a01 …` commands are not available until P3.7. |
| DR23 | Default Hypothesis profile `a01-deterministic` (derandomize, no example database). | Reproducible property tests (D05.3); repeated seeds are still not independent cases (AGENTS.md). |
| DR24 | Strict tooling: mypy `strict`, pytest `--strict-markers --strict-config`, warnings as errors, `xfail_strict`; ruff rules include `DTZ` (naive datetimes) and `S`. | Catches timezone-naive request/evidence times early (D05.1 requires ISO 8601 with offset). |
| DR25 | `reference_oracle/` is a top-level directory outside `src/a01`; at P3.0 it contains only a boundary README. | IMPLEMENTATION_PLAN tree. How it is packaged (separate process or distribution) and which shared schema module it may import are **OPEN** for P3.1/P3.2 (R06, LK02). |

## Source conflicts and ambiguities found in P3.0 (recorded, NOT resolved)

Per AGENTS.md: both records are kept, a resolution is proposed, and nothing is implemented until approved.

| ID | Older record | Newer / other record | Proposed resolution | Needed by |
|---|---|---|---|---|
| CF01 | D04 §11: "scenario-family-disjoint development, calibration and held-out test partitions". D04 §3 also calls the per-case independent grouping a "scenario family g_i". | D05.2: group-disjoint by parent group; "broad S categories may occur across splits but related parent instances must not". ACCEPTANCE DT04 says "group disjoint". | Read D04's "scenario family" as D05's parent group (terminology ambiguity) and follow D05.2. Disjoint S01–S12 families would leave some families with no test cases. Report family overlap across splits descriptively. **Approval required.** | P3.2 |
| CF02 | D04 §10.2 case record includes `family_id`, `split`, `scenario tags`. | D05.2: family/profile/split are "administrative only"; LK03 requires them absent from solver-facing output. | Keep them in a separate administrative metadata block that the solver allowlist excludes. No conflict once they are separated. | P3.1 schema |
| CF03 | D05.1 record-level evidence status: VALID/MISSING/STALE/INCONSISTENT/OUT_OF_DOMAIN/INVALID. | D04 §4.1 and D05.3 scenario-level `EvidenceValidity`: VALID/INSUFFICIENT/INCONSISTENT/OUT_OF_DOMAIN. D05.2 annotation labels add INDETERMINATE. | Three distinct enums at three levels (record, scenario, annotation), plus an explicit, tested record→scenario mapping (e.g. MISSING/STALE → INSUFFICIENT unless an approved rule restores validity). **Approval required.** | P3.1 |
| CF04 | D04 §8: T3 = T2 + "verified deterministic delegation **or established property-preserving abstraction**". | D05.3 / DR10: T3 = T2 + static delegation only. D05.1 lists B4a static simplification separately. | Implement T3 per D05.3/DR10. Treat established abstraction as a separate representation/baseline, so delegation is not conflated with abstraction. Confirm. | P3.4 |
| CF05 | D04 §6 C_use: maximum U* over C. | D05.1: U_H* over C_H. | Already DR04: implement the C_H definition and keep the C-only maximum as a diagnostic. No new decision. | P3.2/P3.4 |
| CF06 | D05.1 clause families SC01–SC06 (applicability, evidence, restrictions, exposure, horizon, other). | D05.2/D05.3 synthetic contracts SC-SYN-01…04 over artificial Booleans b1…b4. | SC-SYN-01…04 are the only P3.1 contracts. Do not label any SC-SYN clause as an SC01–SC06 maritime clause. The "explicit composite rule version" (how the four compose for one case) must be specified. **Approval required.** | P3.1 |

## P3.1: deterministic schema and synthetic contract infrastructure (11 December 2026)

Researcher decisions are recorded in full in `amendments/AMENDMENT_001_P3_1_SPECIFICATION.md` (A001/DR-001…DR-006). Rows below record status changes and implementation choices. Earlier rows are not edited.

| ID | Decision / status | Basis and consequence |
|---|---|---|
| DR09-A2 | P3.0 environment **accepted** by the researcher: uv-managed CPython 3.12.16, existing uv install, unchanged system Python. | P3.0 review. Status: accepted. |
| DR17-A1 | Separate companion files for amendments and traceability **accepted**. Originals and `MANIFEST.sha256` unchanged. | P3.0 review; A001/DR-006. Status: accepted (was proposed). |
| DR19-A1 | Read-only originals **accepted**. | P3.0 review. Status: accepted. |
| DR21-A1 | DR21 **resolved**: the P3.0 initial commit `25497f2` was made after a staged-file review. It sits on the researcher's commit `82c1de6` and is not pushed. | P3.0 review. Status: resolved. |
| DR09-A3 | Dev dependency `jsonschema` 4.26.0 (plus `attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`) and `types-jsonschema` added; 28 packages in `uv.lock`. Used only by tests to validate generated schemas and fixtures under Draft 2020-12; not a runtime dependency. | A001/DR-005 ("generated JSON Schema consistency"). Status: implemented, review. |
| DR26 | A001/DR-001…DR-006 adopted. CF01, CF02, CF03 and CF06 are resolved by A001 (CF03 record→scenario precedence as proposal P-01). CF04 open (P3.4). CF05 unchanged (DR04). | A001. Status: approved by researcher. |
| DR27 | **RD-01 (BLOCKED):** content-derived semantic recommendation types (S11b semantic bypass). Governance scope uses only *declared* types, checked as a whole set. Each candidate assessment records `semantic_type_basis = "DECLARED_ONLY_PENDING_RD01"`. Option B is proposed in `P3_1_IMPLEMENTATION_PLAN.md` §9. | AGENTS.md, DR05, A001/DR-003 step 5. No source defines the reference plan needed to derive types; inventing one would fabricate task semantics. Status: open, researcher decision required. |
| DR28 | **RD-02:** one composed fixture contract `configs/contracts/sc_syn_fixture_v1.json` (semantics `SC-SYN-COMPOSE/1`) instead of the separate `sc_syn_01…04.json` files in the IMPLEMENTATION_PLAN tree. | A001/DR-003 composition. File layout only. Status: proposed. |
| DR29 | Proposals P-01…P-13 (`P3_1_IMPLEMENTATION_PLAN.md` §9) are implemented fail-closed: evidence precedence; NOT_YET_VALID → OUT_OF_DOMAIN; optional inconsistency invalidates the scenario; no widening; no applicable SC-SYN-01 → UNSUPPORTED; strong Kleene; ALL/exposure-area applicability; decision vocabulary; horizon → EXCLUDED; only C2 delivery-eligible; Boolean scenario-level variables; ACCEPTED/REJECTED quality; ms/en/mixed. | Each is the stricter reading where sources are silent. None relaxes delivered safety. Status: proposed, researcher review. |
| DR30 | `CaseAdministration` (scenario family, template/parent group, complexity profile, provenance) is a separate model, never part of the solver-facing `AdvisoryCase`. It has no `split` field in P3.1. | A001/DR-001, CF02, LK03. Enforced by schema-vocabulary and AST import-boundary tests. Status: implemented. |
| DR31 | Hypothesis profiles: `a01-deterministic` now has `deadline=None`, so results never depend on machine speed. The opt-in profile `a01-thorough` (2000 examples) was added. | DR23 reproducibility. Status: implemented. |

## P3.1-R1: semantic scope resolution and contract freeze (11 December 2026)

Researcher decisions are recorded in full in `amendments/AMENDMENT_002_SEMANTIC_SCOPE.md` (A002/SR-01…SR-08) and `amendments/AMENDMENT_003_CONTRACT_FREEZE.md` (A003). Earlier rows are not edited; status changes are recorded here.

| ID | Decision / status | Basis and consequence |
|---|---|---|
| DR27-A1 | **RD-01 resolved.** Governance applies to the complete semantic scope ρ_derived, derived deterministically by `SCOPE-DERIVE/1` from structured advice and the trip relative to an immutable `ReferenceTrip`. The declared set must equal the derived set. `semantic_type_basis = "DERIVED:SCOPE-DERIVE/1"`. No language model is used. | A002/SR-01…03; A003/OD-4…OD-8. Status: implemented. |
| DR28-A1 | RD-02 **accepted**: one composed contract file per version. `sc_syn_fixture_v1.json` (`/1`) is preserved; `sc_syn_fixture_v2.json` (`/2`) is the only version the R1 registry supports. | A002/SR-05. Status: implemented. |
| DR29-A1 | P-02, P-06 (corrected soundness statement), P-07 (plus selector), P-08 (plus six reason codes), P-12 and P-13 **accepted**. P-05 **amended** to exposure-authorizing candidates. P-01 stays provisional. | A003. Status: implemented; register updated. |
| DR32 | Unscheduled Delay: As = As_trip ∪ As_noexp. Exposure assessment is `NOT_APPLICABLE_NO_EXPOSURE` (never PASS). The contract field `non_exposure_advice` controls support; V = VALID is required (E-a). | A003/OD-1, OD-2. Status: implemented. |
| DR33 | Route: R-B. `ReferenceTrip.route_signature` is set; a candidate's signature is derived from its segments. An area, vessel or route change is never admitted. The contract-owned `CANDIDATE_ATTRIBUTE` selector re-encodes J(a). | A003/OD-4. Status: implemented. |
| DR34 | Versioning: case `A01-1.2`, contract `SC-SYN-COMPOSE/2` 2.0.0, `SCOPE-DERIVE/1`, `STRICT_ALL_EVIDENCE_CONSISTENCY`. P3.1 fixtures, the v1 contract and the P3.1 schemas are frozen, with hashes pinned in `HISTORICAL_ARTIFACTS.sha256`. The R1 models reject them with explicit version errors. | A003; researcher instruction to preserve historical records. Status: implemented. |
| DR20-A1 | DR20 **decided** (A002/SR-06). It is implemented as `ARTIFACT_POLICY.md` and `.gitignore` rules only. Ignore rules are not reference isolation. | A002/SR-06. Status: implemented (documentation and ignore rules only). |
| DR35 | Output treatment of an unscheduled Delay: ADVISE with the original plan_id; never VERIFIED_FALLBACK. `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` is reserved. | A003/OD-3. Status: design record; implementation in P3.5. |
| DR36 | New open questions: NQ-1 (time reallocation along the same route signature) and NQ-2 (CAUTION family composition with Delay). | A003. Status: open, not blocking R1. |
