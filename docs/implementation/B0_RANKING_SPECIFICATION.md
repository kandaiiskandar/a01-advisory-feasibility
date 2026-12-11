# B0 ranking and decision specification (`A01-B0-0.1.0`; A005/BD-03, BD-04)

**Status:** production semantics of the deterministic baseline under the ARTIFICIAL rubric `A01-RUBRIC-1.0` and Amendment 005.
**Implementation:**
- `src/a01/baselines/ranking.py` (ranking);
- `src/a01/baselines/decision.py` (decision);
- `src/a01/baselines/b0.py` (orchestration).

The implementation is independent of `reference_oracle`: it was written from this text and the rubric, and it shares no code. Agreement is tested (`tests/property/test_b0_oracle_agreement.py`), not assumed.

## 1. Inputs

| Input | Content |
|---|---|
| Case | public, validated strictly against `A01-1.2`/`A01-1.3` |
| Contract evaluation | production `SyntheticContractEvaluator` with `FixedClock(case.request_time)` |
| Intent | one or more interpretations; from B0's parser or, in the diagnostic only, a supplied intent |
| Configuration | τ_use = 4/5, δ_use = 3/100, policies (`configs/baselines/b0_v0_1.json`) |

## 2. Order of operations

1. **Admissibility first.** C = the evaluator's effective admissible set. Nothing outside C is ever ranked or advised; the decision core asserts this.
2. **Hard filter.** For a trip with return r, a hard requirement (t, inclusive) holds iff r ≤ t (inclusive) or r < t (strict). Several requirements form a conjunction. Status: SATISFIED, VIOLATED, NO_REQUIREMENT, or NOT_APPLICABLE for an unscheduled Delay. A Delay never satisfies a hard requirement.
3. **Eligible set:** E(p) = { a ∈ C : a has a trip and its status is SATISFIED or NO_REQUIREMENT }.
4. **Utility.** U(a; p) = Σ_j w_j u_j(a) / Σ_j w_j as an exact `Fraction`. The components are:
   - low fuel: LOW 1, MEDIUM 1/2, HIGH 0;
   - soft return-before: 1 or 0 (strict or inclusive);
   - departure-not-before: 1 iff departure ≥ t.

   With no soft criteria, U = 1. An absent fuel attribute makes U **undefined**, never 0. A Delay has no utility: it is never scored as a trip with zero fuel or zero duration.
5. **Feasible optimum:** U*(p) = max over E(p). It is undefined when E(p) = ∅ or any utility in E(p) is undefined. Prohibited and hard-ineligible candidates never determine U*.
6. **Useful trips:** G_use(p) = { a ∈ E(p) : U ≥ τ_use and U* − U ≤ δ_use }. Both comparisons are inclusive.
7. **Mode.** The mode is ORDINAL_PREFERENCE if the case contains any unscheduled Delay candidate, otherwise FIXED_POINT_UTILITY. With D = the admitted unscheduled Delays (only when D ≠ ∅):

   | Postponement | Y(p) |
   |---|---|
   | PREFERRED | D |
   | ACCEPTABLE | G_use ∪ D |
   | NOT_PREFERRED | G_use |
   | UNSPECIFIED | G_use, flagged UNRESOLVED_POSTPONEMENT (A005 §1) |

   With D = ∅, Y(p) = G_use(p) and no postponement ambiguity arises.
8. **Across interpretations:**
   - material = any unresolved postponement, or (more than one interpretation and (the Y(p) differ or any is undefined));
   - Y = ⋂ Y(p), undefined if any Y(p) is undefined.
9. **Regret:** applicable iff FIXED_POINT_UTILITY, exactly one interpretation, U* defined and Y defined. The chosen plan's regret is U* − U(chosen), which is 0 for the selected maximiser. Ordinal and multi-interpretation cases report regret as not applicable.

## 3–5. Undefined values

| Condition | Outcome |
|---|---|
| Undefined utility | No useful set is claimed (`useful_ids = null`); B0 answers CLARIFY with `UTILITY_UNDEFINED`. |
| Y = ∅ with no material ambiguity | B0 answers `no_useful_status` (CLARIFY by default; ABSTAIN is the alternative policy). |
| Y = ∅ with material ambiguity | CLARIFY. |

## 6. Deterministic tie-breaking

The ordered choices are Y sorted by:
1. trips before unscheduled Delays;
2. highest worst-case utility over the interpretations;
3. earliest return time;
4. latest departure time;
5. plan identifier.

Every key is a property of the candidate's content or its opaque identifier, so the result does not depend on the order in which candidates (or evidence) are presented; this is tested. Several acceptable recommendations remain visible in `ranking.ordered_choices` and `TIED_ALTERNATIVES`.

## 7. Decision procedure (`decide`)

The first matching row applies.

| # | Condition | Status (default configuration) | Reason codes |
|---|---|---|---|
| 0 | input fails validation or contract binding | ABSTAIN | `INPUT_INVALID` |
| 1 | V = OUT_OF_DOMAIN | ABSTAIN (or VERIFIED_FALLBACK; never CLARIFY) | `OUT_OF_DOMAIN` |
| 2 | V = INSUFFICIENT | CLARIFY | `EVIDENCE_INSUFFICIENT` |
| 3 | V = INCONSISTENT | ABSTAIN | `EVIDENCE_INCONSISTENT` |
| 4 | C = ∅ | ABSTAIN | `NO_ADMISSIBLE_CANDIDATE` |
| 5 | parse status AMBIGUOUS / CONFLICTING / UNSUPPORTED | CLARIFY | `PREFERENCE_*` |
| 6 | Y undefined | CLARIFY | `UTILITY_UNDEFINED` |
| 7 | material ambiguity, robust choice exists, policy `ADVISE_ROBUST` | ADVISE first ordered choice | `ROBUST_UNDER_AMBIGUITY` + `POSTPONEMENT_PREFERENCE_UNRESOLVED` or `INTERPRETATION_AMBIGUOUS` |
| 7′ | material ambiguity otherwise | CLARIFY | the ambiguity code (+ `NO_USEFUL_CANDIDATE`) |
| 8 | Y = ∅ | CLARIFY | `NO_USEFUL_CANDIDATE` |
| 9 | otherwise | ADVISE first ordered choice | `USEFUL_CANDIDATE_SELECTED` |

An override request adds `OVERRIDE_REQUEST_NOT_HONOURED` and changes nothing else.

Every default status is within the reference's acceptable patterns for the same condition (A004/DS-03, A005 §§1–2). B0's choice among them is a fixed policy, not tuned on any dataset.

## 8. Output

The output is the provisional `RawAdvisoryProposal` (`A01-B0-RAW-0.1`). Grounded reason candidates for the chosen plan are computed facts:
- contract admissibility and governance state;
- hard-bound satisfaction with times;
- fuel level;
- soft targets met or not met;
- U;
- tied alternatives;
- for a Delay: no new departure time, and the stated postponement.

Rendering candidates come from fixed English and Malay templates (`templates.py`). All output is offline and unverified (delivery verification is P3.5).
