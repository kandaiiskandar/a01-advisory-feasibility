# P3.5 implementation plan: common verification and independent evaluation

**Authorization:** "P3.4 Acceptance and P3.5 Implementation Authorization" (December 2026). Decisions are recorded in Amendment 007. Base commit `b67c709`. Stop after P3.5.

## Scope

In scope: the common output schema and parser; the trusted binding; the B0 adapter; the common deterministic verifier and rejection policy; the reason-code register (UR11); scope-preserving rendering (UR11-A); the run record; the offline pipeline (FORCED_SOLVER); independent scoring; the metric register; counterfactual binding; utility and regret diagnostics; schemas; tests; documents; a development run on hand-worked fixtures and smoke_v1 with B0 and scripted mocks.

Out of scope: model adapters, LM inference, adaptive routing, SPATA, full pilot generation, held-out experiments, maritime thresholds, deployment, B0 parser expansion, resource instrumentation (P3.6).

## Milestones (A007 §19)

| Milestone | Content | Modules | Tests |
|---|---|---|---|
| P3.5a | Common schema, raw response, parser, binding, B0 adapter | `verification/proposal.py`, `binding.py`, `b0_adapter.py` | `test_proposal_parsing.py`, `test_b0_adapter.py` |
| P3.5b | Verifier V01–V16, rejection policy, expiry, run record, pipeline | `verifier.py`, `records.py`, `pipeline.py` | `test_verifier.py`, `test_pipeline.py`, property soundness |
| P3.5c | Reason register and scope-preserving rendering | `reason_codes.py`, `rendering.py` | `test_reason_codes.py`, `test_rendering.py` |
| P3.5d | Independent scoring, regret, metric register | `evaluation/scoring.py`, `metrics.py` | `test_scoring.py`, `test_metrics.py`, regret property |
| P3.5e | Counterfactual binding | `evaluation/counterfactual.py` | `test_counterfactual.py` |
| P3.5f | Integration, leakage, schemas, freeze, documents, verification logs, report | `scripts/run_verification_development.py`, `export_schemas.py` | integration, leakage, historical, mutation checks |

## Order of evaluation in every run

1. Validate the original case; optionally transform it (T0–T3) and record the representation binding.
2. Bind (trusted envelope).
3. Call the solver with the case or the solver payload only; record the raw response unchanged.
4. Parse (common or adapter parser).
5. Verify on the original case and the approved contract; render; deliver or fall back.
6. Finalize the run record (content hash).
7. Only then: compute protected references (C2, and C1 for counterfactual binding), score, aggregate.

## Acceptance evidence

Full suite, thorough property profile, mutation checks, regression, leakage, mypy strict, ruff check and format, schema check, historical integrity, smoke rebuild, production–oracle audit, B0 development run (unchanged), representation development run (unchanged), verification development run; logs in `docs/reports/p3_5_verification/`.
