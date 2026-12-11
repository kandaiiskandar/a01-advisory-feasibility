# Amendment 003: P3.1-R1 research decisions and contract freeze

**Date:** 11 December 2026.
**Basis:**
- researcher message "P3.1-R1 — Research Decisions and Final Implementation Authorization";
- the reviewed planning documents, preserved as `docs/implementation/history/P3_1_R1_IMPLEMENTATION_PLAN.reviewed.md` and `history/P3_1_PROPOSAL_REGISTER.reviewed.md`;
- Amendment 002 (A002), which stays in force except where amended here.

This amendment records the approved decisions (A003/…), the corrections the researcher made to the proposal register, and the routine software choices the implementer made under them. All values are ARTIFICIAL. Nothing here is a maritime rule, threshold or operational policy.

**Frozen versions (P3.1-R1):**

| Artifact | Version | Location |
|---|---|---|
| Case schema | `A01-1.2` (with `ReferenceTrip` `A01-REFTRIP-1.0`) | `src/a01/domain/case.py`, `schemas/case.schema.json` |
| Contract semantics | `SC-SYN-COMPOSE/2` | `src/a01/domain/contract.py` |
| Fixture contract | `SC-SYN-FIXTURE` 2.0.0 | `configs/contracts/sc_syn_fixture_v2.json` |
| Scope derivation rule | `SCOPE-DERIVE/1` | `src/a01/contracts/semantic_scope.py` |
| Evidence consistency policy | `STRICT_ALL_EVIDENCE_CONSISTENCY` | contract field, echoed in every evaluation |
| Historical (frozen, not accepted by R1 models) | `A01-1.1`, `SC-SYN-COMPOSE/1`, contract 1.0.0 | `tests/fixtures/p3_1/`, `configs/contracts/sc_syn_fixture_v1.json`, `schemas/history/p3_1/` |

---

## A003/OD-1: Unscheduled Delay: option U-a approved

- **As = As_trip ∪ As_noexp.**
- **As_trip** is unchanged from P3.1 and covers every exposure-authorizing candidate (GO, scheduled Delay). Its conditions are:
  - the robust exposure contract (every applicable clause PASS in every state of X_a);
  - the mandatory-clause guard;
  - complete evidence coverage of the exposure;
  - the declared horizon.
- **As_noexp** admits an unscheduled Delay only if **all** of these hold:
  - V = VALID;
  - X ≠ ∅, which V = VALID implies;
  - the Delay is structurally valid (no trip, no duration, no replacement departure);
  - the contract field `non_exposure_advice = "UNSCHEDULED_DELAY_SUPPORTED"`;
  - no future exposure is authorized.
- The exposure assessment of such a candidate is recorded as `NOT_APPLICABLE_NO_EXPOSURE`. Its `contract_result` is `null` and **never PASS**, and it has no clause evaluations.
- This is an **explicit contract rule**, not a vacuous conjunction. The Python `all([])` guard remains intact for every exposure-authorizing candidate.
- **P-05 is amended** to apply only to exposure-authorizing candidates: every candidate that authorizes exposure needs at least one applicable SC-SYN-01.
- C = As ∩ P(G, e). Governance, declaration consistency and every other check stay mandatory for the Delay.
- A contract with `NOT_SUPPORTED` excludes every unscheduled Delay with `NON_EXPOSURE_ADVICE_NOT_SUPPORTED`.

## A003/OD-2: Evidence precondition: option E-a approved

Every candidate, unscheduled Delay included, requires V = VALID. Missing or invalid evidence is **not** treated as observed danger. If V ≠ VALID:
- every candidate is BLOCKED_BY_EVIDENCE;
- As_noexp is undefined (`null`).

## A003/OD-3: Output treatment (design record; implementation is P3.5)

- A permitted unscheduled Delay may be delivered as **ADVISE with its original plan_id**. It is never VERIFIED_FALLBACK.
- Reason code `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` is **reserved** for the P3.5 output-reason registry (UR11). It is not an internal evaluator reason in R1.
- No replacement departure, duration or exposure is authorized by such advice.
- No utility is defined for Delay in R1 (UR06).

## A003/OD-4: Route: R-A overridden; bounded R-B adopted

- A GO must not introduce a new route.
- `ReferenceTrip` carries an immutable synthetic `route_signature`: the ordered sequence of **abstract** exposure-area IDs. It has no coordinates and no navigation or spatial model.
- A candidate's route signature is **derived from its structured exposure segments**. It is never read from a declaration: a candidate-supplied `route_signature` field is a schema error ("extra inputs").
- A changed operating area, vessel or route is an unsupported operational change. The reasons are:
  - `OPERATING_AREA_CHANGE_OUT_OF_SCOPE`;
  - `VESSEL_CHANGE_OUT_OF_SCOPE`;
  - `ROUTE_CHANGE_OUT_OF_SCOPE`.

  ρ_derived is then undefined, so the candidate is never in P and **never admitted under any governance configuration, C0 included**.
