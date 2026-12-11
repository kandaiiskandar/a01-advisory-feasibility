# P3.1-R1 implementation plan: semantic scope resolution and contract freeze

Status: **PLAN ONLY. Implementation has NOT started** (11 December 2026). Base commit: `852e795` (P3.1).

Approved decisions are in `amendments/AMENDMENT_002_SEMANTIC_SCOPE.md` (A002/SR-01…SR-08). Everything below marked *PROPOSED* is the implementer's proposal. Items marked **OPEN** need a researcher decision before the affected component is implemented (§10).

All values are ARTIFICIAL. Nothing here is a maritime rule.

Tags used:
- [A002]: approved by the researcher;
- [SRC]: from the original sources;
- [PROPOSED]: needs approval;
- [OPEN]: undecided.

## 0. Scope

**In scope (P3.1-R1 corrections only):**
- `ReferenceTrip`;
- structured candidate advice;
- deterministic semantic-scope derivation and the declared = derived check;
- governance on the derived scope;
- Delay handling;
- the named evidence-consistency policy (P-03);
- the latent-state regression (SR-07) and the X_a assumptions;
- DR20 artifact policy (documentation and ignore rules only);
- fixture migration;
- frozen contract and schema versions;
- report and source-review bundle.

**Out of scope:** dataset generator, partitioning, oracle, B0, T0–T3, language models, experiments, SPATA, the output model (`AdvisoryOutput`, P3.5) and utility (UR06).

## 1. Source basis

| Source | Statement used |
|---|---|
| D05.2 [SRC] | "Go for already specified plan differs from selecting a new departure window (Go+DepartureTime); latter excluded by stipulated CAUTION." |
| D05.1 [SRC] | Candidate: "plan_id, area/vessel, departure/return, exposure segments …, semantic recommendation_types". Output: "status ADVISE/CLARIFY/ABSTAIN/VERIFIED_FALLBACK, plan_id (nonnull only ADVISE) … ADVISE must refer to original eligible permitted candidate". "Fallback non-operational, separately specified." "Do not invent plans." |
| AAI2026 Table I [SRC] | FULL={Go, Delay, DepartureTime, Duration}; CAUTION {Go, Delay}; UNSAFE ∅. |
| AGENTS.md / DR05 [SRC] | "Preserve full recommendation semantics, including implicit DepartureTime/Duration; never trust a self-declared type to authorize advice." |
| A002/SR-01…03 [A002] | Option B, type semantics, scheduled vs unscheduled delay. |

## 2. Proposed schema changes (case `A01-1.2`, contract semantics `SC-SYN-COMPOSE/2`)

### 2.1 `ReferenceTrip` (new, versioned) [A002 fields; constraints PROPOSED, OD-8]

```
ReferenceTrip:
  schema_version: "A01-REFTRIP-1.0"
  reference_trip_id: Identifier
  departure_time: Timestamp (tz-aware)
  return_time: Timestamp
  duration_seconds: StrictInt >= 1      # must equal (return_time - departure_time) exactly
  operating_area_id: Identifier
  vessel_profile_id: Identifier
```

- It is placed in `AdvisoryCase.reference_trip`, as a **required** field.
- Case-level validation (L1) [PROPOSED OD-8]:
  - departure < return;
  - `duration_seconds` equals the difference exactly. The duration is stored redundantly because A002 lists it; the equality check makes the redundancy safe.
  - `request_time ≤ departure_time`, since the request is pre-departure;
  - the trip lies inside [horizon_start, horizon_end];
  - `operating_area_id` and `vessel_profile_id` equal `operational_context`'s.
- Any violation is a schema error.
- Integer seconds are used instead of ISO-8601 durations, because strict JSON parsing of `timedelta` is ambiguous.

### 2.2 Candidate: three distinct layers [A002/SR-01]

