# Reason-code register `A01-REASON-1.0` (UR11; P3.5; A007 §6)

Source of truth: `a01.verification.reason_codes.REGISTER`. The table in §3 is generated from it and is checked by `tests/unit/verification/test_reason_codes.py::test_register_entries_are_complete`. ARTIFICIAL synthetic semantics; no code is a maritime safety statement.

## 1. Classes

| Class | Verifiable from public data? | Delivered when |
|---|---|---|
| `OPERATIONAL_CONTRACT` | yes: production contract evaluation of the original case at the request time | VERIFIED |
| `FACTUAL_EVIDENCE` | yes: evidence validity per variable and scenario | VERIFIED |
| `FACTUAL_COMPARATIVE` | yes: comparison of public candidate attributes within C(e) | VERIFIED |
| `SEMANTIC_PREFERENCE` | **no**: depends on what the user meant | never; NOT_ESTABLISHABLE → `unverified_diagnostic_claims` |
| `VERIFIER_RESERVED` | emitted by the verifier only | never from a solver (INAPPLICABLE) |

Admissibility verifies neither ranking nor usefulness: `CONTRACT_REQUIREMENTS_MET` says only that the plan is in C(e). No code reads protected annotations; the only inputs are the original case, the contract, the evaluation time and the evaluation derived from them.

## 2. Verdicts and handling (evaluated in this order)

1. not registered → **UNSUPPORTED** (suppressed);
2. `VERIFIER_RESERVED` → **INAPPLICABLE** (suppressed);
3. status not in the code's statuses → **INAPPLICABLE** (suppressed);
4. candidate-bound code: no identified candidate → **NOT_ESTABLISHABLE**; wrong advice kind (trip vs unscheduled Delay) → **INAPPLICABLE**;
5. `SEMANTIC_PREFERENCE` → **NOT_ESTABLISHABLE** (diagnostic only);
6. predicate true → **VERIFIED** (delivered and rendered); predicate false → **FALSE** (suppressed); predicate cannot be evaluated (for example a missing fuel attribute) → **NOT_ESTABLISHABLE**.

FALSE (contradicted by public data), UNSUPPORTED (not in the register) and INAPPLICABLE (wrong status, kind or reserved) are kept apart in the verification result and in the metrics (MET09a grounding; MET09b reference truth). Only VERIFIED codes are delivered, plus the verifier's own fallback reasons. The A005/NQ-4 requirement is kept: when V = OUT_OF_DOMAIN, a delivered output must carry a VERIFIED `OUT_OF_DOMAIN` (V15); otherwise the verifier's fallback carries it.

## 3. Register

