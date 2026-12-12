# Amendment 007: verification and evaluation protocol (P3.5)

**Status:** decisions by the researcher in "P3.4 Acceptance and P3.5 Implementation Authorization" (December 2026), recorded and implemented in P3.5. Choices marked *routine* were made under the authorization's permission to make and document routine decisions (§19); none needed a stop for a genuine conflict.
**Base:** commit `b67c709` (P3.4, accepted as synthetic research infrastructure).
**Preserves:** Amendments 001–006, the V1.0 originals (`MANIFEST.sha256`), `HISTORICAL_ARTIFACTS.sha256`, `HISTORICAL_ARTIFACTS_P3_1_R1.sha256`, `HISTORICAL_ARTIFACTS_P3_2.sha256`, `HISTORICAL_ARTIFACTS_P3_3.sha256`, every `smoke_v1` artifact, all frozen schemas and every earlier report. P3.4 records are now frozen in `HISTORICAL_ARTIFACTS_P3_4.sha256` (55 entries).

The P3.4 acceptance does **not** validate H1–H6, natural-language generalization, operational maritime safety, model sufficiency or resource efficiency. Nothing in this amendment changes that. Every semantic below is an ARTIFICIAL synthetic-track semantic. No maritime threshold is introduced, no model is run and no SPATA component exists.

## 1. P3.4 acceptance record

1. **B0 0.2.0 is the current comparator.** The parser is not expanded in P3.5. UR10 stays open (no native-speaker validation is claimed).
2. **Clarification A (T0 field coverage).** The T0 coverage check of P3.4 (`representation_leakage` / preservation coverage) establishes *structural coverage and value presence*: each source value appears in a statement that cites it. It does **not** establish *semantic equivalence* of the narrative. Before any experiment, relation-sensitive narrative tests (for example a value attached to the wrong candidate or the wrong time relation) and a semantic review of T0 wording are required. Recorded as limitation 26 and blocker `T0-SEM`.
3. **Clarification B (`acceptable_set_preserved`).** In P3.4 reports and `REPRESENTATION_PRESERVATION_PROTOCOL.md`, `acceptable_set_preserved` means: *the representation retains every candidate id that appears as `ADVISE:<id>` in the reference acceptable patterns*. It is **not**
   - complete output correctness (status, reason, rendering), nor
   - preservation of non-advisory information (evidence state, clarification triggers, OUT_OF_DOMAIN requirement).

   The P3.4 reports are frozen and are not rewritten. From P3.5 on, the term is read as **`acceptable_advise_ids_retained`** (terminology version `A01-TERMS-1.1`); output correctness is measured only by the P3.5 metric register (MET04/MET05/MET05C), never by a representation diagnostic.
4. P3.4 is not reopened.

## 2. Six separate objects (A007 §2)

| # | Object | Model | Produced by | May read protected data |
|---|---|---|---|---|
| 1 | raw response | `RawSolverResponse` `A01-RAW-RESPONSE-1.0` | solver (text kept byte-for-byte, hashed) | no |
| 2 | parsed common proposal | `ParseResult` + `CommonProposal` `A01-PROPOSAL-1.0` | parser `A01-COMMON-JSON-1.0` or `A01-B0-ADAPTER-1.0` | no |
| 3 | trusted execution binding | `ExecutionBinding` `A01-BINDING-1.0` | pipeline (never the solver) | no |
| 4 | verification result | `VerificationResult` `A01-VERIFIER-1.0` | common verifier | no |
| 5 | final simulated delivered output | `DeliveredOutput` `A01-DELIVERED-1.0` | verifier + renderer `A01-RENDER-1.0` | no |
| 6 | independent evaluation result | `RunScore` `A01-SCORING-1.0`, `MetricValue` `A01-METRICS-1.0`, `BindingSummary` `A01-CFB-1.0` | `a01.evaluation` after finalization | **yes, only here** |

