# P3.3 implementation plan: deterministic baseline B0 (A005)

**Authorization:** "P3.2 Acceptance and P3.3 Implementation Authorization". **Base:** `d76932e`. **Scope:** P3.3a–e only.

**Out of scope:** T0–T3, the final common delivery verifier, model adapters, adaptive routing, full pilot generation, held-out evaluation, scientific experiments, SPATA, language models and maritime thresholds.

## 1. Milestones

| Milestone | Content | Main files |
|---|---|---|
| P3.3a | NQ-3 (c), NQ-4 and the regret correction as oracle semantics `A01-ORACLE-1.1.0`; legacy 1.0.0 kept for `smoke_v1`; `A01-REF-1.1`; focused regression fixtures; P3.2 records frozen | `reference_oracle/*`, `src/a01/domain/reference.py`, `scripts/build_smoke_dataset.py`, `tests/regression/test_oracle_a005_semantics.py`, `HISTORICAL_ARTIFACTS_P3_2.sha256`, `schemas/history/p3_2/` |
| P3.3b | Controlled preference grammar and parser | `src/a01/baselines/{intent,parser}.py`, `B0_SUPPORTED_GRAMMAR.md`, `tests/unit/baselines/test_parser.py` |
| P3.3c | Independent exact production ranking | `src/a01/baselines/ranking.py`, `B0_RANKING_SPECIFICATION.md`, `tests/unit/baselines/test_ranking.py`, `tests/property/test_b0_oracle_agreement.py` |
| P3.3d | B0 orchestration, configuration, raw proposals, templates; evaluation-only diagnostic | `src/a01/baselines/{b0,decision,config,proposal,templates}.py`, `configs/baselines/b0_v0_1.json`, `src/a01/evaluation/b0_oracle_intent.py`, `B0_DIAGNOSTIC_PROTOCOL.md`, `tests/unit/baselines/test_b0.py`, `tests/leakage/test_b0_isolation.py` |
| P3.3e | Full verification, development execution on `smoke_v1`, mutation checks, report, commit, review bundle | `scripts/run_b0_development.py`, `tests/integration/test_b0_development.py`, `docs/reports/p3_3_verification/`, `docs/reports/P3_3_REPORT.md` |

## 2. Routine choices (A005 marks them *routine*)

- **Clock times.** Times in the preference text are anchored to the reference trip's local date and UTC offset.
- **Weights.** Every parsed soft criterion has weight 1 (equal-weight policy).
- **Default statuses.** Among the acceptable patterns, the defaults are: OUT_OF_DOMAIN → ABSTAIN; INSUFFICIENT → CLARIFY; INCONSISTENT → ABSTAIN; empty admissible set → ABSTAIN; no useful candidate → CLARIFY; material ambiguity with a robust choice → ADVISE it. The alternatives are available as configuration values.
- **Tie-break.** Trips before Delays; then worst-case utility, earliest return, latest departure, plan id.
- **Placement of the diagnostic.** It lives in `a01.evaluation`, which is now *partially implemented* (P3.5 metrics are still not implemented).
- **Version labels.** `A01-B0-0.1.0`, `A01-B0-PARSER-0.1.0`, `A01-B0-INTENT-0.1`, `A01-B0-RAW-0.1`, `A01-B0-CONFIG` 0.1.0.
- **Build script.** `scripts/build_smoke_dataset.py` now requires `--output-root` and refuses to overwrite the frozen in-tree `smoke_v1`.

## 3. Deviations from IMPLEMENTATION_PLAN.md

| Plan item | Deviation | Reason |
|---|---|---|
| `a01.baselines` "parser, ranker, templates" | adds `intent`, `decision`, `config`, `proposal`, `b0` | typed intent, a shared decision core for the diagnostic, and a provisional output type |
| `a01.evaluation` scheduled for P3.5 | one diagnostic module added in P3.3 | A005/BD-06 requires the oracle-intent path to be evaluation-only |
| smoke rebuild test compared `source_sha256` | it now compares payload hashes, counts and all non-source fields | the committed `smoke_v1` manifests are historical records of the P3.2 source tree (A005/BD-08) |
