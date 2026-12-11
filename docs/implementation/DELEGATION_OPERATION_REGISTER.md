# Delegation and operation register (P3.4; A006 §§10, 13)

## 1. Reference operations (D05 Pass 1 identifiers, unchanged)

The reference task graph is a **data-dependency** graph between external operations (D04 Definition 8). It is not a model of any solver's internal reasoning.

| Op | Operation | Depends on |
|---|---|---|
| OP01 | schema validation and contract binding | — |
| OP02 | unit and timestamp normalization of presented attributes | OP01 |
| OP03 | evidence validity | OP02 |
| OP04 | uncertainty: plausible-state sets | OP03 |
| OP05 | admissibility: robust contract and derived scope | OP04 |
| OP06 | preference interpretation | OP01 |
| OP07 | hard preference checks | OP02, OP05, OP06 |
| OP08 | utility | OP06, OP07 |
| OP09 | selection | OP05, OP08 |
| OP10 | explanation | OP09 |
| OP11 | output verification | OP10 |

## 2. Roles per representation (`operations.ROLES`)

| Op | T0 | T1 | T2 | T3 |
|---|---|---|---|---|
| OP01 | shared | shared | shared | shared |
| OP02 | residual | residual | residual | **delegated** (D01–D03) |
| OP03 | residual | residual | transformation | transformation (D04 adds per-candidate support) |
| OP04 | residual | residual | transformation | transformation |
| OP05 | residual | residual | transformation | transformation (D05 adds a scope summary) |
| OP06–OP10 | residual | residual | residual | residual |
| OP11 | deferred verification (P3.5) | same | same | same |
| Residual count n_o / depth d / max out-degree b | 9 / 8 / 2 | 9 / 8 / 2 | 6 / 5 / 2 | 5 / 5 / 2 |

The transformed and delegated operations are counted, not treated as free: their observed cost is in `Measurement.transformation_ns`.

## 3. Static T3 delegation list (fixed; `T3_DELEGATED_OPERATIONS`)

Every operation:
- reads only public case and contract fields and the production contract evaluation at FixedClock(request_time);
- never reads `case.user_preferences`, a gold label or a reference result;
- records the source fields of each derived value in `metadata.derived_fields`.

For an unscheduled Delay every trip-derived value is `null`.

| Id | Semantics | Sources | Output fields | Supports | Cost (per listed candidate) |
|---|---|---|---|---|---|
| D01-TIME-NORMALIZATION | departure and return as local clock time `HH:MM:SS` in the reference trip's UTC offset, plus whole-day offset from the reference departure date; the offset itself | `trip.departure_time`, `trip.return_time`, `reference_trip.departure_time` | `reference_utc_offset`, `departure_local`, `departure_day_offset`, `return_local`, `return_day_offset` | OP02 | O(1) |
| D02-DURATION | exact elapsed seconds (null if not a whole number of seconds) | trip departure and return | `duration_seconds` | OP02 | O(1) |
| D03-SCHEDULE-RELATION | advice kind (GO / SCHEDULED_DELAY / UNSCHEDULED_DELAY); exposure flag; departure and return shift and duration change vs the reference trip (seconds); route signature (consecutive-distinct areas in segment order); equality with the reference route | advice, trip, segments, reference trip | `advice_kind`, `authorizes_exposure`, `departure_shift_seconds`, `return_shift_seconds`, `duration_change_seconds`, `route_signature`, `same_route_as_reference` | OP02 | O(segments) |
| D04-EVIDENCE-SUPPORT | for each cited evidence record: its status at the evaluation time (production evaluator) and whether its validity interval covers the whole trip (null without a trip) | `evidence_ids`, `case.evidence`, `request_time`, contract variables, trip | `cited_evidence[*]` | OP03 | O(cited records) |
| D05-SCOPE-SUMMARY | derived recommendation types ρ(a) relative to the reference trip; governance-permitted types; exposure-contract outcome of the listed (admitted) candidate | advice, trip, reference trip, governance state, policy component, evidence, contract components | `derived_recommendation_types`, `permitted_recommendation_types`, `exposure_contract` | OP05 | O(1) after evaluation |

**Residual for the solver under T3:**
- language interpretation (OP06);
- hard preference checks (OP07): the solver must still compare return times with the interpreted deadline; D01/D02 only make the times explicit;
- utility (OP08);
- selection (OP09);
- explanation (OP10).

No optimal or useful candidate is indicated, and no ranking is computed.

**Independent check:** `a01.evaluation.preservation._derived` recomputes every D01–D05 value with separate code. A tampered value is detected (unit test).

## 4. Excluded from delegation (by decision)

| Excluded | Why |
|---|---|
| Preference parsing or intent extraction | residual language task; an "intent + deterministic ranking" pipeline would be a separate future baseline (A006 §10) |
| Hard-preference eligibility, utility values, ranking, the best plan, useful flags | would encode the answer (leakage) |
| Adaptive or case-dependent delegation, learned selectors, capability prediction | deferred (adaptive representations, SPATA) |
| Clause-by-clause contract traces | already certified by the mask (T2); exposing them is a possible future variant with its own version |

## 5. Accounting outputs (`a01.evaluation.representation_accounting.StructuralCounts`)

- **Presented:** candidates (trip, unscheduled Delay), evidence records, states, pointwise contract clauses.
- **Residual:** operations, dependency depth, maximum out-degree, and clause evaluations: for T0/T1 the production count (candidate × plausible state × applicable clause) over the presented exposure candidates; for T2/T3 zero.
- **Delegated derived values.**
- **Payload:** characters and UTF-8 bytes.
- **Token count:** null; it requires the actual tokenizer.

These are external counts. They are not combined into a scalar and are not claimed to predict model cost.
