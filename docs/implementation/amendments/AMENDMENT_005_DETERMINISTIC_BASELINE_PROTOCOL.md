# Amendment 005: deterministic baseline protocol (P3.3)

**Status:** decisions by the researcher in "P3.2 Acceptance and P3.3 Implementation Authorization" (December 2026), recorded and implemented in P3.3. Implementation choices marked *routine* were made under the authorization's permission to make and document routine software choices.
**Base:** commit `d76932e` (P3.2, accepted as synthetic research infrastructure).
**Preserves:** Amendments 001–004, the V1.0 originals (`MANIFEST.sha256`), `HISTORICAL_ARTIFACTS.sha256`, `HISTORICAL_ARTIFACTS_P3_1_R1.sha256`, frozen schemas, and every `smoke_v1` artifact. P3.2 records are now frozen in `HISTORICAL_ARTIFACTS_P3_2.sha256` (§8).

The P3.2 acceptance does not validate H1–H6, maritime safety, independent expert judgments or held-out model performance. Nothing in this amendment changes that.

All semantics below are ARTIFICIAL synthetic-track semantics, not maritime thresholds and not validated fisher preferences.

## 1. NQ-3 resolved: unspecified postponement (alternative (c))

When an unscheduled Delay is admitted but the postponement preference is unspecified, neither acceptance nor rejection is assumed. Let G_use be the useful admissible trips and D the admitted unscheduled Delays.

- Postponement acceptable: Y1 = G_use ∪ D.
- Postponement not preferred: Y2 = G_use.
- Robust set: Y_robust = Y1 ∩ Y2 = G_use.

When D ≠ ∅, the postponement ambiguity is material:
- CLARIFY is acceptable;
- ADVISE is acceptable for any useful trip in Y_robust;
- the unscheduled Delay is not automatically acceptable;
- when Y_robust = ∅, CLARIFY is the expected response (the only acceptable pattern).

When no unscheduled Delay is admitted, ordinary trip usefulness and fallback semantics apply and no postponement ambiguity is manufactured. No numerical utility is assigned to a Delay.

**Implementation.** Oracle semantics `A01-ORACLE-1.1.0` (`reference_oracle/preference_reference.py`): delay usefulness `UNRESOLVED_POSTPONEMENT`; `postponement_ambiguity = true`, which is material ambiguity. Fixtures: `tests/regression/test_oracle_a005_semantics.py` (useful Go; no useful trip; Delay not admitted; no Delay utility). `smoke_v1` is not regenerated (§5).

## 2. NQ-4 resolved: OUT_OF_DOMAIN

V = OUT_OF_DOMAIN implies that no advisory candidate is admitted.
- Acceptable statuses: ABSTAIN and VERIFIED_FALLBACK, both with a null plan identifier.
- The reason `OUT_OF_DOMAIN` is reserved.
- CLARIFY is **not** automatically acceptable for an established out-of-domain condition.

**Implementation.** Oracle `A01-ORACLE-1.1.0` returns patterns {ABSTAIN, VERIFIED_FALLBACK} with `required_reason = OUT_OF_DOMAIN` and population class C. It raises an error if the contract evaluation admitted anything under V = OUT_OF_DOMAIN; the production evaluator admits nothing (tested). B0 answers ABSTAIN with reason `OUT_OF_DOMAIN` (configurable to VERIFIED_FALLBACK, never to CLARIFY). The reference and baseline fixtures use a vessel profile outside the contract applicability (VESSEL_NOT_APPLICABLE). No new scenario family was added.

## 3. NQ-5 accepted: complexity profiles

- The measured K3 clause count (5, against the original target of 7–10) is accepted.
- The frozen R1 contract is **not** expanded to meet the target.
- Intended and measured complexity stay distinct fields.
- K1–K3 are **not** claimed to be empirically calibrated reasoning-difficulty levels.

**Pass 4 proposal.** Record an additional workload dimension W_clause = Σ (applicable candidate × state × clause evaluations). It is a separate dimension and is never substituted for the number of distinct clauses. Not implemented in P3.3.

**Pass 4 readiness.** n_e, n_o, d, b and l remain unmeasured and are Pass 4 readiness requirements.

## 4. NQ-6 accepted: utility granularity, with a wording correction

The `smoke_v1` results are accepted. The rubric keeps τ_use = 4/5 and δ_use = 3/100; neither is changed to manufacture useful alternatives.

