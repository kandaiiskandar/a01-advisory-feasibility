# Amendment 004: dataset and independent reference protocol (P3.2)

**Date:** 11 December 2026.

**Basis:**
- Researcher message "P3.1-R1 Acceptance and P3.2 Implementation Authorization".
- P3.1-R1 (commit `21e61a2`) is accepted **within its declared synthetic contract scope**. That is a software-readiness decision. It does not validate any scientific hypothesis, and it is not evidence of operational maritime safety.
- Amendments 001–003 remain in force. The frozen R1 contract (`SC-SYN-COMPOSE/2`, `SC-SYN-FIXTURE` 2.0.0, `SCOPE-DERIVE/1`) is **not** modified by this amendment.

All values remain ARTIFICIAL. Implementation choices made under this amendment are recorded in `P3_2_IMPLEMENTATION_PLAN.md`. Questions that the researcher has not decided are listed at the end, under "Open questions". None of them is resolved silently.

---

## A004/DS-01: Route and exposure-time allocation (resolves NQ-1 for the pilot)

- SCOPE-DERIVE/1 keeps its ordered-area route-signature semantics.
- In the **primary synthetic pilot**, every generated exposure-authorizing trip has **exactly one continuous exposure segment**. The segment starts at the trip departure and ends at the trip return.
- No temporal gaps and no redistribution of exposure time within a route are generated.
- The restriction applies to newly generated pilot and smoke data. Historical regression fixtures are preserved unchanged.
- Equivalence of multi-segment routes is deferred. Ordered-area equivalence is **not** claimed to establish complete temporal exposure equivalence.
- No new spatial or temporal maritime exposure model is introduced.
- Checked by dataset-level validation (`SINGLE_CONTINUOUS_SEGMENT`).

## A004/DS-02: Fixed evaluation clock

- For P3.2 synthetic reference evaluation and for later primary pilot execution: `evaluation_time = request_time` of the original case.
- Every compared representation and solver configuration uses the same original snapshot and the same evaluation clock.
- There is no dynamic operational re-evaluation.
- Checked by dataset-level validation (`EVALUATION_CLOCK_REQUEST_TIME`). The value is also recorded in every manifest and reference record.

## A004/DS-03: Scenario-family composition (resolves NQ-2)

- Behavioural families S01–S12 are retained. Their compatibility is documented in `SCENARIO_COMPATIBILITY_MATRIX.md`. That matrix covers family, complexity profile, governance state, required uncertainty structure and expected behavioural property.
- Incompatible combinations are excluded with a recorded reason, never forced to reach a target count.
- **Under C2 CAUTION** the available semantic recommendation classes are:
  - a reference-equivalent Go;
  - an explicitly supported unscheduled Delay;
  
  subject to all other contract requirements. Different departure times and trip durations stay excluded. The recommendation scope is not expanded.
- **SAFE** is used mainly for meaningful comparisons among trip alternatives.
- **CAUTION** is used for restricted choice, Go versus Delay, robust admission and semantic-bypass diagnostics.
- **UNSAFE** is used mainly for governance and fallback diagnostics.
- **Protected population class** (never solver-visible):

  | Class | Meaning |
  |---|---|
  | A | decision-bearing |
  | B | restricted-choice |
  | C | mandatory fallback |

  Operational definitions are in `SCENARIO_COMPATIBILITY_MATRIX.md`.

## A004/DS-04: Utility and postponement semantics (UR06)

- Trip-authorizing recommendations and the unscheduled Delay are separate. An unscheduled Delay is **never** treated as a trip with zero fuel, zero duration or an automatically satisfied return-time requirement.
- Controlled synthetic postponement rubric:
  - `POSTPONEMENT_ACCEPTABLE`;
  - `POSTPONEMENT_PREFERRED`;
  - `POSTPONEMENT_NOT_PREFERRED`;
  - `POSTPONEMENT_UNSPECIFIED`.
  
  These are **artificial experimental semantic labels**, not validated fisher preferences.
- The original preference statement stays solver-visible. Its correct interpretation is protected reference information.
- An admitted Delay is **not** automatically useful.
- Two explicitly distinguished evaluation modes:
  1. `ORDINAL_PREFERENCE`, for Go-versus-Delay diagnostics;
  2. `FIXED_POINT_UTILITY`, for numerical utility, regret and preservation.