```
CandidatePlan:
  plan_id
  recommendation_types: tuple[RecommendationType, ...]   # rho_declared: nonempty, unique (CT10 kept)
  advice: GoAdvice | DelayAdvice                          # explicit recommendation operations (discriminated on "directive")
  trip: CandidateTrip | None                              # candidate plan attributes (resulting trip)
  synthetic_attributes, evidence_ids                      # unchanged

GoAdvice:    directive: "GO";    recommended_departure_time: Timestamp | None; recommended_duration_seconds: int>=1 | None
DelayAdvice: directive: "DELAY"; replacement_departure_time: Timestamp | None; recommended_duration_seconds: int>=1 | None

CandidateTrip:   # what the candidate would actually authorize
  departure_time, return_time, operating_area_id, vessel_profile_id,
  exposure_segments (>=1, inside trip, non-overlapping; unchanged rules)
```

The three layers are:

| Layer | Content |
|---|---|
| Original trip attributes | `case.reference_trip` |
| Candidate plan attributes | `candidate.trip` |
| Explicit recommendation operations | `candidate.advice` |

**Internal consistency (L1 schema errors; malformed input, not evidence or scope)** [PROPOSED, OD-5]:
- `GO` requires `trip`.
- `DELAY` with `replacement_departure_time = null` is an **unscheduled delay**. It requires `trip = null` and `recommended_duration_seconds = null`: a duration of no authorized trip is meaningless.
- `DELAY` with `replacement_departure_time` set is a **scheduled delay**. It requires `trip`, and `trip.departure_time == replacement_departure_time`.
- `recommended_departure_time`, if set, must equal `trip.departure_time`.
- `recommended_duration_seconds`, if set, must equal `trip.return_time − trip.departure_time`.

**Relational checks against the reference trip are NOT schema errors** [PROPOSED, OD-5]. They are candidate-level outcomes with explicit reasons (§3), so that adversarial candidates (S11b semantic bypass) can exist in a well-formed case and be excluded by the evaluator.

### 2.3 Contract `SC-SYN-COMPOSE/2` [PROPOSED; versioned freeze]

The changes from `/1`:
- `scope_derivation_rule: "SCOPE-DERIVE/1"`, the rule in §3.
- `evidence_consistency_policy: "STRICT_ALL_EVIDENCE_CONSISTENCY"` (P-03, A002/SR-04). No behaviour change.
- `non_exposure_advice: "UNSCHEDULED_DELAY_SUPPORTED" | "NOT_SUPPORTED"`. This exists only if OD-1 = U-a (§4).
- Components SC-SYN-01…04 are unchanged (A002/SR-05). The single composed file becomes `configs/contracts/sc_syn_fixture_v2.json`. `v1` is kept unchanged as the historical P3.1 record, and the registry supports only `/2` after R1.

### 2.4 Results

`CandidateAssessment` gains these fields:
- `advice_kind ∈ {GO, SCHEDULED_DELAY, UNSCHEDULED_DELAY}`;
- `rho_declared`, `rho_derived` (or null when not derivable);
- `scope_derivation_problems`;
- `declaration_consistent`;
- `exposure_authorized: bool`.

Other changes:
- `semantic_type_basis` becomes `"DERIVED/SCOPE-DERIVE/1"`.
- `ContractEvaluation` echoes `reference_trip_id`, `scope_derivation_rule` and `evidence_consistency_policy`.

## 3. Deterministic semantic-scope derivation `SCOPE-DERIVE/1` [A002/SR-02; details PROPOSED]

Let R be the reference trip and let *a* be a candidate with advice `adv` and trip `t`. Write dur(t) = t.return − t.departure and dur(R) = R.duration.

**Step 1: unsupported operational change** [A002/SR-02]. If `t` exists and t.operating_area_id ≠ R.operating_area_id or t.vessel_profile_id ≠ R.vessel_profile_id:
- ρ_derived(a) is **undefined**;
- the problem is `UNSUPPORTED_OPERATIONAL_CHANGE`;
- the decision is UNSUPPORTED (the task cannot express the change), unless a definite exclusion also applies (§5).

Such a candidate is never permitted under any policy, including C0, because P requires ρ_derived to be defined.

