# schemas/ — generated JSON Schema artifacts (A001/DR-005)

**Generated; do not edit.** The canonical schema is the Pydantic models in `src/a01/domain/` and `src/a01/contracts/results.py`. To regenerate: `uv run --locked python scripts/export_schemas.py`. `--check` fails if any file is stale (also enforced by `tests/integration/test_json_schemas.py`). Dialect: JSON Schema 2020-12.

| File | Model | Audience |
|---|---|---|
| `case.schema.json` | `a01.domain.case.AdvisoryCase` (schema_version `A01-1.1`) | deployable original task, the solver-facing source. Contains no administrative or protected reference fields |
| `case_administration.schema.json` | `a01.domain.administration.CaseAdministration` | administrative only; **never solver-facing** |
| `contract.schema.json` | `a01.domain.contract.SyntheticContractSpec` | ARTIFICIAL synthetic contract (SC-SYN-COMPOSE/1) |
| `contract_evaluation.schema.json` | `a01.contracts.results.ContractEvaluation` (serialization mode) | evaluation output |

Protected reference, advisory output and run schemas are deferred (P3.2 / P3.5 / P3.6–P3.7).

## Constraints NOT expressed in the generated JSON Schema

A document that passes JSON Schema validation can still be rejected by the Pydantic models, which are authoritative. The following are enforced only by the models or by the evaluator's binding step (`a01.contracts.registry.bind`):

| # | Constraint | Enforced by |
|---|---|---|
| G1 | Unique `plan_id`, `evidence_id`, `state_id`, `segment_id`, `attribute_id`, `variable_id`, `component_id` inside arrays of objects (`uniqueItems` compares whole objects, not keys) | model validators |
| G2 | Identical state assignments under different `state_id`s | `AdvisoryCase` validator |
| G3 | Timestamp ordering: `valid_from < valid_until`; `observed_at ≤ issued_at`; `issued_at, observed_at ≤ request_time`; `request_time ≤ horizon_start < horizon_end`; `departure_time < return_time`; segments inside the trip and non-overlapping; segment `start < end` | model validators |
| G4 | Timezone-awareness: the schema declares `format: date-time`, but format assertion is off by default in JSON Schema validators; naive datetimes are rejected by `AwareDatetime` | Pydantic type |
| G5 | Strict typing: JSON `true` is not an integer (the JSON Schema `integer` type also rejects booleans; Pydantic strict mode is the authority) | Pydantic strict mode |
| G6 | Reference integrity: candidate `evidence_ids` must exist in the case | `AdvisoryCase` validator |
| G7 | Contract composition: ≥1 SC-SYN-01, exactly one SC-SYN-03 and one SC-SYN-04; all variable, attribute and area references declared; operating areas ⊆ `area_ids`; `operationally_validated` must be `false` | `SyntheticContractSpec` validator |
| G8 | Case–contract binding: matching contract id/version; every Ω state assigns exactly the contract variables with values in {0,1}; every candidate declares exactly the contract's synthetic attributes; evaluation time aware and ≥ request time | `bind()` (raises `ContractMismatchError` / `ContractBindingError`) |
| G9 | Administrative provenance: hand-worked fixtures carry no generator version or seed; generated cases carry both | `SourceProvenance` validator |

Gaps G1, G3 and G7 are demonstrated by tests that pass JSON Schema validation but fail model validation.
