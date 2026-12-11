# Traceability log — actual implementation trace (append-only)

Companion to `TRACEABILITY_MATRIX.md` V1.0 (planned mappings R01–R19; unchanged, DR17). As that matrix instructs, each completed phase appends the actual path, test ID, command, commit and result here. Software tests never verify a research hypothesis.

## P3.0 — repository initialization (11 December 2026)

Commit: **none**. The git repository is initialized but has no commit; the initial commit awaits the researcher (DR21). Environment: CPython 3.12.16 (uv-managed), uv 0.13.14, `uv.lock` sha256 `8f573564942104873e5dbca65983b8e8da101f80d33b0f246dc17bf92fb41c7c`.

| Trace ID | Requirement | Actual path(s) | Test ID / command | Result |
|---|---|---|---|---|
| P30-01 | AC00.1 originals preserved (AGENTS.md immutability; DR13; DR17) | `scripts/verify_source_integrity.py`, `tests/integration/test_source_integrity.py` | `shasum -a 256 -c MANIFEST.sha256`; `uv run --locked python scripts/verify_source_integrity.py`; 10 integration tests, including 7 negative controls (silent repair, in-place append, missing file, 3 malformed manifest lines, duplicate path) | exit 0; 28/28 OK. Pre/post inventory of 29 original files: 0 changed |
| P30-02 | AC00.2 reproducible environment (DR09, DR18) | `pyproject.toml`, `uv.lock`, `.python-version` | `rm -rf .venv && uv sync --locked`; `uv lock --check`; `tests/unit/test_dependency_policy.py::test_python_pinned_to_3_12`, `test_declared_dependencies_are_dr09_stack`, `tests/unit/test_package_scaffold.py::test_interpreter_is_python_3_12` | exit 0; 22 packages resolved from the lock |
| P30-03 | AC00.3 docs, policy and traceability readable | `docs/implementation/DEVELOPMENT.md`, this file, `DECISION_REGISTER_AMENDMENTS.md` | manual review (no automated check claimed) | Readable; 6 source conflicts recorded (CF01–CF06) |
| P30-04 | AC00.4 missing originals, raw data and domain blockers documented | `docs/implementation/BLOCKERS_AND_MISSING_INPUTS.md`, `data/raw/aai2026/README.md` | documentation review | MI01–MI04, DV01–DV11, UR01–UR14, EF01–EF02 recorded |
| P30-05 | AC00.5 test/lint/type commands exercised | `Makefile`, `[tool.*]` sections in `pyproject.toml` | `uv run --locked pytest`; `ruff check .`; `ruff format --check .`; `mypy` (strict); `make check` | 47 passed (37 unit, 10 integration; 0 property/regression/leakage: none in P3.0 scope); ruff 0 findings; 23 files formatted; mypy 0 issues in 15 files; all exit 0 |
| P30-06 | AC00.6 no unauthorized implementation or model integration (DR12, DR16) | `src/a01/**/__init__.py` (docstring-only), `tests/unit/test_dependency_policy.py` | `test_no_model_or_inference_library_declared`, `test_no_model_or_inference_library_locked`; `grep -rnE '^\s*(def\|class) ' src/` | 0 function/class definitions in `src/`; no model library declared or locked; no model downloaded |
| P30-07 | R06/R07 boundary (documentation only) | `reference_oracle/README.md`, `data/protected_references/README.md` | none: boundary **stated, not verified**; LK02 is P3.2 | NOT RUN (out of P3.0 scope) |
| P30-08 | R17 HIST provenance | `data/raw/aai2026/README.md` | none; source data absent | NOT APPLICABLE until MI04 supplied; not passed |

Planned mappings R01–R19: all remain **not implemented** (unchanged from V1.0).