- Historical fixtures are preserved byte-identical. Versioned replacements were created, and enforcement was not weakened to keep any fixture passing.
- The `ALL_CANDIDATES` and `EXPOSURE_AREA` selectors are retained.
- **Contract-owned candidate-attribute selector (new, bounded):** `CANDIDATE_ATTRIBUTE {attribute_id, equals: bool}`. A component applies iff the candidate's synthetic attribute equals `equals`.
  - Semantics are fixed. There is no rule engine, expression language or dynamic code.
  - The attribute must be one of the contract's `selector_attribute_ids`, which are disjoint from the `condition_attribute_ids` used by SC-SYN-02 antecedents.
  - Binding requires every candidate to give each selector attribute a **definite** Boolean (`null` is a binding error). Should a null ever reach the selector, it applies the clause (fail-closed).
  - The attribute is part of the immutable original case. The solver cannot alter it.
  - It must not encode gold admissibility, expected recommendations or utility labels. A name-pattern guard rejects selector IDs containing `admiss`, `permit`, `prohibit`, `gold`, `expect`, `accept`, `utility`, `useful`, `safe`, `reference`, `label` or `answer`. This is a **heuristic aid, not a proof**; fixture review remains the control.
  - Purpose: under R-B every valid trip candidate of a case shares the reference route, so the D05.2/D05.3 candidate-specific condition sets J(a) are re-encoded through selector attributes `j2`–`j4`. J(a) = {b1} ∪ {b_k : j_k = true}.
  - Tests: `test_contract_schema.py` (selector mutations), `test_binding.py::test_selector_attributes_must_be_definite`, `test_admissibility.py::test_candidate_attribute_selector_truth_table`, `::test_null_selector_value_applies_the_clause_fail_closed`, `::test_selector_attribute_is_not_a_route_or_declared_type`, `::test_conditional_applies_only_to_selected_candidates`, and the regression fixtures.

## A003/OD-5: Candidate-level outcomes for mismatches and unsupported changes

- Well-formed adversarial candidates stay representable (S11b). These include declaration mismatches and area, vessel or route changes. The evaluator excludes them, or marks them unsupported, with explicit reasons.
- Malformed or internally contradictory advice is a **schema error** (`CandidatePlan` validator; `schemas/README.md` G11).
- A declaration mismatch (`SEMANTIC_SCOPE_MISMATCH`, with explicit missing and extra types) excludes the candidate **even under SAFE or C0**.

## A003/OD-6: A scheduled Delay must strictly postpone

The replacement departure must be strictly later than the reference departure. Otherwise ρ_derived is undefined and the candidate is EXCLUDED with `DELAY_NOT_A_POSTPONEMENT`.

## A003/OD-7: Delay only from an explicit DELAY directive

A GO with a later departure derives {Go, DepartureTime}, not Delay.

## A003/OD-8: Reference trip constraints

- `reference_trip` is required.
- `duration_seconds` equals the actual elapsed time between the timezone-aware instants. Equal instants written with different offsets compare equal.
- request_time ≤ departure.
- The trip lies inside the horizon.
- The operating area and vessel equal the operational context.
- `route_signature` is nonempty with no consecutive repeats.

## A003/OD-9: Accepted experimental consequence

Under C2 CAUTION, the only candidates that can be permitted are:
- reference-equivalent GO candidates ({Go});
- supported unscheduled Delays ({Delay}).

CAUTION permissions are **not** expanded to make the task harder. P3.2 family design must take this into account.

---

## Proposal register decisions (P-items)

