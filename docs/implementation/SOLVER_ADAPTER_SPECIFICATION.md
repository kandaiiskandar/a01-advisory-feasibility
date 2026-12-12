# Solver adapter specification `A01-ADAPTER-1.0` (A008 §§5, 14, 15)

**Code:**
- `src/a01/adapters/base.py` (interface);
- `src/a01/adapters/solvers.py` (B0 and scripted mocks);
- `src/a01/verification/execution.py` (orchestration, `A01-EXECUTION-1.0`).

No language-model adapter exists. Executing a language model requires separate authorization and a versioned binding (A008 R8-04).

## 1. Interface

| Element | Content |
|---|---|
| Identity `AdapterIdentity` | interface version, adapter id and version, solver kind (DETERMINISTIC_BASELINE / SCRIPTED_MOCK_NOT_AI / LANGUAGE_MODEL), input kind, model band, manifest id and SHA-256 (null unless a selected manifest exists), backend and backend version |
| Input kind | `ORIGINAL_CASE_DIRECT` (B0: the public original case) or `FORMATTED_PROMPT` (the exact formatted prompt text) |
| Request `GenerationRequest` | exactly one of `case` / `prompt_text` matching the input kind, plus the declared `InferenceConfig`. Nothing else: no reference, no administrative metadata, no evaluator output. |
| Inference config `A01-INFERENCE-1.0` | id; decoding GREEDY / SAMPLING / NOT_APPLICABLE_DETERMINISTIC_SOLVER; temperature, top_p, seed, max_new_tokens, stop sequences, timeout. `constrained_decoding = NONE`, `structured_output_grammar = NONE`, `retry_policy = NO_RETRY` are fixed literals. SAMPLING requires a temperature and a seed. GREEDY has no positive temperature. Hashed (SHA-256 of canonical JSON) and recorded. |
| Result `GenerationResult` | the unmodified raw text. The generated-token count is present iff the adapter reported it, with a status (BACKEND_REPORTED, ARTIFICIAL_MOCK_NOT_MODEL_TOKENS, UNAVAILABLE_NO_TOKENIZER, NOT_APPLICABLE_DETERMINISTIC_SOLVER). |
| Lifecycle | UNLOADED → LOADING → READY → (FAILED) → CLOSED. `load()` is idempotent when READY; any load error leaves FAILED. Untyped errors are wrapped as `LoadingFailureError(<type name>)`. `generate()` requires READY and the matching input kind. `cancel()` and `_close()` are optional hooks. `mark_failed()` forces a reload before further use. `close()` releases resources. |
| Errors | `AdapterError(detail, partial_text)` with typed subclasses, one per failure outcome (§5). Each preserves partial output. |

Constrained decoding, structured-output grammars and retries are excluded from `A01-INFERENCE-1.0`. Each may enter a later version only as a declared, recorded experimental factor. An adapter never repairs, re-prompts or retries.

## 2. Implemented adapters

| Adapter | Kind | Input | Notes |
|---|---|---|---|
| `B0SolverAdapter` (`A01-B0-0.2.0`) | DETERMINISTIC_BASELINE | ORIGINAL_CASE_DIRECT | Raw text = canonical JSON of `run_b0(case, contract)`. Behaviour is identical to P3.5; a regression test compares binding, raw response, parse, verification and delivered output with the P3.5 `execute_run` on smoke_v1 and the fixtures. The version literal is tested equal to `B0_VERSION`. |
| `ScriptedMockAdapter` | SCRIPTED_MOCK_NOT_AI | FORMATTED_PROMPT | Deterministic scripts (`advise_first`: first listed plan; `constant`). Scripted failures `MockFailure`: each failure outcome, empty, malformed, backend context overflow, slow (timeout). Not AI: its outputs say nothing about any model. |

## 3. Attempt orchestration (`execute_attempt`)

One attempt = one configuration × one original request, executed once:

1. **Preprocessing.** Parse and validate the original case.
2. **Short-circuit evaluation.** Only under CONTRACT_SHORT_CIRCUIT; see `EXECUTION_POLICY_REGISTER.md`.
3. For a FORMATTED_PROMPT adapter:
   - representation (T0–T3);
   - prompt construction;
   - tokenization;
   - context check.

   On a context failure, the solver is not invoked.
