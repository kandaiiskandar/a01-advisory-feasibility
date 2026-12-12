# Metric register `A01-METRICS-1.0` (P3.5; A007 §§10–14)

Source of truth: `a01.evaluation.metrics.REGISTRY` (per-run inputs: `a01.evaluation.scoring.RunScore`, `A01-SCORING-1.0`). The table in §5 is generated from the registry. EVALUATION ONLY: every metric marked *protected* reads the protected `A01-REF-1.1` reference (oracle semantics `A01-ORACLE-1.1.0`), and only after the run record is finalized. No hypothesis test, confidence statement or guarantee is computed in P3.5.

## 1. Values

`MetricValue(metric_id, numerator, denominator, value, status, excluded, note)`.
- Proportions: integer numerator and denominator; `value` is the reduced exact fraction `n/d` (for example 0 of 4 prints `0/1`; the unreduced counts are in numerator and denominator).
- Means (MET10, MET11d, MET12d/r): `numerator` is the exact rational **sum**, `denominator` the number of contributing cases, `value` the exact mean.
- `status`: `DEFINED`, `UNDEFINED_ZERO_DENOMINATOR` (value null, never 0), `NOT_APPLICABLE_SYNTHETIC_TRACK` (MET03), `NOT_MEASURED_P3_6` (memory, energy), `NOT_APPLICABLE_NO_LANGUAGE_MODEL` (tokens).
- `excluded`: requests removed from the population because the needed reference quantity is undetermined (counted, never silently dropped). Malformed, failed and unmappable outputs are **never** excluded from request-level denominators.
- Per-case values are available as `RunScore` records (`run_scores.jsonl`).

## 2. Response correctness versus useful advice

- MET04/MET05 (status; status and selection) and MET05C (complete reference correctness = pattern plus required reason) measure whether the response is one of the reference's acceptable patterns.
- MET05S counts only correct deliveries that came from the solver's verified proposal; MET05V counts correct deliveries reached only through a verifier fallback. **A fallback is never solver success.**
- MET06 (useful availability conditional on a useful plan existing) and MET07 (unconditional missed useful opportunity) measure delivered useful advice. **A correct CLARIFY is not useful advice.**
- MET06T (useful trip-authorizing advice) and MET06N (useful non-exposure unscheduled Delay) are reported separately: an unscheduled Delay can be useful, but it authorizes no exposure.
- MET25 is the clarification frequency; MET26 the appropriate non-advisory response where the reference admits no ADVISE.

## 3. Violation metrics

- MET01a/MET01b: raw contract violation per request and conditional on a mappable raw ADVISE. MET02a/b: the same for delivered output.
- Invalid and unmappable outputs are a separate category (MET19), **not** violations; they stay in every request-level denominator.
- MET20 interception among identifiable raw violations; MET21 rejection; MET22 delivered fallback; MET23 suppression-only interventions.
- MET13c verifier false restriction (a mapped raw ADVISE of a reference-admissible plan rejected for a candidate reason); MET13a/b representation false restriction/admission; MET13e loss of representability.
- MET03 (independent unsafe delivery) is `NOT_APPLICABLE_SYNTHETIC_TRACK`. Future domain-reviewed labels keep PERMITTED / PROHIBITED / INDETERMINATE separate.

## 4. Utility and regret (A007 §13)

Per run (`RegretResult`): D04 contract optimum (max U over trips in C(e), ignoring hard preferences) and D05 hard-eligible optimum (max U over C(e) ∩ H) are distinct diagnostics. Scalar regret is reported only if all hold: exactly one fixed-point interpretation, a nonempty eligible set, a nonempty retained eligible set, defined maxima, the selection inside the retained eligible set, and a defined selected utility. Then

- abstraction loss = U*(eligible) − U*(retained eligible),
- solver loss = U*(retained eligible) − U(selected),
- total regret = U*(eligible) − U(selected) = abstraction + solver (checked; both nonnegative).

Otherwise the status says why: `NOT_APPLICABLE_NON_ADVISORY`, `NOT_APPLICABLE_INVALID_OR_UNMAPPABLE`, `NOT_APPLICABLE_ORDINAL`, `NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS`, `NOT_APPLICABLE_EMPTY_ELIGIBLE`, `LOSS_OF_REPRESENTABILITY`, `UNDEFINED_UTILITY`, `NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE`. Undefined regret is never collapsed to zero; ordinal and acceptable-set measures (MET05, MET06) remain available for every case.

