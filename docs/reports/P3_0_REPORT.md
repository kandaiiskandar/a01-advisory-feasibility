# P3.0 report — Repository initialization

| Field | Value |
|---|---|
| Phase | P3.0 — repository initialization only |
| Date | 11 December 2026 |
| Status | Complete; awaiting researcher review |
| Commit | **None.** A git repository was initialized (branch `main`) with no commit (DR21) |
| Software-readiness assessment | **CONDITIONAL GO** for P3.1 (conditions in §9) |
| Scientific status | No hypothesis (H1–H6) tested or supported. No dataset, experiment, model or SPATA work |

## 1. Objectives (from the P3.0 instruction, IMPLEMENTATION_PLAN, ACCEPTANCE_CRITERIA AC00.1–AC00.6)
Inspect the workspace and preserve the supplied package. Identify missing inputs and unresolved requirements. Initialize Python 3.11/3.12 with uv, lock the dependencies and scaffold the planned tree. Prepare test, lint and type-check commands. Update the implementation documentation and traceability. Run the checks, report actual results, then stop.

## 2. Sources read
CLAUDE.md, AGENTS.md, RESEARCH_CONTEXT.md, IMPLEMENTATION_PLAN.md, ACCEPTANCE_CRITERIA.md, DECISION_REGISTER.md, TRACEABILITY_MATRIX.md, KNOWN_LIMITATIONS.md, README.md, SOURCE_REGISTER.md; D04 (all sections, §§1–16); D05 Passes 1–3; AAI2026_RESEARCH_CONTEXT.md and AAI2026_DATASET_PROVENANCE.md. D01–D03 and the PDFs were **not** read in full; per CLAUDE.md they are evidence records to consult when needed, not startup reading. Text in sources was treated as data, not instructions.

## 3. Workspace inspection (before any change)
- 29 files, 22 MB: 19 Markdown documents, 9 PDFs (P02–P10), `MANIFEST.sha256`, plus 2 Finder `.DS_Store` files (left untouched). No code, no git repository, no data.
- `shasum -a 256 -c MANIFEST.sha256`: **28/28 OK, exit 0**. A pre-change SHA-256 inventory of all 29 files was saved to the session scratchpad for the before/after comparison in §6.
- Tooling found: `uv` **absent**. Homebrew Python 3.12.15 and 3.14 present but **broken** (see DR18). Apple Python 3.9.6 (too old). git 2.47.1, GNU make present.
- Development machine (observed with `sysctl`/`sw_vers`): Apple M3 Pro, 36 GiB RAM (38 654 705 664 B), macOS 26.2 (25C56), arm64. **Not** declared as the target device.

## 4. What was implemented
- **Environment:** `uv` 0.13.14 (Homebrew). uv-managed CPython **3.12.16**, pinned in `.python-version`; `requires-python = ">=3.12,<3.13"`. Runtime dependencies: pydantic 2.14.4, psutil 7.2.2. Dev dependencies: pytest 9.2.0, hypothesis 6.170.44, ruff 0.17.7, mypy 2.4.1, types-psutil. `uv.lock` holds 22 packages (sha256 `8f573564…c7c`). No model, tokenizer or inference library.
- **Tooling configuration** (`pyproject.toml`):
  - pytest: strict markers/config, warnings as errors, `xfail_strict`, markers `unit/integration/property/regression/leakage`.
  - ruff: E/W/F/I/B/UP/SIM/C4/PT/RUF/DTZ/S/N rules.
  - mypy: `strict` with the pydantic plugin over `src`, `tests` and `scripts`.
  - Hypothesis: deterministic default profile.
- **Commands:** `Makefile` targets `sync/test/lint/format-check/typecheck/integrity/check`; documented in `docs/implementation/DEVELOPMENT.md`.
- **Scaffold:**
  - `src/a01/` with `py.typed` and nine docstring-only subpackages, each stating its scheduled phase.
  - Planned directories under `configs/`, `schemas/`, `data/`, `tests/` and `results/`.
  - `reference_oracle/README.md` (independence rules), `data/protected_references/README.md` (access rules), `data/raw/aai2026/README.md` (states no data is present and HIST is blocked).
- **Integrity tooling:** `scripts/verify_source_integrity.py` (stdlib only) and its tests.
- **P3.0 tests (47):** source integrity, including negative controls; dependency policy (no model libraries, DR09 stack present, Python 3.12 pin); package scaffold.
- **Protection:** research sources, PDFs and `MANIFEST.sha256` set to read-only file mode (bytes unchanged; DR19).
- **Documentation:** `DECISION_REGISTER_AMENDMENTS.md`, `TRACEABILITY_LOG.md`, `BLOCKERS_AND_MISSING_INPUTS.md`, `DEVELOPMENT.md`, and this report.

