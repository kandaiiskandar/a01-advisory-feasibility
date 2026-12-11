# A01 development commands (P3.0; schemas target added in P3.1). All Python tooling runs inside the uv-locked environment.
.PHONY: sync test lint format-check typecheck integrity schemas schemas-check check

sync:            ## create/refresh .venv exactly from uv.lock
	uv sync --locked

test:            ## run the test suite
	uv run --locked pytest

lint:            ## static lint
	uv run --locked ruff check .

format-check:    ## formatting check (no rewrite)
	uv run --locked ruff format --check .

typecheck:       ## strict type check of src and tests
	uv run --locked mypy

integrity:       ## verify supplied V1.0 package bytes against MANIFEST.sha256
	uv run --locked python scripts/verify_source_integrity.py

schemas:         ## regenerate JSON Schemas from the Pydantic models (canonical source)
	uv run --locked python scripts/export_schemas.py

schemas-check:   ## fail if committed JSON Schemas differ from the generated ones
	uv run --locked python scripts/export_schemas.py --check

check: lint format-check typecheck schemas-check test integrity
