# P4.1 consolidated findings register (D05 Pass 4.1 source audit)

**Status:** this is a source audit of the 28 consolidated findings from the AI-assisted technical pre-review (P4.1-A to P4.1-D). It is **not** human or independent review. Every human-review item stays NOT_REVIEWED. No production code, frozen artifact, dataset or schema was changed.

**Baseline:** accepted commit `2846309`, documentation checkpoint `bebec6a`. Methods and the list of checks are in `P4_1_SOURCE_AUDIT_REPORT.md`.

**Classifications:**
- **CD** CONFIRMED_DEFECT
- **DI** DOCUMENTATION_INCONSISTENCY
- **AC** ALREADY_CORRECT
- **RD** RESEARCHER_DECISION_REQUIRED
- **HR** HUMAN_REVIEW_REQUIRED
- **DP** DEFERRED_TO_EXPERIMENTAL_PROTOCOL

"Review register" means `docs/implementation/T0_SEMANTIC_REVIEW.md`, which `docs/review/HUMAN_REVIEW_PACKET.md` reproduces. "Public text" means the solver-facing statements in `src/a01/representations/semantics.py` (`A01-REPR-SEMANTICS-0.1`) and `src/a01/representations/instructions.py` (`A01-SOLVER-INSTR-0.1`).

## Classification summary

| ID | Work item | Classification | One-line result |
|---|---|---|---|
| P41-01 | C01 | AC, DI | Non-vacuity is enforced in the code and in the public text; only the review-register line R-QNT-01 is abbreviated |
| P41-02 | C01 | AC, DI | Full precedence is implemented identically and stated publicly; R-QNT-05 is an abbreviation |
| P41-03 | C01 | DI, AC | R-MIS-03 contradicts approved A003 rules 4–5; production and oracle implement the approved semantics |
| P41-04 | C01 | DI, RD, HR | The public postponement text diverges from oracle 1.1.0 and B0 when no Delay is advisable; R-DEL-05 is incomplete |
| P41-05 | C03 | RD, DP | The field is the declared language of the preference text and is used only to choose the rendering language; the fixture mismatch is undocumented |
| P41-06 | C03 | DI, HR | The EVIDENCE_STALE meaning and EN/MS wording mention "not yet valid", which the predicate excludes |
| P41-07 | C03 | HR | 7 Malay strings identified for human review; no change made |
| P41-08 | C02 | DI, AC | MET07's denominator is determinate-usefulness requests, with exclusions counted; "Unconditional" is misleading |
| P41-09 | C02 | AC, DP | MET13b already documents by-design T0/T1 exposure; results must be stratified by representation |
| P41-10 | C01 | **CD**, RD, HR | The public SEM-PLAUSIBLE-STATES wording misstates the approved clause semantics (public instruction text defect) |
| P41-11 | C04 | HR, RD, DP | Complete prompts exported; reason codes are given to the solver as names only |
| P41-12 | C05 | DP | Population-wide preservation and leakage audit belong to dataset preparation |
| P41-13 | C03 | AC, RD | INPUT_INVALID is unverifiable after validation by design, but it is still offered to the solver |
| P41-14 | C03 | AC, HR | The predicate is a factual comparison over C(e) and is documented as not a preference claim; the code name needs review |
| P41-15 | C03 | AC, RD | CLARIFY is a generic status; dialogue usefulness is not measured |
| P41-16 | C03 | AC, HR | RETURN_TIME is a derived consequence of Duration; return = departure + duration holds in all 6 timed examples |
| P41-17 | C03 | AC, HR | Non-advisory texts carry no operational directive in EN or MS (UNSAFE examples generated) |
| P41-18 | C03 | AC (evidence completed), HR | 20 template-language combinations delivered through the frozen pipeline |
| P41-19 | C05 | **CD**, RD, DP | MET05S would count external short-circuit deliveries as solver-attributable |
| P41-20 | C05 | DP | MET06T/N share the useful-exists denominator as designed; opportunity-specific rates are deferred |
| P41-21 | C02 | **CD** (MET10 population), AC, DP | Regret statuses are correct; MET10 includes ORDINAL-mode requests contrary to its register population |
| P41-22 | C02 | AC | Zero denominators give `UNDEFINED_ZERO_DENOMINATOR` and a null value, never 0 |
| P41-23 | C02 | AC, DP | Invalid and unmappable outputs are MET19, not violations, and stay in every request denominator |
| P41-24 | C05 | AC, DP | The simulated delivery time defaults to the fixed request time; the protocol freeze is deferred to P4.4 |
| P41-25 | C02 | DI, AC | The CAUTION-restricted summary is correct; the per-case field name and the CFB-1.0 prose are misleading |
| P41-26 | C05 | DP | The current CFB evaluates the mapped plan of the configured policy's proposal; a C1-generation protocol is deferred |
| P41-27 | C05 | DP (instrumentation largely present) | RES01/02/10–14/20–22/30–33 already separate failures, cold and warm starts, and memory kinds |
| P41-28 | C05 | DP, RD | Objective, feasibility thresholds and Pareto procedure are for P4.4/P4.5 |

Totals: 3 findings contain a **confirmed defect** (P41-10, P41-19, P41-21/MET10). None of them changes a frozen result or any scientific result, because no scientific result exists yet. 8 findings involve a documentation inconsistency. Nothing is claimed resolved.

---

## C01 — Formal semantics

