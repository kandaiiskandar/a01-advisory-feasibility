# Development commands (P3.0; updated P3.1)

Prerequisites: `uv` ≥ 0.13 (installed here via Homebrew) and the uv-managed CPython 3.12.16 (`uv python install 3.12.16`; see DR18). The host Homebrew Python is not used.

| Purpose | Command | `make` target |
|---|---|---|
| Create/refresh `.venv` exactly from the lock | `uv sync --locked` | `make sync` |
| Confirm the lock matches `pyproject.toml` | `uv lock --check` | — |
| Tests | `uv run --locked pytest` | `make test` |
| Lint | `uv run --locked ruff check .` | `make lint` |
| Format check (no rewrite) | `uv run --locked ruff format --check .` | `make format-check` |
| Strict type check (`src`, `tests`, `scripts`) | `uv run --locked mypy` | `make typecheck` |
| Regenerate JSON Schemas from the Pydantic models | `uv run --locked python scripts/export_schemas.py` | `make schemas` |
| Fail if committed schemas are stale | `uv run --locked python scripts/export_schemas.py --check` | `make schemas-check` |
| V1.0 package integrity | `uv run --locked python scripts/verify_source_integrity.py` or `shasum -a 256 -c MANIFEST.sha256` | `make integrity` |
| Everything above | — | `make check` |

`--locked` makes every command fail if `uv.lock` is stale; it does not silently re-resolve.

Test markers (strict): `unit`, `integration`, `property`, `regression`, `leakage`. For example: `uv run --locked pytest -m leakage`.

Property tests use the deterministic Hypothesis profile `a01-deterministic` (100 examples, derandomized, no database, no deadline). For an occasional deeper run: `uv run --locked pytest -m property --hypothesis-profile=a01-thorough` (2000 examples per property).

## Schemas (P3.1, A001/DR-005)
The Pydantic models in `src/a01/domain/` are canonical. `schemas/*.schema.json` are **generated**; never edit them by hand. After changing a model, run `make schemas` and commit the result. `make check` fails if they are stale. `schemas/README.md` lists the constraints JSON Schema cannot express (G1–G9), which only the Pydantic models enforce.

## Synthetic contract evaluation (P3.1)
`a01.contracts.SyntheticContractEvaluator(contract, clock)` evaluates artificial SC-SYN contracts. The clock is always injected (`FixedClock`); contract code never reads the system clock. All values are visibly artificial and carry no maritime meaning.

Not available yet: the planned `uv run a01 …` CLI commands from D05 Pass 3 (P3.7; DR22). No command downloads or runs a language model.

## Change rules
- Never edit any file listed in `MANIFEST.sha256`. Record phase updates in `DECISION_REGISTER_AMENDMENTS.md`, `TRACEABILITY_LOG.md` and `BLOCKERS_AND_MISSING_INPUTS.md` (DR17).
- Add dependencies with `uv add` and commit `uv.lock`. `tests/unit/test_dependency_policy.py` rejects model, tokenizer, inference and hosted-LLM libraries until the researcher authorizes them (DR12).
