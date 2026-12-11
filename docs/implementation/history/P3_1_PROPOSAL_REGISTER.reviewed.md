# P3.1 proposal register (P-01…P-13) and P3.1-R1 proposals

Status date: 11 December 2026. This register states exactly what each P3.1 proposal says and does, as implemented in commit `852e795`. Researcher decisions are taken from A002/SR-04. **"Pending" means not approved; it must not be treated as approved.**

Legend:
- **Accepted:** approved by the researcher.
- **Provisional:** accepted with a stated condition.
- **Pending:** awaiting a decision. The current fail-closed implementation stays in place until decided.

| ID | Short name | Status |
|---|---|---|
| P-01 | Evidence status precedence | **Provisional** (all problems preserved) |
| P-02 | Not-yet-valid record → OUT_OF_DOMAIN | **Pending** |
| P-03 | `STRICT_ALL_EVIDENCE_CONSISTENCY` | **Accepted** (synthetic V1.0; not claimed optimal) |
| P-04 | Complete exposure coverage, no widening | **Accepted** |
| P-05 | Mandatory-clause presence guard | **Accepted**; conflicts with unscheduled delay (R1 OD-1) |
| P-06 | Strong Kleene three-valued logic | **Pending** |
| P-07 | Clause applicability selectors (ALL / EXPOSURE_AREA) | **Pending**; interacts with R1 OD-4 |
| P-08 | Candidate decision and reason vocabulary | **Pending**; R1 proposes extensions |
| P-09 | Horizon compliance part of As | **Accepted** |
| P-10 | Only C2 simulated delivery-eligible | **Accepted** (offline only) |
| P-11 | Boolean, scenario-level synthetic variables | **Accepted** (synthetic V1.0 only) |
| P-12 | Quality flag vocabulary ACCEPTED/REJECTED | **Pending** |
| P-13 | Preference language codes ms/en/mixed | **Pending** |

---

## P-01: Evidence status precedence

**Description.**
- **Record level.** Every check is applied and every failure is recorded. The primary status is the first failing group, in the order INVALID > OUT_OF_DOMAIN > STALE > VALID:
  - INVALID: `QUALITY_REJECTED`, `UNIT_MISMATCH`;
  - OUT_OF_DOMAIN: `UNKNOWN_VARIABLE`, `AREA_MISMATCH`, `VALUE_OUTSIDE_DOMAIN`, `NOT_YET_VALID`;
  - STALE: `EXPIRED`;
  - otherwise VALID.
- **Variable level:**
  - no record → MISSING;
  - VALID records with an empty value intersection → INCONSISTENT, and those records are relabelled;
  - VALID records with a nonempty intersection → VALID;
  - no VALID record → the record precedence above.
- **Scenario level V** (first matching rule):
  1. OUT_OF_DOMAIN: vessel profile or operating area not in the contract applicability;
  2. INCONSISTENT: some variable is INCONSISTENT (P-03);
  3. INSUFFICIENT: some mandatory variable is not VALID;
  4. INCONSISTENT: X = ∅;
  5. VALID.

**Motivation.**
- A001/DR-002 asks for a proposed primary-status precedence that preserves all problems.
- Malformed records (INVALID) are the strongest defect. A record about the wrong place or variable (OUT_OF_DOMAIN) is not usable at all. A stale record was once valid.
- At scenario level, an inapplicable context makes every further judgement meaningless, so it comes first.

**Alternatives.**
- (a) A different order, e.g. STALE before OUT_OF_DOMAIN.
- (b) Report a set of statuses with no primary one.
- (c) Scenario INSUFFICIENT before INCONSISTENT.

**Implementation effect.**
- `classify_record`, `assess_evidence` (`src/a01/contracts/validity.py`).
- Only the *primary* label changes between alternatives. Every problem is still preserved, and admission is identical, because any non-VALID scenario blocks all candidates.

**Decision:** provisionally accepted, conditional on preservation of all problems. This is tested by `test_record_precedence_preserves_every_problem` and `test_out_of_domain_context_takes_precedence_and_preserves_problems`.

## P-02: Not-yet-valid record → OUT_OF_DOMAIN