### P41-01 — Nonempty plausible states and vacuous truth
- **Authoritative source:**
  - D04 §4–5;
  - A001/DR-003 `SC-SYN-COMPOSE/2` steps 2–3;
  - A003 P-05 (amended: presence guard for exposure-authorizing candidates);
  - CT06 (no vacuous conjunction).
- **Actual behaviour:**
  - *Scenario level:* an empty plausible-state set gives INCONSISTENT (`src/a01/contracts/validity.py:4-6`; oracle `reference_oracle/contract_reference.py:178-184`). Only VALID evidence admits anything.
  - *Candidate level:* production `robust_conjunction` returns UNKNOWN for an empty collection (`admissibility.py:87-91`), and `kleene_and` raises on empty input (`:67-71`). The oracle returns UNKNOWN when `not candidate_states` (`contract_reference.py:332`), and its `k_and` raises on empty input.
  - *Empty applicable base-clause set:* this is handled separately. Production `_exposure_contract` adds `NO_APPLICABLE_MANDATORY_CLAUSE` and returns UNKNOWN (`admissibility.py:315-317`); the oracle does the same (`:332`).
  - *Public text:* SEM-EVIDENCE-SCENARIO ("INCONSISTENT if no state … agrees"; "No candidate can be admitted unless the evidence status is VALID") and SEM-ROBUST-EXPOSURE ("at least one SC-SYN-01 clause applies").
  - *Derived argument:* a candidate's supported constraints come from a subset of the usable records. With VALID evidence, the candidate state set is therefore a superset of the nonempty scenario set. The candidate-level guard is defence in depth.
- **Classification:** AC (production, oracle, public text); DI (the review-register line R-QNT-01 omits the nonempty-state condition; R-QNT-03 covers only clause non-vacuity).
- **Evidence:**
  - code locations above;
  - the existing targeted tests (`-k "vacuous or empty_conjunction or rule…"`) passed (177 passed with the C01 selection);
  - the production–oracle audit, 41 cases, 0 discrepancies (accepted P3.7 evidence; not rerun).
- **Proposed correction:** in a versioned review register, R-QNT-01 should read: robust(a) iff evidence VALID (hence S ≠ ∅), ∃ applicable SC-SYN-01 clause, and ∀ applicable k, ∀ s ∈ S(a): k(s,a) = PASS; with S(a) = ∅ or no applicable k giving UNKNOWN. No code change.
- **Required approval:** researcher (register wording).
- **Remaining limitation:** the superset argument is derived from code, not separately property-tested.

### P41-02 — Evidence inconsistency and status precedence
- **Authoritative source:** D04 §4; A001 P-01/P-02 (DR29, DR29-A1); `STRICT_ALL_EVIDENCE_CONSISTENCY`.
- **Actual behaviour:**
  - Record level: INVALID > OUT_OF_DOMAIN (including NOT_YET_VALID, P-02) > STALE > VALID.
  - Scenario level: OUT_OF_DOMAIN (applicability domain) > INCONSISTENT (any variable) > INSUFFICIENT (MANDATORY variable without allowed values) > INCONSISTENT (no agreeing state) > VALID.
  - Production `validity.py:4-6,162-193` and oracle `contract_reference.py:49,123,178-184` follow the same order. The public SEM-EVIDENCE-RECORD and SEM-EVIDENCE-SCENARIO state the complete order.
- **Classification:** AC; DI (R-QNT-05 states only the last INCONSISTENT condition, as an unqualified "iff").
- **Evidence:** code and public text cited; production–oracle audit (P3.7, accepted).
- **Proposed correction:** R-QNT-05 should say "INCONSISTENT(empty state set) applies only after OUT_OF_DOMAIN, variable INCONSISTENT and INSUFFICIENT are excluded", with a reference to SEM-EVIDENCE-SCENARIO. No code change.
- **Required approval:** researcher (register wording).
- **Remaining limitation:** none beyond human review of the register.

### P41-03 — Unsupported operands versus complete clause outcomes
- **Authoritative source:**
  - A003 "Revised unsupported-variable requirements", rules 1–6;
  - A003 P-06 (strong Kleene, sound but not complete);
  - P-05 presence guard;
  - P-07 with the OD-4 selector.
- **Actual behaviour:**
  - An unsupported *literal* is UNKNOWN and is never filled from latent states (production `_literal`, `admissibility.py:112-117`; oracle `_literal`, `contract_reference.py:290-293`).
  - The *clause* is then evaluated with strong Kleene logic:
    - SC-SYN-01 = AND over literals, so a definite 0 on another literal gives FAIL;
    - SC-SYN-02 = (¬antecedent) ∨ body, so a false antecedent gives PASS regardless of an unsupported consequent (rule 4), and an unknown antecedent with a true body gives PASS (rule 5).
  - A null condition attribute gives an UNKNOWN antecedent (`_attribute_truth`; oracle `:302-303`).
  - A null *selector* attribute fails closed: the clause applies (`selector_applies`, `admissibility.py:99-108`; oracle `_applies`, `:265-273`).
  - SC-SYN-01 and SC-SYN-02 are evaluated separately, and the P-05 guard requires at least one applicable SC-SYN-01.
- **Classification:** DI (R-MIS-03 "unsupported variable → clause UNKNOWN (never PASS, never FAIL)" contradicts approved rules 4–5 and FAIL dominance); AC (production and oracle).
- **Evidence:**
  - `test_rule1_*` … `test_rule6_*` and `test_strong_kleene_is_sound_but_not_complete` passed in the targeted run;
  - a smoke_v1 check (scratch script): **0** clause evaluations read an unsupported variable across all smoke_v1 cases, so no existing development result depends on the wording.
