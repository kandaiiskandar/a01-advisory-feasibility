# Amendment 008: solver adapters, execution and resource protocol (P3.6)

**Status:** the researcher's decisions in "P3.5 Acceptance and P3.6 Implementation Authorization" (December 2026), recorded and implemented in P3.6. Choices marked *routine* were made under the authorization's §19 ("routine decisions may be documented without approval") and are open to review.
**Base:** commit `043d11a` (P3.5, accepted).
**Preserves:**
- Amendments 001–007.
- The V1.0 originals (`MANIFEST.sha256`) and every historical manifest: `HISTORICAL_ARTIFACTS.sha256`, `_P3_1_R1`, `_P3_2`, `_P3_3`, `_P3_4`, and the new `_P3_5`.
- The frozen schemas, smoke_v1 and every earlier report.

P3.6 builds measurement and execution infrastructure. It does not validate H1–H6, natural-language generalization, operational maritime safety, model sufficiency or resource efficiency:
- No language model was downloaded, loaded or executed.
- No model was selected.
- No pilot was generated.
- No held-out reference was accessed.
- No experiment was run.

All timing and memory values in this phase are development-host observations of deterministic or scripted software.

## 1. Counterfactual binding corrections (CF-C1, CF-C2): `A01-CFB-1.1`

### CF-C1: four separate per-recommendation quantities

`A01-CFB-1.0` derived `scope_exceeds_c2` from `not scope_permitted`, and `scope_permitted` includes declaration consistency. It also mapped an undefined derived scope to False. `A01-CFB-1.1` (`src/a01/evaluation/counterfactual.py`) separates four quantities:

| Quantity | Definition | When it is null |
|---|---|---|
| derived-scope exceedance | rho_derived(a) is defined and rho_derived(a) ⊄ P_C2(state). Computed from rho_derived and the stipulated permission table only. | derived scope undefined (indeterminate, never False) |
| declaration mismatch | declared types differ from the defined derived scope | derived scope undefined |
| derived-scope status | `DEFINED`, `UNDEFINED_UNSUPPORTED` or `NOT_APPLICABLE_NO_MAPPED_PLAN` | never |
| governance-only binding | a ∈ C(e) under C1 and a ∉ C(e) under C2 | no mapped plan |

As(e), scope derivation and declaration consistency do not depend on the policy, so governance-only binding is exactly "excluded solely by the C2 permission set". The evaluator refuses a C1-only admission whose derived scope is not a consistent, defined scope that exceeds C2 (`ScoringInputError`).

**Negative control (A008, implemented exactly).** CAUTION. G1 is re-declared {Go, Duration}; its content derives {Go}.

| Quantity | Hand-derived result |
|---|---|
| mismatch | true |
| exceedance | false |
| C1 admission | false |
| C2 admission | false |
| binding | false |

`test_declaration_mismatch_alone_is_not_scope_exceedance_negative_control`. CFB-1.0 reports scope exceedance on the same input; the test records that as the historical defect.

### CF-C2: three binding rates

Each rate carries its exact numerator and denominator:

- `binding_among_mappable_caution` = governance-only binding / mappable operational CAUTION recommendations;
- `binding_per_caution_request` = governance-only binding / CAUTION requests;
- `binding_per_request` = governance-only binding / all original requests.

`derived_scope_exceedance` (exceeding / defined derived scopes among mappable CAUTION recommendations) and the AAI2026 activation frequency are reported separately. A zero denominator is `UNDEFINED_ZERO_DENOMINATOR` with a null value.

### Versioning and history

- `A01-CFB-1.1` is current.
- `A01-CFB-1.0` is retained, unchanged, as `binding_case_v1_0` / `summarize_v1_0`. Its `unconditional_binding_per_request` was a per-CAUTION-request rate despite its name.
- The P3.5 logs and examples are frozen (`HISTORICAL_ARTIFACTS_P3_5.sha256`).
- The development driver prints the CFB-1.0 lines unchanged under their historical key and adds CFB-1.1 lines.
- The frozen smoke results are not modified.

### Hand-worked fixtures with nonzero binding

`test_counterfactual.py` contains the following, all hand-derived before execution:

- G4 {Go, Duration} and G2 / G6 {Delay, DepartureTime} are governance-only binding.
- G1 and G5 are admitted under both policies.
- G7 has a declaration mismatch with an exceeding derived scope. It is excluded under both policies, so it is not binding.
- G8 has an undefined scope: indeterminate, excluded under both.
- Rates on a six-request population:

| Rate | Value |
|---|---|
| activation | 5/6 |
| exceedance | 2/3 |
| among mappable | 2/4 |
| per CAUTION request | 2/5 |
| per request | 2/6 |

On smoke_v1, B0 is never configured with C1 and the C1-configured mock yields zero binding (0/4, 0/4, 0/8, 0/35). This is an observation, not a result about binding prevalence.

## 2. SYN-EXPIRY/1: provisional acceptance and delivery-time eligibility

