# P3.5 example run records (hand-worked fixtures only)

DEVELOPMENT EVIDENCE ONLY. ARTIFICIAL synthetic data; not operational maritime advice. No model was run: solvers are the deterministic B0 0.2.0 (configured C2 and C1) and scripted mocks labelled `SCRIPTED_MOCK_NOT_AI`.

- `fixture_run_records.jsonl`: 16 finalized run records (`A01-RUN-1.0`): 8 solvers × 2 hand-worked fixtures (`FX-GOVERNANCE-CAUTION-V2`, `FX-D05-3-UTILITY`). Each holds the unchanged raw response, parse result, trusted binding, verification result and simulated delivered output. Stage timings are observed values from one machine; the content hash excludes them.
- `fixture_run_scores.EVALUATION_ONLY.jsonl`: the matching independent scores (`A01-SCORING-1.0`), computed after finalization from the PROTECTED references (`A01-REF-1.1`, oracle `A01-ORACLE-1.1.0`). Evaluation-only; never solver-facing.

Regenerate with `uv run --locked python scripts/run_verification_development.py --out <dir>` and filter on the two fixture case ids. smoke_v1 run records are not committed (DR20). They are generated at bundle time.
