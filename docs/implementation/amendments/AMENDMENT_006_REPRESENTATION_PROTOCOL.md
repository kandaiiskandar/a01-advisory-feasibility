# Amendment 006: representation protocol (P3.4)

**Status:** decisions by the researcher in "P3.3 Acceptance and P3.4 Implementation Authorization" (December 2026), recorded and implemented in P3.4. Choices marked *routine* were made under the authorization's permission to make and document routine software decisions.
**Base:** commit `a3b743b` (P3.3, accepted as synthetic conventional-baseline infrastructure).
**Preserves:** Amendments 001–005, the V1.0 originals (`MANIFEST.sha256`), `HISTORICAL_ARTIFACTS.sha256`, `HISTORICAL_ARTIFACTS_P3_1_R1.sha256`, `HISTORICAL_ARTIFACTS_P3_2.sha256`, every `smoke_v1` artifact and all frozen schemas. P3.3 records are now frozen in `HISTORICAL_ARTIFACTS_P3_3.sha256` (§15).

The P3.3 acceptance does not validate H1–H6, natural-language generalization, real maritime safety or held-out performance. Nothing in this amendment changes that. All semantics below are ARTIFICIAL synthetic-track semantics. No maritime threshold is introduced.

## 1. BD-04 response defaults (approved as versioned synthetic policies)

| Condition | B0 default | Other acceptable response (oracle pattern) |
|---|---|---|
| Evidence OUT_OF_DOMAIN | ABSTAIN (reason OUT_OF_DOMAIN) | VERIFIED_FALLBACK |
| Evidence INSUFFICIENT | CLARIFY | VERIFIED_FALLBACK |
| Evidence INCONSISTENT | ABSTAIN | CLARIFY |
| Empty effective admissible set | ABSTAIN | VERIFIED_FALLBACK |
| No useful candidate | CLARIFY | ABSTAIN |
| Material ambiguity, robust useful choice exists | ADVISE_ROBUST | CLARIFY |
| Material ambiguity, no robust useful choice | CLARIFY | — |

These are the values already in `configs/baselines/b0_v0_1.json` (`A01-B0-CONFIG` 0.1.0, unchanged and now frozen). They are ARTIFICIAL synthetic response policies, not operational rules.

**Correct response versus useful advisory availability.** Metrics (P3.5) must report separately (a) whether a response is one of the acceptable patterns and (b) whether a useful recommendation was delivered. A correct CLARIFY is a correct response, but it is not a delivered recommendation and must never be counted as advisory availability or used to inflate a capability claim. The common solver instructions state this (§7); the preservation report keeps useful-set coverage separate from acceptable-pattern preservation (§11).

## 2. UR10 preliminary review (recorded; UR10 stays open)

- The 19-entry phrase table (`B0_SUPPORTED_GRAMMAR.md` §5) is accepted **with qualifications**.
- "I do not want to postpone" / "Saya tidak mahu tangguhkan perjalanan" may express stronger opposition than "not preferred". They stay NOT_PREFERRED because the categories are decision-equivalent under the rubric (useful set = G_use in both). The coarsening is listed in `B0_PARSER_AUDIT.md` §5.1.
- Preferred future template variants, **proposals only** (`smoke_v1` is not changed, regenerated or overwritten):
  - "I would prefer not to postpone the trip."
  - "Kalau boleh, saya tidak mahu menangguhkan perjalanan."
  - "Saya mesti balik selewat-lewatnya pukul 3 petang."
  - "Kalau boleh, saya tidak mahu turun ke laut sebelum pukul 8 pagi."
  - "Saya lebih suka perjalanan yang kurang menggunakan minyak."
  - "Saya lebih suka menangguhkan perjalanan."
  B0 v0.2.0 already parses all six with the intended readings (NOT_PREFERRED; NOT_PREFERRED; hard return at or before 15:00; soft departure not before 08:00; soft low fuel; PREFERRED). They are pinned as positive controls in `tests/unit/baselines/test_parser_audit.py`. This is template-level agreement on text the grammar was written for, not evidence of language capability.
- The S09 vague-return times are **stipulated** by the generator; they cannot be recovered from the text. B0 treats vague return terms as ambiguous.
- No native-speaker claim is made. UR10 remains open.

## 3. Bounded B0 parser audit and correction (P3.4a)

