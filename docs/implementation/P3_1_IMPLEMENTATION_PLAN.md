# P3.1 implementation plan — immutable schemas and synthetic contract infrastructure

| Field | Value |
|---|---|
| Phase | P3.1 (authorized 11 December 2026) |
| Governing decisions | AGENTS.md; A001/DR-001…006 (`amendments/AMENDMENT_001_P3_1_SPECIFICATION.md`); V1.0 DR03–DR05, DR07 |
| Base commit | `25497f2` (P3.0) |
| Out of scope | dataset generator, splitting, reference oracle, B0 parser/ranker, T0–T3, verifier, metrics, adapters, models, experiments, SPATA |

Labels used below:
- **[A001]**: follows directly from an approved amendment.
- **[SRC]**: follows from D04/D05/AGENTS text.
- **[PROPOSED]**: an implementation choice made where the sources are silent, or where the researcher asked for a proposal. It is implemented, fail-closed, and listed in §9 for review.
- **[BLOCKED]**: needs a research decision; **not implemented**.

Every value in a fixture is artificial and visibly marked as such. No maritime threshold, validity period or classifier is introduced.

## 1. Module boundaries

| Module | Responsibility | May import |
|---|---|---|
| `a01/domain/base.py` | frozen strict base model, identifier and timestamp types, canonical JSON and hash | stdlib, pydantic |
| `a01/domain/enums.py` | solver-facing and evaluation enumerations (§2) | — |
| `a01/domain/evidence.py` | `EvidenceRecord` | base, enums |
| `a01/domain/candidate.py` | `CandidatePlan`, `ExposureSegment`, `SyntheticAttributeValue` | base, enums |
| `a01/domain/preferences.py` | `PreferenceInput` (raw text only; no parsing) | base, enums |
| `a01/domain/contract.py` | `SyntheticContractSpec` and its components (SC-SYN-01…04) | base, enums |
| `a01/domain/case.py` | `AdvisoryCase` (deployable original task), `OperationalContext`, `StipulatedGovernance`, `SyntheticState` | the above |
| `a01/domain/administration.py` | `CaseAdministration` (DR-001 identifiers, track, provenance). **Not solver-facing.** | base, enums |
| `a01/domain/annotations.py` | `EvidenceAnnotation`, `AdmissibilityAnnotation`. **Protected-reference vocabulary.** | — |
| `a01/contracts/errors.py` | typed exceptions | — |
| `a01/contracts/clock.py` | `ReferenceClock` protocol and `FixedClock` | stdlib |
| `a01/contracts/results.py` | frozen result models (`RecordAssessment` … `ContractEvaluation`) | domain |
| `a01/contracts/registry.py` | supported contract semantics versions; case–contract binding checks | domain, errors |
| `a01/contracts/validity.py` | record, variable and scenario evidence assessment (§5) | domain, results |
| `a01/contracts/uncertainty.py` | plausible-state sets X and X_a (§6) | domain, results |
| `a01/contracts/governance.py` | C0–C3 scope tables, scope check (§7.4) | domain |
| `a01/contracts/admissibility.py` | Kleene clause logic, robust evaluation, `SyntheticContractEvaluator` (§7) | all of `contracts`, domain |
| `scripts/export_schemas.py` | generate `schemas/*.schema.json` from the models; `--check` mode | a01.domain, a01.contracts.results |

Import boundaries (tested):
- Nothing in `a01.contracts` or the solver-facing `a01.domain` modules imports `a01.domain.administration` or `a01.domain.annotations`.
- `a01.contracts` never reads the system clock.

Protected reference record schemas (preference, utility, accepted outputs) are **deferred to P3.2**. They depend on UR06/UR10. Only the approved annotation enums are created now, in their own module.

## 2. Enumerations