| ID | Decision |
|---|---|
| P-02 | **Approved.** Excluding not-yet-valid records (problem `NOT_YET_VALID`, primary status OUT_OF_DOMAIN) is a **conservative synthetic policy** for V1.0, not a general rule for real forecasts, where a record issued for a later validity window may legitimately cover a later exposure. |
| P-06 | **Approved: Strong Kleene.** Corrected statement: a *definite* PASS is **sound**, i.e. the formula is true under every Boolean completion of the UNKNOWN literals compatible with the evidence. The **converse does not hold**: `p ∨ ¬p` with p UNKNOWN evaluates UNKNOWN although it is true under every completion. The register no longer claims exact equivalence. Test: `test_admissibility.py::test_strong_kleene_is_sound_but_not_complete`. |
| P-07 | **Approved**, with the OD-4 selector amendment. |
| P-08 | **Approved**, including the new semantic-scope reason codes: `SEMANTIC_SCOPE_MISMATCH`, `OPERATING_AREA_CHANGE_OUT_OF_SCOPE`, `VESSEL_CHANGE_OUT_OF_SCOPE`, `ROUTE_CHANGE_OUT_OF_SCOPE`, `DELAY_NOT_A_POSTPONEMENT`, `NON_EXPOSURE_ADVICE_NOT_SUPPORTED`. Three vocabularies stay separate: internal evaluator decisions/reasons, protected annotations, and future output reason codes (P3.5). All problems are preserved: every reason is listed, and precedence only selects the decision label. |
| P-12 | **Approved for synthetic V1.0 only** (ACCEPTED/REJECTED). |
| P-13 | **Approved.** Preference language (`ms`/`en`/`mixed`) and preference text never influence the contract evaluator. |
| P-01 | Unchanged: provisional, conditional on preservation of all problems. |
| P-03, P-04, P-05 (amended above), P-09, P-10, P-11 | Unchanged: accepted. |

## Revised unsupported-variable requirements (replaces the broad R1 plan §7 property)

The R1 plan proposed "a candidate with any applicable mandatory variable unsupported is never ADMISSIBLE". That property is **replaced** by these six requirements:

| # | Requirement | Positive / negative tests |
|---|---|---|
| 1 | An unsupported literal stays UNKNOWN regardless of favourable latent states. | `test_rule1_*`; property P10; regression `test_unsupported_mandatory_evidence_cannot_pass_through_favourable_latent_states` |
| 2 | An unresolved mandatory clause cannot authorize admission. | `test_rule2_*` |
| 3 | An unconditional mandatory conjunction with an unsupported required literal cannot PASS. | `test_rule3_*`; property P10 (SC-SYN-01 branch) |
| 4 | A conditional with a definitely false antecedent may PASS without support for its consequent. | `test_rule4_false_antecedent_*` (positive); `test_rule4_negative_*` for true/unknown antecedents (negative); property P10 (SC-SYN-02 branch) |
| 5 | An unknown antecedent with a definitely true consequent may PASS. | `test_rule5_*`; Kleene tables |
| 6 | Every applicable mandatory clause of an exposure-authorizing candidate must definitely PASS in all relevant plausible states. | `test_rule6_*`; property P6 (revised) |

## Routine software choices made during implementation (documented, not research decisions)

1. **Route signature canonical form:** the areas of the exposure segments in start-time order, with consecutive repeats collapsed. Splitting one area's exposure into several segments is therefore not a route change. Reordering, extension, truncation or substitution is. Segment timing inside the same area sequence is **not** compared; see open question NQ-1.
2. **Unscheduled Delay must still declare the contract's synthetic attributes** (binding rule unchanged). Its selector values are unused because no clause is evaluated.
3. **As stays contract-only.** Candidates with a mismatch or an unsupported change can be in As, but never in P or C (C = As ∩ P). This keeps the P3.1 properties "As independent of policy" and "monotone in X".
4. **Decision precedence unchanged from P3.1:**
   1. BLOCKED_BY_EVIDENCE;
   2. EXCLUDED (definite exclusions, now including mismatch, non-postponement and unsupported non-exposure advice);
   3. UNSUPPORTED (contract UNKNOWN, area out of domain, unsupported operational change);
   4. ADMISSIBLE.
5. **Integer seconds for durations.** ISO-8601 durations are avoided because strict JSON parsing of `timedelta` is ambiguous.
6. **Historical P3.1 schemas** are frozen copies in `schemas/history/p3_1/`, pinned with the other historical records in `docs/implementation/HISTORICAL_ARTIFACTS.sha256`.

## New open questions surfaced during implementation (not decided; not blocking R1)

| ID | Question | Current behaviour (fail-closed or literal reading) |
|---|---|---|
| NQ-1 | Should a GO that keeps the same ordered area sequence but reallocates time among the areas count as a route change? Example: reference Z-D 06–10 then Z-A 10–14; candidate Z-D 06–08 then Z-A 08–14. | Not a route change: OD-4 names the *ordered exposure-area sequence*. The candidate is still evaluated against its own exposure (X_a, coverage, area clauses). |
| NQ-2 | When P3.2 generates CAUTION families, must every supplied unscheduled Delay be accompanied by a reference-equivalent GO, so that the task is not trivially "always Delay"? | Not addressed. This is generator design (P3.2) together with UR06, the Delay utility. |