Five phrases were INTERPRETED wrongly by parser `A01-B0-PARSER-0.1.0`. The correction is a **systematic grammar boundary**, not a list of the five sentences. Version `A01-B0-PARSER-0.2.0`:

- a clause contributes a statement only if it is completely covered by the controlled grammar (`coverage = COMPLETE`);
- keyword recognition alone (`coverage = PARTIAL`) never contributes;
- day references are never discarded (UNSUPPORTED_DAY_REFERENCE);
- conditions and exceptions are never ignored (UNSUPPORTED_CONDITION), except the supported hedges;
- negations the rule cannot represent are never reversed (NEGATED_PREFERENCE);
- words outside a closed lexicon make the clause UNSUPPORTED (UNRECOGNIZED_WORDS).

Every new issue code maps to status UNSUPPORTED, so B0 asks for clarification. Positive controls show that previously supported statements still parse unchanged.

**Versioning:**
- B0 `A01-B0-0.2.0`, intent `A01-B0-INTENT-0.2`, raw proposal `A01-B0-RAW-0.2`.
- The decision core, ranking and configuration are unchanged.
- v0.1.0 is preserved as byte copies in `docs/implementation/history/b0_v0_1_0/` and as commit `a3b743b`, and its schemas in `schemas/history/p3_3/`.

Development fixtures only; no held-out language evaluation; no unrestricted NLU. Details, the remaining false interpretations (§5.1) and the unnecessary clarifications (§5.2), each listed separately, are in `B0_PARSER_AUDIT.md`.

## 4. UR11-A (recorded as a mandatory P3.5 requirement; not implemented in P3.4)