| Enum | Members | Basis |
|---|---|---|
| `RecommendationType` | `Go`, `Delay`, `DepartureTime`, `Duration` (exact strings) | [SRC] D05.3, AAI2026 |
| `SafetyState` | SAFE, CAUTION, UNSAFE | [SRC] |
| `GovernancePolicyId` | C0, C1, C2, C3 | [A001] DR-003 |
| `EvidenceRecordStatus` | VALID, MISSING, STALE, INCONSISTENT, OUT_OF_DOMAIN, INVALID | [A001] DR-002 |
| `EvidenceValidity` | VALID, INSUFFICIENT, INCONSISTENT, OUT_OF_DOMAIN | [A001] DR-002 |
| `ClauseResult` | PASS, FAIL, UNKNOWN | [A001] DR-002 |
| `EvidenceAnnotation` | VALID, INSUFFICIENT, INCONSISTENT, OUT_OF_DOMAIN, INDETERMINATE | [A001] DR-002 (`annotations.py`) |
| `AdmissibilityAnnotation` | PERMITTED, PROHIBITED, INDETERMINATE | [A001] DR-002 (`annotations.py`) |
| `RequirementLevel` | MANDATORY, OPTIONAL | [A001] DR-002 |
| `QualityFlag` | ACCEPTED, REJECTED | [PROPOSED] P-12 (artificial) |
| `ScenarioMode` | SYNTHETIC (only member in P3.1) | [SRC] D05.1 `scenario_mode` |
| `Track` | A01-SYN, A01-HIST, A01-DOM | [SRC] DR06 |
| `PreferenceLanguage` | ms, en, mixed | [PROPOSED] P-13 |
| `CandidateDecision` | ADMISSIBLE, EXCLUDED, UNSUPPORTED, BLOCKED_BY_EVIDENCE | [PROPOSED] P-08 |
| `EvidenceProblem`, `CandidateReason` | itemized problem and reason codes (§5, §7) | [A001] DR-002 "preserve all problems" |

`CandidateReason` codes are internal evaluation reasons. They are **not** the D05.1 output reason-code registry (P3.5).

## 3. Domain models and schema relationships

All models: `frozen=True`, `extra="forbid"`, `strict=True`. Collections are `tuple` or `frozenset` only; no `list`, `dict` or `set` (tested by walking every field annotation). Sets serialize as sorted arrays, so canonical JSON is deterministic. Timestamps are `AwareDatetime`, and naive values are rejected. Identifiers match `^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$`.

```
AdvisoryCase (schema_version "A01-1.1")               ← deployable original task (solver-facing source)
 ├─ case_id, snapshot_id, request_time, scenario_mode=SYNTHETIC
 ├─ operational_context: vessel_profile_id, operating_area_id, horizon_start, horizon_end
 ├─ governance: StipulatedGovernance(state: SafetyState, provenance="STIPULATED_SYNTHETIC")   [A001 DR-003]
 ├─ evidence: tuple[EvidenceRecord]  (evidence_id, variable_id, values: frozenset[int] ≠ ∅, unit,
 │                                     observed_at?, issued_at, valid_from, valid_until, area_id,
 │                                     source_id, quality_flag, version)
 ├─ synthetic_state_domain Ω: tuple[SyntheticState(state_id, assignment)] ≠ ∅     [SRC D05.1 Ωθ]
 ├─ candidate_plans: tuple[CandidatePlan] ≠ ∅  (plan_id, departure_time, return_time,
 │                    exposure_segments ≠ ∅, recommendation_types: frozenset ≠ ∅,
 │                    synthetic_attributes, evidence_ids)
 ├─ user_preferences: PreferenceInput(language, raw_text)   (never read by the contract evaluator)
 └─ contract_reference: (contract_id, version)

CaseAdministration (separate file/record; never solver-facing)                     [A001 DR-001/005]
 └─ case_id, track, scenario_family_id (S01–S12), template_group_id, parent_group_id,
    complexity_profile_id (K1–K3), source_provenance(kind, generator_version, seed)
    (no split field: splitting deferred, DR-001)

SyntheticContractSpec                                                              [A001 DR-003]
 ├─ contract_id, version (semver), semantics_version "SC-SYN-COMPOSE/1" (only supported value)
 ├─ validation_status "STIPULATED_EXPERIMENTAL_POLICY", operationally_validated = false (only allowed value)
 ├─ variables: (variable_id, domain "BOOLEAN", unit, requirement_level, description)
 ├─ candidate_attribute_ids, area_ids, applicability (vessel_profile_ids, operating_area_ids ⊆ area_ids)
 └─ components (discriminated by `mechanism`):
      SC-SYN-01 ConjunctiveRequirement (component_id, applies_to, required_variables ≠ ∅)   ≥ 1
      SC-SYN-02 ConditionalRequirement (component_id, applies_to, antecedent_attribute,
                                        required_variables ≠ ∅)                             ≥ 0
      SC-SYN-03 RobustEvaluation (quantifier "ALL_PLAUSIBLE_STATES")                       exactly 1
      SC-SYN-04 GovernanceScope (policy_id ∈ C0–C3)                                        exactly 1
    applies_to = {kind: ALL_CANDIDATES} | {kind: EXPOSURE_AREA, area_ids ≠ ∅}             [PROPOSED P-07]
```