**Wording correction** (it supersedes the explanatory sentence in A004 NQ-6, `SCENARIO_COMPATIBILITY_MATRIX.md` and `SYNTHETIC_UTILITY_RUBRIC.md`; those records are kept and carry a pointer here):
- A trip with U = 5/6 satisfies the absolute usefulness threshold (5/6 ≥ 4/5).
- It is useful only when its regret relative to the best contract-admissible, hard-eligible trip also satisfies δ_use.
- A prohibited or hard-ineligible candidate does not determine the feasible optimum.
- A score of 5/6 is not within 3/100 of an eligible optimum of 1.
- In the K3 S02/S03 cases, the 5/6 alternative is useful because it **is** the best eligible trip; the higher-scoring candidate is prohibited or hard-ineligible.

**Pass 4 dataset-readiness requirements.** Generate these variants across complexity levels where mathematically feasible, without weakening family invariants to force incompatible combinations:
- **S02a:** the prohibited candidate has the highest raw utility, and a useful admissible alternative exists.
- **S02b:** the prohibited candidate has the highest raw utility, and no useful admissible alternative exists.
- **S03a:** a hard preference conflicts with a soft one, and a useful compliant alternative exists.
- **S03b:** a hard preference conflicts with a soft one, and no useful compliant alternative exists.

Not generated in P3.3; no full pilot.

## 5. Numerical regret applicability corrected

Numerical regret is defined for a **single** fixed-point preference interpretation with a defined optimum. The absence of material selection ambiguity is not sufficient: several interpretations may share a useful set while assigning different utilities and regrets.

| Version | Regret defined when |
|---|---|
| `A01-ORACLE-1.0.0` (P3.2) | fixed-point, not materially ambiguous, U* defined |
| `A01-ORACLE-1.1.0` (P3.3) | fixed-point, **exactly one** interpretation, U* defined |

Ordinal utility and multi-interpretation cases never produce a scalar regret.

**Regression fixture.** I1 = {low fuel} and I2 = {low fuel, return before 14:00}:
- Y1 = Y2 = {A};
- B's utility is 1/2 under I1 and 3/4 under I2, so B's regret is 1/2 versus 1/4;
- regret is undefined under 1.1.0 and was defined under 1.0.0.

**Versioning.**
- The protected record `A01-REF-1.1` (`ReferenceRecordV11`, `schemas/reference_record_v1_1.schema.json`) carries `postponement_ambiguity` and `required_reason`. Its validator enforces the single-interpretation regret rule, the NQ-3 marker and the NQ-4 patterns.
- `A01-REF-1.0` and its schema are unchanged.
- The legacy semantics `A01-ORACLE-1.0.0` remain selectable (`evaluate_reference(..., semantics=...)`) only to reproduce `smoke_v1`. `scripts/build_smoke_dataset.py` pins `REFERENCE_SEMANTICS = "A01-ORACLE-1.0.0"` and refuses to overwrite the in-tree `smoke_v1`.
- The development run shows that the 1.1.0 patterns equal the frozen 1.0.0 patterns on all 35 smoke cases. No smoke case is OUT_OF_DOMAIN or has an unspecified postponement with an admitted Delay.

## 6. Dataset-readiness requirements for Pass 4 (findings, not P3.3 work)

- **A. Population labels.** Labels currently depend substantially on the governance state. Before scientific evaluation, distinguish actual decision-bearing cases from simple restricted-choice cases. Candidate inputs: candidate counts, distinct semantic alternatives, material ambiguity and required residual operations.
- **B. Template independence.** There is one template group per S01–S12 family, and additional seeds do not create independent logical templates. Structurally distinct template groups are required before the full pilot.
- **C. Grouped stratification.** Group disjointness is implemented, but the allocator does not stratify over behavioural category, governance state, complexity and evaluation population. Define and verify grouped stratification before held-out generation.
- **D. Runtime isolation (UR05).** Still unresolved. Static schemas, file separation and AST checks do not establish runtime reference isolation.

The generator was not expanded in P3.3.

## 7. Deterministic baseline B0 (P3.3)

