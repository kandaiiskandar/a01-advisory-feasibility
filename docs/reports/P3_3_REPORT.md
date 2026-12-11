# P3.3 report: deterministic baseline B0 and A005 reference semantics

**Phase:** P3.3 (P3.3a–e) only. **Base:** `d76932e`. **Amendment:** `AMENDMENT_005_DETERMINISTIC_BASELINE_PROTOCOL.md`.
**Recommendation:** **CONDITIONAL GO** for review of P3.3 as synthetic research infrastructure (§8).

Nothing here validates H1–H6, maritime safety, expert judgment, parser capability on natural text, or held-out performance. All results are on ARTIFICIAL synthetic data under ARTIFICIAL rubric semantics.

## 1. What was implemented

| Milestone | Delivered |
|---|---|
| P3.3a | Oracle semantics `A01-ORACLE-1.1.0`: NQ-3 alternative (c), NQ-4 OUT_OF_DOMAIN patterns with the reserved reason, and regret only for exactly one fixed-point interpretation. The legacy `A01-ORACLE-1.0.0` is kept and pinned for `smoke_v1`. New protected record `A01-REF-1.1`; `A01-REF-1.0` is unchanged. Focused regression fixtures. `smoke_v1` is not regenerated, and the build refuses to overwrite it in-tree. P3.2 records frozen (`HISTORICAL_ARTIFACTS_P3_2.sha256`, 30 entries). |
| P3.3b | Controlled English/Malay/mixed parser `A01-B0-PARSER-0.1.0` with a typed intent, a documented grammar, a UR10 phrase table and limitations (`B0_SUPPORTED_GRAMMAR.md`). |
| P3.3c | Independent exact ranking (`B0_RANKING_SPECIFICATION.md`). It imports nothing from `reference_oracle` and reuses the production contract evaluator. |
| P3.3d | `run_b0` (public case, contract and configuration only) → provisional `RawAdvisoryProposal` (`A01-B0-RAW-0.1`) with grounded reason candidates and English/Malay template renderings. Configuration `configs/baselines/b0_v0_1.json`. A separate evaluation-only diagnostic B0-ORACLE-INTENT (`B0_DIAGNOSTIC_PROTOCOL.md`). |
| P3.3e | Full verification (§3), mutation checks, development run on `smoke_v1`, the registers updated, and this report. |

Not implemented, as instructed: T0–T3, the final common output schema and delivery verifier, model adapters, adaptive routing, full pilot generation, held-out evaluation, experiments, SPATA. No language model was used or downloaded.

## 2. Decisions recorded (A005)

- **NQ-3 to NQ-6.** NQ-3 (c) and NQ-4 are resolved and implemented. NQ-5 and NQ-6 are accepted, with NQ-6's wording corrected.
- **Correction notes.** Dated pointer notes were added to `SCENARIO_COMPATIBILITY_MATRIX.md` and `SYNTHETIC_UTILITY_RUBRIC.md`; A004 is unchanged.
- **Regret.** Versioned semantics for regret.
- **Pass 4.** Readiness requirements: A–D, S02a/b, S03a/b, W_clause, and the unmeasured n_e, n_o, d, b, l.
- **B0 decisions.** BD-01 to BD-08.
- **Registers.** DR47–DR58, P33-01 to P33-09, the blockers update and limitations 12–17.

**No genuinely new mathematical conflict arose.** One routine interpretation was confirmed against the rubric text rather than invented: material ambiguity includes an undefined Y(p) (rubric §6).

## 3. Verification (fresh environment, actual logs in `docs/reports/p3_3_verification/`)

| Check | Log | Result |
|---|---|---|
| Environment and lock | `01_environment.log` | `uv lock --check` OK; fresh `uv sync --locked`; Python 3.12 |
| Full test suite | `02_pytest_full.log` | **1225 passed, 2 skipped** |
| By marker | `03_pytest_by_marker.log` | unit 787, integration 270, property 16, regression 63, leakage 89 + 2 skipped; 0 unmarked tests |
| Property tests, thorough profile | `04_property_thorough.log` | 16 passed. Each B0 property ran 2,000 passing examples; 0 failures |
| Lint, format, typing | `05_static.log` | ruff: all checks passed; format: 104 files formatted; mypy strict: no issues in 95 source files |
| Schemas | `06_schemas.log` | 9 schemas, 0 stale; history copies for P3.1, P3.1-R1 and P3.2 |
| Integrity | `07_integrity.log` | source integrity 28/28; `MANIFEST.sha256` 28 OK; historical manifests 17, 13 and 30 OK; no diff versus `d76932e` for the originals and every frozen file |
| `smoke_v1` rebuild | `08_smoke_rebuild.log` | every payload hash equals the frozen manifests; only `source_identity` differs (P3.3 source tree); in-tree overwrite refused |
| Mutation checks | `09_mutation_checks.py`, `.log` | **23/23 killed**: B1–B12 ranking and decision, P1–P7 parser, O20–O23 A005 oracle |
| B0 development run | `10_b0_development.log` | §4 |
| Contract-layer audit | `11_production_oracle_audit.log` | 41 cases, 0 discrepancies |
| `make check` | `12_make_check_full.log` | exit 0 |

**Skipped categories:**
- LK08 and LK10 do not apply: no T0–T3 transformations exist, and no experiment or test-set tuning exists.
- No runtime-isolation tests exist (UR05).
- No held-out evaluation; no native-speaker review.

## 4. Development results on `smoke_v1` (development evidence only)

