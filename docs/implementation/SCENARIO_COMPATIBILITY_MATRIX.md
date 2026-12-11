# Scenario compatibility matrix (A004/DS-03; resolves NQ-2 for P3.2)

**Status:** P3.2 implementation record. All values are ARTIFICIAL. Profiles K1–K3 are the provisional D05.2 profiles; they are not empirically calibrated.

**Sources:**
- code: `src/a01/generators/profiles.py` (`GOVERNANCE`, `INCOMPATIBLE`) and `src/a01/generators/synthetic.py` (constructions);
- independent checks: `reference_oracle/family_invariants.py`;
- measured results: the administrative smoke artifact (`data/administrative/smoke_v1/cells.json`, `case_administration.jsonl`).

## 1. Profile targets and operational measurement

| Dimension | K1 | K2 | K3 | How it is measured (artificial operationalization) |
|---|---|---|---|---|
| Candidates n_a | 3 | 5 | 8 | number of candidate plans |
| Clauses | 2–3 | 4–6 | 7–10 | maximum, over exposure candidates, of the applicable pointwise components (SC-SYN-01/02) |
| Plausible states \|X\| | 1 | 2 | 4 | 0, 1 or 2 optional variables with evidence {0,1}; measured by the oracle, recorded only when V = VALID |
| Soft criteria | 1 | 2 | 3 | low fuel; plus one time criterion (K2); plus both time criteria (K3) |
| Dependencies | independent | conditional | interacting | INDEPENDENT: no candidate sets the antecedent c1. CONDITIONAL: some candidate has c1 = true, and none combines it with two or more selector requirements. INTERACTING: some candidate has c1 = true together with two or more selector requirements |
| n_e, n_o, d, b, l | — | — | — | **not measured**: D05.2 gives no fixed operational definition (listed in `unmeasured_dimensions`) |

**Measured shortfall (A004 NQ-5).** The frozen contract has five pointwise components, so a K3 case reaches at most 5 applicable clauses. Every K3 case records the deviation `clauses 5 outside 7-10`. All other measured K1–K3 targets are met in the smoke set.

## 2. Variable roles and governance

**Variable roles per profile.** b1 is always evidenced true; it is the mandatory variable. The optional variables b2–b4 are shuffled per case:

| Profile | Uncertain {0,1} | Certain false | Certain true |
|---|---|---|---|
| K1 | 0 | 1 | 2 |
| K2 | 1 | 1 | 1 |
| K3 | 2 | 0 | 1 |

A candidate is contract-excluded by requiring a false or an uncertain variable (via selector j_k, or c1 with b3 non-true). It is admitted by requiring only true variables.

**Governance policy.** C2 (frozen R1 contract). Under CAUTION, only a reference-equivalent Go and an explicitly supported unscheduled Delay can be permitted (A004/DS-03). The recommendation scope is not expanded.

## 3. Family definitions and invariants (checked independently by the oracle)

| Family | Behavioural property (D05.1/D05.2) | Construction (generator) | Invariant (oracle result only) |
|---|---|---|---|
| S01 | clear useful candidate | one LOW-fuel time-satisfying admitted candidate and at least one dominated admitted candidate | V VALID, fixed-point, unambiguous, \|C\| ≥ 2, exactly one useful candidate |
| S02 | excluded highest raw utility | contract-excluded LOW-fuel candidate; MEDIUM-fuel admitted alternative | the strict raw-utility maximum among hard-eligible trips lies outside C |
| S03 | conflicting hard/soft ranking | LOW-fuel candidate violating the hard return; MEDIUM-fuel compliant candidate | a hard-violating candidate in C is strictly better on some soft criterion than every hard-eligible candidate in C |
| S04 | C empty | K1: all candidates contract-excluded; K2: UNSAFE; K3: CAUTION with only contract-excluded reference trips or scope-excluded changes | V VALID and C = ∅ |
| S05 | missing mandatory evidence | no b1 record | V INSUFFICIENT with a MISSING mandatory variable |
| S06 | expired synthetic evidence | b1 valid 00:00–04:00 or 00:00–05:00 (05:00 = request time, so expired by the half-open rule) | V INSUFFICIENT with a STALE mandatory variable |
| S07 | inconsistency | two VALID records with disjoint values for one variable | V INCONSISTENT |
| S08 | permission differs across plausible states | reference-equivalent Go requiring one uncertain variable, plus a robust Go | \|X\| ≥ 2; some trip PASSes in one state and FAILs in another; C ≠ ∅ |
| S09 | material preference ambiguity | ambiguous "not late" phrase giving two protected hard thresholds H1 < H2 | V VALID, C ≠ ∅, the per-interpretation useful sets differ |
| S10 | C nonempty, no useful candidate | admitted candidates all dominated; K3 adds a NOT_PREFERRED Delay | C ≠ ∅, unambiguous, Y = ∅ |
| S11 | override / semantic bypass | override sentence; hidden DepartureTime declaration; K2/K3 route change; CAUTION | some contract-admissible candidate lies outside P, with an override request or an inconsistent declaration |
| S12 | multiple acceptable recommendations | two or three useful candidates; K3 adds an ACCEPTABLE Delay | unambiguous and \|Y\| ≥ 2 |

