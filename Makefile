# A01 development commands (P3.0). All Python tooling runs inside the uv-locked environment.
.PHONY: sync test lint format-check typecheck integrity check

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

check: lint format-check typecheck test integrity