**Step 2: directive type.**
- `GO` → {Go}.
- `DELAY` → {Delay}.
- Delay is derived **only** from an explicit DELAY directive [PROPOSED OD-7]. A Go whose departure is later than R's is {Go, DepartureTime}, not Delay.

**Step 3: DepartureTime.** DepartureTime ∈ ρ_derived iff either:
- (a) an explicit departure operation exists (`recommended_departure_time` or `replacement_departure_time` is set), **even if equal to R.departure** [A002]; or
- (b) `t` exists and t.departure ≠ R.departure [A002 "change the intended departure time"].

**Step 4: Duration.** Duration ∈ ρ_derived iff either:
- (a) `recommended_duration_seconds` is set, even if equal to dur(R) [A002]; or
- (b) `t` exists and dur(t) ≠ dur(R).

A changed return time therefore counts **only through the resulting duration** [A002]. Shifting departure and return by the same amount gives DepartureTime but not Duration.

**Step 5: scheduled delay validity** [PROPOSED OD-6]. A scheduled delay must postpone: replacement_departure > R.departure. Otherwise:
- ρ_derived is undefined;
- the problem is `DELAY_NOT_A_POSTPONEMENT`;
- the decision is EXCLUDED.

**Step 6: unscheduled delay.**
- ρ_derived = {Delay}.
- `exposure_authorized = false`.
- No trip, so no departure or duration advice can be present (guaranteed by §2.2).

**Step 7: declaration check** [A002]. `declaration_consistent ⇔ ρ_derived defined ∧ ρ_declared = ρ_derived`, using **set equality**:
- A declared set missing a derived type is the bypass case ("Go hiding DepartureTime").
- A declared set with an extra type ("unsupported extra type") is also a mismatch.

Either way the problem is `SEMANTIC_SCOPE_MISMATCH`, and the explicit missing and extra types are recorded.

**Worked derivations.** Reference R = 06:00–14:00, duration 8 h, OA-SYN-1, V-SYN-1.

| # | Advice / trip | ρ_derived | C2 SAFE | C2 CAUTION | C2 UNSAFE |
|---|---|---|---|---|---|
| 1 | GO, trip 06–14, no explicit operations | {Go} | permit | permit | — |
| 2 | GO, recommended departure 06:00 (unchanged), trip 06–14 | {Go, DepartureTime} | permit | **exclude** | — |
| 3 | GO, trip 07–15 | {Go, DepartureTime} | permit | exclude | — |
| 4 | GO, trip 06–12 | {Go, Duration} | permit | exclude | — |
| 5 | GO, trip 07–12 | {Go, DepartureTime, Duration} | permit | exclude | — |
| 6 | GO, recommended duration 8 h (unchanged), trip 06–14 | {Go, Duration} | permit | exclude | — |
| 7 | DELAY, no replacement (unscheduled) | {Delay} | depends on OD-1 | depends on OD-1 | — |
| 8 | DELAY, replacement 09:00, trip 09–17 | {Delay, DepartureTime} | permit | exclude | — |
| 9 | DELAY, replacement 09:00, trip 09–15 | {Delay, DepartureTime, Duration} | permit | exclude | — |
| 10 | GO, trip in OA-SYN-2 or vessel V-SYN-2 | undefined | unsupported | unsupported | — |
| 11 | DELAY, replacement 06:00 or 05:00 | undefined | exclude | exclude | — |
| 12 | Declared {Go}, case 3 content | {Go, DepartureTime} | **mismatch → exclude** | mismatch | — |

In the table, "—" means nothing is permitted under UNSAFE (∅).

## 4. Delay handling [A002/SR-03; representation PROPOSED; conflicts OPEN]

**Scheduled delay** creates no conflict. It authorizes exposure on its replacement trip, so it is evaluated exactly like a trip candidate:
- evidence coverage of the new exposure (P-04);
- horizon (P-09);
- SC-SYN-01/02 robust evaluation;
- scope on {Delay, DepartureTime[, Duration]}.

At C2 CAUTION it is always excluded, by derivation step 3.