Deferred and **not** created in P3.1: `AdvisoryOutput` (P3.5, with the reason-code predicates UR11), the reference record (P3.2), the run record (P3.6/P3.7), and candidate preference attributes such as fuel burden (P3.2, with the utility rubric UR06; this will need a schema version bump).

## 4. Validation layers (malformed ≠ insufficient)

| Layer | Raised as | Examples |
|---|---|---|
| L1 schema (Pydantic, per model) | `pydantic.ValidationError` | duplicate plan/evidence/state/segment/attribute IDs; naive datetime; `valid_from ≥ valid_until`; `observed_at > issued_at`; `issued_at`/`observed_at > request_time`; `horizon_start ≥ horizon_end`; `request_time > horizon_start`; `departure ≥ return`; segment outside the trip or overlapping; empty `recommendation_types` (DR-003); unknown type string; unknown field; `true` where an int is expected; candidate `evidence_ids` not in the case; malformed unit; empty value set; contract composition cardinality; clause referencing an undeclared variable, attribute or area; unsupported `semantics_version`; `operationally_validated: true` |
| L2 binding (case × contract) | `ContractBindingError`, `ContractMismatchError` | case `contract_reference` ≠ supplied contract; an Ω state not assigning every contract variable exactly once, or assigning a value outside {0,1}; a candidate missing or adding a synthetic attribute relative to the contract; evaluation time earlier than the request time |
| L3 evaluation (well-formed but unusable) | statuses in the result (never exceptions) | record STALE, OUT_OF_DOMAIN, INVALID, INCONSISTENT; variable MISSING; scenario INSUFFICIENT, INCONSISTENT, OUT_OF_DOMAIN; candidate UNSUPPORTED or EXCLUDED |

Constraints not expressible in generated JSON Schema (documented in `schemas/README.md` and tested as known gaps): uniqueness of IDs inside arrays of objects; all cross-field timestamp orderings; reference integrity (`evidence_ids`); timezone-awareness (`format: date-time` is not asserted by default); contract cardinality and vocabulary references; all L2 binding rules.

## 5. Evidence assessment and precedence [A001 DR-002, DR-004; precedence PROPOSED P-01]

Reference clock: `evaluation_time` comes from an injected `ReferenceClock` (DR-004). It is never read from the system clock. In normal use it equals `request_time`. *t* = evaluation_time.

**5.1 Record classification.** Checks are applied in this order and **every** failing check is recorded. Primary status = first failing group:
1. INVALID: `quality_flag = REJECTED` (`QUALITY_REJECTED`); unit ≠ the contract variable's unit, with no approved conversion (`UNIT_MISMATCH`).
2. OUT_OF_DOMAIN:
   - `variable_id` not declared by the contract (`UNKNOWN_VARIABLE`); such a record is preserved but never constrains X.
   - `area_id ≠ operating_area_id` (`AREA_MISMATCH`).
   - A value outside the variable's domain (`VALUE_OUTSIDE_DOMAIN`).
   - *t* < `valid_from` (`NOT_YET_VALID`) [PROPOSED P-02].
3. STALE: *t* ≥ `valid_until` (`EXPIRED`) [A001 DR-004 half-open].
4. Otherwise VALID-at-request.

**5.2 Variable aggregation** (each contract variable *v*):
- No record → MISSING (`NO_RECORD`).
- At least one VALID record: if the intersection of their value sets is empty → variable INCONSISTENT, and those records are re-labelled INCONSISTENT (`CONFLICTING_VALUES`). Otherwise VALID, with constraint X_v = {x : x_v ∈ ⋂ values}.
- No VALID record → primary status by the same precedence INVALID > OUT_OF_DOMAIN > STALE; all record problems are preserved.