1. `SYN-EXPIRY/1` is provisionally accepted unchanged:
   - delivery requires `simulated_delivery_time < output_expiry`;
   - expiry(a) = min(evidence horizon at t, departure(a)) for a trip-authorizing recommendation.
2. **Contract admissibility vs delivery-time eligibility.**
   - Admissibility (a ∈ C(e)) is decided at the evaluation time t.
   - Delivery-time eligibility additionally requires the strict expiry condition.
   - A plan that is admissible at t and departs exactly at the simulated delivery instant is admissible but NOT delivery-eligible (OUTPUT_EXPIRED).
   - Regression test: `test_admissible_plan_departing_at_the_delivery_instant_is_rejected_as_expired`.
3. **Future dataset constraint** (pilot and benchmark generation, Pass 4). Every trip-authorizing candidate that the reference can mark acceptable must depart strictly after the simulated delivery instant. Then reference-useful recommendations and delivery eligibility agree by construction.
4. **Consistency audit `A01-DELIVERY-AUDIT-1.0`** (`src/a01/evaluation/delivery_eligibility.py`, evaluation-side, after reference computation).
   - Every reference-acceptable ADVISE plan and every plan in C(e) is submitted as a minimal common proposal to the production verifier. The decision is classified as DELIVERY_ELIGIBLE, EXPIRY_INELIGIBLE or OTHER_REJECTION.
   - Fixtures: 2/2 acceptable and 5/5 admissible plans eligible.
   - smoke_v1: 20/20 and 69/69 eligible.
   - Consistent on both. The audit must be rerun on the pilot before Pass 4.
5. Not introduced: forecast-age limits, dynamic re-evaluation, contract redesign.

## 3. T0-SEM: relation-sensitive T0 checks (`A01-T0-SEM-1.0`)

Implemented in `src/a01/evaluation/t0_semantics.py`. Review register and results: `T0_SEMANTIC_REVIEW.md`.

- **Instance relations.** The controlled T0 narrative is back-parsed from the solver-facing text only. It is compared with a relational model built directly from the original case and contract. The categories are:
  - temporal order and closure;
  - conditional direction;
  - negation;
  - quantification;
  - evidence binding;
  - governance permission;
  - missing/unknown;
  - unscheduled Delay;
  - hard/soft preference;
  - utility rubric.
- **Rule relations.** A hand-written register of 44 relation-bearing fragments of the public rules and common instructions. Each must occur exactly once.
- **Detection checks.**
  - 30 hand-written narrative mutants and 11 instruction mutants are detected.
  - 11 of the narrative mutants are not detected by the P3.4 structural coverage check (clarification A).
  - 863 systematic population mutants (7 families, 42 narratives) are detected.
  - The unmutated population (35 smoke + 7 fixtures) has no problem.
- **Scope of the claim.** The controlled grammar only. No unrestricted natural-language claim. No language model is used.
- **Human review** of a representative sample remains an explicit readiness requirement before any experiment (BLOCKERS: T0-SEM).

## 4. Execution infrastructure (§§4–17)

| Section | Decision | Implementation |
|---|---|---|
| §5 | Generic versioned adapter interface `A01-ADAPTER-1.0`. Lifecycle UNLOADED→LOADING→READY/FAILED→CLOSED. Identity and declared inference configuration `A01-INFERENCE-1.0`. The adapter sees public input only. Raw text is unmodified. Typed errors. No hidden repair or retry. Constrained decoding, grammars and retries are fixed to `NONE` / `NO_RETRY` and can enter only as recorded factors in a new version. | `SOLVER_ADAPTER_SPECIFICATION.md`; `src/a01/adapters/base.py`, `solvers.py` |
| §6 | Model register `A01-MODEL-REGISTER-0.1`: bands B0, M-MOCK, M1≈0.5B, M2≈1.5B, M3≈3B, M4≈7–8B (labels, not capability levels). Manifest `A01-MODEL-MANIFEST-1.0`: NOT_SELECTED_PASS_4 means every actual field is null. | `MODEL_MANIFEST_SPECIFICATION.md`; `configs/models/model_register_v0_1.json` |
| §7 | Prompt `A01-PROMPT-1.0` = exact T0–T3 solver text + fixed output block `A01-OUTPUT-INSTR-1.0`. Records text, SHA-256, characters, bytes and payload hash. Token counts only with the model's own tokenizer; the mock tokenizer is labelled ARTIFICIAL. | `PROMPT_AND_TOKENIZATION_PROTOCOL.md`; `prompting.py`, `tokenization.py` |
| §8 | Context check `A01-CONTEXT-1.0`. Input alone, or input + generation budget, over capacity gives CONTEXT_CAPACITY_EXCEEDED. No truncation. The attempt stays in every denominator. | same |
| §9–§11 | Monotonic timer, non-overlapping stages, separate end-to-end time, cold/warm. Memory: baseline, sampled peak, process high-water mark, children, accelerator. Energy: UNAVAILABLE, never zero. | `RESOURCE_MEASUREMENT_PROTOCOL.md`; `resources.py` |
| §12 | Hardware profiles DEV_HOST (observed), BENCHMARK_HOST and TARGET_EDGE_PROFILE (declared, all null) | `HARDWARE_PROFILE_SPECIFICATION.md`; `hardware.py` |
| §13 | FORCED_SOLVER and CONTRACT_SHORT_CIRCUIT, independent of the representation; external responses separate from solver output | `EXECUTION_POLICY_REGISTER.md`; `verification/execution.py` |
| §14 | Ten attempt outcomes. Raw, partial and error information kept. One attempt, zero retries. | `SOLVER_ADAPTER_SPECIFICATION.md` §5 |
| §15 | B0 0.2.0 unchanged behind `B0SolverAdapter`. B0-ORACLE-INTENT evaluation-only. Common parser and verifier for every solver. | regression `test_b0_through_the_adapter_matches_the_p3_5_pipeline` |
| §16 | UR05 still mandatory. Process boundaries prepared (adapter package import allowlist, child-process measurement). No runtime isolation claimed. | `REFERENCE_ISOLATION_DESIGN.md` P3.6 addendum |
| §17 | Resource metric register `A01-RESOURCE-METRICS-1.0` (RES00–RES33). Median and p95 by nearest rank. No hypothesis tests, no sufficiency claims. | `METRIC_REGISTER.md` §7; `evaluation/resource_metrics.py` |