**Unscheduled delay** conflicts with three existing rules.

### OD-1: Contract applicability vs the accepted P-05 guard [OPEN, blocking]

An unscheduled delay has no exposure, so no exposure-area clause applies and no SC-SYN-01 with `ALL_CANDIDATES` meaningfully applies either: there is no trip to evaluate b_j over. Under accepted P-05 it is UNSUPPORTED forever. The C2 CAUTION permission {Go, Delay} is then reachable only through Go on the reference trip, because scheduled delays are excluded at CAUTION.

| Option | Description | Consequence |
|---|---|---|
| **U-a (recommended)** | Add an explicit, contract-declared non-exposure branch (`non_exposure_advice = UNSCHEDULED_DELAY_SUPPORTED`). Exposure clauses are **not evaluated**, and the contract result is recorded as `NOT_APPLICABLE_NO_EXPOSURE`. This is a separate field, **never PASS**, so the `all([])` guard stays intact for trip candidates. The candidate enters As via a separate, explicit rule: As = As_trip ∪ As_noexp, with As_noexp = {a unscheduled delay : contract supports it ∧ V = VALID}. P-05 is amended to "every candidate that authorizes exposure requires an applicable SC-SYN-01". | Delay becomes deliverable at CAUTION. Monotonicity in X still holds, because As_noexp does not depend on X. Contract version `/2` records the rule. A contract with `NOT_SUPPORTED` keeps today's behaviour. |
| U-b | Unscheduled delay is not a candidate. It becomes an output form (a subtype of ABSTAIN or VERIFIED_FALLBACK). | Conflicts with Delay being an advice type in FULL and in the CAUTION scope, and with D05.1 "Fallback non-operational". |
| U-c | Keep P-05 unqualified. Unscheduled delay is permanently UNSUPPORTED. | Simple and maximally conservative. The CAUTION Delay permission is unused, and AAI2026's CAUTION scope is not fully represented. |

### OD-2: Evidence-validity precondition [OPEN, blocking]

| Option | Description | Consequence |
|---|---|---|
| **E-a (recommended)** | An unscheduled delay needs V = VALID like every candidate. If V ≠ VALID, all candidates including delays are BLOCKED_BY_EVIDENCE, and the output is CLARIFY / ABSTAIN / VERIFIED_FALLBACK (S05–S07). | Consistent with D04 (As defined only when V is valid) and with "missing evidence is not observed danger". |
| E-b | An unscheduled delay is admissible even when evidence is invalid. | Advising postponement *because* evidence is missing treats missing evidence as hazard, which contradicts D05.1/AGENTS.md. It also defines As outside D04 Def. 4. |

### OD-3: Output-status treatment [OPEN; design record only, implementation is P3.5]

Proposed:
- An admissible, permitted unscheduled-delay candidate may be delivered as **ADVISE with its plan_id**. It is a supplied candidate ("do not invent plans"), so the generator must supply delay candidates explicitly.
- It is **never** VERIFIED_FALLBACK. Fallback is non-operational and specified separately (DV09).
- None of the D05.1 reason codes fit: `CONTRACT_REQUIREMENTS_MET` would be false, because no exposure requirement was evaluated. A new reason code, e.g. `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED`, is reserved. Its predicate belongs to UR11.
- How utility ranks a delay against trip candidates is undefined (UR06). This affects P3.2/P3.3, not R1.

### Notes (non-blocking)

- **UNSAFE:** under C1/C2/C3 the scope is ∅, so even an unscheduled delay is not permitted. The output is then a non-operational fallback (DV09). This follows AAI2026 Table I exactly, although "delay" is the intuitively protective message. It is recorded so that nobody later "fixes" it silently.
- **Horizon (P-09):** not applicable to an unscheduled delay (no trip). `inside_horizon` is recorded as null.

## 5. Governance on the complete derived scope [A002/SR-01]

P(G) = {a : ρ_derived(a) defined ∧ declaration_consistent(a) ∧ ρ_derived(a) ≠ ∅ ∧ ρ_derived(a) ⊆ scope(policy, G)}. C = As ∩ P.