- **Proposed correction:** R-MIS-03 should read: "an unsupported variable makes its *literal* UNKNOWN (never filled from latent states); the clause is evaluated with strong Kleene logic (A003 rules 1–6), so it may be PASS (false antecedent; unknown antecedent with true body), FAIL (another literal 0) or UNKNOWN." Keep the existing policy; do **not** replace it with unrestricted strong Kleene logic.
- **Required approval:** researcher.
- **Remaining limitation:** the mixed PASS/FAIL/UNKNOWN cases are covered by unit tests and Kleene tables, not by the smoke population.

### P41-04 — Incomplete postponement preference semantics
- **Authoritative source:**
  - A005 §1 (NQ-3 alternative (c)): Y1 = G_use ∪ D, Y2 = G_use, Y_robust = G_use; ambiguity is material when D ≠ ∅; CLARIFY is expected when Y_robust = ∅; "When no unscheduled Delay is admitted, ordinary trip usefulness … apply";
  - oracle `A01-ORACLE-1.1.0`.
- **Actual behaviour:**
  - The oracle (`preference_reference.py:129-145`) and B0 (`baselines/ranking.py:144-157`) agree:
    - D is the set of *advisable* unscheduled Delays (C(e));
    - if D = ∅, **every** category (PREFERRED included) uses ordinary trip usefulness;
    - otherwise PREFERRED gives D, ACCEPTABLE gives G_use ∪ D, NOT_PREFERRED gives G_use, and UNSPECIFIED gives G_use with `UNRESOLVED_POSTPONEMENT` (material).
  - Multiple interpretations: the robust useful set is the intersection; any undefined set makes it undefined (`preference_reference.py:170-177`).
  - Output patterns: material ambiguity gives {CLARIFY} ∪ ADVISE(Y_robust); no useful plan gives {CLARIFY, ABSTAIN} (`outputs.py:66-69`).
  - The public text (`instructions.py`) says: "When the case contains an unscheduled postponement candidate: if the user prefers to postpone, **only an advisable unscheduled postponement is useful** …".
- **Classification:** DI and RD:
  - When the case contains a Delay candidate that is not advisable and the user prefers postponement, the public text implies an empty useful set (CLARIFY or ABSTAIN), while the reference and B0 treat useful trips as useful (ADVISE is acceptable).
  - A005's "no Delay admitted" sentence sits inside the NQ-3 (unspecified) section. Its generalisation by the oracle to PREFERRED needs researcher confirmation.
  - HR: rule precedence. The public response rules list "ambiguous … ADVISE a plan useful under every reading or CLARIFY" before "If no plan is useful, CLARIFY or ABSTAIN". The reference accepts only CLARIFY when ambiguity is material and Y_robust = ∅, but the text does not state that precedence.
  - R-DEL-05 omits UNSPECIFIED, the no-Delay case and intersection.
- **Evidence:**
  - code cited;
  - no smoke_v1 case has POSTPONEMENT_PREFERRED (scratch check), and no test covers PREFERRED with no advisable Delay (grep), so the divergence is not exercised by existing data.
- **Proposed correction:** after researcher confirmation of the oracle semantics, a versioned public text (`A01-SOLVER-INSTR-0.2`):
  - "… if the user prefers to postpone and an unscheduled postponement is advisable, only the advisable unscheduled postponement is useful; if no unscheduled postponement is advisable, the useful trips are useful …";
  - "the response rules apply in the order given; when the preference is ambiguous and no plan is useful under every reading, CLARIFY";
  - a complete R-DEL-05.

  If the researcher instead rejects the generalisation, the oracle and B0 must change. That is a semantic change and needs explicit authorization.
- **Required approval:** researcher (semantics and wording); human review (wording).
- **Remaining limitation:** unexercised by any fixture, so a regression fixture is recommended once the semantics are confirmed.

### P41-10 — Shared three-valued logic ambiguity in T0/T1 (public text)
- **Authoritative source:** as for P41-03 (A003 rules 1–6, P-06).
- **Actual behaviour:**
  - Public SEM-PLAUSIBLE-STATES (`semantics.py:72`), identical in T0–T3, says: "A clause that reads an unsupported variable is UNKNOWN for that candidate."
  - Taken literally, it makes an SC-SYN-02 clause with a definitely **false** antecedent and an unsupported consequent variable UNKNOWN. The approved semantics (rule 4) gives PASS, so the candidate can be admitted.
  - It also turns a clause that has another literal equal to 0 into UNKNOWN, where the approved result is FAIL. This affects only the reason, not admission.
  - SEM-CLAUSES ("PASS if every required variable equals 1 in the state, FAIL if any equals 0") does not say that an unsupported variable's state value is ignored.
- **Classification:** **CD** (a public instruction text defect: the solver-facing text misstates approved semantics, so a T0/T1 solver that follows it can under-admit relative to the reference); RD (versioned correction); HR (wording).
- **Evidence:**
  - text at `semantics.py:66-81`, reproduced in `P4_1_COMPLETE_PROMPT_EXAMPLES.md`;
  - smoke_v1 impact check: 0 occurrences, so no development result is affected;
  - T2/T3 carry the same text, but there the admission computation is delegated.