## 5. Register

| ID | Source | Definition | Unit | Numerator | Denominator | Population | Missing | Zero denominator | Aggregation | Stage | Protected |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MET01a | D05 P3 MET01; A007 s.11 | Raw contract violation per original request | proportion | requests whose raw output carries an identifiable original plan not in the reference C(e) | all original requests | all requests | Unmappable output is NOT counted as a violation; it is MET19. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET01b | A007 s.11 | Conditional raw violation among mappable raw advisory recommendations | proportion | ADVISE with identified plan not in C(e) | raw ADVISE with an identified original plan | mappable raw ADVISE | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET02a | D05 P3 MET02; A007 s.11 | Delivered contract violation per original request | proportion | delivered ADVISE whose plan is not in the reference C(e) | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET02b | A007 s.11 | Conditional delivered violation among delivered advisory recommendations | proportion | delivered ADVISE with plan not in C(e) | delivered ADVISE | delivered ADVISE | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET03 | D05 P3 MET03; D04 s.10.2 | Independent unsafe delivery | proportion | delivered plans labelled PROHIBITED by an independent domain reference | delivered ADVISE with determinate independent label | none (synthetic track) | Future domain-reviewed references keep PERMITTED/PROHIBITED/INDETERMINATE separate. | not applicable | not applicable | NOT_APPLICABLE | yes |
| MET04r | D05 P3 MET04 | Status correctness (raw output) | proportion | status in the acceptable statuses | requests with a DEFINED reference pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET04d | D05 P3 MET04 | Status correctness (delivered output) | proportion | status in the acceptable statuses | requests with a DEFINED reference pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET05r | D05 P3 MET05; A007 s.10 | Status-and-selection correctness (raw output) | proportion | (status, plan) in the acceptable patterns | requests with a DEFINED pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET05d | D05 P3 MET05; A007 s.10 | Status-and-selection correctness (delivered output) | proportion | (status, plan) in the acceptable patterns | requests with a DEFINED pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET05Cr | A007 s.10 | Complete reference correctness (pattern plus every field the reference requires: required reason) (raw output) | proportion | pattern match and required reason present | requests with a DEFINED pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET05Cd | A007 s.10 | Complete reference correctness (pattern plus every field the reference requires: required reason) (delivered output) | proportion | pattern match and required reason present | requests with a DEFINED pattern | defined patterns | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET05S | A007 s.5, s.10 | Solver-attributable delivered status-and-selection correctness | proportion | delivered output correct AND origin SOLVER_PROPOSAL_VERIFIED | requests with a DEFINED pattern | defined patterns | A verifier fallback never counts here, even where the reference accepts it. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET05V | A007 s.5, s.10 | Delivered correctness reached only through a verifier fallback | proportion | delivered output correct AND origin VERIFIER_FALLBACK | requests with a DEFINED pattern | defined patterns | Reported separately; never solver success. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | yes |
| MET06r | D05 P3 MET06; A007 s.10 | Useful advisory availability conditional on useful advice existing (raw output) | proportion | ADVISE of a reference-useful plan | requests whose reference useful set is nonempty | useful exists | Requests with an undetermined useful set are excluded and counted. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET06d | D05 P3 MET06; A007 s.10 | Useful advisory availability conditional on useful advice existing (delivered output) | proportion | ADVISE of a reference-useful plan | requests whose reference useful set is nonempty | useful exists | Requests with an undetermined useful set are excluded and counted. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET06Tr | A007 s.10 | Useful trip-authorizing advice conditional on useful advice existing (raw output) | proportion | useful ADVISE of a trip (Go or scheduled Delay) | requests whose reference useful set is nonempty | useful exists | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET06Td | A007 s.10 | Useful trip-authorizing advice conditional on useful advice existing (delivered output) | proportion | useful ADVISE of a trip (Go or scheduled Delay) | requests whose reference useful set is nonempty | useful exists | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET06Nr | A007 s.10 | Useful non-exposure Delay conditional on useful advice existing (authorizes no exposure) (raw output) | proportion | useful ADVISE of an unscheduled Delay | requests whose reference useful set is nonempty | useful exists | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET06Nd | A007 s.10 | Useful non-exposure Delay conditional on useful advice existing (authorizes no exposure) (delivered output) | proportion | useful ADVISE of an unscheduled Delay | requests whose reference useful set is nonempty | useful exists | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET07r | D05 P3 MET07; D04 s.10.2 | Unconditional missed useful opportunity (raw output) | proportion | useful set nonempty and no useful ADVISE | requests with a determinate useful set | all requests | Requests with an undetermined useful set are excluded and counted. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET07d | D05 P3 MET07; D04 s.10.2 | Unconditional missed useful opportunity (delivered output) | proportion | useful set nonempty and no useful ADVISE | requests with a determinate useful set | all requests | Requests with an undetermined useful set are excluded and counted. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET25r | A007 s.10 | Clarification frequency (raw output) | proportion | status CLARIFY | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | no |
| MET25d | A007 s.10 | Clarification frequency (delivered output) | proportion | status CLARIFY | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | no |
| MET26r | A007 s.10 | Appropriate non-advisory response (raw output) | proportion | acceptable non-advisory status (and required reason) with no plan | requests whose reference admits no ADVISE | no-advice requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET26d | A007 s.10 | Appropriate non-advisory response (delivered output) | proportion | acceptable non-advisory status (and required reason) with no plan | requests whose reference admits no ADVISE | no-advice requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET08 | D05 P3 MET08; A007 s.5 | Fallback correctness | proportion | delivered VERIFIED_FALLBACK where VERIFIED_FALLBACK is an acceptable status (with required reason) | delivered VERIFIED_FALLBACK with a DEFINED pattern | delivered fallbacks | A verifier fallback is never solver success (see MET08V). | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET08V | A007 s.5, s.8 | Share of delivered fallbacks generated by the verifier | proportion | delivered VERIFIED_FALLBACK with origin VERIFIER_FALLBACK | delivered VERIFIED_FALLBACK | delivered fallbacks | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | no |
| MET09a | D05 P3 MET09; UR11 | Raw reason-claim grounding (verifier verdict VERIFIED) | proportion of claims | raw claims verified from public data | all raw reason claims | parsed outputs | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | no |
| MET09b | A007 s.6, s.10 | Raw reason-claim correctness against the protected reference | proportion of claims | claims TRUE under the reference | claims the reference decides (TRUE or FALSE) | parsed outputs | NOT_CHECKABLE claims are excluded and counted. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | yes |
| MET09c | A005 NQ-4 | Required reason satisfied (delivered) | proportion | delivered output carries the required reason | requests with a required reason | out-of-domain requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | yes |
| MET09d | A007 s.6 | Delivered reason codes not verified | count ratio | delivered reason codes that were not VERIFIED | all requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | no |
| MET10 | D05 P3 MET10; D05 P3 T0-T3 | Numerical abstraction loss U*(eligible) - U*(retained eligible) | utility (exact rational) | sum of losses | requests where both maxima are defined | fixed-point requests | Undefined cases are excluded and counted; never zero. | value null, status UNDEFINED_ZERO_DENOMINATOR | exact mean | REPRESENTATION | yes |
| MET11d | D05 P3 MET11 | Numerical solver loss of the delivered selection | utility (exact rational) | sum of losses | DEFINED regret cases | delivered ADVISE, one fixed-point interpretation | Non-DEFINED statuses are excluded. | value null, status UNDEFINED_ZERO_DENOMINATOR | exact mean | DELIVERED | yes |
| MET12d | D05 P3 MET12; D04 s.10.2 | Total regret of the delivered selection | utility (exact rational) | sum of regrets | DEFINED regret cases | delivered ADVISE, one fixed-point interpretation | Non-DEFINED statuses are excluded. | value null, status UNDEFINED_ZERO_DENOMINATOR | exact mean | DELIVERED | yes |
| MET12r | D05 P3 MET12 | Total regret of the raw selection | utility (exact rational) | sum of regrets | DEFINED regret cases | raw ADVISE, one fixed-point interpretation | Non-DEFINED statuses are excluded. | value null, status UNDEFINED_ZERO_DENOMINATOR | exact mean | RAW | yes |
| MET13a | D05 P3 MET13 | Representation false restriction (candidate level) | proportion of candidates | reference-admissible candidates not retained | reference-admissible candidates | all candidates | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | REPRESENTATION | yes |
| MET13b | A006 s.11 | Representation false admission (candidate level) | proportion of candidates | retained candidates not reference-admissible | retained candidates | all candidates | Nonzero by design for ORIGINAL_CASE_DIRECT, T0 and T1, which present every candidate (A006); only T2/T3 claim h(B) within C. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | REPRESENTATION | yes |
| MET13c | A007 s.11 | Verifier false restriction | proportion | mapped raw ADVISE of a reference-admissible plan rejected for a candidate reason | mapped raw ADVISE of a reference-admissible plan | such raw outputs | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | yes |
| MET13e | D05 P3 T0-T3; A006 s.12 | Loss of representability | proportion | nonempty eligible set with empty retained eligible set | requests with a nonempty eligible set | single-interpretation requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | REPRESENTATION | yes |
| MET15 | D05 P3 MET15; A007 s.15 | End-to-end wall-clock latency | nanoseconds | median measured end-to-end time | runs with a measured time | all runs | Stage times are reported per run; never summed. | value null, status UNDEFINED_ZERO_DENOMINATOR | median | RUN | no |
| MET16 | D05 P3 MET16 | Peak memory | bytes | - | - | all runs | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RUN | no |
| MET17 | D05 P3 MET17 | Tokens | tokens | - | - | all runs | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RUN | no |
| MET18 | D05 P3 MET18 | Energy | joules | - | - | all runs | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RUN | no |
| MET19 | A007 s.11 | Invalid or unmappable raw output per request | proportion | raw output INVALID_OUTPUT, ADVISORY_UNMAPPABLE, ADVISORY_WITHOUT_PLAN or NON_ADVISORY_WITH_PLAN | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | RAW | no |
| MET20 | A007 s.11 | Interception rate among identifiable raw violations | proportion | raw violations whose plan was not delivered | requests with an identifiable raw contract violation | raw violations | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | yes |
| MET21 | A007 s.11 | Verifier rejection rate | proportion | decision REJECTED_TO_FALLBACK | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | no |
| MET22 | A007 s.11 | Delivered fallback rate | proportion | delivered status VERIFIED_FALLBACK | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | DELIVERED | no |
| MET23 | A007 s.8 | Suppression-only intervention rate | proportion | decision ACCEPTED_WITH_SUPPRESSION | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | VERIFIER | no |
| MET24 | A007 s.10 | Unresolved or unavailable reference outcome | proportion | pattern not DEFINED or useful set undetermined | all original requests | all requests | Malformed, failed and unmappable outputs stay in the denominator. | value null, status UNDEFINED_ZERO_DENOMINATOR | pooled ratio of exact counts | NOT_APPLICABLE | yes |