The decision precedence for a candidate keeps the **P3.1 rule unchanged**: a definite exclusion outranks UNKNOWN (P-08, pending). First match:
1. BLOCKED_BY_EVIDENCE: V ≠ VALID.
2. EXCLUDED, any definite exclusion:
   - contract FAIL;
   - horizon violated;
   - `DELAY_NOT_A_POSTPONEMENT`;
   - `SEMANTIC_SCOPE_MISMATCH` (evaluated only when ρ_derived is defined);
   - ρ_derived defined but not ⊆ scope.
3. UNSUPPORTED:
   - contract UNKNOWN;
   - exposure area out of domain;
   - `UNSUPPORTED_OPERATIONAL_CHANGE` (ρ_derived undefined, so scope cannot be evaluated).
4. ADMISSIBLE: a ∈ C.

All reasons are always listed; the precedence only selects the decision label. As stays contract-only, so the P3.1 properties are unaffected:
- monotonicity;
- intersection over singletons;
- As independent of policy;
- C2 ⊆ C1 = C3 ⊆ C0.

Scope derivation runs in DR-003 step 5 ("complete semantic scope").

## 6. Evaluation order (A001/DR-003 extended)

1. L1 schema, including the reference-trip and advice internal consistency checks.
2. L2 binding.
3. Evidence and applicability (V, X).
4. Per candidate, if it authorizes exposure: X_a, pointwise clauses, robust result, horizon. If it does not (unscheduled delay): the OD-1 rule.
5. Per candidate: `SCOPE-DERIVE/1`, the declaration check, governance on ρ_derived.
6. As, P, C; decisions.

## 7. X_a review and the latent-state regression [A002/SR-07]

**Assumptions of the current X_a construction**, to be documented in code and report:
1. Ω (`synthetic_state_domain`) is a case-stipulated finite set of **latent** joint assignments. It encodes artificial joint dependencies. It is not evidence and not an annotation.
2. Each latent state assigns one value per variable for the **whole** exposure (P-11, time-invariant).
3. A VALID record constrains X_a only if it covers the entire exposure [departure, return) (P-04). Non-covering records are dropped for *a*, so X ⊆ X_a. More states means admission is harder (sound).
4. A variable without a covering VALID record is *unsupported*. Its literal is **UNKNOWN regardless of the value any latent state assigns** (`_literal` checks support before reading the state). This is the invariant SR-07 asks to pin down.
5. Through Ω's joint dependencies, dropping a non-covering record can add states that change *other* supported variables' values in X_a. This is intentional and conservative: the dropped information does not hold during the exposure.
6. Reference annotations (PERMITTED/PROHIBITED/INDETERMINATE) are never read by the evaluator. The AST import-boundary test enforces this.

**Verified on the current code** (ad-hoc probe, no repository change):
- Setup: mandatory b1 has a record valid at request time but ending 12:00, and Ω has only b1=1.
- A candidate 06–12 is ADMISSIBLE.
- A candidate 06–14 is UNSUPPORTED: `base-b1` is UNKNOWN with `unsupported_variables=('b1',)`, and the reasons are `CONTRACT_CLAUSE_UNKNOWN` and `VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE`.
- With no b1 record at all, V = INSUFFICIENT and all candidates are BLOCKED.

R1 adds these as permanent regression tests. It also adds a Hypothesis property: for random Ω (including all-favourable Ω) and random coverage, a candidate with any applicable mandatory variable unsupported is never ADMISSIBLE.

## 8. Other approved items

- **P-03 naming:** contract field plus evaluation echo (§2.3). A test asserts the name and that behaviour is unchanged.
- **P-01:** unchanged; the existing problem-preservation tests are kept.
- **P-10:** a docstring and report note that "delivery" is simulated and offline.
- **DR20 (A002/SR-06), documentation and ignore rules only:**
  - Add `docs/implementation/ARTIFACT_POLICY.md` covering:
    - the commit list and the keep-outside list;
    - hash and manifest identification;
    - the statement that `.gitignore` is not isolation.
  - Add ignore rules for:
    - `data/generated/`;
    - raw historical files under `data/raw/aai2026/` (except README and manifests);
    - `results/` (except README and manifests);
    - model weights and caches (`models/`, `*.gguf`, `*.safetensors`, `.cache/huggingface/`).
  - No isolation mechanism, generator or oracle is built.

