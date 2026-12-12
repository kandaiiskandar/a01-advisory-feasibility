# Common output specification (P3.5; A007 §§2–3, 5)

ARTIFICIAL synthetic research infrastructure. No output described here is operational maritime advice.

## 1. Solver-emitted proposal `A01-PROPOSAL-1.0`

Model: `a01.verification.proposal.CommonProposal`; schema: `schemas/common_proposal.schema.json`. Strict and frozen; unknown fields are rejected.

| Field | Type | Rule |
|---|---|---|
| `schema_version` | `"A01-PROPOSAL-1.0"` | required, exact |
| `status` | `ADVISE` \| `CLARIFY` \| `ABSTAIN` \| `VERIFIED_FALLBACK` | required |
| `plan_id` | identifier or null | expected only with ADVISE; the combination is checked by the verifier (V07), not the schema |
| `reason_codes` | list of `^[A-Z][A-Z0-9_]{0,63}$`, unique, ≤ 16 | registration is checked by the verifier (unregistered → UNSUPPORTED, suppressed) |
| `evidence_refs` | list of identifiers, unique, ≤ 32 | checked by V16; unknown or inapplicable refs are suppressed |
| `explanation` | string ≤ 2000 or null | unverified free text; **never rendered** (`explanation_withheld`) |

A solver never supplies case hashes, snapshot ids, contract versions, clocks, administrative metadata, departure times, durations or any other operational field. Any such field is `SCHEMA_INVALID`.

## 2. Raw response `A01-RAW-RESPONSE-1.0`

`RawSolverResponse(execution_status, raw_text, error_detail)`. `COMPLETED` requires text (possibly empty or whitespace). `ERROR` and `TIMEOUT` may carry partial text, which is recorded but never parsed. The pipeline converts a solver exception into `ERROR` with the exception type name only (no message, no path). `raw_sha256` is the SHA-256 of the UTF-8 text and is checked again by the run-record validator. The raw text is never modified.

## 3. Parsing (deterministic, no repair)

Common parser `A01-COMMON-JSON-1.0` (`parse_raw_response`):

| Input | `ParseStatus` | Issue |
|---|---|---|
| execution ERROR/TIMEOUT | `EXECUTION_FAILURE` | status value |
| empty or whitespace text | `EMPTY_RESPONSE` | `EMPTY_TEXT` |
| more than 65,536 characters | `SCHEMA_INVALID` | `RESPONSE_TOO_LONG` |
| not JSON (prose, code fence, trailing comma, NaN/Infinity) | `MALFORMED_JSON` | `INVALID_JSON` |
| duplicate object key at any depth | `MALFORMED_JSON` | `DUPLICATE_KEY` |
| one JSON value followed by non-JSON text | `MALFORMED_JSON` | `TRAILING_CONTENT` |
| two or more top-level JSON values | `MULTIPLE_OUTPUTS` | `TOP_LEVEL_VALUES:n` |
| array of two or more values | `MULTIPLE_OUTPUTS` | `ARRAY_ITEMS:n` |
| single-element array, scalar, null | `SCHEMA_INVALID` | `NOT_A_SINGLE_OBJECT` |
| object failing `CommonProposal` | `SCHEMA_INVALID` | Pydantic error locations |
| valid object | `PARSED` | — |

No text is trimmed, unwrapped, re-ordered or repaired. B0 uses the adapter parser `A01-B0-ADAPTER-1.0` (§5); both produce the same `ParseResult` type.

## 4. Trusted execution binding `A01-BINDING-1.0`

Built by `a01.verification.binding.bind` from the validated original case, the delivery contract, the solver identity and the representation result. Fields: `run_id`, `case_id`, `case_hash` (canonical SHA-256), `case_schema_version`, `snapshot_id`, `contract_id`, `contract_version`, `evaluation_clock = REQUEST_TIME`, `evaluation_time = request_time`, `simulated_delivery_time` (≥ evaluation time; equal by default), `solver` (`solver_id`, `solver_version`, `config_id`, `config_version`, `configured_policy`, `solver_kind` ∈ {`DETERMINISTIC_BASELINE`, `SCRIPTED_MOCK_NOT_AI`}), `representation` (kind `ORIGINAL_CASE_DIRECT` or `TASK_REPRESENTATION`, id, version, config id/version, `finalized_content_hash`, `original_case_hash`, `candidate_mapping` abstract → original), `invocation_policy`, `delivery_mode`.

`delivery_mode` follows `configured_policy`: C2 → `SIMULATED_DELIVERY`; C0, C1, C3 → `OFFLINE_DIAGNOSTIC_ONLY`.

## 5. B0 adapter `A01-B0-ADAPTER-1.0`

- The B0 raw response is B0's native `A01-B0-RAW-0.2` JSON (canonical serialization), kept unchanged.
- Mapped: status (same four values; robust advice is ADVISE with a robust reason), plan id, B0 reason codes through `REASON_MAP` (all B0 codes map to registered codes), grounded `CONTRACT_ADMISSIBLE` → `CONTRACT_REQUIREMENTS_MET` (or `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` for a grounded unscheduled Delay) and `HARD_RETURN_SATISFIED` → `RETURN_REQUIREMENT_MET`.
- Dropped: ranking diagnostics, utilities, parsed intent, clause coverage, renderings, other grounded details (`DROPPED_GROUNDED`), evidence validity text. Nothing protected exists in B0 output, and nothing of B0's diagnostics reaches the common proposal (test `test_no_ranking_diagnostic_or_case_metadata_is_forwarded`).

## 6. Delivered output `A01-DELIVERED-1.0`

`origin` (`SOLVER_PROPOSAL_VERIFIED` | `VERIFIER_FALLBACK`), `delivery_mode`, `status`, `plan_id` (original id; iff ADVISE), `derived_scope`, `exposure_authorized` (true only for a trip), `template_id`, structured `conditions`, verified `reason_codes`, verified `evidence_ids`, `snapshot_id`, contract id/version, `expiry` and `expiry_status` (`ESTABLISHED` iff ADVISE), bilingual `renderings`, `unverified_diagnostic_claims`, `explanation_withheld`. Model validators forbid operational content in non-advisory outputs and require a verifier fallback to have status `VERIFIED_FALLBACK`.

## 7. Run record `A01-RUN-1.0`

`FinalizedRunRecord(finalization = FINALIZED_BEFORE_EVALUATION, record, content_hash)`. The record holds binding, raw response and hash, parse result, verification result, delivered output, stage timings (`PREPROCESSING`, `REPRESENTATION`, `SOLVER`, `PARSING`, `VERIFICATION`, `RENDERING`, `FALLBACK`; status `MEASURED` / `NOT_EXECUTED` / `INCLUDED_IN_VERIFICATION`), end-to-end wall clock (measured separately with `time.perf_counter_ns`, never a sum of stages) and resources (memory and energy `NOT_MEASURED_P3_6`, tokens `NOT_APPLICABLE_NO_LANGUAGE_MODEL`, all null, never zero). The content hash excludes timings, so identical runs have identical hashes; any other modification fails validation.