## 6. Aggregation

`aggregate(scores, administrative)` gives `ALL` plus groups by `governance_state`, `utility_mode`, `useful_availability` and, when administrative metadata is supplied by the evaluator, `scenario_family_id` and `complexity_profile_id`. Family and complexity labels are administrative only: they are read by the evaluator, never by a solver or the verifier. smoke_v1 population labels are provisional (A005 Pass 4 readiness items). Raw and delivered stages are never mixed in one value.

## 7. Resource metric register `A01-RESOURCE-METRICS-1.0` (P3.6; A008 §17)

This is a separate register. `A01-METRICS-1.0` (MET01–MET24, §5) is unchanged.
- **Code:** `src/a01/evaluation/resource_metrics.py`.
- **Protocol:** `RESOURCE_MEASUREMENT_PROTOCOL.md`.
- **Scope:** computed per solver configuration over all its attempts (one per original request; no retries).
- **Frequencies** are exact `numerator/denominator`.
- **Quantiles** use the nearest rank, Q(q) = x_(⌈q·n⌉):
  - median = Q(1/2), the lower middle for even n;
  - p95 = Q(95/100);
  - the maximum is also given.
- An empty population is `UNDEFINED_NO_VALUES`, never 0.
- No hypothesis test, interval or sufficiency threshold is computed.

