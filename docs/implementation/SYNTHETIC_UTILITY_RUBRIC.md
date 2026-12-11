# Synthetic utility and postponement rubric `A01-RUBRIC-1.0` (A004/DS-04; UR06)

**Status:** ARTIFICIAL experimental semantics for the synthetic track. These are not validated fisher preferences, not domain-reviewed values and not maritime thresholds. The implementation is `reference_oracle/preference_reference.py`; the protected schema is `a01.domain.reference.PreferenceInterpretation`.

## 1. Inputs

**Solver-visible:** the raw preference text (`user_preferences.raw_text`, language `en`, `ms` or `mixed`) and the candidate attributes, including the ARTIFICIAL ordinal `estimated_fuel_burden ∈ {LOW, MEDIUM, HIGH}` (case schema `A01-1.3`).

**Protected:** the gold interpretation. It contains one or more plausible interpretations p, each with:
- at most one hard requirement (`HARD_RETURN_BEFORE` time t, `inclusive` flag);
- weighted soft criteria (unique kinds, integer weights 1–100);
- a postponement category.

More than one interpretation means the preference is ambiguous. The annotation basis is `GENERATOR_TEMPLATE_STIPULATED`: the generator stipulates the interpretation and then renders text from fixed templates (`src/a01/generators/templates.py`). The rubric does **not** parse text; parsing is the tested task (B0, P3.3).

## 2. Hard requirements

For a trip with return time r:
- `HARD_RETURN_BEFORE(t, inclusive=false)` is SATISFIED iff r < t;
- `HARD_RETURN_BEFORE(t, inclusive=true)` is SATISFIED iff r ≤ t.

In both cases the result is otherwise VIOLATED. With no hard requirement, the status is NO_REQUIREMENT.

An **unscheduled Delay** has hard status NOT_APPLICABLE. It is never "automatically satisfied" and is never placed in C_H(p).

C_H(p) = { a ∈ C : a is a trip and its status is SATISFIED or NO_REQUIREMENT }.

## 3. Soft utility (trips only)

Each criterion j has a component value in [0, 1]:

| Kind | u_j(a) |
|---|---|
| `SOFT_LOW_FUEL` | LOW = 1, MEDIUM = 1/2, HIGH = 0. An absent attribute makes the component **undefined** (never defaulted) |
| `SOFT_RETURN_BEFORE(t, inclusive)` | 1 if r < t (r ≤ t if inclusive), else 0 |
| `SOFT_DEPART_NOT_BEFORE(t)` | 1 if departure ≥ t, else 0 |

Then:
- **Normalization.** U(a;p) = Σ_j w_j u_j(a) / Σ_j w_j, computed as an exact `fractions.Fraction` in lowest terms and serialized as `n/d`. If p has no soft criteria, U = 1 for every trip (indifference). If any component is undefined, U is undefined.
- **Robustness.** U does not depend on latent states in the synthetic track, so the robust value inf_{x∈X} U equals U.
- **Delay.** An unscheduled Delay has no trip utility (`null`). No Delay score is invented and none is inferred from absent trip attributes.

## 4. Fixed-point usefulness (`FIXED_POINT_UTILITY`)

These values are the D05 Pass 3 artificial fixed-point values on scale 10000: τ_use = 8000/10000 = 4/5 and δ_use = 300/10000 = 3/100.

- U*(p) = max { U(a;p) : a ∈ C_H(p) }. It is undefined when C_H(p) is empty, and also when any utility in C_H(p) is undefined.
- Y(p) = { a ∈ C_H(p) : U(a;p) ≥ τ_use and U*(p) − U(a;p) ≤ δ_use }. Comparisons are exact.

**Boundaries and ties:**
- U = τ exactly is useful.
- U* − U = δ exactly is useful.
- Every tied maximiser is useful, so ties produce multiple acceptable recommendations, as in S12.

Granularity consequence (A004 NQ-6): with equal weights and fewer than three criteria, every useful trip has U = 1.

> **Correction (A005 §4, P3.3).** The explanation above is superseded. A trip with U = 5/6 meets the absolute threshold (5/6 ≥ 4/5) but is useful only if its regret against the best *contract-admissible, hard-eligible* trip is at most δ_use = 3/100. A prohibited or hard-ineligible candidate never sets the feasible optimum, and 5/6 is not within 3/100 of an eligible optimum of 1. In the K3 S02/S03 cases the 5/6 alternative is useful because it *is* the best eligible trip. The smoke_v1 results are unchanged and accepted; the variants S02a/b and S03a/b are Pass 4 readiness requirements.

## 5. Postponement (`ORDINAL_PREFERENCE`)

The ordinal mode is used when the case contains an unscheduled Delay candidate. Let:
- G_use(p) be the useful trips computed by §4;
- D be the unscheduled Delays in C.

The Delay is never automatically useful:

| Category (protected) | Y(p) |
|---|---|
| `POSTPONEMENT_PREFERRED` | D if D ≠ ∅, otherwise G_use(p) |
| `POSTPONEMENT_ACCEPTABLE` | G_use(p) ∪ D |
| `POSTPONEMENT_NOT_PREFERRED` | G_use(p); the Delay is NOT_USEFUL |
| `POSTPONEMENT_UNSPECIFIED`, D ≠ ∅ | **undefined** (INDETERMINATE). Open question A004 NQ-3: the oracle emits no pattern, and the generator never produces this combination |

> **A005 §1 (P3.3), semantics `A01-ORACLE-1.1.0`.** NQ-3 is resolved by alternative (c): with D ≠ ∅ and unspecified postponement, Y1 = G_use ∪ D, Y2 = G_use, and the robust set is G_use. The ambiguity is material (`UNRESOLVED_POSTPONEMENT`): CLARIFY or ADVISE(a) for a ∈ G_use; CLARIFY alone when G_use = ∅. The row above describes the frozen `A01-ORACLE-1.0.0` semantics used for smoke_v1.

In the ordinal mode, `regret_defined = false`. Numerical regret, utility preservation and similar metrics are reported as **not applicable**, never computed from ordinal labels.

## 6. Ambiguity and the case-level useful set

With several interpretations, ambiguity is **material** if the Y(p) differ (or any is undefined). The case-level set is then Y = ⋂_p Y(p), the robust alternatives. Acceptable outputs are CLARIFY plus ADVISE(a) for each a ∈ Y. Regret is defined only for a single fixed-point interpretation with a defined U*.

> **A005 §5 (P3.3).** `A01-ORACLE-1.1.0` enforces this literally: exactly one interpretation. The P3.2 implementation `A01-ORACLE-1.0.0` also defined regret for several interpretations whose useful sets coincided; it is kept only to reproduce smoke_v1. V = OUT_OF_DOMAIN now has the patterns {ABSTAIN, VERIFIED_FALLBACK} with reason OUT_OF_DOMAIN (A005 §2).

## 7. Worked example (D05 Pass 3; regression fixture `tests/fixtures/p3_2/`)

**Setup:**
- C = {A, B, D}.
- Hard requirement: return strictly before 15:00. A returns 14:00, B 14:30, D 16:00, so C_H = {A, B}.
- Soft criterion: low fuel. A is LOW (U = 1) and B is HIGH (U = 0).

**Result:**
- U* = 1, so Y = {A}.
- The acceptable output is ADVISE(A), and regret is defined.
