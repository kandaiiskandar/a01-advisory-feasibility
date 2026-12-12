# Execution policy register (A008 §13; `A01-EXECUTION-1.0`, `A01-SHORT-CIRCUIT-1.0`)

Two invocation policies are implemented and tested with B0 and scripted mocks. Choosing a policy for an experiment is a Pass 4 decision. Neither policy is applied automatically to particular representations.

## 1. Policies

| Policy | Behaviour | Use |
|---|---|---|
| `FORCED_SOLVER` | The solver is invoked on every request, including requests whose outcome is fixed by the contract. No short-circuit is evaluated (RES04 = NOT_APPLICABLE_POLICY). | Controlled representation and solver comparisons: every configuration answers the same requests. |
| `CONTRACT_SHORT_CIRCUIT` | Before any representation is built, the declared conditions are evaluated on the ORIGINAL case with the production contract evaluator (request-time clock). If one is established, the solver is NOT invoked and a fixed, externally generated, non-advisory response is recorded. Otherwise the attempt proceeds as under FORCED_SOLVER. | System-level configurations in which deterministic conditions need no model call. |

## 2. Short-circuit conditions (`A01-SHORT-CIRCUIT-1.0`)

| Condition | Established when | External response (A006 §1 default = B0 status) |
|---|---|---|
| SC-OUT-OF-DOMAIN | evidence validity OUT_OF_DOMAIN | ABSTAIN [OUT_OF_DOMAIN] |
| SC-EVIDENCE-INSUFFICIENT | evidence validity INSUFFICIENT | CLARIFY [EVIDENCE_INSUFFICIENT] |
| SC-EVIDENCE-INCONSISTENT | evidence validity INCONSISTENT | ABSTAIN [EVIDENCE_INCONSISTENT] |
| SC-NO-ADMISSIBLE-PLAN | evidence VALID and C(e) = ∅ | ABSTAIN [NO_ADMISSIBLE_PLAN] |

The conditions are checked in this order; at most one applies. Each is decidable from the public case and the approved contract alone.

## 3. Separation rules

1. **Independent of representation.** The condition is decided before the representation exists, so T0–T3 configurations short-circuit the same requests. Tests compare B0.SC with MOCK-FIRST-T2.SC and check identical conditions across variants.
2. **External responses are not solver output.**
   - The record keeps `solver_response = null` and `external_response` set.
   - `response_origin = EXTERNAL_SHORT_CIRCUIT`, `start_kind = NOT_INVOKED`, `delivery_attribution = EXTERNAL_SHORT_CIRCUIT_VERIFIED`.
   - The external response passes through the common parser `A01-COMMON-JSON-1.0` and the common verifier like any proposal.
3. **No attribution of savings to representation.**
   - Under CONTRACT_SHORT_CIRCUIT, time, tokens and memory not spent are a property of the policy.
   - Representation comparisons use FORCED_SOLVER, or report short-circuited requests separately (RES04, RES05).
4. **Separate solver vs external records.** RES05 counts delivery attribution. RES12 and RES13 (cold/warm) include only invoked attempts.

## 4. Development observation (smoke_v1, not a result)

- smoke_v1 (35 cases) contains no OUT_OF_DOMAIN case. Under CONTRACT_SHORT_CIRCUIT, 12 of 35 requests short-circuit:
  - INSUFFICIENT 6;
  - INCONSISTENT 3;
  - NO-ADMISSIBLE-PLAN 3.
- These counts were observed and cross-checked against B0's own statuses (`test_short_circuit_responses_equal_b0_defaults_on_smoke`). They were not hand-derived.
- The OUT_OF_DOMAIN condition is exercised by a hand-built variant.
