# Model register and manifest specification (A008 §6)

**Versions:** register `A01-MODEL-REGISTER-0.1` (status `PROVISIONAL_BANDS_FINAL_REGISTER_PASS_4`) and manifest `A01-MODEL-MANIFEST-1.0`.
**Code:** `src/a01/adapters/models.py`.
**Data:** `configs/models/model_register_v0_1.json`.
**Schema:** `schemas/model_register.schema.json`.

No model is selected, downloaded or executed in P3.6. Choosing the final models and their configurations is a Pass 4 decision that needs separate authorization.

## 1. Provisional bands

| Band | Solver kind | Nominal scale | Manifest |
|---|---|---|---|
| B0 | DETERMINISTIC_BASELINE | conventional deterministic solver (B0 0.2.0) | none |
| M-MOCK | SCRIPTED_MOCK_NOT_AI | scripted mock for infrastructure tests only | none |
| M1 | LANGUAGE_MODEL | ≈0.5B frozen parameters | `MANIFEST-M1`, NOT_SELECTED_PASS_4 |
| M2 | LANGUAGE_MODEL | ≈1.5B frozen parameters | `MANIFEST-M2`, NOT_SELECTED_PASS_4 |
| M3 | LANGUAGE_MODEL | ≈3B frozen parameters | `MANIFEST-M3`, NOT_SELECTED_PASS_4 |
| M4 | LANGUAGE_MODEL | ≈7–8B reference model | `MANIFEST-M4`, NOT_SELECTED_PASS_4 |

- Every band is `NOT_A_VALIDATED_CAPABILITY_LEVEL`. Bands are labels for a future comparison. They do not claim that capability scales with them.
- The register lists exactly these six bands, in this order.
- A band has a manifest iff it is a language-model band.

## 2. Manifest fields

`selection_status` is either `NOT_SELECTED_PASS_4` or `SELECTED`.

| Field | Meaning when SELECTED |
|---|---|
| `model_id`, `revision` | exact model identifier and immutable revision (e.g. a commit hash) |
| `parameter_count`, `parameter_count_definition` | the count and what it counts (e.g. with or without embeddings). A count without a definition is invalid. |
| `weight_format`, `quantization` | storage format and quantization scheme (or "none") |
| `tokenizer_id`, `tokenizer_revision` | the model's own tokenizer (token counts depend on it; PROMPT_AND_TOKENIZATION_PROTOCOL.md) |
| `chat_template_source` | where the chat template comes from (the tokenizer's template at that revision) |
| `backend`, `backend_version` | inference backend and exact version |
| `context_capacity_tokens` | the declared context window used by the context check (`A01-CONTEXT-1.0`, capacity source MODEL_MANIFEST) |
| `files` | at least one `{path, sha256, size_bytes}` per weight, tokenizer and configuration file |
| `license`, `provenance` | licence identifier and where the files came from |
| `frozen_weights` | must be `true`: A01 compares frozen-weight models only |

Validation rules:
- **NOT_SELECTED_PASS_4:** every field above is null and `files` is empty. No identifier, revision, count, hash, licence or capacity is invented.
- **SELECTED:** every field is required, `files` is non-empty and `frozen_weights` is `true`.

A file's size is a storage fact. It is never used as runtime memory (RESOURCE_MEASUREMENT_PROTOCOL.md).

## 3. Use in records

`AdapterIdentity` carries `model_band`, `model_manifest_id` and `model_manifest_sha256`. In P3.6 only B0 and M-MOCK adapters exist. A LANGUAGE_MODEL adapter cannot be bound (A008 R8-04).

Tests (`tests/unit/adapters/test_resources_hardware_models.py`) check:
- the committed register;
- that an unselected manifest with any value is rejected;
- that a selected manifest missing any field is rejected;
- that a selected manifest without frozen weights is rejected;
- band order.