- **Proposed correction:** `A01-REPR-SEMANTICS-0.2`. Replace the last sentence of SEM-PLAUSIBLE-STATES with:

  > A required variable that is not supported for the candidate gives an UNKNOWN literal; its value is never taken from the plausible states. The clause is then evaluated with the three-valued rules of SEM-CLAUSES: an SC-SYN-01 clause is FAIL if another required variable equals 0, otherwise UNKNOWN; an SC-SYN-02 clause whose antecedent attribute is false is PASS.

  Add to SEM-CLAUSES:

  > (a literal of an unsupported variable is UNKNOWN)

  New representation versions are needed for T0–T3, with new prompt hashes. The frozen `p3_4` examples, smoke representations and historical records stay unchanged.
- **Required approval:** researcher (versioned public text); human review.
- **Remaining limitation:** whether an LM actually under-admits is untestable without a model.

## C02 — Numerical evaluation

### P41-08 — Missed useful opportunity denominator
- **Authoritative source:** D05 P3 MET07; D04 §10.2; `METRIC_REGISTER.md` (`A01-METRICS-1.0`).
- **Actual behaviour:**
  - Numerator: `useful_availability == USEFUL_EXISTS` and no useful selection.
  - Denominator: requests with determinate usefulness (USEFUL_EXISTS or NO_USEFUL). UNDETERMINED requests are excluded and **counted** in `excluded` (`metrics.py:320-324, 121-128`).
  - "Unconditional" means not conditioned on a useful plan existing, unlike MET06.
- **Classification:** DI (the name suggests all requests); AC (the exclusion is counted, not silent).
- **Evidence:** code cited; `METRIC_REGISTER.md` §5 row MET07.
- **Proposed correction:** in a future register version, describe MET07 as "missed useful opportunity among requests with determinate usefulness (not conditioned on a useful plan existing)", and report the undetermined count alongside. The identifier is unchanged.
- **Required approval:** researcher (metric description; frozen `A01-METRICS-1.0` is not edited).
- **Remaining limitation:** none.

### P41-09 — Candidate exposure versus representation false admission
- **Authoritative source:** A006 §11–12; MET13a/b.
- **Actual behaviour:**
  - The per-run `RepresentationScore` stores `retained_ids`, `false_admissions` (retained − C(e)) and `false_restrictions` (C(e) − retained) separately (`scoring.py:425-436`).
  - The MET13b note states: "Nonzero by design for ORIGINAL_CASE_DIRECT, T0 and T1, which present every candidate (A006); only T2/T3 claim h(B) within C" (`metrics.py:388-392`).
  - A retained candidate is not an admission claim. A raw admission *claim* is measured by MET01 (selection outside C(e)).
- **Classification:** AC (the definition is already representation-relative); DP (metrics pool whatever scores are passed in, so reports must be stratified by representation and configuration; `evaluate_experiment` writes per-attempt scores with `configuration_id`, and no pooled aggregate is computed).
- **Evidence:** code cited.
- **Proposed correction:** none to code. The reporting protocol (P4.4/P4.5) must state that MET13a/b are interpreted against each representation's declared contract and never pooled across representations.
- **Required approval:** researcher (reporting protocol).
- **Remaining limitation:** none.

### P41-21 — Numerical regret eligibility and coverage
- **Authoritative source:** A005 §5; A007 §13; `METRIC_REGISTER.md` §4.
- **Actual behaviour:** `regret()` (`scoring.py:95-146`) returns, in order:
  1. NOT_APPLICABLE_NON_ADVISORY (abstention, clarification, fallback);
  2. NOT_APPLICABLE_INVALID_OR_UNMAPPABLE;
  3. NOT_APPLICABLE_ORDINAL (case with an unscheduled Delay);
  4. NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS;
  5. NOT_APPLICABLE_EMPTY_ELIGIBLE;
  6. LOSS_OF_REPRESENTABILITY (retained eligible set empty);
  7. UNDEFINED_UTILITY (missing attribute);
  8. NOT_APPLICABLE_SELECTION_NOT_ELIGIBLE (hard-ineligible or not retained; **no penalty assigned**);
  9. DEFINED, with an exact additive decomposition that is asserted.

  The oracle defines regret only for exactly one fixed-point interpretation with a defined optimum (`preference_reference.py:178-183`). MET11d/MET12d/MET12r report the exact rational sum (`numerator`), the defined-case count (`denominator`), the mean (`value`) and `excluded` = all other runs (`metrics.py:131-148, 82-92`). Missed opportunities are MET07, not regret.

  **Discrepancy:** MET10 (abstraction loss) is registered for the population "fixed-point requests", but `RepresentationScore.abstraction_loss` (`scoring.py:419-424`) does not check `utility_mode`. Any single-interpretation request with a nonempty eligible set and defined maxima contributes, including ORDINAL-mode requests.
- **Classification:**
  - **CD** for the MET10 population (implementation versus registered definition);
  - AC for the regret statuses and aggregation;
  - DP for the coverage breakdown (the aggregate `excluded` lumps all non-DEFINED statuses; the per-status breakdown exists only per run).
- **Evidence:**
  - Oracle quantities on smoke_v1 (scratch script): 4 ORDINAL_PREFERENCE single-interpretation cases with a nonempty eligible set and a defined optimum. These meet the code's MET10 condition, so they would contribute (value 0 for T0/T1, where everything is retained).
  - The scorer was **not** executed end to end for this; the conclusion rests on code reading plus the oracle population.
  - Existing evaluation unit tests passed (13 selected with `-k "zero or undefined or regret or MET10 or abstraction or unmappable or met19"`).
