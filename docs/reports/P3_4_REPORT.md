# P3.4 report: T0–T3 representations (Amendment 006)

**Authorization:** "P3.3 Acceptance and P3.4 Implementation Authorization" (December 2026).
**Base:** `a3b743b`.
**Status:** implemented and verified on synthetic development data; committed locally, not pushed. P3.4 stops here.

ARTIFICIAL synthetic research software. Nothing below validates H1–H6, natural-language generalization, maritime safety or held-out performance. No model was downloaded or executed.

## 1. Summary

- **P3.4a, parser correction.** B0's parser is corrected by a systematic grammar boundary:
  - the five source-review phrases are no longer interpreted;
  - 312 systematic day-reference and condition variants are rejected;
  - previously supported statements still parse;
  - B0 0.2.0 gives the same `smoke_v1` development figures as 0.1.0.
- **P3.4b–d, representations.** Four representations share one typed interface, one instruction block and one semantics block:
  - T0 narrative;
  - T1 structured;
  - T2 production mask;
  - T3 static delegation D01–D05.
  Administrative metadata is kept separate from the payload.
- **P3.4e, independent checks.** Preservation, leakage and accounting checks run after each transformation. LK08 is active. On `smoke_v1` and the D05.3 fixture:
  - T2/T3 equal the production admissible set in 35/35 cases;
  - there are 0 false admissions and 0 false restrictions against the independent oracle;
  - there are 0 preservation defects and 0 leakage problems;
  - results are deterministic.
- **P3.4f.** The full suite gives 1806 passed and 1 skipped (LK10). mypy strict, ruff and format are clean; 12 schemas are current; `verify_source_integrity` and all five SHA-256 manifests pass; 21/21 mutants are killed.

**Recommendation: CONDITIONAL GO** for the researcher's review of P3.5 authorization (§8).

## 2. Deliverables

| Deliverable | Path |
|---|---|
| Amendment | `docs/implementation/amendments/AMENDMENT_006_REPRESENTATION_PROTOCOL.md` |
| Plan | `docs/implementation/P3_4_IMPLEMENTATION_PLAN.md` |
| Parser audit | `docs/implementation/B0_PARSER_AUDIT.md`; `B0_SUPPORTED_GRAMMAR.md` §7 |
| Representation register (with D03 crosswalk) | `docs/implementation/REPRESENTATION_REGISTER.md` |
| Field mapping | `docs/implementation/REPRESENTATION_FIELD_MAPPING.md` |
| Delegation and operation register | `docs/implementation/DELEGATION_OPERATION_REGISTER.md` |
| Preservation protocol | `docs/implementation/REPRESENTATION_PRESERVATION_PROTOCOL.md` |
| Registers | DR59–DR72 (`DECISION_REGISTER_AMENDMENTS.md`); P34-01..09 (`TRACEABILITY_LOG.md`); "P3.4 update" (`BLOCKERS_AND_MISSING_INPUTS.md`); limitations 18–24 (`KNOWN_LIMITATIONS_AMENDMENTS.md`); P3.4 addendum (`REFERENCE_ISOLATION_DESIGN.md`) |
| Code | `src/a01/representations/` (base, facts, semantics, instructions, operations, t0–t3); `src/a01/evaluation/{preservation,representation_leakage,representation_accounting}.py`; `src/a01/baselines/{parser,intent,proposal,decision}.py`; `scripts/run_representations_development.py`; `scripts/export_schemas.py` |
| Configs and schemas | `configs/representations/t{0..3}_v0_1.json`; `schemas/{representation_config,solver_payload,representation_result}.schema.json`; `schemas/b0_raw_proposal.schema.json` (RAW-0.2) |
| History | `docs/implementation/history/b0_v0_1_0/` (B0 v0.1.0 source identity); `schemas/history/p3_3/`; `docs/implementation/HISTORICAL_ARTIFACTS_P3_3.sha256` (40 entries) |
| Examples | `docs/reports/p3_4_examples/`: 4 committed hand-worked fixtures × T0–T3, payload plus metadata |
| Verification logs | `docs/reports/p3_4_verification/01–13` plus `09_mutation_checks.py` |

