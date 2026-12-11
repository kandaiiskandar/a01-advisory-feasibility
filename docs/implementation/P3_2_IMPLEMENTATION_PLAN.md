# P3.2 implementation plan: synthetic dataset, independent reference oracle, leakage control

**Status:** authorized and implemented (11 December 2026). Base commit: `21e61a2` (P3.1-R1, accepted).

**Decisions:**
- Amendment 004 (A004/DS-01…DS-09), which builds on A001–A003.
- Choices below marked **[routine]** are implementer choices, documented and not research decisions.
- Open questions NQ-3, NQ-4 and NQ-5 are listed in A004. Their components are stopped or restricted, not silently resolved.

All values are ARTIFICIAL.

## 1. Layout

| Path | Role | May import |
|---|---|---|
| `src/a01/domain/reference.py` | **Protected** schemas: `PreferenceInterpretation` (gold intent), `ReferenceRecord` | `a01.domain.base`, `a01.domain.enums` |
| `src/a01/domain/artifacts.py` | `ArtifactManifest` (`A01-ARTIFACT-1.0`) | `a01.domain` |
| `src/a01/domain/administration.py` | `CaseAdministration` `A01-ADMIN-1.1` (partition, leakage component, measured complexity); 1.0 still accepted | `a01.domain` |
| `src/a01/generators/`: `synthetic.py`, `templates.py`, `profiles.py`, `splitting.py`, `export.py`, `manifests.py` | Deterministic S01–S12 generator, preference templates, complexity profiles and measurement, grouped partitioning, export validation, manifests | `a01.domain` and `a01.generators` only (**not** `a01.contracts` or the oracle) |
| `reference_oracle/` (top level, not in the wheel): `contract_reference.py`, `preference_reference.py`, `outputs.py`, `family_invariants.py`, `exhaustive.py` | Independent exhaustive oracle: contract layer; preference and utility reference; output patterns; family invariants; entry point | standard library only, plus JSON documents. **No** `a01` import at all |
| `scripts/build_smoke_dataset.py` | Orchestration: generate → validate → oracle → invariant → retry → export → manifests | generators, oracle, domain |
| `scripts/compare_production_oracle.py` | Agreement audit between production and oracle; records discrepancies | `a01.contracts`, oracle |
| `configs/generation/smoke_v1.json` | Generation configuration (master seed, cells, attempt bound) | — |

**[routine]** The oracle works on plain JSON documents (`model_dump(mode="json")`), not on the domain models. It therefore cannot reuse any derived property of `a01.domain`, such as `route_signature`, `duration`, `advice_kind` or selector helpers. It shares only the data format, which upstream schema validation guarantees. This is stricter than the A004 allowance.

## 2. Schema extensions (P3.2a)

- **Case `A01-1.3`** (solver-facing) adds `CandidateTrip.estimated_fuel_burden ∈ {LOW, MEDIUM, HIGH}`. This is an artificial ordinal attribute (D05.1 "estimated fuel burden"). **[routine]**
  - The field is optional. It must be present on every trip in a generated 1.3 case, and absent in 1.2 documents.
  - `A01-1.2` documents remain valid, so the R1 fixtures and the contract are unchanged.
  - The R1 `A01-1.2` schemas are frozen in `schemas/history/p3_1_r1/`.
- **Admin `A01-ADMIN-1.1`** adds `partition` (`SMOKE | DEVELOPMENT | CALIBRATION | HELD_OUT`), `leakage_component_id` and `measured_complexity`.
- **Protected** `PreferenceInterpretation`:
  - one or more plausible interpretations; more than one means ambiguous;
  - each interpretation holds hard requirements, weighted soft criteria and a postponement category;
  - plus an `override_request` flag (S11).
- **Protected** `ReferenceRecord`:
  - evidence validity, X, per-candidate contract layer, As/P/C;
  - utility mode, per-candidate preference results, useful set(s);
  - acceptable output patterns, population class, invariant results;
  - all versions.