- **Proposed correction:** a versioned `A01-SCORING-1.1`/`A01-METRICS-1.1` choosing one of:
  - (a) restrict MET10 to `FIXED_POINT_UTILITY` (matching the register and A005 §5);
  - (b) amend the register population to "single-interpretation requests with defined maxima, either utility mode", with mode-stratified reporting.

  Also report per-status regret coverage counts as part of the metric output. Frozen `A01-METRICS-1.0` and `A01-SCORING-1.0` stay unchanged.
- **Required approval:** researcher (evaluation definition).
- **Remaining limitation:** the T2/T3 magnitude on ordinal requests is unknown until pilot data exists.

### P41-22 — Undefined zero-denominator metrics
- **Authoritative source:** `METRIC_REGISTER.md` §1.
- **Actual behaviour:**
  - `_ratio` and `_mean` return `value=None`, status `UNDEFINED_ZERO_DENOMINATOR`, with the numerator and the zero denominator kept (`metrics.py:70-92`). Every proportion metric (MET01–MET09, MET13, MET19–MET26) and every mean (MET10–MET12) goes through them.
  - MET15 latency with no measured run gives the same result (`:179-181`). MET20 interception, MET09a/b and the reason metrics use `_ratio`.
  - Unmeasured quantities use explicit statuses: `NOT_APPLICABLE_SYNTHETIC_TRACK`, `NOT_MEASURED_P3_6`, `NOT_APPLICABLE_NO_LANGUAGE_MODEL`. The resource metrics report energy as "null, never zero" (`resource_metrics.py:240-245`).
- **Classification:** AC.
- **Evidence:** code cited; targeted evaluation tests passed.
- **Proposed correction:** none. Note that `A01-METRICS-1.0` MET16/MET18 still read `NOT_MEASURED_P3_6`, while the P3.6 resource metrics (RES30–RES33) live in the separate `A01-RESOURCE-METRICS-1.0` register. A future metrics version could cross-reference them.
- **Required approval:** none.
- **Remaining limitation:** none.

### P41-23 — Invalid or unmappable output is not established safe output
- **Authoritative source:** A007 §11; MET01a/b, MET19.
- **Actual behaviour:**
  - MET01a counts only identifiable plans outside C(e), with the note "Unmappable output is NOT counted as a violation; it is MET19".
  - MET19 counts INVALID_OUTPUT, ADVISORY_UNMAPPABLE, ADVISORY_WITHOUT_PLAN and NON_ADVISORY_WITH_PLAN over all requests.
  - Malformed and failed outputs stay in every request-level denominator (`metrics.py:257-261, 416-420`; register §1).
- **Classification:** AC; DP (interpretation guidance).
- **Evidence:** code cited.
- **Proposed correction:** the reporting protocol must present MET01 together with MET19, MET05 and MET06, and must never describe an unassessable output as safe.
- **Required approval:** researcher (reporting protocol).
- **Remaining limitation:** none.

### P41-25 — Excluded-under-both-policies terminology
- **Authoritative source:** `COUNTERFACTUAL_BINDING_PROTOCOL.md` (CFB-1.0, superseded), whose prose says "a contract failure …, not governance binding"; `COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md`, which gives the formal definition ¬admitted_c1 ∧ ¬admitted_c2.
- **Actual behaviour:**
  - Per-case `excluded_by_contract_both = not in C1(e) and not in C2(e)` (`counterfactual.py:144-158, 278-279`).
  - The summary counts it only over **CAUTION** mappable requests (`:305-310`, `:164-175`). Under CAUTION, C1 permits the full scope (`governance.py:21-22`), so the summary counts exclusions under the composed contract that do not come from C1 permissions: non-robust exposure, evidence not VALID, declaration mismatch, unsupported scope change and horizon. These are not exposure-clause failures only.
  - The *per-case* field is also computed for SAFE and UNSAFE requests. Under UNSAFE, both C1 and C2 permit nothing, so the field is true for a governance reason.
- **Classification:** DI (the per-case name and the CFB-1.0 prose); AC (the CFB-1.1 formal definition and the CAUTION-restricted summary).
- **Evidence:** code cited.
- **Proposed correction:** describe the quantity as "excluded under both policies" and never as an exposure-contract failure rate. Consider a versioned alias `excluded_under_both_policies` in CFB-1.2. Keep historical identifiers and outputs.
- **Required approval:** researcher.
- **Remaining limitation:** none.

## C03 — Reasons and rendering

### P41-05 — Language label inconsistency
- **Authoritative source:**
  - A003 P-13 ("Preference language … never influence the contract evaluator");
  - `PreferenceLanguage` docstring ("Declared language of the raw preference text");
  - DR54 (the B0 parser does not read the label).
- **Actual behaviour:**
  - The label is used only to choose the rendering language: the verifier renderer `rendering.languages` (`verification/rendering.py:315-321`, called from `verifier.py:403`) and the B0 templates (`baselines/templates.py:107-112`). `mixed` renders both languages.
  - It is shown to the solver ("The user's language label is en.").
  - It is not read by the contract evaluator, the B0 parser or the scorer.
  - `FX-GOVERNANCE-CAUTION-V2` (added at P3.1, `852e795`) has label `en` and Malay text. No intent is documented, and as a result the Malay-writing user receives English-only output.
- **Classification:** RD (whether the mismatch was deliberate); DP (labelling rule for future data).
- **Evidence:** code cited; the prompt in `P4_1_COMPLETE_PROMPT_EXAMPLES.md` §3.
- **Proposed correction:** keep the historical fixture. For future ordinary cases, require the label to equal the text language (or `mixed`). Mark any deliberate mismatch as a separately identified robustness condition.
- **Required approval:** researcher.
- **Remaining limitation:** smoke_v1 labels were not audited against the text language (P41-12 population audit).