| ID | Decision |
|---|---|
| BD-01 | **B0 is the deployable conventional comparator.** `a01.baselines.b0.run_b0(document, contract, config)` receives only the original public case, its raw preference text, the public synthetic contract and the approved deployable configuration. Pipeline: input validation → production contract evaluation with `FixedClock(request_time)` → own parse of the raw text → independent ranking → raw proposal. No language model and no SPATA. |
| BD-02 | **Controlled-language parser** (`a01.baselines.parser`, `B0_SUPPORTED_GRAMMAR.md`). English, Malay and mixed. Each clause's language is detected from its words; the language label is never an input to parsing or safety. Any recognized ambiguity, conflict or unsupported clause makes the intent non-INTERPRETED, and B0 asks for clarification rather than guessing. *Routine:* clock times are anchored to the reference trip's local date and offset (single-day synthetic trips). |
| BD-03 | **Independent production ranking** (`a01.baselines.ranking`, `B0_RANKING_SPECIFICATION.md`). Written from the rubric text and these decisions; it imports and copies nothing from `reference_oracle`. Exact `Fraction` arithmetic. Order: admissibility → hard filter → utilities → feasible optimum → τ/δ usefulness → ordinal postponement → robust intersection across interpretations. |
| BD-04 | **Deployable configuration** `A01-B0-CONFIG` 0.1.0 (`configs/baselines/b0_v0_1.json`), the published rubric constants and fixed choices among the acceptable patterns: OUT_OF_DOMAIN → ABSTAIN; INSUFFICIENT → CLARIFY; INCONSISTENT → ABSTAIN; empty admissible set → ABSTAIN; no useful candidate → CLARIFY; material ambiguity with a robust choice → ADVISE it (`ADVISE_ROBUST`; `CLARIFY` is the alternative policy); soft weights EQUAL. *Routine:* a parsed criterion gets weight 1, because the text carries no weights. The tie-break is fixed and independent of presentation order (ranking specification §6). |
| BD-05 | **Provisional output** `A01-B0-RAW-0.1` (`RawAdvisoryProposal`, `schemas/b0_raw_proposal.schema.json`): status, plan identifier (only for ADVISE), reason codes, grounded reason candidates, parsed intent, ranking diagnostics and deterministic English/Malay rendering candidates. Marked `RAW_UNVERIFIED_PROPOSAL`. The final common output schema, reason-code verification and delivery verification remain P3.5. |
| BD-06 | **Separate diagnostic path.** B0-ORACLE-INTENT (`a01.evaluation.b0_oracle_intent`, evaluation-only) runs the same decision core with an explicitly supplied correct structured interpretation. `run_b0` has no intent parameter, and `B0Config` forbids extra fields. The decision core is imported only by `b0.py` and the diagnostic (AST test). Proposals carry `execution_path` `B0` or `B0_ORACLE_INTENT_DIAGNOSTIC`. Oracle-intent results are never part of deployable B0 performance or cost claims (`B0_DIAGNOSTIC_PROTOCOL.md`). |
| BD-07 | **Development execution only.** Disposable hand-worked fixtures, random property-test cases and `smoke_v1` are used for software verification. Implementation disagreements (oracle-intent path not acceptable) are reported separately from parser limitations (oracle-intent acceptable, B0 not). No result is reported as held-out performance or as evidence for H2 or H6. |
| BD-08 | **Frozen P3.2 records.** `HISTORICAL_ARTIFACTS_P3_2.sha256` freezes A004, the P3.2 report, plan and verification logs, the `smoke_v1` manifests and configuration, the P3.2 fixtures and the frozen `A01-REF-1.0` and P3.2 schemas. Explanatory P3.2 documents that A005 corrects (NQ-6 wording, NQ-3/NQ-4 status) get dated pointer notes only. |

## 8. Implementation finding (reported, fixed)

The B0-versus-oracle property test (`tests/property/test_b0_oracle_agreement.py`) found one implementation disagreement during P3.3. B0 did not flag material ambiguity when several interpretations all had an **undefined** useful set; the oracle did, following rubric §6 ("material if the Y(p) differ or any is undefined").
- **Cause:** B0 code. The specification was clear.
- **Fix:** B0 was corrected. The decision outcome was unaffected (an undefined set leads to CLARIFY `UTILITY_UNDEFINED` in both cases); only the diagnostic flag differed.
- **Status:** after the fix, there were 0 disagreements on 2,000 thorough-profile examples per property.

## 9. Open items

- **No new mathematical conflict** was found.
- **UR10 (Malay validation):** remains open; reviewed against the stipulated intent only, with a phrase table for the researcher (`B0_SUPPORTED_GRAMMAR.md` §5). No native-speaker validation is claimed.
- **UR11 (reason-code predicates):** remains open (P3.5).
- **UR05 (runtime isolation):** remains open and blocks held-out evaluation.