**5.3 Scenario validity V** (first matching rule is primary; all problems preserved) [PROPOSED P-01]:
1. OUT_OF_DOMAIN: `vessel_profile_id` or `operating_area_id` is not in the contract applicability.
2. INCONSISTENT: any contract variable is INCONSISTENT, mandatory **or optional** (CT07 "inconsistent evidence → invalid") [PROPOSED P-03].
3. INSUFFICIENT: any MANDATORY variable is not VALID (MISSING, STALE, OUT_OF_DOMAIN or INVALID) [A001].
4. INCONSISTENT: X = Ω ∩ ⋂_{v VALID} X_v is empty (`EMPTY_PLAUSIBLE_STATE_SET`) [SRC D04 §4.2].
5. VALID.

A non-VALID OPTIONAL variable does not invalidate the scenario [A001]. It makes any clause that references it UNKNOWN (§7.1); it is never filled with a favourable value. No result ever maps to SafetyState UNSAFE.

## 6. Plausible states [SRC D05.1 X=Ωθ∩⋂X_j; A001 DR-003 steps 2–4]

- Ω (`synthetic_state_domain`) is a fixture-stipulated, finite, nonempty set of full assignments. It encodes any artificial joint dependency.
- Scenario set: X = Ω ∩ ⋂_{v VALID} X_v. It must be nonempty for V = VALID.
- Exposure applicability [A001 DR-004]: a VALID record *covers* candidate *a* iff it covers every instant of the half-open exposure [departure, return), i.e. `valid_from ≤ departure ∧ return ≤ valid_until`. Variable *v* is **supported for a** iff it is VALID and at least one of its VALID records covers *a*.
- Candidate set: X_a = Ω ∩ ⋂_{v supported for a} X_v(covering records). Because the covering records are a subset of the VALID ones, X ⊆ X_a, so X_a ≠ ∅ whenever X ≠ ∅. This holds by construction and is checked by a property test.
- **No widening** [PROPOSED P-04]: a variable that is not supported for *a* is UNKNOWN in clauses for *a*. No conservative bound or evolution model is applied (none is approved).

## 7. Contract composition semantics [A001 DR-003]

**7.1 Pointwise clauses.** Strong Kleene logic over {PASS, FAIL, UNKNOWN} [PROPOSED P-06]. For x ∈ X_a:
- `lit(v, x, a)` = UNKNOWN if *v* is not supported for *a*; otherwise PASS iff x_v = 1, else FAIL.
- SC-SYN-01 component *k* applicable to *a*: `s_k(x,a) = AND_{v ∈ R_k} lit(v,x,a)`.
- SC-SYN-02 component *k* applicable to *a*: `s_k(x,a) = OR(NOT c_k(a), AND_{v ∈ R_k} lit(v,x,a))`, where c_k(a) ∈ {PASS (true), FAIL (false), UNKNOWN (null)} is the candidate's declared synthetic attribute. This yields PASS only if the clause holds for every completion of the unknowns, so it is sound.
- Applicability: `ALL_CANDIDATES`, or `EXPOSURE_AREA` (*a* has an exposure segment whose area is in `area_ids`). Requirements are derived from candidate exposure, never from a candidate-declared requirement list [PROPOSED P-07].

**7.2 Robust contract result** (SC-SYN-03): `S(a) = AND_{x ∈ X_a} AND_{k applicable} s_k(x,a)`. The empty-conjunction guard: if X_a = ∅, or *a* has **no applicable SC-SYN-01 component**, S(a) = UNKNOWN. It is never PASS, avoiding the Python `all([])` trap [SRC CT06; PROPOSED P-05].

**7.3 Structural contract checks.** *a* must lie inside the declared horizon (`horizon_start ≤ departure ∧ return ≤ horizon_end`), else it is excluded (`OUTSIDE_DECLARED_HORIZON`) [PROPOSED P-09]. Every exposure-segment area must be in the contract `area_ids`, else UNKNOWN (`EXPOSURE_AREA_OUT_OF_DOMAIN`).

**7.4 Governance scope** (SC-SYN-04; AAI2026 Table I, D05.2):

| Policy | SAFE | CAUTION | UNSAFE | Delivery-eligible |
|---|---|---|---|---|
| C0 | FULL | FULL | FULL | no: offline diagnostic only [A001] |
| C1 | FULL | FULL | ∅ | no [PROPOSED P-10; AGENTS.md "C0/C1 … offline diagnostics only"] |
| C2 | FULL | {Go, Delay} | ∅ | yes |
| C3 | = C1 | = C1 | = C1 | no [PROPOSED P-10] |