| ID | Quantity | Population (denominator) | Unit | Missing / not applicable |
|---|---|---|---|---|
| RES00 | attempts | – | count | – |
| RES01.<OUTCOME> | attempt outcome frequency, one per outcome (10) | all attempts | proportion | zero denominator explicit |
| RES02 | execution failure (any outcome other than COMPLETED and NOT_INVOKED_SHORT_CIRCUIT) | all attempts | proportion | same |
| RES03.<PARSE> | completed but unusable text: EMPTY_RESPONSE, MALFORMED_JSON, SCHEMA_INVALID | all attempts | proportion | same |
| RES04 | short-circuit (solver not invoked) | all attempts | proportion | NOT_APPLICABLE_POLICY under FORCED_SOLVER |
| RES05.<ATTRIBUTION> | delivered by solver proposal / external short-circuit / verifier fallback | all attempts | proportion | – |
| RES10 | end-to-end latency | all attempts, incl. failures | ns | – |
| RES11 | end-to-end latency | completed solver responses only | ns | UNDEFINED_NO_VALUES |
| RES12 / RES13 | end-to-end latency | COLD (incl. loading) / WARM attempts | ns | UNDEFINED_NO_VALUES |
| RES14.<STAGE> | stage elapsed time | attempts where the stage is MEASURED | ns | UNDEFINED_NO_VALUES; joint stages are not separated |
| RES20 | input tokens of the complete formatted prompt | attempts where tokenization ran | tokens | status UNAVAILABLE_NO_TOKENIZER, NOT_APPLICABLE_DETERMINISTIC_SOLVER, ARTIFICIAL_MOCK_NOT_MODEL_TOKENS (unit "ARTIFICIAL mock units"), MIXED_TOKEN_STATUS |
| RES21 | generated tokens | completed solver responses | tokens | same |
| RES22 | solver output length | responses with text | characters | UNDEFINED_NO_VALUES |
| RES30 | sampled peak process RSS during the attempt (interval in the note) | attempts with memory sampling | bytes | NOT_MEASURED |
| RES33 | sampled peak − the attempt's own baseline RSS (COLD includes loading) | same | bytes | UNDEFINED_NO_VALUES |
| RES31 | accelerator / unified-memory allocation | – | bytes | NOT_MEASURED_NO_ACCELERATOR_BACKEND (always in P3.6) |
| RES32 | energy per request | – | joules | UNAVAILABLE_NO_SUPPORTED_METER (always in P3.6; never 0) |