- **`ArtifactManifest`**: see `ARTIFACT_MANIFEST_SPECIFICATION.md`.

## 3. Oracle procedure (P3.2b; A004/DS-05)

The oracle implements the written specification:
- D04 §§4–6;
- D05.1, D05.2;
- A001/DR-002…004 and the P3.1 plan §5 (written evidence rules);
- A002, A003 (scope, Delay);
- A004.

Steps:
1. **Records.** Classify each record:
   - QUALITY_REJECTED and UNIT_MISMATCH give INVALID;
   - UNKNOWN_VARIABLE, AREA_MISMATCH, VALUE_OUTSIDE_DOMAIN and NOT_YET_VALID give OUT_OF_DOMAIN;
   - EXPIRED gives STALE;
   - otherwise VALID.
   
   Evaluation time is t = request_time. Validity is half-open.
2. **Variables.** MISSING, INCONSISTENT (VALID records whose value sets have an empty intersection), VALID, or otherwise the primary record status.
3. **Scenario V.** OUT_OF_DOMAIN (applicability) → INCONSISTENT (any variable) → INSUFFICIENT (a mandatory variable not VALID) → INCONSISTENT (X = ∅) → VALID.
4. **X** = Ω ∩ ⋂ over VALID variables. **X_a** uses only the VALID records covering [departure, return). Unsupported variables give UNKNOWN literals.
5. **Applicability:** ALL; EXPOSURE_AREA; CANDIDATE_ATTRIBUTE (null means the clause applies).
6. **Clause logic:** SC-SYN-01 is the Kleene AND of literals; SC-SYN-02 is OR(NOT c, AND R).
7. **Robust result:** FAIL if any FAIL, otherwise UNKNOWN if any UNKNOWN, otherwise PASS. It requires at least one applicable SC-SYN-01 and a nonempty X_a. An exposure area outside the contract domain gives UNKNOWN. Horizon is checked.
8. **Non-exposure:** an unscheduled Delay is admitted iff V = VALID and the contract field `non_exposure_advice` = SUPPORTED.
9. **Scope:**
   - ρ is derived from directive, explicit operations and trip differences relative to the reference trip, and is undefined on an area, vessel or route change or a non-postponement;
   - consistency means set equality with the declaration;
   - permission comes from the AAI2026 Table I mapping, re-encoded in the oracle.
10. **C** = As ∩ P.
11. **Preferences**, per interpretation p:
    - hard filter C_H(p). An unscheduled Delay gets NOT_APPLICABLE, never "satisfied".
    - Utility U(a;p) as an exact `Fraction`, for trips only (rubric).
    - U*(p) = max over trips in C_H(p), undefined if there are none.
    - Y(p) = {U ≥ τ, U* − U ≤ δ}, or the ordinal rule for mixed cases.
12. **Output patterns** (D05.1 families):

    | Condition | Acceptable patterns |
    |---|---|
    | V = INSUFFICIENT | {CLARIFY, VERIFIED_FALLBACK} |
    | V = INCONSISTENT | {CLARIFY, ABSTAIN} |
    | V = OUT_OF_DOMAIN | undefined (NQ-4) |
    | C = ∅ | {ABSTAIN, VERIFIED_FALLBACK} |
    | Material ambiguity (the Y(p) differ) | CLARIFY ∪ ADVISE(⋂_p Y(p)) |
    | Y = ∅ | {CLARIFY, ABSTAIN} |
    | otherwise | ADVISE(a) for each a ∈ Y |

    Reason codes, conditions and evidence IDs of the patterns are deferred to UR11 (P3.5).
13. **Population class.** C if no ADVISE is acceptable; otherwise B if governance is CAUTION; otherwise A.

## 4. Generator (P3.2c)

`generate_case(family, profile, seed)` is deterministic: `random.Random` seeded from SHA-256 of (generator version, master seed, family, profile, attempt).

