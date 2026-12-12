# Language-model execution binding `A01-BINDING-1.1` (LM-BIND; A009 §8)

Implementation: `src/a01/experiments/lm_binding.py`. Schemas: `lm_execution_binding.schema.json`, `model_approval.schema.json`. Tests: `tests/unit/experiments/test_artifacts_and_lm_binding.py`. `A01-BINDING-1.0` is frozen and unchanged: it still refuses a LANGUAGE_MODEL adapter (tested).

## 1. Bound fields

| Field | Content | Check |
|---|---|---|
| `manifest` + `manifest_sha256` | `A01-MODEL-MANIFEST-1.0`: model id and revision, weight file paths, SHA-256 and sizes, `frozen_weights`, tokenizer id and revision, chat-template source, backend and version, weight format, quantization, context capacity, license, provenance | `selection_status == SELECTED`; the hash equals the canonical hash of the manifest |
| `inference` + `inference_sha256` | `A01-INFERENCE-1.0` | the hash matches; decoding is not the deterministic-solver value; `max_new_tokens` is declared |
| `hardware` + `hardware_sha256` | `A01-HARDWARE-1.0` | the hash matches; `observation == OBSERVED_ON_HOST` (declared placeholders are refused) |
| `case_id`, `case_sha256` | the original case identity | — |
| `contract_id`, `contract_version`, `configured_policy` | governance | — |
| `invocation_policy` | FORCED_SOLVER or CONTRACT_SHORT_CIRCUIT | — |
| `prompt` | `FormattedPrompt`: exact text, representation identity, template id, revision and source | `template_source == MODEL_TOKENIZER_CHAT_TEMPLATE`; the template id and revision equal the manifest's chat-template source and tokenizer revision |
| `execution_class`, `approval` | see §2 | see §2 |

Any missing field, contradictory hash or mismatched template is rejected by validation. Seven rejection cases are tested, plus the mock-template case and the hash-contradiction case.

## 2. Execution classes and authorization

- **ARTIFICIAL_BINDING_TEST**
  - The manifest's `provenance` must start with `ARTIFICIAL-TEST-MANIFEST`, and no approval may be attached.
  - Such a binding is valid, but it is **never** authorized for execution.
  - It exercises the binding logic with scripted adapters only. It is not language-model execution.
- **APPROVED_MODEL_EXECUTION**
  - The manifest must not be artificial.
  - It needs an `A01-MODEL-APPROVAL-1.0` record that names this exact `manifest_id` and `manifest_sha256` and a scientific configuration.
- **`authorize_execution(binding, approvals)`** additionally requires the approval to be present in the researcher's approval registry.
  - Through P3.7 the registry is empty, so every real model execution is refused (`ModelExecutionNotAuthorizedError`).
  - A test shows that only an explicit registry entry authorizes a (hypothetical) approved binding. No model is involved.

## 3. Not done

The following were not done:
- no model was selected or downloaded;
- no backend-specific inference was written, and no tokenizer was loaded;
- no context feasibility was measured.

Real execution stays blocked until a Pass 4 approval (`PASS_4_READINESS_REGISTER.md`: LM-BIND, model/tokenizer, backend, hardware).