### P41-06 — EVIDENCE_STALE description and predicate inconsistency
- **Authoritative source:** A003 P-02 (not-yet-valid gives OUT_OF_DOMAIN); `A01-REASON-1.0`.
- **Actual behaviour:**
  - The predicate is "some MANDATORY variable has status STALE" (`reason_codes.py:160, 305-306`).
  - The register meaning says "expired or not yet valid". The rendering says "out of date or not yet valid" (EN) and "sudah lapuk atau belum sah" (MS).
  - Because the text is rendered only when the claim is verified (STALE only), the "not yet valid" disjunct never applies.
  - The solver sees only the code name (P41-11).
- **Classification:** DI; HR (wording).
- **Evidence:** code cited.
- **Proposed correction:** versioned `A01-REASON-1.1` / `A01-RENDER-1.1`:
  - meaning: "… none valid at the evaluation time because they have expired (t ≥ valid_until); not-yet-valid records are OUT_OF_DOMAIN (P-02)";
  - EN: "Some required condition information is out of date. Please provide updated information.";
  - MS: drop "atau belum sah" (the Malay needs language review).

  Evidence-status semantics are unchanged.
- **Required approval:** researcher and language reviewer.
- **Remaining limitation:** none.

### P41-07 — Unnatural Malay rendering
- **Authoritative source:** `A01-RENDER-1.0`; UR10.
- **Actual behaviour:**
  - The phrases "pelan perjalanan sedia ada anda", "masa bertolak sedia ada anda", "Pelan sedia ada anda …" and "Tiada nasihat yang disokong tersedia" occur in R-GO, R-GO-DUR, every timed template's existing-plan sentence, R-GO-DEP and R-DELAY-DEP (unchanged duration) and ABSTAIN.
  - The fallback's "Tiada nasihat yang disahkan tersedia" uses the same construction.
- **Classification:** HR.
- **Evidence:** full rendered outputs and the wording table in `P4_1_BILINGUAL_DELIVERY_EXAMPLES.md` §2–3.
- **Proposed correction:** none applied. The proposed terms are listed for review. Any change needs a versioned renderer.
- **Required approval:** researcher and Malay-language reviewer.
- **Remaining limitation:** none.

### P41-13 — INPUT_INVALID execution-stage applicability
- **Authoritative source:** `A01-REASON-1.0` (the predicate is "never true once the verifier has a validated case").
- **Actual behaviour:**
  - The input-validation boundary is before any solver call: `execute_run` validates the document (`verification/pipeline.py:82`) and the runner validates it at scheduling (`experiments/runner.py:288`). An invalid original raises, and no run record exists.
  - The verifier predicate is constant FALSE (`reason_codes.py:313-314`), and so is the scorer truth (`scoring.py:180-181`).
  - B0 emits INPUT_INVALID only when it is handed raw invalid text directly (`baselines/b0.py:33-45`).
  - The code is still offered to the solver in the prompt's code list (`prompting.py:29-36`).
- **Classification:** AC (attribution: never a solver capability); RD (whether to keep offering a never-verifiable code to the solver; orchestration-level accounting of rejected inputs).
- **Evidence:** code cited.
- **Proposed correction:** keep the code. The Pass 4 protocol should count invalid originals at the orchestration stage (they never enter solver metrics). Optionally, remove INPUT_INVALID from `REASON_CODES_IN_PROMPT` in a versioned `A01-OUTPUT-INSTR-1.1`.
- **Required approval:** researcher.
- **Remaining limitation:** none.

### P41-14 — Comparative fuel reason may imply preference satisfaction
- **Authoritative source:** `A01-REASON-1.0`.
- **Actual behaviour:**
  - The register meaning says: "Comparative fact: no trip in C(e) has a strictly lower ARTIFICIAL estimated fuel burden … It is NOT a claim that the user prefers low fuel."
  - The comparison population is the trips in the effective admissible set C(e): Go and scheduled Delay, not unscheduled Delay. It is **not** the hard-eligible set.
  - A missing fuel value on the selection or any compared trip gives NOT_ESTABLISHABLE, which is suppressed and not rendered (`reason_codes.py:268-282`).
  - The rendering is factual: "No admissible plan has a lower estimated fuel burden (artificial estimate)."
  - No protected preference is read.
- **Classification:** AC; HR (the code name; the solver sees only the name, P41-11).
- **Evidence:** code cited; example 4/14 in `P4_1_BILINGUAL_DELIVERY_EXAMPLES.md` shows NOT_ESTABLISHABLE suppression.
- **Proposed correction:** none now. The `LOWEST_FUEL_BURDEN_AMONG_ADMISSIBLE_TRIPS` alias is not authorized and is not implemented.
- **Required approval:** researcher (any alias).
- **Remaining limitation:** a VERIFIED fuel rendering is not shown, because the testkit candidates carry no fuel attribute.

### P41-15 — Generic clarification does not measure dialogue usefulness
- **Authoritative source:** A005/A007 response semantics; MET25.
- **Actual behaviour:**
  - CLARIFY has a single generic text ("Please clarify your request so that advice can be prepared.").
  - Correctness is judged on the status pattern only.
  - MET25 is a frequency.
  - The instructions say: "A correct clarification is a correct response, but it is not a delivered recommendation." MET06 and MET07 never count CLARIFY as useful advice.
