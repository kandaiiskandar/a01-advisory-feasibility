# P3.6 implementation plan: solver adapters, execution and resource instrumentation

**Authorization:** "P3.5 Acceptance and P3.6 Implementation Authorization" (December 2026). Decisions are recorded in `amendments/AMENDMENT_008_SOLVER_AND_RESOURCE_PROTOCOL.md`.
**Base:** `043d11a` (P3.5).
**Stop:** after P3.6. No push.

## Milestones (A008 §19) and their deliverables

| Milestone | Content | Main files | Tests |
|---|---|---|---|
| P3.6a | Corrections: CFB-1.1 (CF-C1, CF-C2); SYN-EXPIRY/1 boundary and delivery-eligibility audit; T0-SEM relation checks; P3.5 freeze (`HISTORICAL_ARTIFACTS_P3_5.sha256`, `schemas/history/p3_5/`) | `evaluation/counterfactual.py`, `delivery_eligibility.py`, `t0_semantics.py` | `test_counterfactual.py`, `test_delivery_eligibility.py`, `test_t0_semantics.py`, `test_t0_semantics_population.py`, `test_historical_artifacts.py` |
| P3.6b | Adapter interface, lifecycle, inference config, failure taxonomy; B0 and scripted-mock adapters | `adapters/base.py`, `solvers.py` | `tests/unit/adapters/test_adapter_base.py` |
| P3.6c | Prompt construction, tokenizer interface, context check | `adapters/prompting.py`, `tokenization.py` | `test_prompting_and_tokens.py` |
| P3.6d | Timing, memory, energy, hardware profiles, model register | `adapters/resources.py`, `hardware.py`, `models.py`; `configs/models/model_register_v0_1.json` | `test_resources_hardware_models.py` |
| P3.6e | Execution orchestration, invocation policies, run record A01-RUN-1.1, resource metric register | `verification/execution.py`, `evaluation/resource_metrics.py` | `test_execution_attempts.py`, `test_resource_metrics.py`, `test_adapter_isolation.py` |
| P3.6f | Development run, mutation checks, documentation, verification logs, report, review bundle | `scripts/run_execution_development.py`, docs, `docs/reports/p3_6_verification/` | `test_execution_development.py`; mutation harness |

## Preservation rules followed

The following are byte-identical to `043d11a`:
- the V1.0 originals and every historical manifest;
- frozen schemas, smoke_v1 and every P3.5 artifact (verified by `test_historical_artifacts.py`);
- `A01-RUN-1.0`, `A01-BINDING-1.0`, `A01-DELIVERED-1.0`, `A01-METRICS-1.0`;
- B0 0.2.0;
- `COUNTERFACTUAL_BINDING_PROTOCOL.md`.

Six new schemas were exported. The 20 existing schemas are unchanged.

## Out of scope (not done)

- Language-model download or execution; model selection.
- Pilot generation; held-out access; experiments; H1–H6 claims.
- Maritime thresholds; SPATA.
- Runtime isolation (UR05); P3.7.