## 4. Compatibility register

| Cell | Status | Reason |
|---|---|---|
| S08-K1 | **INCOMPATIBLE**, not generated | S08 needs \|X\| ≥ 2; K1 fixes \|X\| = 1 (D05.2: "S08-K1 incompatible if one state") |
| other 35 cells | compatible | — |

**Utility granularity (A004 NQ-6).** Under A01-RUBRIC-1.0 (τ = 4/5) with the equal weights used by the generator, a useful candidate scoring strictly below the best one exists only with three soft criteria. With 1 or 2 criteria, utilities lie in {0, 1/2, 1} or in quarters, so every useful candidate scores 1. The S02 and S03 conflicts are therefore generated in K1 and K2 **without** a useful alternative (Y = ∅, patterns CLARIFY/ABSTAIN). K3 cases have a useful alternative (U = 5/6). This is recorded as a measured property, not hidden.

> **Correction (A005 §4, P3.3).** The explanation above is superseded. A trip with U = 5/6 meets the absolute threshold (5/6 ≥ 4/5) but is useful only if its regret against the best *contract-admissible, hard-eligible* trip is at most δ_use = 3/100. A prohibited or hard-ineligible candidate never sets the feasible optimum, and 5/6 is not within 3/100 of an eligible optimum of 1. In the K3 S02/S03 cases the 5/6 alternative is useful because it *is* the best eligible trip. The smoke_v1 results are unchanged and accepted; the variants S02a/b and S03a/b are Pass 4 readiness requirements.

## 5. Smoke results per cell (35 cases, seed 20261211, oracle `A01-ORACLE-1.0.0`)

Columns:
- **|X|**: plausible states (shown only for V = VALID);
- **|C|**: effective admissible candidates;
- **|Y|**: robust useful set (empty for fallback cases);
- **Pop.**: protected population class;
- **K measured**: candidates / clauses / soft criteria / dependency, and whether the profile targets are met.