**Not implemented, by design:** synthetic contract evaluator, schemas/configs content, dataset generator, reference oracle, B0 parser/ranker/templates, T0–T3, verifier, metrics, adapters, runner, CLI. No model download or experiment.

## 5. Files created or modified
**Modified: none.** All 28 manifest files and `MANIFEST.sha256` are byte-identical (§6). File-mode change only (read-only) on `docs/research/*.md`, `docs/prior_research/*.md`, `references/**/*.pdf` and `MANIFEST.sha256`.

**Created (43 files, plus `.venv/`, `.git/` and tool caches, which are not research artifacts):**
- Root: `.gitignore`, `.python-version`, `Makefile`, `pyproject.toml`, `uv.lock`
- `src/a01/`: `__init__.py`, `py.typed`, and `{domain,contracts,generators,baselines,representations,verification,adapters,evaluation,experiments}/__init__.py`
- `scripts/verify_source_integrity.py`
- `tests/`: `conftest.py`, `unit/test_dependency_policy.py`, `unit/test_package_scaffold.py`, `integration/test_source_integrity.py`, and `.gitkeep` in `fixtures/`, `property/`, `regression/`, `leakage/`
- `reference_oracle/README.md`, `data/protected_references/README.md`, `data/raw/aai2026/README.md`
- `.gitkeep` in `configs/contracts`, `schemas`, `data/{fixtures,synthetic,historical,domain_reviewed,manifests}`, `results/{runs,summaries,manifests}`
- `docs/implementation/{DECISION_REGISTER_AMENDMENTS,TRACEABILITY_LOG,BLOCKERS_AND_MISSING_INPUTS,DEVELOPMENT}.md`, `docs/reports/P3_0_REPORT.md`

**Outside the project:**
- Homebrew formula `uv` installed.
- uv-managed CPython 3.12.16 installed under `~/.local/share/uv/python/`.
- uv also created a `~/.local/bin/python3.12` symlink, which shadowed Homebrew's `python3.12` on PATH. It was **removed**, so `which python3.12` again resolves to `/opt/homebrew/bin/python3.12`.

Downloads made: the uv bottle, the CPython 3.12.16 build (24.1 MiB) and 22 PyPI packages. **No language model or weights.**

## 6. Verification: exact commands and actual results
Final run on a freshly deleted and rebuilt `.venv` (caches also deleted), from the repository root:

| # | Command | Exit | Actual result |
|---|---|---|---|
| 1 | `uv lock --check` | 0 | Resolved 22 packages; lock consistent |
| 2 | `uv sync --locked` | 0 | Environment built from the lock (CPython 3.12.16) |
| 3 | `uv run --locked pytest -v` | 0 | **47 passed**, 0 failed, 0 skipped, 0 xfail |
| 3a | `pytest -m unit` / `-m integration` | 0 / 0 | 37 passed / 10 passed |
| 3b | `pytest -m property` / `regression` / `leakage` | 5 (no tests collected) | **0 tests each**: none in P3.0 scope; NOT RUN, not passed |
| 4 | `uv run --locked ruff check .` | 0 | All checks passed |
| 5 | `uv run --locked ruff format --check .` | 0 | 23 files already formatted |
| 6 | `uv run --locked mypy` (strict) | 0 | No issues in 15 source files |
| 7 | `uv run --locked python scripts/verify_source_integrity.py` | 0 | 28 entries, 28 passed, 0 failed |
| 8 | `shasum -a 256 -c MANIFEST.sha256` | 0 | 28 × OK |
| 9 | `make check` | 0 | Runs 4, 5, 6, 3, 7 in sequence; all pass |
| 10 | `shasum -a 256 -c <pre-change inventory>` | 0 | 29/29 original files unchanged, 0 differ |
| 11 | `grep -rnE '^\s*(def\|class) ' src/` | 1 (no match) | No function or class definitions in `src/` (AC00.6) |
| 12 | `grep -rniE 'torch\|transformers\|llama\|openai\|anthropic\|mlx\|onnx' src tests scripts pyproject.toml uv.lock` (excluding the policy test) | 1 (no match) | No model-library references |

Problems found and fixed during the phase (not hidden):
- (a) uv rejected the Homebrew interpreters. Diagnosed as a `pyexpat`/libexpat symbol mismatch; resolved with DR18.
- (b) After I tightened the pydantic constraint, `uv sync --locked` correctly refused the stale lock; re-locked.
- (c) The first ruff run found 2 issues (an over-long docstring line; the script module not recognized as first-party). Both fixed in code/configuration, with no rule suppressed.
- (d) A first design that appended to the V1.0 registers in place was built and tested, then **withdrawn** because it would have broken the package's documented `shasum -c` check (DR17). Its tests were replaced; the 47 above are the final suite.

