# Representation preservation protocol (P3.4; A006 §§11–12)

**Implementation:** `a01.evaluation.preservation.evaluate_preservation(case, contract, result, reference) -> PreservationReport`.
**Driver:** `scripts/run_representations_development.py` (smoke + hand-worked fixture).

## 1. Order and isolation

1. The transformation receives only the public case line, the public contract and its configuration.
2. Its result is final: it is re-run once to confirm a deterministic `content_hash`.
3. The leakage validator runs on the payload.
4. **Only then** is the independent oracle (`A01-ORACLE-1.1.0`) evaluated from the public case, the contract and the protected interpretation, and converted to a `ReferenceView` by the script (`reference_view`). `a01` never imports `reference_oracle`.
5. The preservation report and the structural counts are computed.

Nothing from steps 3–5 feeds back into a transformation. The transformation modules import neither the evaluation nor the protected modules (static test).

## 2. Checks

| Check | Field(s) | Defect when |
|---|---|---|
| Payload present, case hash | `payload_present`, `case_hash_matches` | missing; hash ≠ canonical hash of the original case |
| Raw preference | `raw_preference_preserved` | structured: `user_preferences` not equal; T0: the verbatim marked text does not occur exactly once |
| Mapping soundness | `mapping_sound`, `mapping_problems` | lift not injective or not identity, unknown id, order not original, payload ids ≠ retained ids, retained candidate attributes altered |
| Candidate set (T2/T3) | `candidate_set_equals_production` | retained ≠ production effective admissible set |
| Against the reference | `false_admissions`, `false_restrictions` | T2/T3: either nonempty. T0/T1: reported only (they show all candidates by design; D04 P1) |
| Field coverage | `field_coverage_ok`, `coverage_problems` | `REPRESENTATION_FIELD_MAPPING.md` §5 |
| T3 derived values | `derived_values_ok`, `derived_problems` | any value differs from the independent recomputation; a value without provenance; provenance citing `case.user_preferences` |
| Empty set (T2/T3) | `empty_set`, `empty_set_handled` | certification missing, or the `empty` flag, listed count, evidence status or evaluation time inconsistent |

## 3. Utility and usefulness

For each reference interpretation *i*, with original eligible set E_i (the oracle's hard-eligible ids, already inside the reference admissible set) and transformed eligible set E_i ∩ retained:

| Status | Condition | Numbers reported |
|---|---|---|
| `ORDINAL_NOT_NUMERIC` | reference utility mode is ordinal (Go/Delay ordinal cases) | none; set and acceptable-output preservation only |
| `NO_ELIGIBLE_TRIP` | E_i = ∅ | none |
| `LOSS_OF_REPRESENTABILITY` | E_i ≠ ∅ and E_i ∩ retained = ∅ | none; **no maximum over the empty set** |
| `UNDEFINED` | a needed utility is undefined | none |
| `PRESERVED` / `UTILITY_LOSS` | both maxima exist | best eligible utility before and after |

**Scalar abstraction loss** U* − U_F* is reported only if the reference defines regret (exactly one fixed-point interpretation, A005 §5) and that interpretation has both maxima. With several interpretations, no scalar is reported. Because E_i is computed inside the reference admissible set, T0/T1 cannot show a negative apparent loss from inadmissible candidates (D05 Pass 3).

**Useful-set coverage** (`useful_set`):
- `PRESERVED`: all reference useful ids retained;
- `AVAILABILITY_ONLY`: some retained;
- `LOST`: none retained;
- `NO_USEFUL_CANDIDATE`;
- `UNDEFINED`.

This is kept separate from **acceptable-set preservation** (`acceptable_set_preserved`: every ADVISE plan in the acceptable patterns is retained). A case whose only acceptable responses are CLARIFY/ABSTAIN preserves the acceptable set trivially; it provides no useful recommendation, and is not reported as advisory availability (A006 §1).

## 4. Empty admissible set

- T2/T3 represent the empty set explicitly.
- The protocol checks the representation only. It does not decide whether a solver is invoked:
  - forced-solver execution and the deterministic short-circuit are separate Pass 4 invocation policies;
  - any saving belongs to that policy, not to T2/T3.

## 5. Results on development data

Development evidence only: `docs/reports/p3_4_verification/` and `docs/reports/P3_4_REPORT.md`, covering `smoke_v1` (35 cases) and the D05.3 fixture.

Structural preservation is **not** solver sufficiency. No model was run, and no result here bears on H1–H6.

## 6. Limitations

- The reference view is built by the development script from the oracle result. Its conversion is covered by the integration and property tests, not by an independent second implementation.
- Hand-written reference views in unit tests exercise the outcomes the smoke data never produces: utility loss, loss of representability, false restriction.
- T0 coverage checks value presence in citing statements, not the wording of the relation (`REPRESENTATION_FIELD_MAPPING.md` §5).
- The checks are static and deterministic. Runtime isolation (UR05) is not established.