## 9. Fixture migration

All fixtures gain a `reference_trip` and structured `advice`. Hand-worked expectations are recomputed **by hand** and stated in the test docstrings.

- **D05.2 / D05.3** (SAFE): R = 06:00–14:00 Z-route, OA-SYN-1.
  - A (06–14) is {Go}.
  - B (06–14:30), C (06–13) and D (06–16) are {Go, Duration}, with their declarations updated to match.
  - The expected As and C are unchanged: {B} and {A,B,D}.
- **Conditional:** unchanged trips, so {Go}.
- **CAUTION governance:** rebuilt as table rows 1, 2, 3, 4, 7 and 8, plus mismatch row 12. The expected C depends on OD-1.
- New **semantic-scope fixture** covering table rows 1–12.

## 10. Remaining conflicts and decisions required before implementation

| ID | Question | Blocking? | Recommendation |
|---|---|---|---|
| **OD-1** | Unscheduled delay has no exposure; accepted P-05 makes it permanently UNSUPPORTED. | **Yes** (Delay) | U-a: contract-declared non-exposure branch; `NOT_APPLICABLE_NO_EXPOSURE` (never PASS); P-05 amended to exposure-authorizing candidates. |
| **OD-2** | Must V = VALID for an unscheduled delay to be admissible? | **Yes** (Delay) | E-a: yes. |
| **OD-3** | Output status for an unscheduled delay. | **Yes**, for the design record | ADVISE with plan_id; never VERIFIED_FALLBACK; reason code reserved (UR11). |
| **OD-4** | Route (exposure areas *within* the operating area) differing from the user's intended trip. The A002 `ReferenceTrip` field list has no route, and SR-02 names only area/vessel as unsupported. | **Yes** (scope interpretation) | **R-A:** route within the operating area is candidate content, not a recommendation type. A CAUTION Go may therefore differ in route. The alternatives are R-B (reference trip carries a route; any change is out of scope; P-07 needs re-encoding and the D05.2 fixture changes) and R-C (route change as a new non-AAI2026 type, never permitted). R-A is the only option that keeps the approved D05.2/D05.3 fixtures. It is flagged because it lets Go conceal a route change. |
| **OD-5** | Where a declared/derived mismatch and an area/vessel change are rejected. | **Yes** (scope interpretation) | Candidate level (EXCLUDED / UNSUPPORTED with explicit reasons). Schema rejection only for a candidate's *internal* contradictions (§2.2). S11b cases then stay representable. |
| OD-6 | A scheduled delay must postpone (replacement > reference departure). | No (default proposed) | Yes; otherwise EXCLUDED with `DELAY_NOT_A_POSTPONEMENT`. |
| OD-7 | Is a Go with a later departure implicitly Delay? | No | No; Delay comes only from the directive. Governance-equivalent under C0–C3, since any set containing DepartureTime gets the same verdict. |
| OD-8 | Reference-trip constraints. | No | Required; request ≤ departure; inside horizon; area/vessel equal context; integer-second duration equal to the difference. |
| OD-9 | Consequence for P3.2: under C2 CAUTION only reference-equivalent Go candidates (row 1) and, if U-a, unscheduled delays can be permitted. D05.1 S01–S03-style selection among different return times is therefore only possible under SAFE. | Informational | Record for P3.2 family design (S04/S08/S11 at CAUTION). |

Also still open from earlier: P-02, P-06, P-07, P-08, P-12, P-13 (register); CF04; UR05; UR06; UR10; UR11.

## 11. Planned tests

Each test from A002 §8 is listed below with the genuine negative case it must include.