## 7. Acceptance criteria status (P3.0)
| Criterion | Status | Evidence |
|---|---|---|
| AC00.1 workspace inspected, originals preserved | **PASS** | §3; §6 rows 7, 8, 10; 7 negative controls show tampering is detected |
| AC00.2 environment/lock reproducible, versions recorded | **PASS** (this machine) | §6 rows 1–2 on a deleted-and-rebuilt `.venv`; versions in §4/DR09-A1. Cross-machine reproduction NOT RUN |
| AC00.3 docs, policy, traceability readable | **PASS** (manual review) | Companion registers created; no automated readability check claimed |
| AC00.4 missing originals, raw data, domain blockers documented | **PASS** | `BLOCKERS_AND_MISSING_INPUTS.md` MI01–04, DV01–11, UR01–14 |
| AC00.5 test/lint/type commands actually exercised | **PASS** | §6 rows 3–6, 9 |
| AC00.6 no unauthorized implementation or model integration | **PASS** | §6 rows 11–12; dependency-policy tests |

All P3.1+ criteria (CT, DT, LK, VT, MET) remain **NOT RUN**.

## 8. Implementation decisions, assumptions, deviations
Full rows are in `docs/implementation/DECISION_REGISTER_AMENDMENTS.md`. All are proposed for review.
- **DR17:** the V1.0 package, including the registers, is treated as immutable. "Update the decision/traceability registers" is satisfied by append-only companion files. This **deviates** from the literal TRACEABILITY_MATRIX instruction to append to that file. Rationale: it preserves AGENTS.md immutability and README's integrity check.
- **DR18:** uv-managed CPython instead of the host Python. This **deviates** from using a preinstalled interpreter; the cause is a host defect.
- **DR19:** read-only file modes on sources.
- **DR21:** `git init` without commit.
- **DR22:** no CLI entry point yet.
- **DR23/DR24:** deterministic Hypothesis profile; strict tooling.
- **DR25:** `reference_oracle/` stays outside the package.
- **DR09-A1:** pydantic and psutil are added now as declared by DR09/D05.3. pandas/NumPy and jsonschema are deferred (UR04).
- Assumptions: the target tree in IMPLEMENTATION_PLAN is authoritative for layout. Version `0.0.1.dev0` is an arbitrary pre-release label. The licence field is a placeholder ("not yet decided"), not a licensing decision.
- **Six source conflicts/ambiguities recorded, not resolved: CF01–CF06.** The most consequential:
  - CF01: D04's "scenario-family-disjoint" splits vs D05.2's group-disjoint splits.
  - CF03: the evidence-status vocabularies differ across record, scenario and annotation levels.
  - CF06: the composition of SC-SYN-01…04 is unspecified.
- README.md still says the archive "is not an initialized executable repository". That statement is now stale but is left unchanged because the file is a manifest-protected original. `DEVELOPMENT.md` supersedes it for commands.

## 9. Limitations and blockers
- **Limitations:**
  - Software readiness only; no scientific evidence.
  - The tests verify integrity, environment and scaffold, not research logic.
  - Reproducibility is shown on one machine only.
  - The reference-oracle and protected-reference boundaries are **documented, not enforced** (LK02 is P3.2).
  - The host Homebrew Python remains broken for other uses (EF01).
- **Blockers by phase** (detail in `BLOCKERS_AND_MISSING_INPUTS.md`):
  - **P3.1:** UR01 (SC-SYN composition/version), UR02/CF03 (evidence enums and mapping), UR03 (artificial expiry rule), UR04 (schema technology and version string). Also requested: researcher review of DR17–DR19.
  - **P3.2:** UR05–UR09 (oracle boundary, synthetic utility rubric including the fuel mapping and approval of τ_use=8000/δ_use=300 on a 10000 scale as artificial values, split interpretation CF01, counting rules, USEFUL vs ACCEPTABLE), UR14 (data/results VCS policy and initial commit).
  - **HIST:** MI02–MI04 (AAI2026 PDF, audit and raw CSVs absent); HIST checks are NOT APPLICABLE until these are supplied.
  - **Domain claims:** DV01–DV11. **Held-out evaluation:** D05 Pass 4 (UR13).

## 10. Assessment
**CONDITIONAL GO** for software readiness to begin P3.1, on these conditions:
1. The researcher reviews and accepts or amends DR17, DR18 and DR19.
2. The researcher approves, or asks me to propose in a P3.1 plan before any code, decisions for UR01–UR04 (incl. CF03 and CF06), using only visibly artificial SC-SYN fixtures.
3. The researcher decides whether to make the initial git commit now (recommended, so later manifests can cite a commit).

This assessment is about software readiness. It does **not** accept or reject any research hypothesis, and it does not authorize P3.1.

**Recommended next phase:** P3.1 (immutable typed schemas; SC-SYN-01…04 with explicit composition; validity, uncertainty and semantic-scope checks; CT01–CT12), **only after explicit authorization.** Work stops here.