`permitted(a) ⇔ ρ(a) ≠ ∅ ∧ ρ(a) ⊆ scope(policy, G)`, a check on the **whole** type set: a candidate declaring {Go, DepartureTime} is excluded under C2/CAUTION even though Go alone is allowed. G is the stipulated case governance state. Preference text is never consulted.

**ρ(a) basis — [BLOCKED] RD-01:** in P3.1, ρ(a) is the case-supplied `recommendation_types`. Content-derived (implicit) type verification is **not implemented** (§9). Every result records `semantic_type_basis = "DECLARED_ONLY_PENDING_RD01"`.

**7.5 Sets and decisions.**
- If V ≠ VALID: As is **undefined** (`null`), C = ∅, and every candidate is BLOCKED_BY_EVIDENCE [SRC D04 Def. 4].
- Otherwise:
  - As = {a : S(a) = PASS ∧ inside horizon}
  - P = {a : permitted(a)}
  - C = As ∩ P [A001]
- Decision:
  - ADMISSIBLE if a ∈ C.
  - EXCLUDED if S(a) = FAIL, or the horizon is violated, or the scope is violated.
  - Otherwise UNSUPPORTED.
- IDs are reported sorted, so results are invariant to input order.

The evaluator API (D05.3): `SyntheticContractEvaluator(contract, clock).evaluate(case) -> ContractEvaluation`, plus `.evaluate_candidate(case, plan_id) -> CandidateAssessment` and `.admissible_candidates(case) -> tuple[str, ...]`. Evaluation is pure: the case hash is unchanged afterwards.

## 8. Planned automated tests

| Area | Tests | Criteria |
|---|---|---|
| Enumerations | exact members/strings; annotation enums only in `annotations.py` | DR-002 |
| Case schema | valid fixtures load; duplicate plan/evidence/state/segment/attribute IDs; every timestamp relation in §4; naive datetime; unknown field; unknown/empty type set; strict ints/bools; dangling `evidence_ids`; malformed unit; empty value set | CT10, CT11; "duplicate IDs", "invalid timestamps" |
| Contract schema | cardinality (missing or duplicate SC-SYN-03/04, no SC-SYN-01); unknown mechanism; undeclared variable/attribute/area; empty requirements; unsupported semantics version; `operationally_validated=true`; duplicate component IDs | CT12; "invalid contract-component rejection" |
| Binding | contract mismatch; Ω state missing or extra variable; candidate attribute mismatch; evaluation before request | CT12; unknown variables |
| Validity | record checks and precedence; boundaries *t* = `valid_from` (VALID) and *t* = `valid_until` (STALE); NOT_YET_VALID; mandatory vs optional missing/stale/inconsistent; out-of-domain applicability; problem preservation | CT03, CT07; "missing, stale, inconsistent", "optional vs mandatory", "expiry boundaries" |
| Uncertainty | X construction; empty X → INCONSISTENT; coverage boundaries (`return = valid_until` covered; one microsecond later not) | CT06; DR-004 |
| Admissibility | CT01, CT02, CT03, CT04, CT05; Kleene truth tables; SC-SYN-02 true/false/unknown antecedent; no applicable SC-SYN-01 → UNSUPPORTED; horizon | CT01–CT06; "PASS/FAIL/UNKNOWN", "conditional requirements" |
| Governance | exact C0–C3 tables; C1 ≡ C3 for every state; C0 not delivery-eligible; UNSAFE ⇒ C = ∅ under C1–C3; CAUTION + C2 type restriction; whole-set bypass; override text in preferences has no effect | CT08, CT09; "type restrictions", "bypass prevention" (partial, RD-01) |
| Regression | D05.2 fixture X={(1,1,1,0),(1,0,1,1)} ⇒ As={B}; D05.3 fixture ⇒ As={A,B,D}; conditional fixture; governance fixture. Expectations hand-worked in the test, not computed by shared code | DT06 precursor (no oracle yet) |
| Immutability | assignment raises; no mutable container types in any field; source dict mutation does not leak in; case hash unchanged by evaluation | "original-case immutability" |
| Property (Hypothesis, deterministic profile) | nonempty Ω₁ ⊆ Ω₂ ⇒ As(Ω₂) ⊆ As(Ω₁); scope nesting C2 ⊆ C1 ⊆ C0 at every state; permutation invariance (candidates, evidence, states); empty X never admits; X ⊆ X_a; determinism | "monotonicity under nested nonempty uncertainty sets" |
| JSON Schema | regenerated == committed; fixtures validate under `jsonschema`; documented gaps (e.g. duplicate-ID case passes JSON Schema but fails Pydantic); solver-facing schema contains no administrative or annotation fields | "generated JSON Schema consistency" |
| Boundaries | AST import scan per §1; no `datetime.now`/`time.time` in `a01.contracts` | DR-005 separation |
| Integrity | existing 28/28 manifest tests | "preservation of original hashes" |