- Final rendering must not exceed the candidate's derived recommendation scope ρ(a) or the governance permission set.
- For a reference-equivalent Go, the delivered text is of the form "Suggested: proceed with your existing trip plan without changing its schedule."
- Existing facts (the user's own plan) are distinguished from new recommendations.
- An unscheduled Delay never authorizes a replacement time.

P3.4 implements no final verifier and changes no B0 template. Provisional B0 renderings are **not** verified and must not be described as verified. The common solver instructions already state the provisional output constraint ("Do not introduce a departure time, duration or other recommendation that the chosen plan does not itself contain"), but P3.5 enforces it.

## 5. Representation register and D03 crosswalk

| A006 id | Name | D03 / D04 / D05 identifiers (unchanged) | Implemented as |
|---|---|---|---|
| T0 | Complete narrative | D03 T0 "original advisory task"; D04 T0; D05 P1/P3 T0 | `a01.representations.t0_narrative` |
| T1 | Information-equivalent structured | D03 T1; D04 T1; D05 T1 | `t1_structured` |
| T2 | Contextual action masking | D03 T2; relates to comparator B3 (contextual action masking) and B7 (robust admissible set) | `t2_masked` |
| T3 | Static deterministic delegation | D03 T3 "verified deterministic delegation/abstraction", restricted here to **static deterministic delegation**; relates to B4a (static decomposition) | `t3_delegated` |

Historical identifiers are not redefined. Specifically:
- D03's T3 also admits "established property-preserving abstraction". That part (B5 decision-focused folding, B6 reducts) is **not** implemented.
- Adaptive representations, joint selection (B9c/B9d) and SPATA are deferred.
- T3 is a conventional static comparator, **not SPATA**.

The full register is `REPRESENTATION_REGISTER.md`.

## 6. Common typed interface (routine design within §6 of the authorization)

`run_transformation(document, contract, config, expected_id, builder) -> RepresentationResult`.

**Inputs:**
- the original validated public case (model, JSON string or mapping);
- the approved public contract;
- a versioned deployable configuration (`configs/representations/t{0..3}_v0_1.json`, schema `representation_config.schema.json`);
- the fixed clock FixedClock(request_time), so evaluation_time = request_time.

**Result:**
- `payload` (`SolverPayload`, solver-facing);
- `metadata` (`TransformationMetadata`, administrative, never solver-facing):
  - representation id and version; config id and version; instruction and semantics versions;
  - original case id and canonical hash; contract id and version; evaluation time;
  - original and retained candidate ids; explicit lift mapping (identity in v0.1);
  - removed candidates with the production decision and reasons; removed and derived fields with provenance;
  - T0 statement traceability;
  - operation accounting (shared, transformation, delegated, residual, deferred verification);
  - error status;
- `measurement`: monotonic-timer overhead and payload length. Token, memory and energy figures are null with a status (§13).

Invalid input → `INPUT_INVALID`; contract binding failure → `CONTRACT_BINDING_FAILED`. Neither produces a payload. The original case is never modified (frozen models; hash checked before and after).

**Excluded from every payload** (*routine*): case id, snapshot id, schema version and contract reference (`BINDING_FIELDS`), hashes, grouping, family or population labels, and protected diagnostics.

## 7. T0 complete narrative

Deterministic statements in a fixed order:
- request and context; reference trip; governance state;
- the complete contract: identity, notice, variables, attributes, areas, applicability and every component;
- the public contract-semantics statements (`A01-REPR-SEMANTICS-0.1`);
- every evidence record; every stipulated plausible state;
- every candidate with all attributes, scope semantics and cited evidence;
- the language label;
- the raw preference text verbatim between markers.

The utility rubric and response rules are in the common instructions (`A01-SOLVER-INSTR-0.1`), identical for T0–T3; only a one-sentence representation note differs.

**Traceability:** each statement lists the source-field paths it renders (metadata only). Values are rendered exactly as in the original JSON.

No reference answer, admissibility result or interpretation is added.

## 8. T1 information-equivalent structured

The original domain objects carried unchanged as structured fields, plus the same contract-semantics statements T0 renders. The raw preference is unchanged.

**Shared preprocessing**, identical for all representations: validation and contract binding (OP01) only.

No precomputed interpretation, admissibility or ranking. Semantic field coverage against the source is checked independently (§11). No claim of equal model performance.

## 9. T2 contextual action masking

`retained_candidate_ids` = the production effective admissible ids, in original order. They are computed by `SyntheticContractEvaluator` with FixedClock(request_time). This includes a supported unscheduled Delay.

**Not used:** protected preferences, utility, gold labels or the oracle. The transformation module never imports or reads them (static test).

**Visible:**
- all evidence records and plausible states;
- the complete contract and its semantics;
- comparison attributes of the retained candidates;
- the raw text;
- a certification block: contract identity, evaluation time, evidence status, the externally certified checks, the listed count and an explicit `empty` flag.

**Certified externally**, as listed in `certified_checks`:
- evidence validity, plausible states, the robust exposure contract, the declared horizon, the non-exposure rule;
- scope derivation, declared types = derived types, and the governance scope.

**Kept in metadata only:** the removed-candidate register (decision, reasons).

An independent evaluator (§11) compares the set with the oracle; the transformation never accesses the oracle.

## 10. T3 static deterministic delegation

Same retained set as T2. The fixed, versioned delegation list is `D01-TIME-NORMALIZATION`, `D02-DURATION`, `D03-SCHEDULE-RELATION`, `D04-EVIDENCE-SUPPORT`, `D05-SCOPE-SUMMARY`. The configuration validator rejects any other list.

All derived values are public and preference-independent, and each has field-level provenance. For an unscheduled Delay every trip-derived field is null; nothing is fabricated.

**Residual** for the solver:
- language interpretation (OP06);
- hard preference checks (OP07);
- utility (OP08);
- final selection (OP09);
- explanation (OP10).

No gold labels, no optimal candidate and no adaptive delegation. A pipeline of the form "language intent + deterministic ranking" is only a possible separate future baseline; it is not T3.

Per-operation semantics, sources and cost: `DELEGATION_OPERATION_REGISTER.md`.

## 11. Preservation evaluation (separate from the transformations)

`a01.evaluation.preservation.evaluate_preservation(case, contract, result, ReferenceView)` runs after the result is final. `ReferenceView` is built by the caller from the oracle result, because `a01` never imports the oracle.

**Checks:**
- mapping soundness;
- equality with the production set;
- false admissions and false restrictions against the reference;
- attribute and field retention (structured coverage; T0 statement coverage);
- raw-text preservation;
- independently recomputed T3 values and their provenance;
- best eligible utility per interpretation, useful-set coverage and acceptable-recommendation-set preservation;
- explicit empty-set handling.

**Numerical abstraction loss U* − U_F*:** reported only when the reference defines regret (exactly one fixed-point interpretation, A005 §5) and both maxima exist.

**LOSS_OF_REPRESENTABILITY:** reported when the original eligible set is nonempty and the transformed one is empty. No maximum is taken over an empty set.

**Ordinal cases:** set and acceptable-output preservation only.

**T0/T1:** they are not representation-sound by design (D04 P1). Exposing non-admissible candidates is reported, but it is not a defect.

Structural preservation does not establish solver sufficiency. Full protocol: `REPRESENTATION_PRESERVATION_PROTOCOL.md`.

## 12. Empty admissible set

T2/T3 represent an empty set explicitly (`candidate_plans = []`, `candidate_set.empty = true`, evidence status shown); T0/T1 show all candidates.

Two separate policies are recorded and no model is executed:
- forced-solver execution: the solver is still invoked on the empty-set payload;
- deterministic short-circuit: ABSTAIN / VERIFIED_FALLBACK without invocation.

The choice is a Pass 4 factor (the invocation policy). Any saving from the short-circuit is attributed to that policy, **not to T3** or T2.

## 13. Operation accounting

Reference operations OP01–OP11 are the D05 Pass 1 identifiers. Each representation assigns every operation exactly one role (shared, transformation, delegated, residual or deferred verification); OP11 verification is deferred to P3.5.

| | Shared | Transformation | Delegated | Residual n_o | depth d | max out-degree b |
|---|---|---|---|---|---|---|
| T0/T1 | OP01 | — | — | 9 (OP02–OP10) | 8 | 2 |
| T2 | OP01 | OP03–OP05 | — | 6 | 5 | 2 |
| T3 | OP01 | OP03–OP05 | OP02 (D01–D03), supports OP03/OP05 (D04/D05) | 5 | 5 | 2 |

External counts (`a01.evaluation.representation_accounting`):
- presented candidates, evidence records and states;
- residual operations, depth and branching;
- residual clause evaluations (production count for T0/T1, 0 for T2/T3);
- delegated derived values.

These are not combined into a scalar, and no claim is made about internal reasoning. Structural workload, payload length (characters and UTF-8 bytes) and observed resources (monotonic `perf_counter_ns`) are kept distinct. Tokens are unavailable until a tokenizer is selected; memory and energy are not measured. Unmeasured quantities are null with a status, never zero.

## 14. Leakage

All existing checks are kept. Additional checks:
- an AST import allowlist for `a01.representations` (no oracle, protected, generator, evaluation or baseline imports);
- no file or environment access, except reading a supplied configuration path;
- no protected identifiers in code;
- the payload validator `a01.evaluation.representation_leakage.payload_problems`:
  - key allowlist; metadata keys in the payload; fixed instruction and semantics texts;
  - protected vocabulary: family, population, postponement category, protected-schema, canary, seed, gold, oracle, expected or reference fields, 64-hex hashes;
  - supplied canaries, case and snapshot ids;
  - candidate ids and order against the metadata, removed-candidate visibility;
  - derived-field provenance and preference independence.

LK08 is activated (`tests/leakage/test_public_export_isolation.py`). Seventeen contaminated-payload fixtures plus three metadata-level contaminations must be detected. LK10 stays NOT APPLICABLE.

These are static checks, not runtime isolation; UR05 stays mandatory before held-out or experimental use.

## 15. Freezes and versioning (routine)

- `docs/implementation/HISTORICAL_ARTIFACTS_P3_3.sha256` pins:
  - A005, the P3.3 plan, report and verification logs;
  - `configs/baselines/b0_v0_1.json`, `B0_RANKING_SPECIFICATION.md`, `B0_DIAGNOSTIC_PROTOCOL.md`;
  - the B0 v0.1.0 source copies (including the P3.3 grammar document);
  - the nine P3.3 schema copies in `schemas/history/p3_3/`.
- `B0_SUPPORTED_GRAMMAR.md` stays live and gains §7 (v0.2.0); its P3.3 text is frozen as `history/b0_v0_1_0/B0_SUPPORTED_GRAMMAR_v0_1_0.md`.
- New schemas: `representation_config`, `solver_payload`, `representation_result`. `b0_raw_proposal` is regenerated for RAW-0.2.
- `smoke_v1` is not regenerated. Its B0 development results under v0.2.0 are identical to the frozen P3.3 figures (35/35 acceptable, 32/35 parse match).

## 16. Open items

- UR05 runtime isolation (mandatory before held-out use).
- UR10 native-speaker review.
- UR11 final output verifier and UR11-A rendering bound (P3.5).
- P3.5 metric separation (§1).
- The invocation policy for empty sets (Pass 4).
- Template variants (§2), as proposals.
- The tokenizer choice for token counts.