## 3. Decisions recorded (A006)

1. BD-04 response defaults are approved as versioned synthetic policies. They equal the frozen `b0_v0_1.json`. Correct-response scoring stays separate from useful advisory availability: a CLARIFY is not a delivered recommendation.
2. UR10 preliminary review is recorded; UR10 stays open:
   - the phrase table is accepted with qualifications;
   - strong "do not want to postpone" stays NOT_PREFERRED;
   - six template variants are proposed but not applied (v0.2.0 already parses them as intended; pinned);
   - S09 vague times are stipulated.
3. Parser boundary correction, versioning, and preservation of v0.1.0.
4. UR11-A is recorded as mandatory for P3.5; it is not implemented here.
5. T0–T3 register and D03 crosswalk. T3 is static delegation, not abstraction and not SPATA.
6. Sections 6–14: interface, T0/T1/T2/T3 semantics, preservation, empty sets, accounting and leakage, as specified.

Routine choices are listed in `P3_4_IMPLEMENTATION_PLAN.md` §2: identity lift, binding fields excluded, one instruction block, `ReferenceView` outside `a01`, a representation-specific leakage validator, committed examples from committed fixtures only, and the fractional-second rule.

**No new mathematical conflict arose.**

## 4. Verification (actual results; fresh environment `uv sync --locked`, Python 3.12.16)

| Log | Check | Result |
|---|---|---|
| 01 | environment, `uv lock --check`, fresh sync | pass |
| 02 | full pytest | **1806 passed, 1 skipped** (LK10 NOT APPLICABLE) |
| 03 | by marker | unit 1231; integration 348; property 18; regression 63; leakage 146 + 1 skipped; unmarked: none (exit 5 = no tests collected) |
| 04 | thorough Hypothesis (2000 examples per property) | 18 properties pass, including both representation properties (2000 passing each; 119 / 162 invalid draws) |
| 05 | ruff, ruff format, mypy strict | clean; 123 files formatted; 114 source files |
| 06 | schema export check | 12 schemas, 0 stale; history p3_1 4, p3_1_r1 4, p3_2 7, p3_3 9 |
| 07 | integrity | `verify_source_integrity` 28/28. `shasum -c`: MANIFEST 28, P3.1 17, P3.1-R1 13, P3.2 30, P3.3 40. Empty `git diff` vs `a3b743b` over originals, earlier manifests, contracts, fixtures, schema history, A001–A005, earlier reports, plans and logs, smoke_v1 manifests, B0 config and specs, `reference_oracle` |
| 08 | smoke_v1 rebuild (legacy semantics pinned) | 7/7 payload hashes equal the frozen manifests; in-tree overwrite refused |
| 09 | mutation checks | **21/21 killed**: 4 parser-boundary, 12 transformation, 5 evaluator/validator mutants |
| 10 | B0 0.2.0 development | 35/35 acceptable, oracle-intent 35/35, parse match 32/35, frozen patterns 35/35; equal to P3.3 |
| 11 | production vs oracle audit | 41 cases, 0 discrepancies |
| 12 | representation development | 35 smoke cases + 1 fixture; 0 problems; examples regenerate byte-identically |
| 13 | `make check` | pass |

**Mutation finding.** The first mutation run left mutant R11 (an arbitrary T3 delegation list accepted) alive. The configuration test was passing for the wrong reason: strict mode rejected a Python list before the delegation validator ran. The test now validates from JSON and matches the validator's message. On rerun, all 21 mutants are killed.

**Not executed:**
- model inference, token counts (no tokenizer), memory and energy measurement;
- runtime isolation tests (UR05);
- held-out or natural-text language evaluation;
- native-speaker review;
- the delivery verifier (P3.5);
- any scientific experiment.

## 5. Development results (smoke_v1, 35 cases; DEVELOPMENT EVIDENCE ONLY)