**Description.** A record with evaluation time t < `valid_from` gets problem `NOT_YET_VALID` and primary status OUT_OF_DOMAIN (not STALE, not MISSING).

**Motivation.**
- A001/DR-002 lists no "not yet valid" status.
- STALE means expired, which is semantically wrong for a record not yet in force.
- MISSING would hide that a record exists.
- OUT_OF_DOMAIN ("outside the record's temporal domain") is the closest existing label.

**Alternatives.**
- (a) A new record status NOT_YET_VALID (amends A001/DR-002).
- (b) Treat it as STALE.
- (c) Treat it as MISSING.

**Implementation effect.**
- One branch in `classify_record`.
- At scenario level a mandatory variable whose only record is not yet valid gives INSUFFICIENT. That holds under every alternative except (a), which would need a new mapping.
- **Separate issue:** exposure coverage already ignores records that do not cover [departure, return). A record that becomes valid later is unusable for the request-time scenario check but could in principle cover a later exposure. P3.1 does not use such records (fail-closed).

**Decision:** pending.

## P-03: `STRICT_ALL_EVIDENCE_CONSISTENCY`

**Description.** Any contract variable whose VALID records have an empty value intersection makes the scenario INCONSISTENT. This applies whether the variable is mandatory or optional. All candidates are then BLOCKED_BY_EVIDENCE.

**Motivation.**
- CT07: "inconsistent evidence → invalid".
- Conflicting authoritative records indicate a data-integrity problem whose scope is unknown.

**Alternatives.**
- (a) Relevance-aware: optional inconsistency affects only candidates whose applicable clauses reference that variable. The researcher has deferred this.
- (b) An inconsistent optional variable is treated as unsupported (UNKNOWN) instead.

**Implementation effect.**
- Scenario rule 2 in `assess_evidence`.
- **R1 change:** the policy becomes an explicit, versioned contract field `evidence_consistency_policy = "STRICT_ALL_EVIDENCE_CONSISTENCY"`, echoed in every `ContractEvaluation`. No behaviour change.

**Decision:** accepted for synthetic V1.0 under this name; not claimed optimal.

## P-04: Complete exposure coverage, no widening

**Description.**
- A VALID record supports candidate *a* only if valid_from ≤ departure and return ≤ valid_until.
- A variable with no covering VALID record is *unsupported for a*: its literals are UNKNOWN in every state of X_a.
- No conservative bound or evolution model is substituted.

**Motivation.** D05.1: "forecast interval must cover required exposure, not only departure"; "Missing/stale input only replaced/widened with an approved conservative bound/evolution model; otherwise fallback". No such model is approved.

**Alternatives.**
- (a) Partial coverage by several consecutive records.
- (b) An approved widening model.

**Implementation effect:** `supported_constraints`, `candidate_states`, `_literal`.

**Decision:** accepted.

## P-05: Mandatory-clause presence guard

**Description.** If no SC-SYN-01 component applies to candidate *a*, or X_a = ∅, then S(a) = UNKNOWN (never PASS). The decision is UNSUPPORTED with reason `NO_APPLICABLE_MANDATORY_CLAUSE`.

**Motivation.**
- Avoids the vacuous-truth trap: Python's `all([])` is `True`, a generalization of CT06.
- A candidate never "passes" a contract that imposes nothing on it.

**Alternatives.** Vacuous PASS (rejected as unsafe-by-default).

**Implementation effect.** `_assess_candidate`, `robust_conjunction`.

**Decision:** accepted.

**R1 conflict.** An unscheduled delay authorizes no exposure, so under the current exposure-based applicability no SC-SYN-01 applies to it. An unqualified P-05 makes it permanently UNSUPPORTED, and the Delay permission in C2 CAUTION ({Go, Delay}) is then only usable through a *scheduled* delay. But a scheduled delay is itself excluded at CAUTION (A002/SR-03). See R1 plan OD-1.

## P-06: Strong Kleene three-valued logic

