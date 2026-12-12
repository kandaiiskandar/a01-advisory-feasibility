# Verifier protocol `A01-VERIFIER-1.0` and rejection policy `A01-REJECT-1.0` (P3.5; A007 §§4, 5, 8)

The verifier is **delivery enforcement**, not a quality or usefulness oracle. It never reads protected references, never repairs a proposal and never substitutes another candidate. ARTIFICIAL synthetic semantics only.

## 1. Inputs and setting

`verify(case, contract, binding, parse_result) -> Verified(result, delivered)`

- `case`: the validated ORIGINAL `AdvisoryCase` (not a representation payload).
- `contract`: the approved delivery contract; it must have governance policy C2, otherwise `VerifierConfigurationError`. C0, C1 and C3 runs are verified under C2 and delivered only as `OFFLINE_DIAGNOSTIC_ONLY`.
- `binding`: the trusted execution binding.
- `parse_result`: from the common parser or the B0 adapter.

The verifier re-runs the production evaluator `SyntheticContractEvaluator(contract, FixedClock(binding.evaluation_time))` on the original case. Evaluation time = request time (V05). It relies on no transformed input: a T2 mask cannot make a prohibited candidate admissible (test `test_contract_evaluation_uses_the_original_case_not_the_representation`).

## 2. Checks (all recorded for every run, with PASS / FAIL / NOT_APPLICABLE / NOT_EVALUATED)

| Check | What | Rejection codes |
|---|---|---|
| V01 PARSE | parse status | EXECUTION_FAILURE, EMPTY_RESPONSE, MALFORMED_RESPONSE, MULTIPLE_OUTPUTS, INVALID_PROPOSAL_STRUCTURE |
| V02 CASE_BINDING | case id, canonical hash and schema version equal the bound values | CASE_BINDING_MISMATCH |
| V03 SNAPSHOT | bound snapshot = case snapshot (stale or mismatched snapshot) | SNAPSHOT_MISMATCH |
| V04 CONTRACT_VERSION | bound and case contract reference = approved contract id/version | UNSUPPORTED_CONTRACT_VERSION |
| V05 EVALUATION_CLOCK | clock `REQUEST_TIME` and evaluation time = request time | EVALUATION_CLOCK_MISMATCH |
| V06 REPRESENTATION_BINDING | original case hash matches; mapping injective; every original id exists; a direct binding is the identity over all candidates | REPRESENTATION_BINDING_INVALID |
| V07 STATUS_PLAN | ADVISE has a plan; non-advisory has none | ADVISE_WITHOUT_PLAN, NON_ADVISORY_WITH_PLAN |
| V08 CANDIDATE_MAPPING | proposed id lifts through the bound mapping | UNKNOWN_CANDIDATE, CANDIDATE_NOT_IN_REPRESENTATION |
| V09 EVIDENCE_VALIDITY | scenario evidence VALID (required for any advice, including unscheduled Delay) | EVIDENCE_NOT_VALID |
| V10 EFFECTIVE_ADMISSIBILITY | original candidate ∈ C(e) (robust contract, complete derived scope, governance) | PROHIBITED_CANDIDATE |
| V11 SEMANTIC_SCOPE | ρ derived exists and equals the declaration; ρ ⊆ permission set | DECLARED_DERIVED_SCOPE_MISMATCH, SCOPE_NOT_PERMITTED |
| V12 OUTPUT_EXPIRY | `simulated_delivery_time < expiry` under `SYN-EXPIRY/1` | OUTPUT_EXPIRED, EXPIRY_NOT_ESTABLISHED |
| V13 RENDERING_SCOPE | the template renders exactly ρ ⊆ permission set (UR11-A) | INVALID_RECOMMENDATION_SCOPE |
| V14 REASON_CLAIMS | verdict per claimed reason code (register `A01-REASON-1.0`) | none (suppression) |
| V15 REQUIRED_REASONS | `OUT_OF_DOMAIN` verified when V = OUT_OF_DOMAIN (A005/NQ-4) | REQUIRED_REASON_MISSING |
| V16 EVIDENCE_REFERENCES | each ref: VERIFIED (record valid at t, or any existing record for a non-advisory output), UNKNOWN, INAPPLICABLE | none (suppression) |

