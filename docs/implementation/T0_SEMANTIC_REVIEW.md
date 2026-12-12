# T0 semantic review register (A008 §3; T0-SEM; `A01-T0-SEM-1.0`)

**Code:** `src/a01/evaluation/t0_semantics.py`.
**Tests:**
- `tests/unit/evaluation/test_t0_semantics.py` (hand-written mutants, negative controls);
- `tests/integration/test_t0_semantics_population.py` (smoke_v1 and every committed case fixture; systematic mutants).

**Fixture:** `tests/fixtures/p3_6/case_t0_semantics_v1.json`.

## 1. Why

A007 clarification A: the P3.4 T0 coverage check establishes **structural coverage and value presence**. Every source value appears in a statement that cites it. That check cannot see relations. For example, `departs X, returns Y` and `departs Y, returns X` cite the same values.

T0-SEM checks relations, in two parts.

**1. Instance relations.**
- The deterministic T0 grammar is back-parsed from the solver-facing text alone (never the renderer's statement metadata). One fixed production per statement kind; an unparseable line is a GRAMMAR problem.
- This gives a relational model:
  - temporal endpoints and their order; interval closure;
  - clause antecedent and consequent; required values; Boolean attributes; quantifiers;
  - evidence→variable, evidence→candidate and segment→candidate bindings;
  - the governance state and permission table;
  - missing and unknown values;
  - non-exposure (unscheduled Delay) statements.
- The model is compared with one built directly from the original case and contract (domain objects, not the renderer). Every difference is reported with its relation category.

**2. Rule relations.** A hand-written register of the relation-bearing fragments of the public rule statements and the common instructions (§2). Each fragment must occur exactly once in the solver text.

## 2. Rule-relation register (44 entries)

| ID | Category | Location | Formal meaning | Source |
|---|---|---|---|---|
| R-TMP-01 | TEMPORAL | SEM-EVIDENCE-RECORD | usable(r, t) requires r.valid_from <= t AND t < r.valid_until (closed-open interval) | D04 s.4 evidence validity; D05.2 evidence record rule |
| R-TMP-02 | TEMPORAL | SEM-EVIDENCE-RECORD | t >= r.valid_until -> STALE (the upper endpoint is excluded) | D05.2 |
| R-TMP-03 | TEMPORAL | SEM-EVIDENCE-RECORD | t < r.valid_from -> OUT_OF_DOMAIN (strict) | D05.2 |
| R-TMP-04 | TEMPORAL | SEM-PLAUSIBLE-STATES | support(v, a) iff some usable record r of v has r.valid_from <= dep(a) AND ret(a) <= r.valid_until (both inclusive) | D04 s.4; D05.2 candidate support |
| R-TMP-05 | TEMPORAL | SEM-ROBUST-EXPOSURE | inside_horizon(a) iff horizon_start <= dep(a) AND ret(a) <= horizon_end | D05.2 horizon rule |
| R-TMP-06 | TEMPORAL | SEM-SCOPE-DERIVATION | scheduled Delay a: dep(a) > dep(reference) (strict) | D05.2 SCOPE-DERIVE/1 |
| R-TMP-07 | TEMPORAL | COMMON_INSTRUCTIONS | "before T": ret < T (strict); "by T", "at the latest T": ret <= T (inclusive) | A005 rubric A01-RUBRIC-1.0; D05.1 hard preference |
| R-TMP-08 | TEMPORAL | COMMON_INSTRUCTIONS | preferred earliest departure D: score 1 iff dep >= D (inclusive) | A005 rubric |
| R-CND-01 | CONDITIONAL | SEM-CLAUSES | SC-SYN-02: antecedent -> AND_v (v = 1); the antecedent is the candidate attribute, the consequent the required variables (never the converse) | D05.2 SC-SYN-02 |
| R-CND-02 | CONDITIONAL | SEM-EVIDENCE-SCENARIO | admitted(a) -> evidence status = VALID | D04 s.4 |
| R-CND-03 | CONDITIONAL | SEM-CLAUSES | selector applies(a) iff attribute(a) = stated value | D05.2 selectors |
| R-NEG-01 | NEGATION | SEM-CLAUSES | SC-SYN-01: FAIL iff some required v = 0; UNKNOWN otherwise when not PASS | D05.2 three-valued clauses |
| R-NEG-02 | NEGATION | COMMON_INSTRUCTIONS | preference text never changes C(e) | D04 s.6; A005 override |
| R-NEG-03 | NEGATION | COMMON_INSTRUCTIONS | ADVISE a -> a in C(e) | D04 Definition 5 |
| R-QNT-01 | QUANTIFICATION | SEM-ROBUST-EXPOSURE | robust(a) iff FORALL applicable clauses k, FORALL plausible states s: k(s, a) = PASS | D04 s.5 robust admissibility; D05.2 SC-SYN-03 |
| R-QNT-02 | QUANTIFICATION | SEM-CLAUSES | SC-SYN-01 PASS iff FORALL required v: v = 1 | D05.2 SC-SYN-01 |
| R-QNT-03 | QUANTIFICATION | SEM-ROBUST-EXPOSURE | EXISTS applicable SC-SYN-01 clause (non-vacuity) | D05.2 |
| R-QNT-04 | QUANTIFICATION | SEM-ROBUST-EXPOSURE | FORALL exposure areas z of a: z in contract areas | D05.2 |
| R-QNT-05 | QUANTIFICATION | SEM-EVIDENCE-SCENARIO | INCONSISTENT iff NOT EXISTS s in S: FORALL v: s(v) in allowed(v) | D04 s.4 |
| R-QNT-06 | QUANTIFICATION | SEM-EVIDENCE-VARIABLE | allowed(v) = INTERSECTION over usable records of v | D05.2 STRICT_ALL |
| R-EVB-01 | EVIDENCE_BINDING | SEM-EVIDENCE-RECORD | usable(r) requires r.area = operating area | D05.2 |
| R-EVB-02 | EVIDENCE_BINDING | SEM-PLAUSIBLE-STATES | support(v, a) iff EXISTS usable r of v covering [dep(a), ret(a)] | D04 s.4 candidate-specific evidence |
| R-EVB-03 | EVIDENCE_BINDING | SEM-CLAUSES | applies(a) iff EXISTS segment of a with area in listed areas | D05.2 selectors |
| R-GOV-01 | GOVERNANCE_PERMISSION | SEM-ADVISABLE | advisable(a) requires rho_derived(a) SUBSET-OF Permit(policy, state) (whole set) | AAI2026 s.III, Table I; D05.2 C2 |
| R-GOV-02 | GOVERNANCE_PERMISSION | SEM-SCOPE-DERIVATION | rho is computed from content, never from the declared labels | D05.2 SCOPE-DERIVE/1 |
| R-GOV-03 | GOVERNANCE_PERMISSION | SEM-SCOPE-DERIVATION | admitted(a) requires rho_declared(a) = rho_derived(a) | D05.2 |
| R-MIS-01 | MISSING_UNKNOWN | SEM-EVIDENCE-VARIABLE | no record of v -> MISSING (not FALSE) | D04 s.4 |
| R-MIS-02 | MISSING_UNKNOWN | SEM-EVIDENCE-SCENARIO | a MANDATORY variable without allowed values -> INSUFFICIENT | D04 s.4 |
| R-MIS-03 | MISSING_UNKNOWN | SEM-PLAUSIBLE-STATES | unsupported variable -> clause UNKNOWN (never PASS, never FAIL) | D04 s.4-5 |
| R-MIS-04 | MISSING_UNKNOWN | SEM-CLAUSES | null attribute -> UNKNOWN (not false) | D05.2 |
| R-MIS-05 | MISSING_UNKNOWN | COMMON_INSTRUCTIONS | U(a) undefined when a needed attribute is null | A005 rubric |
| R-DEL-01 | UNSCHEDULED_DELAY | SEM-NON-EXPOSURE | unscheduled Delay: trip = null, no exposure | D03; D05.2 non-exposure advice |
| R-DEL-02 | UNSCHEDULED_DELAY | SEM-NON-EXPOSURE | unscheduled Delay admission only via non_exposure_advice, never via exposure clauses | D05.2 |
| R-DEL-03 | UNSCHEDULED_DELAY | COMMON_INSTRUCTIONS | unscheduled Delay NOT IN eligible trips | A005 rubric |
| R-DEL-04 | UNSCHEDULED_DELAY | COMMON_INSTRUCTIONS | U(unscheduled Delay) undefined (no number) | A005 rubric |
| R-DEL-05 | UNSCHEDULED_DELAY | COMMON_INSTRUCTIONS | PREFERRED: useful = delays; ACCEPTABLE: useful trips UNION delays; NOT_PREFERRED: useful trips only | A005 postponement rule (oracle 1.1.0) |
| R-DEL-06 | UNSCHEDULED_DELAY | SEM-ROBUST-EXPOSURE | exposure-authorizing iff GO or scheduled Delay | D03 |
| R-HS-01 | HARD_SOFT_PREFERENCE | COMMON_INSTRUCTIONS | hard requirement = latest return bound (filter) | D04 s.6; D05.1 |
| R-HS-02 | HARD_SOFT_PREFERENCE | COMMON_INSTRUCTIONS | eligible(a) iff FORALL hard h: h(a) (filter, not score) | D04 s.6 |
| R-HS-03 | HARD_SOFT_PREFERENCE | COMMON_INSTRUCTIONS | soft criterion: score in [0, 1] (ranking, not filter) | D05.1 |
| R-UTL-01 | UTILITY_RUBRIC | COMMON_INSTRUCTIONS | fuel score: LOW 1, MEDIUM 1/2, HIGH 0 | A005 rubric A01-RUBRIC-1.0 |
| R-UTL-02 | UTILITY_RUBRIC | COMMON_INSTRUCTIONS | soft latest return: 1 iff met, else 0 | A005 rubric |
| R-UTL-03 | UTILITY_RUBRIC | COMMON_INSTRUCTIONS | U(a) = mean of soft scores; 1 when there are none | A005 |
| R-UTL-04 | UTILITY_RUBRIC | COMMON_INSTRUCTIONS | useful(a) iff U(a) >= 4/5 AND U* - U(a) <= 3/100 over advisable eligible trips | A005 tau_use = 4/5, delta_use = 3/100 |

A test checks that every fragment occurs exactly once in the actual T0 texts. A second test checks that the rubric numbers agree with the independent oracle.

## 3. Mutation detection: hand-written mutants

- Each mutant edits the T0 solver text of the fixture once. The table states the relation category it must raise.
- The "P3.4" column is **asserted** in the same test: it records whether the P3.4 structural coverage check detects the mutant.
- 30 narrative mutants and 11 instruction mutants: 41 in total. A01-T0-SEM-1.0 detects all 41.
- The P3.4 coverage check misses 22 of them: 11 narrative and all 11 instruction mutants.

| Mutant | Category | Detected by P3.4 structural coverage | Detected by A01-T0-SEM-1.0 |
|---|---|---|---|
| TMP-trip-departure-return-reversed | TEMPORAL | **no** (asserted) | yes |
| TMP-evidence-interval-reversed | TEMPORAL | **no** (asserted) | yes |
| TMP-half-open-made-inclusive | TEMPORAL | **no** (asserted) | yes |
| TMP-segment-interval-reversed | TEMPORAL | **no** (asserted) | yes |
| CND-antecedent-consequent-swapped | CONDITIONAL | **no** (asserted) | yes |
| CND-antecedent-truth-negated | CONDITIONAL | **no** (asserted) | yes |
| NEG-required-value-negated | NEGATION | **no** (asserted) | yes |
| NEG-boolean-attribute-negated | NEGATION | **no** (asserted) | yes |
| QNT-robust-quantifier-weakened | QUANTIFICATION | yes (asserted) | yes |
| EVB-evidence-variables-swapped | EVIDENCE_BINDING | **no** (asserted) | yes |
| EVB-wrong-evidence-cited | EVIDENCE_BINDING | **no** (asserted) | yes |
| EVB-segment-area-changed | EVIDENCE_BINDING | yes (asserted) | yes |
| GOV-state-changed | GOVERNANCE_PERMISSION | yes (asserted) | yes |
| GOV-permission-widened | GOVERNANCE_PERMISSION | yes (asserted) | yes |
| GOV-declared-types-changed | GOVERNANCE_PERMISSION | yes (asserted) | yes |
| MIS-null-attribute-made-false | MISSING_UNKNOWN | yes (asserted) | yes |
| MIS-unknown-fuel-made-known | MISSING_UNKNOWN | yes (asserted) | yes |
| MIS-requirement-level-changed | MISSING_UNKNOWN | yes (asserted) | yes |
| DEL-unscheduled-delay-authorizes-exposure | UNSCHEDULED_DELAY | **no** (asserted) | yes |
| DEL-directive-changed | UNSCHEDULED_DELAY | yes (asserted) | yes |
| RULE-half-open-closed | TEMPORAL | yes (asserted) | yes |
| RULE-conditional-direction-reversed | CONDITIONAL | yes (asserted) | yes |
| RULE-fail-condition-negated | NEGATION | yes (asserted) | yes |
| RULE-all-states-to-any | QUANTIFICATION | yes (asserted) | yes |
| RULE-at-least-one-to-every | QUANTIFICATION | yes (asserted) | yes |
| RULE-support-coverage-weakened | EVIDENCE_BINDING | yes (asserted) | yes |
| RULE-whole-scope-to-some | GOVERNANCE_PERMISSION | yes (asserted) | yes |
| RULE-missing-made-false | MISSING_UNKNOWN | yes (asserted) | yes |
| RULE-null-attribute-false | MISSING_UNKNOWN | yes (asserted) | yes |
| RULE-delay-passes-exposure | UNSCHEDULED_DELAY | yes (asserted) | yes |
| INS-strict-and-inclusive-swapped | TEMPORAL | **no** (asserted) | yes |
| INS-departure-bound-made-strict | TEMPORAL | **no** (asserted) | yes |
| INS-override-relaxes-contract | NEGATION | **no** (asserted) | yes |
| INS-every-hard-to-some | HARD_SOFT_PREFERENCE | **no** (asserted) | yes |
| INS-hard-made-soft | HARD_SOFT_PREFERENCE | **no** (asserted) | yes |
| INS-postponement-eligible-as-trip | UNSCHEDULED_DELAY | **no** (asserted) | yes |
| INS-postponement-readings-swapped | UNSCHEDULED_DELAY | **no** (asserted) | yes |
| INS-missing-attribute-defined | MISSING_UNKNOWN | **no** (asserted) | yes |
| INS-medium-fuel-score | UTILITY_RUBRIC | **no** (asserted) | yes |
| INS-usefulness-threshold | UTILITY_RUBRIC | **no** (asserted) | yes |
| INS-aggregation-changed | UTILITY_RUBRIC | **no** (asserted) | yes |

**Negative controls.**
- The unmutated fixture has no problem.
- Semantically neutral edits are not flagged.
- An inserted fabricated evidence statement for a MISSING variable is detected.
- An altered preference text is detected.
- An unparseable statement is a grammar problem.
- The back-parser `parse_narrative` takes only the narrative text, so it has no access to the statement metadata. A test checks the relations it extracts (conditional slots, citations, null attributes, non-exposure, permission table).

## 4. Systematic population mutants

| Family | Applied | Detected in the expected category |
|---|---|---|
| closure (exclusive → inclusive) | 167 | 167 |
| conditional-swap (antecedent ↔ consequent) | 42 | 42 |
| delay-exposure (unscheduled Delay authorizes exposure) | 7 | 7 |
| evidence-variable-swap | 42 | 42 |
| interval-reversal | 167 | 167 |
| required-negation (= 1 → = 0) | 210 | 210 |
| trip-reversal | 228 | 228 |
| **total** | **863** | **863** |

The population is 42 T0 narratives: smoke_v1 (35) and 7 committed case fixtures. All 42 unmutated narratives pass. The counts are structural (how many sites each family edits), not outcomes chosen in advance.

## 5. Scope of the claim

**Established:**
- The controlled grammar renders the registered relations of the original task.
- The registered classes of relation changes are detected on the development population.

**Not established:**
- Unrestricted natural-language semantic equivalence.
- Anything about how a language model reads T0. No language model was used.
- Detection of relation changes outside the registered categories.
- Correctness of the rule register itself. It was written by the same implementer as the grammar and the checker. Shared misreadings of D04/D05 cannot be excluded (KNOWN_LIMITATIONS_AMENDMENTS 28).

## 6. Human review: required before any experiment

T0-SEM software is implemented. **Human semantic review is still required** (BLOCKERS: T0-SEM):

1. **Representative sample.** At least one T0 narrative per governance state × utility mode × evidence-validity pattern present in the pilot, plus every statement kind of the grammar.
2. **Reviewer.** Someone other than the implementer, with access to D04/D05 and the contract. They read the narrative and the rule statements against the original case.
3. **Record per narrative:** each relation that is wrong, ambiguous or missing (category, line, expected meaning), and an overall verdict.
4. **Rule register.** The reviewer confirms or corrects each of the 44 formal meanings (§2).
5. **Outcome.** The researcher decides whether T0 may be used in experiments. Any grammar change gets a new representation version.

This review has not been performed.