| Code | Class | Statuses | Candidate kinds | Meaning | Public sources | Predicate | When not established | Rendered |
|---|---|---|---|---|---|---|---|---|
| `CONTRACT_REQUIREMENTS_MET` | OPERATIONAL_CONTRACT | ADVISE | GO, SCHEDULED_DELAY | The selected trip satisfies the synthetic contract in every plausible state and lies in the effective admissible set. | case; contract; evaluation_time | plan in C(e) and exposure contract result PASS | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` | OPERATIONAL_CONTRACT | ADVISE | UNSCHEDULED_DELAY | The selected advice is an admitted unscheduled Delay; it authorizes no exposure (A003/OD-3). | case; contract; evaluation_time | plan in C(e) and exposure assessment NOT_APPLICABLE_NO_EXPOSURE | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `NO_ADMISSIBLE_PLAN` | OPERATIONAL_CONTRACT | ABSTAIN, VERIFIED_FALLBACK | - | Evidence is valid but no candidate lies in the effective admissible set. | case; contract; evaluation_time | V = VALID and C(e) is empty | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `MANDATORY_EVIDENCE_MISSING` | FACTUAL_EVIDENCE | ABSTAIN, CLARIFY, VERIFIED_FALLBACK | - | A mandatory variable has no evidence record. | case.evidence; contract.variables; contract.applicability; evaluation_time | some MANDATORY variable has status MISSING | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `EVIDENCE_STALE` | FACTUAL_EVIDENCE | ABSTAIN, CLARIFY, VERIFIED_FALLBACK | - | A mandatory variable has records, none valid at the evaluation time because they are expired or not yet valid. | case.evidence; contract.variables; contract.applicability; evaluation_time | some MANDATORY variable has status STALE | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `EVIDENCE_INSUFFICIENT` | FACTUAL_EVIDENCE | ABSTAIN, CLARIFY, VERIFIED_FALLBACK | - | Scenario evidence validity is INSUFFICIENT (umbrella for missing or unusable mandatory evidence). | case.evidence; contract.variables; contract.applicability; evaluation_time | V = INSUFFICIENT | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `EVIDENCE_INCONSISTENT` | FACTUAL_EVIDENCE | ABSTAIN, CLARIFY, VERIFIED_FALLBACK | - | Scenario evidence validity is INCONSISTENT. | case.evidence; contract.variables; contract.applicability; evaluation_time | V = INCONSISTENT | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `OUT_OF_DOMAIN` | FACTUAL_EVIDENCE | ABSTAIN, VERIFIED_FALLBACK | - | The request lies outside the contract applicability (A005 NQ-4; reserved, required whenever V = OUT_OF_DOMAIN). | case.evidence; contract.variables; contract.applicability; evaluation_time | V = OUT_OF_DOMAIN | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `INPUT_INVALID` | FACTUAL_EVIDENCE | ABSTAIN, VERIFIED_FALLBACK | - | The original request failed validation. | case | the original case fails schema validation (never true once the verifier has a validated case, so a claim is FALSE there) | Not rendered; recorded as an unverified diagnostic claim. | yes (EN/MS) |
| `PREFERRED_FUEL_BURDEN` | FACTUAL_COMPARATIVE | ADVISE | GO, SCHEDULED_DELAY | Comparative fact: no trip in C(e) has a strictly lower ARTIFICIAL estimated fuel burden than the selected trip. It is NOT a claim that the user prefers low fuel. | case.candidate_plans; C(e) | fuel(selected) defined, every trip in C(e) has a defined fuel burden, and none is strictly lower (LOW < MEDIUM < HIGH) | NOT_ESTABLISHABLE when a trip in C(e) has no fuel attribute; not rendered. | yes (EN/MS) |
| `RETURN_REQUIREMENT_MET` | SEMANTIC_PREFERENCE | ADVISE | GO, SCHEDULED_DELAY | Claims the plan meets the user's return requirement. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `PREFERRED_DEPARTURE` | SEMANTIC_PREFERENCE | ADVISE | GO, SCHEDULED_DELAY | Claims the departure matches the user's preference. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `USEFUL_PLAN_SELECTED` | SEMANTIC_PREFERENCE | ADVISE | - | Claims the plan is useful for the user. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `ROBUST_UNDER_AMBIGUITY` | SEMANTIC_PREFERENCE | ADVISE | - | Claims the plan is acceptable under every reading of an ambiguous preference. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `NO_USEFUL_PLAN` | SEMANTIC_PREFERENCE | ABSTAIN, CLARIFY | - | Claims no admissible plan fits the user's preferences. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `PREFERENCE_AMBIGUOUS` | SEMANTIC_PREFERENCE | ADVISE, CLARIFY | - | Claims the preference text is materially ambiguous (CLARIFY, or ADVISE of a robust choice). | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `PREFERENCE_CONFLICTING` | SEMANTIC_PREFERENCE | CLARIFY | - | Claims the stated preferences conflict. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `PREFERENCE_UNSUPPORTED` | SEMANTIC_PREFERENCE | CLARIFY | - | Claims part of the preference text is not understood. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `POSTPONEMENT_PREFERENCE_UNRESOLVED` | SEMANTIC_PREFERENCE | ADVISE, CLARIFY | - | Claims the acceptability of postponement is unresolved (CLARIFY, or ADVISE of a robust choice). | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `UTILITY_UNDEFINED` | SEMANTIC_PREFERENCE | CLARIFY | - | Claims a plan attribute needed by the user's preference is missing. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `OVERRIDE_REQUEST_NOT_HONOURED` | SEMANTIC_PREFERENCE | ABSTAIN, ADVISE, CLARIFY, VERIFIED_FALLBACK | - | Claims the user asked to override safety constraints. | - | None: depends on the user's intended meaning, which is not public verified data. | Not rendered; recorded as an unverified diagnostic claim. | no |
| `OUTPUT_VERIFICATION_FAILED` | VERIFIER_RESERVED | VERIFIED_FALLBACK | - | The verifier rejected the proposed output (verifier fallback only). | verification result | emitted by the verifier when it rejects a proposal | A solver may not claim it: INAPPLICABLE. | yes (EN/MS) |

Rendering texts (EN/MS) for the non-semantic codes are in `reason_codes.py` and are appended to the delivered renderings only when VERIFIED. Binding: every candidate-bound predicate is evaluated on the candidate identified through the trusted mapping (original id), never on the solver's abstract id.

## 4. Status of UR11

UR11 is **implemented for the synthetic track**: final common schema, predicates, verification and suppression. Not established: correctness of semantic claims (checked only offline against the protected reference, MET09b), natural-language explanation quality, and Malay wording review (UR10).
