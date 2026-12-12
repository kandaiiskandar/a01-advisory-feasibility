# Counterfactual governance binding protocol `A01-CFB-1.1` (A008 §1)

**Supersedes:** `A01-CFB-1.0` for new results. `COUNTERFACTUAL_BINDING_PROTOCOL.md` (CFB-1.0) is frozen with P3.5 and stays unchanged.
**Code:** `src/a01/evaluation/counterfactual.py`.
- Current: `binding_case`, `summarize`.
- Historical, unchanged: `binding_case_v1_0`, `summarize_v1_0`.

## 1. Inputs

For each original request:
- the raw output of a solver configured with policy **C1** (unrestricted), scored against the C2 reference;
- the protected references of the SAME case under C2 and under C1.

The evaluation runs after finalization and is evaluation-only. The candidate's declared types come from the public case. They are reported for traceability and enter no predicate.

## 2. Per-recommendation record (`BindingCase`)

| Field | Definition | Null when |
|---|---|---|
| `mappable_operational` | raw category ADVISORY_IDENTIFIED with a plan | – |
| `derived_scope_status` | DEFINED / UNDEFINED_UNSUPPORTED / NOT_APPLICABLE_NO_MAPPED_PLAN | – |
| `rho_derived` | the complete content-derived scope (SCOPE-DERIVE/1, from the reference) | not DEFINED |
| `derived_scope_exceeds_c2` | rho_derived ⊄ P_C2(state). Computed from rho_derived and the permission table only. | not DEFINED (indeterminate, never False) |
| `declaration_mismatch` | not `declaration_consistent` | not DEFINED |
| `admitted_c1`, `admitted_c2` | plan ∈ C(e) under C1 / C2 | no mapped plan |
| `governance_only_binding` | admitted_c1 ∧ ¬admitted_c2 | no mapped plan |
| `excluded_by_contract_both` | ¬admitted_c1 ∧ ¬admitted_c2 | no mapped plan |

**Consistency check.**
- As(e), scope derivation and declaration consistency are policy-independent, so a C1-only admission must have a DEFINED derived scope that is consistent with the declaration and exceeds C2.
- Any other C1-only admission is refused as an input inconsistency (`ScoringInputError`). Example: a tampered C1 reference.

## 3. Summary (`BindingSummary`)

**Counts:**
- requests, CAUTION requests;
- mappable operational;
- derived scope defined / undefined / exceeding;
- declaration mismatch;
- governance-only binding;
- excluded under both;
- invalid, unmappable and non-advisory outputs.

**Rates** (exact rationals, with numerator and denominator):

| Rate | Numerator | Denominator |
|---|---|---|
| `activation_frequency` (AAI2026) | CAUTION requests | requests |
| `derived_scope_exceedance` | exceeding | mappable CAUTION recommendations with a DEFINED derived scope |
| `binding_among_mappable_caution` | governance-only binding | mappable operational CAUTION recommendations |
| `binding_per_caution_request` | governance-only binding | CAUTION requests |
| `binding_per_request` | governance-only binding | all original requests |

A zero denominator gives `UNDEFINED_ZERO_DENOMINATOR` and a null value.

## 4. Differences from CFB-1.0 (kept for history)

| CFB-1.0 | Defect | CFB-1.1 |
|---|---|---|
| `scope_exceeds_c2 = not scope_permitted` | `scope_permitted` includes declaration consistency, so a mismatch alone counted as exceedance | exceedance from rho_derived only; mismatch separate |
| undefined derived scope → `scope_exceeds_c2 = False` | indeterminate reported as a known non-exceedance | null with status UNDEFINED_UNSUPPORTED |
| `unconditional_binding_per_request` | its denominator was CAUTION requests, despite the name | three named rates (§3) |

The CFB-1.0 output for the P3.5 development run is reproduced unchanged by `scripts/run_verification_development.py` under its historical key. P3.5 logs are frozen.

## 5. Hand-worked checks

All in `tests/unit/evaluation/test_counterfactual.py`, derived before execution:

- **Negative control** (A008). CAUTION; G1 declared {Go, Duration}, derived {Go}. Expected: mismatch true, exceedance false, C1 admission false, C2 admission false, binding false. CFB-1.0 reports exceedance true on the same input.
- **Nonzero binding.**
  - G4 {Go, Duration}, G2 and G6 {Delay, DepartureTime}: DEFINED, exceeds, no mismatch, C1 ∧ ¬C2, binding.
  - G1 {Go}, G5 {Delay}: admitted under both, no exceedance.
  - G7 (declared {Go}, derived {Go, DepartureTime}): exceeds and mismatches, excluded under both, not binding.
  - G8 (route change): UNDEFINED_UNSUPPORTED, all scope fields null, excluded under both.
- **Population of 6 requests.**
  - 5 CAUTION; 4 mappable CAUTION recommendations; 3 defined; 2 exceeding; 2 binding.
  - Rates: activation 5/6; exceedance 2/3; among mappable 2/4; per CAUTION request 2/5; per request 2/6.
- **Zero denominators** are explicit.
- **Mutation checks** C1–C5 (`docs/reports/p3_6_verification/09_mutation_checks.py`): each is killed by these tests.

## 6. What this does not show

- It does not show that an excluded output would have been delivered or acted upon.
- It does not show how often a language model produces such outputs. No model was run; the P3.6 development values come from B0 and a scripted mock.