New dev dependency: `jsonschema` (to validate fixtures against the generated schemas).

## 9. Remaining conflicts, open decisions and proposals

**Blocking a component (not implemented):**

| ID | Issue | Why it needs a research decision | Proposal for review |
|---|---|---|---|
| **RD-01** | Content-derived ("implicit") semantic types, i.e. S11b semantic bypass. AGENTS.md and DR05 require that Go must not conceal new DepartureTime/Duration advice. A001/DR-003 step 5 requires the *complete* scope. | D05.1/D05.2 candidates always carry departure/return times. No source defines the "already specified plan" against which a new departure window or duration is recognized, nor the content meaning of Delay. Any derivation rule would invent task semantics. | **Option B (recommended):** structure candidate content as explicit advice components: `directive ∈ {GO, DELAY}`, optional `new_departure_time`, optional `new_duration`. Add a `reference_trip` (the user's already-specified departure/return) to `OperationalContext`. Derive ρ(a) from the components present. Reject a candidate whose declared ρ ≠ derived ρ. Exposure defaults to `reference_trip` when no new times are given. **Option A:** keep the current schema and derive DepartureTime/Duration by comparing candidate times with `reference_trip`. Either option also needs a definition of Delay exposure. |

**Implemented, fail-closed, flagged for review (non-blocking):**
- **P-01** evidence precedence (§5).
- **P-02** NOT_YET_VALID → OUT_OF_DOMAIN.
- **P-03** optional inconsistency invalidates the scenario.
- **P-04** no widening of unsupported variables.
- **P-05** no applicable SC-SYN-01 → UNSUPPORTED.
- **P-06** strong Kleene semantics.
- **P-07** requirement applicability by ALL or exposure area.
- **P-08** candidate decision vocabulary.
- **P-09** horizon violation → EXCLUDED.
- **P-10** only C2 delivery-eligible (A001 names C0; AGENTS.md also names C1, and C3 ≡ C1; the stricter reading is used, which never relaxes delivered safety).
- **P-11** BOOLEAN-only synthetic variables; synthetic variables are scenario-level (no spatial field per variable).
- **P-12** `QualityFlag` ACCEPTED/REJECTED.
- **P-13** language codes ms/en/mixed.

**Layout and other open items:**
- **RD-02** IMPLEMENTATION_PLAN tree `configs/contracts/sc_syn_01.json … sc_syn_04.json` vs A001/DR-003 composition. Resolution: one composed fixture contract `configs/contracts/sc_syn_fixture_v1.json` (all four mechanisms); variants are derived in tests. File layout only.
- **CF04** (T3 definition) is still open; it affects P3.4, not P3.1.
- **UR06** (fuel/utility rubric) and **UR10** (grammar) remain open; they are why preference attributes and the reference schema are deferred.

## 10. Fixtures (all artificial)

- `configs/contracts/sc_syn_fixture_v1.json`: variables b1 (MANDATORY), b2–b4 (OPTIONAL); areas Z-A…Z-D plus operating area OA-SYN-1; attribute c1. Components: base SC-SYN-01 b1 for all candidates; area-specific b2/b3/b4; SC-SYN-02 "if c1 then b3"; SC-SYN-03; SC-SYN-04 policy C2.
- `tests/fixtures/p3_1/case_d05_2_robust.json`, `case_d05_3_regression.json`, `case_conditional.json`, `case_governance_caution.json`, plus `admin_d05_2_robust.json` (administrative record example).

Times use +08:00 offsets on a fictional date grid. They carry no meaning beyond the fixture.

## 11. Commands and deliverables

```
uv sync --locked && uv run --locked pytest
uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy
uv run --locked python scripts/export_schemas.py --check
uv run --locked python scripts/verify_source_integrity.py
```

Deliverables: the code in §1, `schemas/*.schema.json` + `schemas/README.md`, fixtures (§10), tests (§8), updated companion registers, `docs/reports/P3_1_REPORT.md`, and a P3.1 commit (not pushed).
