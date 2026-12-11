# P3.4 implementation plan: T0–T3 representations (A006)

**Authorization:** "P3.3 Acceptance and P3.4 Implementation Authorization".
**Base:** `a3b743b`.
**Scope:** P3.4a–f only.

**Out of scope:**
- the final common delivery verifier, UR11-A enforcement and actual model adapters;
- adaptive routing, adaptive representations, joint selection and SPATA;
- full pilot generation, held-out evaluation and scientific experiments;
- any model execution or download;
- maritime thresholds;
- changes to `smoke_v1`.

## 1. Milestones

| Milestone | Content | Main files |
|---|---|---|
| P3.4a | Bounded B0 parser audit and correction (grammar boundary); versioning B0 0.2.0 / parser 0.2.0 / intent 0.2 / RAW-0.2; v0.1.0 source identity preserved; P3.3 schemas copied | `src/a01/baselines/{parser,intent,proposal,decision}.py`; `docs/implementation/history/b0_v0_1_0/`; `schemas/history/p3_3/`; `B0_PARSER_AUDIT.md`; `B0_SUPPORTED_GRAMMAR.md` §7; `tests/unit/baselines/test_parser_audit.py` |
| P3.4b | Common typed interface; T0 narrative; T1 structured; common instructions and contract semantics | `src/a01/representations/{base,facts,semantics,instructions,t0_narrative,t1_structured,__init__}.py`; `configs/representations/t{0,1}_v0_1.json` |
| P3.4c | T2 contextual masking with the production evaluator | `t2_masked.py`; `t2_v0_1.json` |
| P3.4d | T3 static deterministic delegation D01–D05; operation register | `t3_delegated.py`, `operations.py`; `t3_v0_1.json`; `DELEGATION_OPERATION_REGISTER.md` |
| P3.4e | Independent preservation, leakage and accounting; LK08; development driver; examples | `src/a01/evaluation/{preservation,representation_leakage,representation_accounting}.py`; `scripts/run_representations_development.py`; tests in `unit/representations`, `leakage`, `integration`, `property`; `docs/reports/p3_4_examples/` |
| P3.4f | Schemas, freeze of P3.3 records, registers, verification, commit, review bundle | `scripts/export_schemas.py`; `HISTORICAL_ARTIFACTS_P3_3.sha256`; registers; `docs/reports/p3_4_verification/`; `P3_4_REPORT.md` |

## 2. Routine choices (A006 marks them *routine*)

- **Identity lift.** Abstract choice id = original plan id; the retained order is the original order.
- **Binding fields.** Case id, snapshot id, schema version and contract reference are excluded from every payload.
- **Shared text.** One instruction block for T0–T3; only a one-sentence representation note differs. The response-rule text follows the oracle's acceptable patterns (not only B0's defaults), so that it does not favour B0's choices.
- **T2 content.** T1 plus the mask plus a minimal certification block. All evidence and the full contract stay visible.
- **T3 content.** T2 plus D01–D05; no further removal.
- **Preservation placement.** The evaluation lives in `a01.evaluation` and takes a plain `ReferenceView`, which is built by scripts and tests from the oracle result, so `a01` never imports the oracle.
- **Leakage validator.** A representation-specific validator, because the public rubric text legitimately uses words ("useful", "admissible") that the P3.2 export checker treats as protected.
- **Committed examples.** Built from committed hand-worked fixtures only; `smoke_v1` case payloads stay out of Git (DR20).
- **Fractional seconds.** Durations and shifts are null if not a whole number of seconds; the evaluator applies the same rule independently.

## 3. Deviations from IMPLEMENTATION_PLAN.md and D05 Pass 3

- D05 Pass 3 names `TaskRepresentation.transform(case)`. P3.4 uses module-level `transform(document, contract, config)` functions plus a registry (`a01.representations.TRANSFORMS`), so the contract and configuration are explicit inputs.
- D03's T3 also admits "established property-preserving abstraction". P3.4 implements static deterministic delegation only (A006 §5).
- "Complexity measurements" are the external counts of `DELEGATION_OPERATION_REGISTER.md` §5. n_e and l (D04 §8) are not computed as scalars: the counts of presented evidence and candidates and the payload length are reported separately.
- No model execution: invocation policy and solver sufficiency remain Pass 4 / later phases.