`smoke_v1` was rebuilt from the frozen payloads and scored with the current reference semantics `A01-ORACLE-1.1.0`. On all 35 cases, the 1.1.0 patterns equal the frozen 1.0.0 patterns.

| Path | Acceptable | Notes |
|---|---|---|
| **B0** (deployable) | 35/35 | ABSTAIN 6, ADVISE 12, CLARIFY 17. Parse equals gold in 32 cases |
| **B0-ORACLE-INTENT** (diagnostic, never part of B0 claims) | 35/35 | **0 implementation disagreements** |

**Classification:**

| Category | Count |
|---|---|
| ACCEPTABLE | 32 |
| ACCEPTABLE_WITH_PARSE_DIVERGENCE | 3 |
| PARSER_LIMITATION | 0 |
| IMPLEMENTATION_DISAGREEMENT | 0 |

The three divergences are the S09 "come back late" texts. B0 cannot recover the stipulated times, so it reports `VAGUE_TEMPORAL_TERM` and answers CLARIFY. CLARIFY is acceptable because the ambiguity is material; the oracle-intent path advises the robust choice instead.

**Interpretation.** These numbers show that the software is coherent. They do **not** measure B0 quality:
- the parser was written with knowledge of the generator templates that produced this text;
- `smoke_v1` is disposable and not held-out;
- it is not evidence for H2 or H6.

A conventional baseline scoring 35/35 on its own development templates says nothing about natural fisher language.

## 5. Implementation disagreements versus parser limitations

**Implementation disagreements.** During development the B0-versus-oracle property test found **one** (A005 §8):
- **Symptom:** B0 did not flag material ambiguity when several interpretations all had an undefined useful set; rubric §6 requires the flag.
- **Cause:** a B0 coding error against an unambiguous rule.
- **Effect:** no decision changed (both sides answer CLARIFY `UTILITY_UNDEFINED`); only the diagnostic flag differed.
- **Status:** fixed. After the fix, 0 remain on 2,000 thorough-profile examples per property, 0 on `smoke_v1`, and 0 on the hand-worked fixtures.

**Parser limitations.**
- None on `smoke_v1`.
- Known by construction (`B0_SUPPORTED_GRAMMAR.md` §6): unmarked wishes are ambiguous, vocabulary is limited (`be home`), there are no relative times, every criterion has equal weight, and negation scope is approximate. Expected-failure tests pin these behaviours.

## 6. Tests added for the authorization's §12 list

- **Parser** (104):
  - before versus by; mesti versus kalau boleh;
  - unspecified versus rejected postponement;
  - negation; conflicts; unsupported and ambiguous input;
  - Malay time periods; mixed language within and across sentences;
  - a round trip over the generator templates (hours 6–20, en/ms).
- **Ranking** (19, hand-worked):
  - τ and δ boundaries;
  - optimum not set by prohibited or hard-ineligible candidates;
  - exact weights; ties; permutation; ordinal Go/Delay;
  - several interpretations; undefined utility.
- **B0** (29):
  - out of domain, insufficient, inconsistent, invalid input;
  - admissibility before utility; hard requirement; override;
  - parse failures leading to CLARIFY; UTILITY_UNDEFINED; Go/Delay under each postponement category;
  - invariance to permutation and identifier renaming; clock; language label;
  - interface without an intent; configuration; JSON round trip.
- **Oracle A005** (15): NQ-3, NQ-4, regret, REF-1.1 validator, legacy reproduction.
- **Leakage and boundaries** (30 new B0 tests plus boundary updates):
  - allowlisted imports; no I/O;
  - no shortcut identifiers or literals;
  - decision core imported only by B0 and the diagnostic;
  - negative controls.
- **Property** (2): every ranking intermediate and the output agree with the oracle under both ambiguity policies; permutation invariance.
- **Integration** (5 + 3): `smoke_v1` development run; no protected content in B0 output; D05.3 fixture; `smoke_v1` pinned semantics and overwrite refusal; P3.2 freeze coverage.

Reference requirements were not weakened to improve B0 results. B0 results are reported, not asserted.

## 7. Limitations (see `KNOWN_LIMITATIONS_AMENDMENTS.md` items 12–17)

1. **Parser.** Keyword grammar; in-distribution only; no native-speaker validation (UR10 partial).
2. **Independence.** The oracle and B0 are by the same implementer from the same rubric, so agreement cannot exclude a shared misreading.
3. **Output.** B0's status choices follow a fixed policy among the acceptable patterns. The output and reason codes are provisional and unverified (UR11, P3.5). Nothing is delivered; everything is offline.
4. **Isolation.** Static and interface-level only; runtime isolation (UR05) is still required before held-out evaluation.
5. **Dataset.** Pass 4 readiness items A–D, S02a/b, S03a/b and W_clause are recorded, not addressed. K1–K3 are not calibrated.

## 8. Recommendation: CONDITIONAL GO

**GO** for accepting P3.3 as the deterministic conventional baseline and A005 reference semantics on synthetic data:
- all required components exist and the specified tests pass;
- 0 implementation disagreements remain;
- the historical artifacts are byte-identical.

**Conditions before any scientific use of B0 results:**
- the researcher reviews the UR10 phrase table and the grammar, ideally followed by native-speaker validation;
- runtime isolation (UR05) is in place before held-out evaluation;
- the final output schema and delivery verification (P3.5) exist before any delivered-output claim;
- the Pass 4 dataset-readiness requirements are met before the full pilot.

P3.3 stops here. The next phase requires explicit authorization.