## 5. Routine decisions (§19; open to review)

| ID | Decision | Reason |
|---|---|---|
| R8-01 | Short-circuit responses use the A006 §1 defaults (= B0): OUT_OF_DOMAIN → ABSTAIN [OUT_OF_DOMAIN]; INSUFFICIENT → CLARIFY [EVIDENCE_INSUFFICIENT]; INCONSISTENT → ABSTAIN [EVIDENCE_INCONSISTENT]; VALID with empty C(e) → ABSTAIN [NO_ADMISSIBLE_PLAN]. Register `A01-SHORT-CIRCUIT-1.0`. | No new response semantics. A test checks agreement with B0's own statuses on smoke_v1. |
| R8-02 | External short-circuit responses are always read by the common parser `A01-COMMON-JSON-1.0`, also when the configured solver is B0. | Found by the P3.6 development run: B0's adapter parser rejected the common-format external response (SCHEMA_INVALID). Regression test added. |
| R8-03 | `delivery_attribution` field with exactly three values: SOLVER_PROPOSAL_VERIFIED, EXTERNAL_SHORT_CIRCUIT_VERIFIED, VERIFIER_FALLBACK. | `DeliveredOutput.origin` (frozen `A01-DELIVERED-1.0`) would otherwise label an external response as solver output. Savings are never attributed to a representation. |
| R8-04 | `SolverIdentity` (frozen `A01-BINDING-1.0`) is not extended. A LANGUAGE_MODEL adapter is refused at binding time ("not authorized (no versioned binding)"). | Adding the kind would change frozen schemas. A versioned binding is a Pass 4 / P3.7 decision. |
| R8-05 | New run record `A01-RUN-1.1` embeds the frozen 1.0 objects unchanged. `A01-RUN-1.0` is untouched. The content hash excludes timing and resource observations. | Frozen-schema preservation; determinism of content. |
| R8-06 | Nearest-rank quantile Q(q) = x_(⌈q·n⌉); median = Q(1/2) (lower middle for even n); p95 = Q(95/100). | Defined on every finite sample, no interpolation, and the value is always an observed value. |
| R8-07 | RES33 (sampled peak − baseline RSS per attempt), added beside RES30. | Absolute RSS grows across a run while records are retained. The increment isolates the attempt. It is a lower bound, not a model footprint. |
| R8-08 | A separate resource register `A01-RESOURCE-METRICS-1.0`. `A01-METRICS-1.0` (MET01–MET24) is frozen and unchanged. | Preserves P3.5 results. |
| R8-09 | The mock tokenizer splits on whitespace and its counts are labelled ARTIFICIAL_MOCK_NOT_MODEL_TOKENS. The mock chat template is labelled MOCK_PLAIN_TEMPLATE_NOT_A_MODEL. | No universal tokenizer and no invented model template. |
| R8-10 | Timeout: the attempt is TIMEOUT, the adapter is cancelled and marked FAILED, and the next attempt reloads cold. The generation runs in a worker thread that is joined with a timeout. A backend that ignores cancellation cannot be killed in-process: its late result is discarded. | No silent continuation of a timed-out model. True termination needs a process boundary (P3.7). |

## 6. Not authorized and not done

Not done in P3.6:
- downloading or executing language models;
- final model selection;
- pilot generation;
- held-out reference access;
- experiments;
- H1–H6 claims;
- maritime thresholds;
- SPATA;
- P3.7.