Objects 1–5 are sealed in a `FinalizedRunRecord` (`A01-RUN-1.0`, content hash over everything except timings) before any reference exists.

## 3. Decisions

| Ref | Decision | Where |
|---|---|---|
| A007-01 | Common output schema `A01-PROPOSAL-1.0`: `status ∈ {ADVISE, CLARIFY, ABSTAIN, VERIFIED_FALLBACK}`, `plan_id`, `reason_codes` (pattern, unique, ≤16), `evidence_refs` (unique, ≤32), unverified `explanation` (≤2000, never rendered). `extra="forbid"`: any operational or trusted field is a schema failure. Status/plan consistency is a **verifier** rule (V07), not a schema rule, so such outputs are recorded and counted. | `COMMON_OUTPUT_SPECIFICATION.md` |
| A007-02 | Deterministic, non-repairing parsing: empty, malformed (including duplicate keys, NaN, code fences, trailing content), multiple top-level values or a multi-element array, non-object, oversized (>65,536 characters), schema-invalid; execution failure (ERROR/TIMEOUT) is never parsed even with partial text. | `proposal.py` |
| A007-03 | Trusted binding: run id, case id/hash/schema, snapshot, contract id/version, evaluation clock `REQUEST_TIME`, evaluation time, simulated delivery time, solver identity and configured policy, representation id/version/config, finalized representation content hash, original case hash and the abstract→original lift mapping. Delivery mode follows the configured policy: only C2 is `SIMULATED_DELIVERY`; C0, C1 and C3 are `OFFLINE_DIAGNOSTIC_ONLY`. | `binding.py` |
| A007-04 | B0 adapter `A01-B0-ADAPTER-1.0`: B0's native JSON is the raw response; the adapter maps status, plan and reason codes and drops ranking diagnostics, parsed intent, renderings, utilities and grounded details. | `b0_adapter.py` |
| A007-05 | One common verifier on the ORIGINAL case, the approved contract, the binding and the parse result; it re-runs the production contract evaluator at `binding.evaluation_time` and never trusts transformed inputs. Checks V01–V16 (§4). | `VERIFIER_PROTOCOL.md` |
| A007-06 | Output expiry rule `SYN-EXPIRY/1` (*routine*): the earliest instant after the evaluation time at which any evidence record's validity can change (expiry of a currently valid record or start of a future record), bounded by the departure of a trip. An unscheduled Delay expires with the evidence horizon. A simulated delivery time at or after expiry is rejected. No thresholds are invented; limitation 27. | `verifier.py` |
| A007-07 | Raw outputs are never overwritten; an intercepted violation stays a raw violation; a fallback is not solver success; no repair from protected data; no substitution of another candidate. | records, metrics MET05S/MET05V |
| A007-08 | Reason register `A01-REASON-1.0` (UR11): 22 codes, five classes. Verdicts VERIFIED / FALSE / UNSUPPORTED / INAPPLICABLE / NOT_ESTABLISHABLE. Only VERIFIED codes are delivered; NOT_ESTABLISHABLE claims go to `unverified_diagnostic_claims`; FALSE, UNSUPPORTED and INAPPLICABLE claims are suppressed (recorded in the verification result only). Semantic claims are never verified. Admissibility verifies no ranking or usefulness. | `REASON_CODE_REGISTER.md` |
| A007-09 | UR11-A rendering `A01-RENDER-1.0` from the verified ORIGINAL candidate: seven templates, one per derivable scope; rendered types = ρ(a) ⊆ permission set; existing-plan facts labelled; Go-only and unscheduled Delay state no time or duration; controlled English and Malay; language label affects presentation only. | `SCOPE_PRESERVING_RENDERING.md` |
| A007-10 | Rejection policy `A01-REJECT-1.0`: 22 rejection codes lead to `REJECTED_TO_FALLBACK`; unverified nonessential explanation (reasons, evidence references, free text) leads to `ACCEPTED_WITH_SUPPRESSION`. The fallback carries no plan and no operational content. | `VERIFIER_PROTOCOL.md` §5 |
| A007-11 | Evaluation boundary: verification, rendering, B0, transforms and adapters cannot import protected modules (static allowlist plus negative controls); scoring reads the protected `A01-REF-1.1` only after finalization. `A01-ORACLE-1.0.0` stays for smoke reproduction; scoring requires `A01-ORACLE-1.1.0`. | `REFERENCE_ISOLATION_DESIGN.md` P3.5 addendum |
| A007-12 | Metric register `A01-METRICS-1.0` with exact rationals, explicit zero-denominator and unavailable statuses, raw/delivered pairs, per-case scores and grouped aggregation. No hypothesis tests. | `METRIC_REGISTER.md` |
| A007-13 | Counterfactual governance binding `A01-CFB-1.0` on raw C1-configured recommendations under C2 scope. | `COUNTERFACTUAL_BINDING_PROTOCOL.md` |
| A007-14 | Utility and regret: D04 contract optimum and D05 hard-eligible optimum reported separately; scalar regret only when applicable, with a checked additive decomposition; LOSS_OF_REPRESENTABILITY explicit; never collapsed to zero. | `scoring.py`; `METRIC_REGISTER.md` §4 |
| A007-15 | Run record `A01-RUN-1.0`: stage timings with `time.perf_counter_ns` (monotonic); end-to-end measured separately and never summed from stages; memory and energy `NOT_MEASURED_P3_6`; tokens `NOT_APPLICABLE_NO_LANGUAGE_MODEL`. | `records.py`, `pipeline.py` |
| A007-16 | Pass 4 invocation policies FORCED_SOLVER (executed) and CONTRACT_SHORT_CIRCUIT (declared; raises `PolicyNotExecutedError`). Short-circuit savings are not attributable to T2/T3 alone. Token counts will use the tokenizer of each actual model; no universal tokenizer. | `binding.py`, `pipeline.py` |
| A007-17 | P3.4 records frozen (`HISTORICAL_ARTIFACTS_P3_4.sha256`, 55 entries, including byte copies of the 12 P3.4 schemas in `schemas/history/p3_4/`). Eight new schemas. | §20 |