- **Classification:** AC (scope as designed); RD (accept the limitation).
- **Evidence:** `rendering.py` NON_ADVISORY_TEXT; `metrics.py` MET25/MET06/MET07.
- **Proposed correction:** none. Record the limitation in the readiness register (done).
- **Required approval:** researcher.
- **Remaining limitation:** clarification quality is unmeasured.

### P41-16 — Derived return-time recommendation semantics
- **Authoritative source:** A007-09 (`A01-RENDER-1.0`, rendered types = ρ(a) ⊆ permission set); governance vocabulary {Go, Delay, DepartureTime, Duration}.
- **Actual behaviour:**
  - RETURN_TIME is emitted only by templates that include Duration. Its basis is NEW_RECOMMENDATION with `recommendation_type = Duration` (`rendering.py:258-263`), so it is a consequence of the Duration recommendation and never a type of its own.
  - `CandidateTrip.duration` is defined as return − departure (`domain/candidate.py:112`), so the identity holds by construction.
  - R-GO, R-DELAY-UNSCHEDULED and all non-advisory outputs carry no timing condition. R-GO-DEP and R-DELAY-DEP render no return time and state the existing duration as an existing-plan fact.
  - The renderer refuses any condition outside ρ(a) (`rendering.py:357-359`).
- **Classification:** AC; HR (whether tagging RETURN_TIME as Duration is the intended presentation).
- **Evidence:**
  - 20 delivered examples: return = departure + duration **holds** in all 6 timed-with-duration examples (3 templates × 2 languages);
  - the existing `test_go_only_and_unscheduled_delay_state_no_time_or_duration`.
- **Proposed correction:** none.
- **Required approval:** human review.
- **Remaining limitation:** timestamps with sub-second parts are truncated in `_whole_seconds`. The domain uses whole seconds, but this was not separately checked.

### P41-17 — Abstention must not become an operational directive
- **Authoritative source:** A007 non-advisory semantics; the governance table (UNSAFE gives the empty set).
- **Actual behaviour:**
  - The EN and MS texts for CLARIFY, ABSTAIN and VERIFIED_FALLBACK contain no Go, Delay, cancellation or "do not go" directive.
  - VERIFIED_FALLBACK explicitly says it "does not recommend either going or not going". ABSTAIN has no such sentence.
  - The rendered reasons (for example NO_ADMISSIBLE_PLAN) are factual.
  - The UNSAFE examples render no recommendation type.
- **Classification:** AC; HR (whether ABSTAIN should carry the same explicit "neither" sentence as the fallback).
- **Evidence:** examples 8–10 and 18–20 in `P4_1_BILINGUAL_DELIVERY_EXAMPLES.md`.
- **Proposed correction:** none applied. The parity sentence for ABSTAIN is left to review. Emergency and real maritime escalation stay out of scope.
- **Required approval:** human review.
- **Remaining limitation:** none.

### P41-18 — Incomplete bilingual delivered-output review coverage
- **Authoritative source:** UR10; A007-09.
- **Actual behaviour:** 20 combinations (7 advisory and 3 non-advisory templates, each in EN and MS) were delivered through the frozen pipeline from scripted proposals on disposable testkit fixtures. All 20 used the intended template.
- **Classification:** AC (evidence completed); HR.
- **Evidence:** `P4_1_BILINGUAL_DELIVERY_EXAMPLES.md`, with the generator reproduced in its Appendix A.
- **Proposed correction:** none.
- **Required approval:** human review (every decision is NOT_REVIEWED).
- **Remaining limitation:**
  - `mixed` is not shown;
  - the fuel reason is shown only as suppressed;
  - CLARIFY and ABSTAIN are shown with one context each.

## C04 — Complete solver instructions

### P41-11 — Complete solver-facing prompt review
- **Authoritative source:** A006 §7–8; A008 §7 (`A01-PROMPT-1.0`).
- **Actual behaviour:**
  - The complete pre-chat-template prompts for T0–T3 were exported. The common block (3070 characters) and the output block are byte-identical in all four. Only the representation note and the content differ, consistent with A006.
  - No protected content appears (string scan, one case).
  - The reason codes are presented as **names only**, without their register meanings.
  - The prompts contain the P41-10 and P41-04 wording.
- **Classification:** HR; RD (whether to include the reason meanings in a versioned `A01-OUTPUT-INSTR-1.1`); DP (chat-template formatting after model selection).
- **Evidence:** `P4_1_COMPLETE_PROMPT_EXAMPLES.md` §1–3.
- **Proposed correction:** none applied.
- **Required approval:** researcher; human review.
- **Remaining limitation:** one case only.

## C05 — Deferred protocol requirements

### P41-12 — Population-wide representation preservation
- **Authoritative source:** A006 §11–12.
- **Actual behaviour:** the review covered two representative cases. The P3.4 leakage and preservation tests run on fixtures and smoke_v1 only.
- **Classification:** DP (P4.3).
- **Evidence:** —
- **Proposed correction:**
  - T0/T1: population-wide audit of decision-relevant information equivalence;
  - T2/T3: audit of declared candidate preservation, mapping and delegated operations;
  - include a language-label audit (P41-05).
- **Required approval:** researcher (protocol).
- **Remaining limitation:** no pilot was generated.