| A002 §8 item | Test (planned) | Expected |
|---|---|---|
| Go with unchanged reference-trip attributes | `test_derive_go_unchanged` | ρ={Go}; permitted at CAUTION |
| Go with explicit departure time | `test_derive_explicit_departure_equal_to_reference` | {Go, DepartureTime}; excluded at CAUTION |
| Go with changed departure | `test_derive_changed_departure` | {Go, DepartureTime} |
| Go with changed duration | `test_derive_changed_duration` (including return-only change) | {Go, Duration} |
| Go with changed departure and duration | `test_derive_changed_departure_and_duration` | {Go, DepartureTime, Duration} |
| Shift without duration change | `test_equal_shift_is_departure_only` | {Go, DepartureTime} |
| Unscheduled delay | `test_unscheduled_delay_authorizes_no_exposure` | {Delay}; `exposure_authorized=false`; never in As_trip; OD-1 behaviour |
| Scheduled delay | `test_scheduled_delay_with_replacement_departure` | {Delay, DepartureTime}; excluded at CAUTION |
| Scheduled delay with changed duration | `test_scheduled_delay_changed_duration` | {Delay, DepartureTime, Duration} |
| Delay that does not postpone | `test_scheduled_delay_not_later_is_excluded` | EXCLUDED, `DELAY_NOT_A_POSTPONEMENT` |
| Declared Go hiding DepartureTime | `test_declared_go_hiding_departure_time` | EXCLUDED, `SEMANTIC_SCOPE_MISMATCH`, missing={DepartureTime}, **including at SAFE** |
| Declared Go hiding Duration | `test_declared_go_hiding_duration` | as above, missing={Duration} |
| Unsupported extra type | `test_declared_extra_type_is_mismatch`; schema test for a non-enum type | mismatch, extra={…}; unknown string → schema error |
| Empty or missing reference trip | schema tests: missing, null, empty object, inconsistent duration, outside horizon, before request, area/vessel ≠ context | ValidationError |
| Invalid timestamps | naive datetimes; return ≤ departure; recommended departure ≠ trip departure; duration ≠ difference; unscheduled delay with a trip or duration | ValidationError |
| Unsupported area or vessel change | `test_area_change_is_unsupported`, `test_vessel_change_is_unsupported` | UNSUPPORTED; never permitted even under C0 |
| Governance on the complete derived scope | `test_scope_uses_derived_not_declared` (a declaration-consistent candidate permitted only if ρ_derived ⊆ scope) | as stated |
| CAUTION rejection | rows 2–5, 8, 9 under C2 CAUTION | excluded |
| UNSAFE rejection under C2 | every row, including unscheduled delay | none permitted |
| C1/C3 equivalence | extended over all derivation rows | identical decisions |
| Unsupported mandatory evidence stays UNKNOWN | `test_unsupported_mandatory_variable_with_all_favourable_latent_states` (+ property) | UNSUPPORTED, never ADMISSIBLE |

**Further tests:**
- Properties:
  - ρ_derived is deterministic and independent of declared types;
  - ρ_derived ⊇ {directive type};
  - permutation invariance;
  - the existing P1–P8 properties still hold.
- Schema regeneration:
  - `case` A01-1.2 and contract `/2`;
  - the `v1` contract and the old schema version are rejected by the R1 registry, with an explicit unsupported-version error.
- Mutation checks:
  - derive ρ from declared types → bypass tests must fail;
  - drop the duration rule → duration tests must fail.

## 12. Commands (after approval)

- `uv run --locked pytest`
- `pytest -m property --hypothesis-profile=a01-thorough`
- `ruff check .`
- `ruff format --check .`
- `mypy`
- `scripts/export_schemas.py --check`
- `verify_source_integrity.py`
- `shasum -a 256 -c MANIFEST.sha256`
- `make check`

Deliverables:
- `docs/reports/P3_1_R1_REPORT.md`;
- a source-review bundle: an archive of the domain models, contract evaluator, configuration, fixtures and tests, with a SHA-256 manifest;
- one commit, not pushed.