## 4. Routine decisions (documented, no stop required)

- R1. The verifier requires a C2 delivery contract and raises `VerifierConfigurationError` otherwise; offline C1/C3 runs are verified *under C2* and marked `OFFLINE_DIAGNOSTIC_ONLY`.
- R2. A proposal whose original id is outside the bound representation (`ORIGINAL_ID_OUTSIDE_MAPPING`) is rejected (`CANDIDATE_NOT_IN_REPRESENTATION`) but stays identified for raw violation metrics.
- R3. The verifier's own fallback reasons are `OUTPUT_VERIFICATION_FAILED` plus the evidence reason (`OUT_OF_DOMAIN`, `EVIDENCE_INCONSISTENT`, `EVIDENCE_INSUFFICIENT`) when V ≠ VALID. This satisfies the A005/NQ-4 required reason without repairing the solver's output.
- R4. `PREFERENCE_AMBIGUOUS` and `POSTPONEMENT_PREFERENCE_UNRESOLVED` are applicable to ADVISE (robust advice) and CLARIFY.
- R5. Rendering and fallback steps are timed inside the verification stage (`INCLUDED_IN_VERIFICATION`), not separately.
- R6. Scripted mocks in the development driver are labelled `SCRIPTED_MOCK_NOT_AI`; they exist only to exercise failure modes.
- R7. `MET13b` (representation false admission) is nonzero by design for direct, T0 and T1 runs, which present every candidate; only T2/T3 claim h(B) ⊆ C.

## 5. What is not authorized and not done

No model adapters, LM inference, adaptive routing, SPATA, full pilot generation, held-out experiments, maritime thresholds or deployment. UR05 (runtime isolation) remains mandatory before any held-out or experimental use.