**Description.**
- Clause algebra over {PASS, FAIL, UNKNOWN}:
  - NOT: swaps PASS and FAIL; UNKNOWN stays UNKNOWN;
  - AND: FAIL if any operand FAILs, else UNKNOWN if any is UNKNOWN, else PASS;
  - OR: the dual of AND.
- SC-SYN-02 "if c then R" is evaluated as OR(NOT c, AND R).

**Motivation.**
- Strong Kleene yields PASS exactly when the formula is true under *every* completion of the unknowns. That is sound for admission.
- It lets an unknown antecedent still PASS when the consequent certainly holds.

**Alternatives.**
- (a) Weak Kleene: any UNKNOWN operand gives UNKNOWN. This is strictly more conservative and makes candidates with an unknown attribute but certain consequent UNSUPPORTED.
- (b) Two-valued logic with UNKNOWN treated as FAIL. This is unsound for reason codes because it conflates FAIL and UNKNOWN.

**Implementation effect.**
- `kleene_not`, `kleene_and`, `kleene_or`, `evaluate_clause`.
- Under weak Kleene, regression fixture `case_conditional.json` P3 stays UNSUPPORTED. The parametrized case `(None, [1]) → ADMISSIBLE` in `test_conditional_requirement` would become UNSUPPORTED.

**Decision:** pending.

## P-07: Clause applicability selectors

**Description.**
- An SC-SYN-01/02 component applies to *a* either always (`ALL_CANDIDATES`) or if one of *a*'s exposure segments lies in a listed area (`EXPOSURE_AREA`).
- This is how the candidate-specific condition set J(a) of D05.2/D05.3 is realized.
- Requirements are never taken from a list declared by the candidate itself.

**Motivation.**
- D05.3: "SC-SYN-01 condition vocabulary b1…b4 (candidate-specific subset)".
- A candidate-declared J(a) would let a candidate exempt itself (a bypass).

**Alternatives.**
- (a) J(a) stipulated per candidate by the case, but outside the candidate's solver-visible content.
- (b) Applicability by time window.
- (c) Both.

**Implementation effect.**
- `AllCandidates` / `ExposureAreaSelector`, `selector_applies`.
- **R1 interaction:** if route (exposure areas) is treated as part of the reference trip and changes are out of scope (OD-4 option R-B), candidates within one case can no longer differ in area. The D05.2 J(A)={b1,b2}, J(B)={b1,b3}, J(C)={b1,b4} fixture would then need another encoding.

**Decision:** pending.

## P-08: Candidate decision and reason vocabulary

**Description.**
- `CandidateDecision`:
  - ADMISSIBLE (a ∈ C);
  - EXCLUDED (contract FAIL, horizon violated, or scope violated);
  - UNSUPPORTED (contract UNKNOWN);
  - BLOCKED_BY_EVIDENCE (V ≠ VALID).
- `CandidateReason` codes: `CONTRACT_CLAUSE_FAILED`, `CONTRACT_CLAUSE_UNKNOWN`, `VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE`, `CONDITION_ATTRIBUTE_UNKNOWN`, `NO_APPLICABLE_MANDATORY_CLAUSE`, `EXPOSURE_AREA_OUT_OF_DOMAIN`, `OUTSIDE_DECLARED_HORIZON`, `RECOMMENDATION_TYPE_OUT_OF_SCOPE`, `SCENARIO_EVIDENCE_NOT_VALID`.

**Motivation.**
- These are internal evaluator labels, kept separate from the protected annotations (PERMITTED/PROHIBITED/INDETERMINATE) and from the D05.1 *output* reason registry, which is not yet implemented (UR11).

**Alternatives.**
- (a) Reuse the annotation vocabulary. Rejected because it would leak annotation semantics into the solver-side evaluator.
- (b) Map directly to D05.1 output reason codes now.

**Implementation effect.**
- `enums.py`, `admissibility.py`.
- **R1 proposes additions:** `SEMANTIC_SCOPE_MISMATCH`, `UNSUPPORTED_OPERATIONAL_CHANGE`, `DELAY_NOT_A_POSTPONEMENT`, `NO_EXPOSURE_AUTHORIZED` (plan §3–4).

**Decision:** pending.

## P-09: Horizon compliance is part of As