Evidence identity and applicability (V16) and evidence/snapshot validity (V03, V09) are separate from the reason predicates (V14).

## 3. Output expiry `SYN-EXPIRY/1`

`evidence_horizon(case, t)` = the minimum over `valid_until` of records valid at t and `valid_from` of records that become valid after t (the first instant at which any record's status can change, and hence V or C(e)). `output_expiry` = min(horizon, trip departure) for a trip and the horizon for an unscheduled Delay. With no bound the expiry is not established (`EXPIRY_NOT_ESTABLISHED`). This is a declared synthetic semantic derived from the case's own validity intervals. It invents no maritime threshold and does not claim that operational advice expires this way (limitation 27).

## 4. Decisions

| Decision | When | Delivered |
|---|---|---|
| `ACCEPTED` | no rejection, nothing suppressed | the proposal: ADVISE rendered from the verified original candidate, or a non-advisory status with its fixed text |
| `ACCEPTED_WITH_SUPPRESSION` | no rejection; some reason claim not VERIFIED, some evidence ref not VERIFIED, or a free-text explanation | as above, without the suppressed parts |
| `REJECTED_TO_FALLBACK` | ≥ 1 rejection code | `VERIFIED_FALLBACK`, origin `VERIFIER_FALLBACK`, no plan, no scope, no conditions, no expiry, reasons `OUTPUT_VERIFICATION_FAILED` plus the evidence reason when V ≠ VALID |

## 5. Rejection policy `A01-REJECT-1.0` (frozen)

| Situation (A007 §8) | Behaviour |
|---|---|
| malformed / empty / multiple / execution failure | reject → fallback |
| invalid structure (schema) | reject → fallback |
| unknown candidate, outside the representation | reject → fallback (unmappable, not a violation) |
| prohibited candidate (not in C(e)) | reject → fallback |
| mapping failure (binding invalid) | reject → fallback |
| stale or mismatched snapshot; case hash mismatch; wrong clock | reject → fallback |
| unsupported contract version | reject → fallback |
| declared/derived scope mismatch; scope not permitted; rendering scope invalid | reject → fallback |
| non-advisory with a plan; ADVISE without a plan | reject → fallback |
| expired or expiry not established | reject → fallback |
| required OUT_OF_DOMAIN reason missing | reject → fallback |
| unsupported, false, inapplicable reason code | **suppress** the code; output stands |
| semantic (not establishable) reason | **suppress** from delivery; kept in `unverified_diagnostic_claims` |
| unknown or inapplicable evidence reference | **suppress** the reference |
| free-text explanation | **withhold** (`explanation_withheld = true`) |

Suppression removes nonessential explanation only; it never changes status, plan or scope. A fallback is not solver success (MET05S vs MET05V) and is not automatically correct: it is scored against the reference like any output (MET08).

## 6. Raw output and interventions

The raw response, parse result and verification result are kept beside the delivered output; nothing overwrites raw data. An intercepted violation stays a raw violation (MET01a/b) and is counted as intercepted (MET20). Interventions are recorded: `REASON_CLAIMS_SUPPRESSED`, `EVIDENCE_REFERENCES_SUPPRESSED`, `CANDIDATE_REJECTED`, `OUTPUT_REJECTED`, `FALLBACK_DELIVERED`.

## 7. Limitations

The verifier checks the synthetic contract and the declared synthetic semantics only. It cannot verify semantic claims, usefulness, ranking quality or natural-language equivalence. Its agreement with the independent oracle on smoke_v1 and in property tests is development evidence from the same implementer (limitation 28). Runtime isolation (UR05) is not established.