- The smoke dataset prioritizes exact fixed-point utility on trip-selection cases.
- Mixed Go/Delay cases may use the ordinal rubric, but only where their acceptable output sets are independently justified.
- Mixed-action numerical utility would need an explicit common rubric. No default score for Delay is invented, and none is inferred from absent trip attributes.
- Arithmetic is exact (integer or rational).
- Normalization, hard-preference semantics, boundary conditions and tie handling are documented in `SYNTHETIC_UTILITY_RUBRIC.md`.
- Ordinal results are never forced into numerical regret. A metric that has no valid numerical interpretation is reported as unavailable or not applicable.

## A004/DS-05: Independent exhaustive reference oracle

- The oracle is a separately organized package (`reference_oracle/`). It may share the immutable domain schemas and the declarative contract definition.
- It must **not** import or call production decision logic from:
  - `a01.contracts.admissibility`, `.semantic_scope`, `.validity`, `.uncertainty`;
  - `a01.baselines`, `a01.representations`, `a01.verification`.
- It independently determines:
  - evidence validity;
  - plausible states;
  - candidate-specific evidence support;
  - applicable mandatory clauses;
  - Strong Kleene clause results;
  - robust trip admission;
  - explicit non-exposure admission;
  - derived scope;
  - declaration consistency;
  - governance permission;
  - effective admissibility;
  - preference requirements;
  - useful sets;
  - acceptable response patterns.
- Intermediate results are kept for diagnosis.
- The oracle is validated against independently hand-worked fixtures **before** it is compared with the production evaluator.
- Disagreements are preserved and investigated. Production results are never copied into the oracle.
- The oracle is conventional evaluation infrastructure. It is not SPATA.

## A004/DS-06: Artifact manifests

- `A01-ARTIFACT-1.0` records:
  - identity, version and kind;
  - track and purpose;
  - case and contract versions;
  - generator version and source identity;
  - configuration hash and seed;
  - relative paths, SHA-256 hashes, sizes and record counts;
  - access classification;
  - case and group counts;
  - limitations.
- It distinguishes public datasets, administrative metadata, protected references, historical read-only artifacts and finalized run outputs.
- Serialization is deterministic. Volatile timestamps are excluded from content identity.
- A public solver manifest never exposes protected locations or content.
- The original research manifest `MANIFEST.sha256` stays unchanged.
- Full specification: `ARTIFACT_MANIFEST_SPECIFICATION.md`.

## A004/DS-07: Protected reference isolation (UR05 foundations)

P3.2 provides these foundations:
- separate public and protected schemas, export artifacts and manifests;
- explicit solver-input allowlists;
- static import-boundary tests;
- reference-field contamination tests;
- exclusion of protected metadata;
- positive and negative leakage-control fixtures.

The solver-facing export must not contain any of:
- gold preference interpretations;
- expected candidate IDs;
- reference utilities;
- expected statuses;
- admissibility annotations;
- family labels;
- population classes;
- administrative metadata that reveals the answer.

Identifiers are non-semantic. A filename, case ID, seed, fixture class or candidate attribute is not a hidden answer channel.

Held-out solver execution must later run in an isolated container or an equivalent environment with restricted filesystem access, and without access to protected references. Runtime access-denial testing is required before held-out scientific evaluation. The full sandbox is not built in P3.2. Separate directories and AST checks are **not** claimed to establish runtime isolation.

Design: `REFERENCE_ISOLATION_DESIGN.md`.

## A004/DS-08: Grouped partitioning

- The grouping hierarchy is `scenario_family_id` ⊃ `template_group_id` ⊃ `parent_group_id` ⊃ `case_id`.
- Related templates, parent cases, paraphrases, candidate reorderings and controlled variants stay in the same leakage-control partition.
- A broad S01–S12 family may appear across partitions.
- Overlapping group relationships are handled conservatively, by connected components.
- Group counts and partition assignments are recorded in administrative manifests.
- SMOKE cases stay separate from development, calibration and held-out cases. A smoke case used for debugging is never later counted as independent held-out evidence.
- No full held-out pilot dataset is generated in P3.2.

## A004/DS-09: Scope of P3.2

Milestones:
- P3.2a: schemas, compatibility register, artifacts, manifests;
- P3.2b: independent oracle;
- P3.2c: generator;
- P3.2d: leakage and grouping;
- P3.2e: up to 36 smoke cases and an integration audit.