| | T0 | T1 | T2 | T3 |
|---|---|---|---|---|
| Candidates presented (total) | 189 | 189 | 69 | 69 |
| Equal to production set | — | — | 35/35 | 35/35 |
| False admissions / restrictions vs oracle | (120 non-admissible shown by design) / 0 | same | 0 / 0 | 0 / 0 |
| Explicit empty sets | 0 | 0 | 12 | 12 |
| Interpretations: PRESERVED / NO_ELIGIBLE_TRIP / ORDINAL | 22 / 12 / 4 | same | same | same |
| Scalar abstraction loss (only where regret is defined) | 0 in 16 cases; undefined in 19 | same | same | same |
| Loss of representability | 0 | 0 | 0 | 0 |
| Useful set: PRESERVED / no useful candidate | 15 / 20 | same | same | same |
| Residual operations n_o / depth / max out-degree | 9 / 8 / 2 | 9 / 8 / 2 | 6 / 5 / 2 | 5 / 5 / 2 |
| Residual clause evaluations (total) | 1116 | 1116 | 0 | 0 |
| Delegated derived values (total) | 0 | 0 | 0 | 1133 |
| Payload characters, median (min–max) | 15,683 (14,210–17,745) | 22,749 (20,420–26,015) | 20,570 (18,304–23,563) | 22,248 (18,532–27,445) |
| Transformation time, median | 0.56 ms | 0.59 ms | 1.02 ms | 0.98 ms |

**Interpretation limits:**
- Smoke data cannot show utility loss or false restriction, because the production and oracle sets agree (audit 41/0). Those outcomes are exercised only by hand-written reference views (`test_preservation.py`).
- 20 of 35 cases have no useful candidate. In these, a correct CLARIFY or ABSTAIN is not a delivered recommendation.
- Times are observed `perf_counter_ns` values on one machine, not resource claims.
- Payload characters are not tokens and not a cost model. The structured payloads are longer than the narrative.

## 6. Tests added or changed

**Added:**
- `tests/unit/baselines/test_parser_audit.py` (380);
- `tests/unit/representations/test_representations.py` (51);
- `tests/unit/representations/test_preservation.py` (13);
- `tests/leakage/test_representation_isolation.py` (56);
- `tests/integration/test_representations_development.py` (7);
- `tests/property/test_representation_properties.py` (2).

**Changed:**
- `test_parser.py`: one issue code;
- `test_public_export_isolation.py`: LK08 activated with positive and negative controls;
- `test_module_boundaries.py`: representations are no longer a later phase;
- `test_package_scaffold.py`: representations implemented; evaluation partial;
- `test_historical_artifacts.py`: P3.3 manifest; p3_3 schema history.

No expected value was copied from transformation or evaluator output.

## 7. Limitations (full list: `KNOWN_LIMITATIONS_AMENDMENTS.md` 18–24)

- The parser boundary is lexical and template-aware. Natural text will often be UNSUPPORTED, and the remaining false interpretations and unnecessary clarifications are pinned, not fixed.
- No solver evidence: nothing shows that T2/T3 help or that T0 and T1 are equally usable.
- T0 coverage is value-level; the wording was reviewed by reading only.
- The same implementer wrote the transformations and the independent checks.
- The instructions are provisional and untested with models.
- Static isolation only; UR05 open.

## 8. Recommendation: CONDITIONAL GO

**P3.4 is ready for review.** All required representations, checks, documents and freezes are in place, and the full verification passes. P3.5 (common delivery verifier, UR11 and UR11-A, P3.5 metrics) can proceed on authorization, subject to these conditions:

1. **P3.5 metrics.** They must separate correct-response scoring from useful advisory availability (A006 §1).
2. **UR11-A** must be enforced by the P3.5 verifier before any rendering is called verified.
3. **UR05** runtime isolation stays a blocking prerequisite for held-out evaluation.
4. **UR10** stays open. Any template change follows the proposals in A006 §2 as a new dataset version, not a `smoke_v1` edit.
5. **Pass 4 decisions** are still needed: empty-set invocation policy and tokenizer selection.

The next phase needs explicit researcher authorization.