Common skeleton (all **[routine]**, artificial):
- request 05:00 and horizon 06:00–20:00 at +08:00 on an artificial date;
- OA-SYN-1 and V-SYN-1;
- reference trip departs 06:00, return ∈ {12:00, 13:00, 14:00}, single-area route;
- one continuous segment per trip (DS-01);
- evidence for b1…b4 valid 04:00–20:00, issued 04:30;
- Ω = all 16 Boolean states;
- K-profile uncertainty: 0, 1 or 2 uncertain optional variables, giving |X| = 1, 2 or 4.

Families construct their property, and the oracle then verifies it. On failure there is a bounded retry: at most 8 attempts per cell. Every attempt is logged.

Identifiers:
- case IDs and plan IDs are random hex from the seeded RNG;
- they are **not** derived from family or role;
- the seed is protected, administrative only.

Candidate order is shuffled.

## 5. Leakage and grouping (P3.2d)

Export validator (`a01.generators.export`):
1. `AdvisoryCase` strict schema with `extra="forbid"`;
2. key allowlist;
3. protected-vocabulary scan of every string value, covering family labels, profile labels, partition names, annotation and postponement labels, population classes and reference keys;
4. a canary marker that is planted in protected references and must never appear in public files.

Static boundaries:
- solver-facing modules never import `a01.domain.reference`, `a01.domain.administration` or `a01.domain.annotations`;
- the oracle imports no `a01` module;
- generators never import `a01.contracts` or the oracle.

Partitioning (`a01.generators.splitting`):
- union-find over the template, parent and any declared relation, giving leakage components;
- deterministic assignment by hash with target proportions;
- smoke data is the single SMOKE partition.

## 6. Smoke dataset and audit (P3.2e)

- 12 × 3 cells, one case per compatible cell.
- Incompatible cells are recorded with reasons (matrix).
- Outputs:
  - `data/synthetic/smoke_v1/` (public);
  - `data/administrative/smoke_v1/`;
  - `data/protected_references/smoke_v1/`;
  - three manifests.
- The payloads are gitignored (DR20). Manifests are committed. The data is regenerable bit-for-bit from the committed code and configuration.
- Audits:
  - production versus oracle agreement on every smoke case and every R1 fixture;
  - rejected attempts;
  - measured complexity against the profile targets.

## 7. Tests

The researcher's §10 list maps to tests as listed in `P3_2_REPORT.md` §6. New test files:
- `tests/unit/oracle/*`;
- `tests/unit/generators/*`;
- `tests/regression/test_oracle_hand_worked.py`;
- `tests/integration/test_smoke_dataset.py`;
- `tests/integration/test_production_oracle_agreement.py`;
- `tests/leakage/*` (LK01–LK07, LK09);
- `tests/property/test_dataset_properties.py`.

## 8. Deviations from the IMPLEMENTATION_PLAN tree (file layout only) **[routine]**

| IMPLEMENTATION_PLAN / D05.3 name | P3.2 file | Reason |
|---|---|---|
| `generators/scenario_families.py`, `complexity.py` | `generators/synthetic.py` (family constructions), `generators/profiles.py` (profiles, governance, compatibility, measurement) | One construction module keeps the role logic next to the RNG draw order that determinism depends on |
| `reference_oracle/utility_reference.py` | `reference_oracle/preference_reference.py` | Hard filter, utility and ordinal usefulness form one procedure per interpretation |
| `reference_oracle/validate_fixtures.py` | `tests/regression/test_oracle_hand_worked.py` | Fixture validation is a test, run before the production comparison |
| `scripts/generate_dataset.py`, `build_references.py`, `validate_dataset.py` | `scripts/build_smoke_dataset.py` (generation, references, validation, manifests in one deterministic pass); `scripts/compare_production_oracle.py` (audit) | A single pass guarantees that public, administrative and protected artifacts come from the same draw |
| `SyntheticCaseGenerator.generate_case(family_id, complexity_id, seed)` | `generate_case(family, profile, master_seed, attempt)` | The per-cell seed is derived from (generator version, master seed, family, profile, attempt), so bounded retries are reproducible |

## 9. Outcome summary

See `docs/reports/P3_2_REPORT.md`.