**Description.**
- A candidate outside [horizon_start, horizon_end] is EXCLUDED with `OUTSIDE_DECLARED_HORIZON`.
- It is excluded from As itself, so the exclusion holds under C0 as well.

**Motivation.** SC05 horizon family (D05.1); bounded A01 task.

**Alternatives.** Treat it as a scope restriction (part of P). Rejected.

**Implementation effect.** `inside_horizon` in `_assess_candidate`.

**Decision:** accepted.

## P-10: Only C2 is simulated delivery-eligible

**Description.**
- `DELIVERY_ELIGIBLE_POLICIES = {C2}`.
- C0, C1 and C3 are evaluated but flagged `delivery_eligible = false`.

**Motivation.** A001 names C0 as diagnostic-only, AGENTS.md names C0/C1, and C3 ≡ C1.

**Alternatives.** C1/C3 delivery-eligible.

**Implementation effect.** `governance.py`.

**Decision:** accepted. All configurations remain offline. "Delivery" is simulated only.

## P-11: Boolean, scenario-level synthetic variables

**Description.**
- Variable domain is `BOOLEAN` only.
- Each variable has one value per latent state for the whole scenario, with no spatial or temporal field per variable.
- Exposure areas select clauses (P-07); they do not index variables.

**Motivation.** D05.2: b_j ∈ {0,1} artificial; no approved spatial or temporal evolution model.

**Alternatives.** Per-area or per-time variables.

**Implementation effect.** `VariableSpec`, `SyntheticState`.

**Decision:** accepted for synthetic V1.0 only.

## P-12: Quality flag vocabulary

**Description.** `QualityFlag` ∈ {ACCEPTED, REJECTED}. REJECTED makes a record INVALID.

**Motivation.** D05.1 lists `quality_flag` without values. A minimal artificial binary flag.

**Alternatives.**
- (a) A graded vocabulary, e.g. GOOD/SUSPECT/BAD.
- (b) Source-specific flags (needed for HIST).

**Implementation effect.** `EvidenceRecord.quality_flag`, `classify_record`.

**Decision:** pending.

## P-13: Preference language codes

**Description.** `PreferenceLanguage` ∈ {`ms`, `en`, `mixed`}. Preference text is never consulted by the contract evaluator.

**Motivation.** D05.1 Malay/English examples. Code-mixing is common in the target population.

**Alternatives.**
- (a) BCP-47 tags.
- (b) Drop the field and detect language.

**Implementation effect.** `PreferenceInput`. It matters for P3.3 (UR10), not for contract evaluation.

**Decision:** pending.

---

## P3.1-R1 proposals (new; all require approval)

These are stated in full in `P3_1_R1_IMPLEMENTATION_PLAN.md`.

| ID | Topic | Blocking? | Recommendation |
|---|---|---|---|
| OD-1 | Contract applicability of unscheduled delay vs accepted P-05 | **Blocking** (Delay) | U-a: explicit, contract-declared non-exposure branch |
| OD-2 | Evidence-validity precondition for unscheduled delay | **Blocking** (Delay) | E-a: requires V = VALID like every candidate |
| OD-3 | Output-status treatment of unscheduled delay | **Blocking** for the design record; implementation is P3.5 | ADVISE with plan_id; never VERIFIED_FALLBACK; new reason code reserved |
| OD-4 | Route / exposure-area variation relative to the reference trip | **Blocking** (scope interpretation) | R-A: route within the operating area is candidate content, not a recommendation type |
| OD-5 | Where a declared/derived mismatch is rejected | **Blocking** (scope interpretation) | Candidate-level exclusion with reason; schema rejection only for internal contradictions |
| OD-6 | Scheduled delay must postpone | Non-blocking (has a recommended default) | Replacement departure strictly later than reference departure |
| OD-7 | Go with a later departure is not derived as Delay | Non-blocking | Delay only from an explicit DELAY directive |
| OD-8 | Reference-trip constraints | Non-blocking | Required; pre-departure; inside horizon; area/vessel equal operational context |
| OD-9 | Consequence for CAUTION cases in P3.2 | Informational | — |