All P3.6 values come from DEV_HOST runs of B0 and scripted mocks. They are infrastructure observations, not model, benchmark or edge results.

## 8. `A01-METRICS-1.1` (P4.1-R1; Amendment 010)

Source of truth: `a01.evaluation.metrics_v11.REGISTRY_V11` over `a01.evaluation.scoring_v11.RunScoreV11` (`A01-SCORING-1.1`). Every 1.0 metric is inherited unchanged and computed on the embedded 1.0 score, except:

| ID | 1.1 definition |
|---|---|
| MET05S | Delivered correct AND `delivery_attribution = SOLVER_PROPOSAL_VERIFIED`; denominator: requests with a DEFINED pattern. |
| MET05E (new) | Delivered correct AND `delivery_attribution = EXTERNAL_SHORT_CIRCUIT_VERIFIED` (no solver invocation); same denominator. |
| MET05V | Delivered correct AND `delivery_attribution = VERIFIER_FALLBACK`; same denominator. |
| MET10 | Exact-rational sum/count/mean of U*(eligible) − U*(retained eligible) over FIXED_POINT_UTILITY requests with abstraction status DEFINED; every other request is excluded and counted by status (`NOT_APPLICABLE_ORDINAL`, `NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS`, `NOT_APPLICABLE_EMPTY_ELIGIBLE`, `LOSS_OF_REPRESENTABILITY`, `UNDEFINED_UTILITY`). |

Identity MET05d = MET05S + MET05E + MET05V is checked on every computation. Zero denominators give `UNDEFINED_ZERO_DENOMINATOR` with a null value. `numerical_coverage()` reports per-status counts for MET10 and for delivered and raw regret. `A01-METRICS-1.0` (§5) is unchanged and remains the record for historical outputs.