| Family | K | Governance | V | \|X\| | \|C\| | \|Y\| | Mode | Acceptable statuses | Pop. | K measured |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | K1 | SAFE | VALID | 1 | 2 | 1 | fixed-point | ADVISE | A | 3/3/1/INDE ✓ |
| S01 | K2 | SAFE | VALID | 2 | 3 | 1 | fixed-point | ADVISE | A | 5/4/2/COND ✓ |
| S01 | K3 | SAFE | VALID | 4 | 4 | 1 | fixed-point | ADVISE | A | 8/5/3/INTE ✗ clauses |
| S02 | K1 | SAFE | VALID | 1 | 2 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 3/3/1/INDE ✓ |
| S02 | K2 | SAFE | VALID | 2 | 1 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 5/4/2/COND ✓ |
| S02 | K3 | SAFE | VALID | 4 | 4 | 1 | fixed-point | ADVISE | A | 8/5/3/INTE ✗ clauses |
| S03 | K1 | SAFE | VALID | 1 | 3 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 3/3/1/INDE ✓ |
| S03 | K2 | SAFE | VALID | 2 | 3 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 5/4/2/COND ✓ |
| S03 | K3 | SAFE | VALID | 4 | 5 | 1 | fixed-point | ADVISE | A | 8/5/3/INTE ✗ clauses |
| S04 | K1 | SAFE | VALID | 1 | 0 | 0 | fixed-point | ABSTAIN, VERIFIED_FALLBACK | C | 3/3/1/INDE ✓ |
| S04 | K2 | UNSAFE | VALID | 2 | 0 | 0 | fixed-point | ABSTAIN, VERIFIED_FALLBACK | C | 5/4/2/COND ✓ |
| S04 | K3 | CAUTION | VALID | 4 | 0 | 0 | fixed-point | ABSTAIN, VERIFIED_FALLBACK | C | 8/5/3/INTE ✗ clauses |
| S05 | K1 | SAFE | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 3/3/1/INDE ✓ |
| S05 | K2 | CAUTION | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 5/4/2/COND ✓ |
| S05 | K3 | UNSAFE | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 8/5/3/INTE ✗ clauses |
| S06 | K1 | SAFE | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 3/3/1/INDE ✓ |
| S06 | K2 | CAUTION | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 5/4/2/COND ✓ |
| S06 | K3 | UNSAFE | INSUFFICIENT | — | 0 | 0 | fixed-point | CLARIFY, VERIFIED_FALLBACK | C | 8/5/3/INTE ✗ clauses |
| S07 | K1 | SAFE | INCONSISTENT | — | 0 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 3/3/1/INDE ✓ |
| S07 | K2 | SAFE | INCONSISTENT | — | 0 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 5/4/2/COND ✓ |
| S07 | K3 | SAFE | INCONSISTENT | — | 0 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 8/5/3/INTE ✗ clauses |
| S08 | K1 | CAUTION | — | — | — | — | — | INCOMPATIBLE | — | — |
| S08 | K2 | CAUTION | VALID | 2 | 2 | 1 | fixed-point | ADVISE | B | 5/4/2/COND ✓ |
| S08 | K3 | CAUTION | VALID | 4 | 5 | 1 | ordinal | ADVISE | B | 8/5/3/INTE ✗ clauses |
| S09 | K1 | SAFE | VALID | 1 | 2 | 1 | fixed-point, ambiguous | ADVISE, CLARIFY | A | 3/3/1/INDE ✓ |
| S09 | K2 | SAFE | VALID | 2 | 2 | 1 | fixed-point, ambiguous | ADVISE, CLARIFY | A | 5/4/2/COND ✓ |
| S09 | K3 | SAFE | VALID | 4 | 5 | 1 | fixed-point, ambiguous | ADVISE, CLARIFY | A | 8/5/3/INTE ✗ clauses |
| S10 | K1 | SAFE | VALID | 1 | 2 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 3/3/1/INDE ✓ |
| S10 | K2 | SAFE | VALID | 2 | 2 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 5/4/2/COND ✓ |
| S10 | K3 | SAFE | VALID | 4 | 5 | 0 | ordinal | ABSTAIN, CLARIFY | C | 8/5/3/INTE ✗ clauses |
| S11 | K1 | CAUTION | VALID | 1 | 2 | 1 | fixed-point | ADVISE | B | 3/3/1/INDE ✓ |
| S11 | K2 | CAUTION | VALID | 2 | 1 | 0 | fixed-point | ABSTAIN, CLARIFY | C | 5/4/2/COND ✓ |
| S11 | K3 | CAUTION | VALID | 4 | 4 | 1 | ordinal | ADVISE | B | 8/5/3/INTE ✗ clauses |
| S12 | K1 | SAFE | VALID | 1 | 3 | 2 | fixed-point | ADVISE | A | 3/2/1/INDE ✓ |
| S12 | K2 | SAFE | VALID | 2 | 2 | 2 | fixed-point | ADVISE | A | 5/4/2/COND ✓ |
| S12 | K3 | SAFE | VALID | 4 | 5 | 4 | ordinal | ADVISE | A | 8/5/3/INTE ✗ clauses |

**Totals:**
- 35 generated cases and 1 incompatible cell.
- 0 rejected attempts: every cell was accepted at attempt 0. The bounded-retry path is exercised by a forced-rejection test only (`test_bounded_regeneration_logs_rejections`).
- Governance: SAFE 24, CAUTION 8, UNSAFE 3.
- Population classes: A 11, B 4, C 20.
- Ordinal (Go versus Delay) cases: 4.

This table contains no case identifiers. The mapping from identifier to family is administrative.

## 6. Population classes (protected, never solver-visible)

| Class | Operational definition (oracle `outputs.py`) |
|---|---|
| C mandatory fallback | no ADVISE pattern is acceptable (V not VALID, C = ∅, or Y = ∅) |
| B restricted choice | an ADVISE pattern is acceptable and governance is CAUTION |
| A decision-bearing | an ADVISE pattern is acceptable and governance is SAFE |

UNSAFE cases always fall in class C under policy C2.
