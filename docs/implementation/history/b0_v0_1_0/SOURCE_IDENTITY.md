# B0 v0.1.0 source identity (A006 §3; P3.3 commit a3b743b)

These files are **byte copies** of the B0 `A01-B0-0.1.0` implementation (parser `A01-B0-PARSER-0.1.0`, intent `A01-B0-INTENT-0.1`, raw proposal `A01-B0-RAW-0.1`) as committed in P3.3 (`a3b743b`). The `.txt` suffix keeps them out of the import path, so they cannot be executed by accident.

To execute v0.1.0, check out the commit: `git worktree add <dir> a3b743b`. Its development results are frozen in `docs/reports/p3_3_verification/10_b0_development.log`.

| Copy | Original path at a3b743b |
|---|---|
| `__init__.py.txt` … `templates.py.txt` | `src/a01/baselines/<name>.py` |
| `b0_oracle_intent.py.txt` | `src/a01/evaluation/b0_oracle_intent.py` |
| `b0_v0_1.json.txt` | `configs/baselines/b0_v0_1.json` (still current, unchanged) |
| `B0_SUPPORTED_GRAMMAR_v0_1_0.md` | `docs/implementation/B0_SUPPORTED_GRAMMAR.md` as accepted in P3.3 (the live document gains §7 for v0.2.0) |

Hashes are in `docs/implementation/HISTORICAL_ARTIFACTS_P3_3.sha256`, which `tests/integration/test_historical_artifacts.py` verifies.