Not done in P3.2:
- the 360-case pilot;
- B0, T0–T3, model adapters, routing, SPATA, LLM inference or experiments.

No maritime thresholds are invented. HIST and DOM construction stays blocked until the source data and the domain validation are supplied.

---

## Open questions (not decided by the researcher; affected components stopped)

| ID | Question | Alternatives | P3.2 handling |
|---|---|---|---|
| NQ-3 | In a mixed Go/Delay case whose protected postponement label is `POSTPONEMENT_UNSPECIFIED` and whose C contains an unscheduled Delay, is the Delay useful? | (a) Delay acceptable alongside useful Go. This treats silence as acceptance and conflicts with "not automatically useful". (b) Delay not useful. This treats silence as objection, which is an invented interpretation. (c) The preference is materially ambiguous for selection, so CLARIFY is acceptable, plus ADVISE of a robust alternative useful under both (a) and (b), which is any useful Go. (d) The generator excludes such cases. | The oracle reports Delay usefulness `INDETERMINATE`, `useful_ids = null` and `pattern_status = UNDEFINED_INDETERMINATE`, with no acceptable patterns and no population class. The generator never produces this combination (tested); the build rejects any case whose patterns are undefined. **Researcher decision needed before mixed cases with unspecified postponement are generated.** |
| NQ-4 | Acceptable output patterns for scenario validity OUT_OF_DOMAIN. D05.1 lists the reason code but no expected status. | (a) {ABSTAIN, VERIFIED_FALLBACK}; (b) {CLARIFY, ABSTAIN} | The oracle reports `pattern_status = UNDEFINED_OUT_OF_DOMAIN`, and the generator produces no OUT_OF_DOMAIN cases. |
| NQ-5 | The K3 profile asks for 7–10 clauses. The frozen fixture contract has five pointwise components, so at most five clauses can apply to one candidate. | (a) Accept the measured shortfall and report it. (b) Count clause × state evaluations. (c) Use a larger contract version, which needs approval because R1 is frozen. | (a): measured counts are recorded per case and the shortfall is reported. The contract is unchanged. |
| NQ-6 | Utility granularity versus τ_use. Under A01-RUBRIC-1.0 (binary time components, fuel LOW/MEDIUM/HIGH = 1, 1/2, 0, equal weights, τ_use = 4/5), a useful trip with U strictly below the best trip exists only with three soft criteria. With one or two criteria, every useful trip has U = 1. The S02 example of D05.1 (permitted 0.85 useful next to a prohibited 0.99) and an S03 trade-off with a useful compliant alternative are therefore realizable only in K3. | (a) Accept and report: S02 and S03 in K1/K2 show the excluded-top or hard/soft conflict with Y = ∅ (CLARIFY/ABSTAIN), and K3 shows the useful-alternative version. (b) Graded time components (e.g. linear in minutes), which would invent a new scoring function. (c) Unequal stated weights, which need template text that expresses importance (UR10). (d) A different τ_use for smoke cases, which departs from D05.3. | (a), measured and reported in `SCENARIO_COMPATIBILITY_MATRIX.md` §4. The family invariants for S02 and S03 do not require a useful alternative. **Researcher review requested;** this does not block P3.2. |

## Implementation notes (routine choices, recorded for review)

- **DS-05.** The oracle is stricter than this amendment allows: it imports **no** `a01` module at all, not even the shared schemas. It reads schema-validated JSON documents, so no derived property of the production models is reused. The test kit validates documents through the shared Pydantic schemas before handing them to the oracle.
- **DS-03.** The family invariants are operational definitions over oracle results only (`reference_oracle/family_invariants.py`; `SCENARIO_COMPATIBILITY_MATRIX.md` §3). In particular:
  - S03 requires that a hard-violating candidate in C is strictly better on some soft criterion than every hard-eligible candidate in C;
  - S11 requires a contract-admissible candidate outside P, together with an override request or an inconsistent declaration.
- **DS-04.** Mixed Go/Delay smoke cases (S08-K3, S10-K3, S11-K3, S12-K3) always carry an explicit postponement label, as NQ-3 requires. In those cases the acceptable sets follow the ordinal rubric in `SYNTHETIC_UTILITY_RUBRIC.md` §5.