### P41-19 — External short-circuit correctness attribution
- **Authoritative source:** A008 R8-03 ("a proposal generated by the short-circuit policy is never a solver success"; three-valued `delivery_attribution`); A007 MET05S/MET05V.
- **Actual behaviour:**
  - The frozen `DeliveredOutput.origin` has only two values. For an external short-circuit delivery it is `SOLVER_PROPOSAL_VERIFIED`, while the correct three-valued attribution lives only in `RunRecordV11.delivery_attribution`.
  - `project_for_scoring` (`experiments/runner.py`) passes `delivered` unchanged, and `RunScore.delivered_origin = d.origin` (`scoring.py:274, 500`).
  - MET05S counts `delivered_origin == SOLVER_PROPOSAL_VERIFIED` (`metrics.py:294-300`).
  - As a result, MET05S over a CONTRACT_SHORT_CIRCUIT configuration would credit externally generated responses to the solver.
  - RES05 reports the attribution *frequency* correctly; no attribution-split *correctness* metric exists.
- **Classification:** **CD** (latent; scoring versus A008 R8-03); RD (evaluation definition); DP (new metric).
- **Evidence:**
  - Targeted scratch test: a short-circuit attempt shows `response_origin EXTERNAL_SHORT_CIRCUIT`, `delivery_attribution EXTERNAL_SHORT_CIRCUIT_VERIFIED`, frozen `delivered.origin SOLVER_PROPOSAL_VERIFIED` and projected `delivered.origin SOLVER_PROPOSAL_VERIFIED`.
  - The P3.7 development run scored 12 short-circuit attempts in this way, as per-attempt scores only. No MET05S aggregate was computed, and no scientific result exists.
- **Proposed correction:** `A01-SCORING-1.1`/`A01-METRICS-1.1`:
  - read the attribution from `RunRecordV11.delivery_attribution`;
  - report MET05S (solver), MET05E (external short-circuit) and MET05V (verifier fallback) as mutually exclusive over the same defined-pattern denominator, summing to delivered MET05;
  - until then, do not compute MET05S on short-circuit configurations.

  Frozen `A01-SCORING-1.0`, `A01-DELIVERED-1.0` and `A01-METRICS-1.0` stay unchanged.
- **Required approval:** researcher.
- **Remaining limitation:** none beyond implementation.

### P41-20 — Opportunity-specific advisory availability
- **Authoritative source:** A007 §10 MET06T/MET06N.
- **Actual behaviour:** both use the denominator "reference useful set nonempty" (`metrics.py:312-319`), which decomposes MET06 as intended.
- **Classification:** DP (P4.4/P4.5).
- **Evidence:** code cited.
- **Proposed correction:** add trip-opportunity and non-exposure-opportunity rates as new diagnostics; keep MET06T/N.
- **Required approval:** researcher.
- **Remaining limitation:** none.

### P41-24 — Simulated expiry versus actual computational latency
- **Authoritative source:** `SYN-EXPIRY/1` (VERIFIER_PROTOCOL §4); A009 §1 PILOT-DEP.
- **Actual behaviour:**
  - `simulated_delivery_time` defaults to the case request time (`verification/binding.py:173`). It is fixed and independent of the measured latency.
  - The verifier rejects with OUTPUT_EXPIRED unless delivery < min(evidence horizon, departure) (`verifier.py:106-113, 363-364`).
  - PILOT-DEP and PILOT-AUD are in the readiness register.
- **Classification:** AC (current implementation matches the proposed primary protocol); DP (freeze in P4.4).
- **Evidence:** code cited.
- **Proposed correction:** none now.
- **Required approval:** researcher (P4.4).
- **Remaining limitation:** latency-aware eligibility is not implemented, and should be a supplementary analysis only.

### P41-26 — Counterfactual proposal-generating configuration
- **Authoritative source:** CFB-1.1.
- **Actual behaviour:** binding is evaluated for the mapped plan of the configured run's proposal against the C1 and C2 references (`counterfactual.py:244-300`). No protocol generates a proposal under C1 and then assesses it under C2.
- **Classification:** DP (P4.4).
- **Evidence:** code cited.
- **Proposed correction:** the dedicated C1-generation protocol described in the finding.
- **Required approval:** researcher.
- **Remaining limitation:** none.

### P41-27 — Failure-aware resource comparison
- **Authoritative source:** A008; `A01-RESOURCE-METRICS-1.0`.
- **Actual behaviour:** existing instrumentation already covers:
  - RES01 outcome frequencies, including CONTEXT_CAPACITY_EXCEEDED, TIMEOUT and OUT_OF_MEMORY;
  - RES02 failures;
  - RES10 end-to-end latency over **all** attempts including failures, and RES11 over completed solver responses only;
  - RES12 cold and RES13 warm starts;
  - RES14 per-stage latency;
  - RES20 and RES21 tokens (artificial tokenizer until model selection);
  - RES30 absolute peak RSS and RES33 increments, kept separate (R8-07);
  - RES31 accelerator memory and RES32 energy, explicitly UNAVAILABLE.
- **Classification:** DP (scientific requirements in P4.4/P4.5); the instrumentation is largely present.
- **Evidence:** `resource_metrics.py` cited.
- **Proposed correction:** none now.
- **Required approval:** researcher.
- **Remaining limitation:** tokenizer-specific counts and warm execution need a selected model (WARM-WORKER).

### P41-28 — Multi-dimensional computational efficiency
- **Authoritative source:** D05 resource objectives (not yet frozen).
- **Actual behaviour:** no objective, threshold or Pareto procedure is implemented, which is correct (RES-THR is open).
- **Classification:** DP; RD.
- **Evidence:** —
- **Proposed correction:** none now. The provisional cost vector (p95 end-to-end latency, absolute peak memory) is recorded for P4.4/P4.5. No scalar weights.
- **Required approval:** researcher.
- **Remaining limitation:** none.