4. **Model loading.** Cold if the adapter is not READY, otherwise warm.
5. **Solver.** The generation runs in a worker thread joined with the declared timeout.
6. **Common parsing.**
   - Solver text is read by the configured parser: the common parser, or the B0 adapter parser for B0's native output.
   - An external response is always read by the common parser.
7. **Common verification.** Mapping, rendering and fallback.
8. **Finalize.** Produces `FinalizedRunRecordV11`. The content hash excludes timing and resources.

`attempts = 1` and `retries = 0` are literal fields of the record.

## 4. Run record `A01-RUN-1.1`

`RunRecordV11` embeds the frozen 1.0 objects unchanged (`ExecutionBinding`, `RawSolverResponse`, `ParseResult`, `VerificationResult`, `DeliveredOutput`) and adds:

| Field | Content |
|---|---|
| `execution` | adapter identity, inference config and hash, invocation policy, short-circuit record, response origin, outcome, error type and detail, start kind COLD / WARM / NOT_INVOKED, generation index, attempts 1, retries 0, lifecycle after |
| `prompt` | the formatted prompt (null iff no prompt was built) |
| `tokens` | input and generated token counts with status, context check, output characters |
| `solver_response`, `external_response`, `raw_response` | exactly one of solver and external is present when a response exists. `raw_response` equals it, or the typed failure response. |
| `delivery_attribution` | SOLVER_PROPOSAL_VERIFIED, EXTERNAL_SHORT_CIRCUIT_VERIFIED or VERIFIER_FALLBACK |
| `timing`, `resources` | `RESOURCE_MEASUREMENT_PROTOCOL.md` |

Validators reject the following tampering (each has a negative-control test):
- a raw response that is neither the solver nor the external one;
- a raw-hash mismatch;
- a policy mismatch with the binding;
- a binding-hash mismatch;
- a prompt present without being built;
- a wrong attribution.

## 5. Failure taxonomy (A008 §14)

| Outcome | Raised by | Partial text kept | Adapter state after |
|---|---|---|---|
| COMPLETED | – | – | READY |
| CONTEXT_CAPACITY_EXCEEDED | pre-check (solver not called) or `ContextCapacityExceededError` from the backend | yes, if reported | unchanged / READY |
| MODEL_UNAVAILABLE | `ModelUnavailableError` (load) | – | FAILED |
| UNSUPPORTED_BACKEND | `UnsupportedBackendError` (load) | – | FAILED |
| LOADING_FAILURE | `LoadingFailureError`, or any untyped load error | – | FAILED |
| TIMEOUT | the orchestrator (thread join) | no | cancelled, FAILED (reload next time) |
| OUT_OF_MEMORY | `SolverOutOfMemoryError` or `MemoryError` | yes, if reported | FAILED |
| BACKEND_EXECUTION_ERROR | `BackendExecutionError` or any other exception | yes, if reported | READY |
| INTERRUPTED | `InterruptedExecutionError` or `KeyboardInterrupt` | yes | FAILED |
| NOT_INVOKED_SHORT_CIRCUIT | short-circuit policy | – | not touched |

- Empty and malformed outputs are COMPLETED executions whose parse status is EMPTY_RESPONSE or MALFORMED_JSON. Partial output is never treated as a complete response, and zero output is never treated as success.
- A failed attempt's raw response has the execution status of the failure, partial text if any, and `error_detail = "<OUTCOME>: <detail>"`. The verifier delivers its fallback.
- `SystemExit` and similar are re-raised, never swallowed.
- Every failed attempt stays in every request-level denominator (MET19–MET22, RES01–RES02).

## 6. Boundaries

- `a01.adapters` imports only `a01.adapters`, the domain base, case and contract, and representation base. `solvers.py` may also import `a01.baselines.b0`.
- Only `a01.verification.execution` imports the adapters.
- The adapters perform no network access, read no reference and know nothing of evaluation.
- Checks: `tests/leakage/test_adapter_isolation.py`, `tests/integration/test_module_boundaries.py`, `tests/leakage/test_verification_isolation.py`.
- These are static checks. Runtime isolation (UR05) is not claimed.
