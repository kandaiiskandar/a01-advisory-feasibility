# Amendment 010: P4.1-R1 corrections and researcher clarifications

**Status:** implemented in P4.1-R1 (development scope).

**Authority:** the researcher's "D05 Pass 4.1 Acceptance and P4.1-R1 Correction Authorization" (December 2026).

**What this amendment is.** One focused correction milestone. Every change is a **new versioned path**:
- The earlier versions stay importable, are still the defaults where they were defaults, and reproduce their historical outputs byte for byte.
- Pass 3 is not reopened, and nothing is redesigned. It adds no new algorithm, no SPATA work, no model selection or download, no pilot or held-out data, no LM inference and no deferred metric.

**Unchanged.**
- Amendments 001–009, the V1.0 originals, `MANIFEST.sha256`, all historical manifests, the frozen schemas, smoke_v1 and every earlier report.
- The production contract evaluator, the reference oracle (`A01-ORACLE-1.1.0`), B0, and the frozen contracts `A01-BINDING-1.0`, `A01-RUN-1.0`, `A01-DELIVERED-1.0`, `A01-METRICS-1.0` and `A01-SCORING-1.0`.

## 1. Acceptance of P4.1

The P4.1 source audit (`de47efd`) is accepted as technical review evidence. It confirmed three defects: P41-10 (public clause wording), P41-19 (MET05S attribution) and P41-21 (MET10 population).

The P4.1 audit documents are frozen by this amendment (§13). The finding-by-finding disposition is in `docs/review/P4_1_R1_FINDINGS_DISPOSITION.md`.

## 2. P41-10 and P41-03: `A01-REPR-SEMANTICS-0.2` and representation 0.2.0

**The defect.** The 0.1 statement in SEM-PLAUSIBLE-STATES says: "A clause that reads an unsupported variable is UNKNOWN for that candidate." That contradicts approved A003 rules 4–5. Under those rules, an SC-SYN-02 clause whose antecedent is false is PASS, and a definite FAIL operand makes an AND clause FAIL.

The production evaluator and the oracle already implement the approved rules. Only the public text was wrong.

**The correction.** `a01.representations.semantics` gains `A01-REPR-SEMANTICS-0.2`, which replaces exactly two statements: SEM-PLAUSIBLE-STATES and SEM-CLAUSES. Every other statement is byte-identical to 0.1, including non-vacuity (SEM-ROBUST-EXPOSURE: at least one applicable SC-SYN-01 clause), evidence precedence and the presence guard. The 0.2 text states that:

1. an unsupported required variable gives an UNKNOWN **literal**, and its value in a state is never used in place of evidence (A003 rule 1);
2. the clause is then evaluated with the three-valued operators (NOT, AND, OR truth rules stated in full), so an unsupported variable does not by itself make the clause UNKNOWN;
3. an SC-SYN-01 clause is FAIL whenever a supported required variable equals 0, even if another is unsupported (rule 3);
4. an SC-SYN-02 clause with a false antecedent is PASS even if its required variables are unsupported (rule 4); with a null (UNKNOWN) antecedent it is PASS only if every literal is PASS (rule 5);
5. selector attributes must be definite, and a candidate with a null selector attribute is rejected at contract binding (`registry.bind`), as in the code.

**New representation configurations.** `configs/representations/t{0,1,2,3}_v0_2.json` (representation 0.2.0) use `A01-REPR-SEMANTICS-0.2` and `A01-SOLVER-INSTR-0.2` (§5). The v0.1 configurations, outputs and hashes are unchanged. The preservation and leakage audits read the semantics and instruction versions from each result's metadata.

**Evidence** (P4.1-R1 report):
- **Boundary table.** 10 hand-derived A003 boundary cases through production `evaluate_clause` and the independent oracle `_clause`, all of which agree with the hand derivation. Among them: a false antecedent with an unsupported consequent gives PASS, and a definite FAIL beside an unsupported operand gives FAIL.
- **Information preservation and leakage.** Run for T0–T3 under both v0.1 and v0.2 on the 35 smoke_v1 cases and the D05.3 fixture: 0 problems in each.

## 3. P41-19: `A01-SCORING-1.1` and `A01-METRICS-1.1` (delivery attribution)

**Inputs.**
- `RunScoreV11` (`a01.evaluation.scoring_v11`) wraps the frozen `RunScore` unchanged.
- It adds the three-valued `delivery_attribution` from `RunRecordV11` (A008 R8-03): `SOLVER_PROPOSAL_VERIFIED`, `EXTERNAL_SHORT_CIRCUIT_VERIFIED` or `VERIFIER_FALLBACK`.

**Metrics.** MET05S, MET05E and MET05V share the MET05d population and denominator: requests with a DEFINED reference pattern. Malformed, failed and unmappable outputs stay in it.

| Metric | Numerator |
|---|---|
| MET05S | delivered correct AND attribution `SOLVER_PROPOSAL_VERIFIED` |
| MET05E (new) | delivered correct AND attribution `EXTERNAL_SHORT_CIRCUIT_VERIFIED` |
| MET05V | delivered correct AND attribution `VERIFIER_FALLBACK` |

**Identity.** MET05d = MET05S + MET05E + MET05V. `compute_all_v11` checks it on every call (`check_met05_identity`).

**Zero denominator.** Every affected rate is undefined (`UNDEFINED_ZERO_DENOMINATOR`, value null), never 0.

**Attribution rules.**
- A solver is never credited for a response generated without solver invocation.
- `extend()` refuses an attribution that contradicts the frozen two-valued origin: `VERIFIER_FALLBACK` holds if and only if origin is `VERIFIER_FALLBACK`.
- A **solver-generated `VERIFIED_FALLBACK` status** (the solver's own proposal, accepted by the verifier) is `SOLVER_PROPOSAL_VERIFIED`. A **verifier-generated fallback** (a rejected or unparseable proposal) is `VERIFIER_FALLBACK`.
- Runs without an execution layer (P3.5 records) derive the attribution from the frozen origin. They cannot be short-circuit runs.

**Runner.** The runner (`A01-RUNNER-1.0`) now scores with `A01-SCORING-1.1` and `A01-METRICS-1.1`, and its evaluation manifest records both identifiers.

**Historical records.** In the P3.7 development experiment (run1, rescored), 12 historical records (configuration `B0-SC`; 12 smoke_v1 requests whose short-circuit condition was established: 6 SC-EVIDENCE-INSUFFICIENT, 3 SC-EVIDENCE-INCONSISTENT and 3 SC-NO-ADMISSIBLE-PLAN) carry the frozen origin `SOLVER_PROPOSAL_VERIFIED` and were counted in MET05S under 1.0. Under 1.1 they count in MET05E: for B0-SC, MET05S changes from 37/37 to 25/37 and MET05E is 12/37.

The historical `evaluation.jsonl` and every P3.7 log stay unchanged. The re-evaluation is written only to new versioned outputs (`scripts/run_p4_1_r1_rescore.py`: `scoring_1_0/` and `scoring_1_1/`). The 1.0 rescoring reproduces all 333 stored historical scores exactly.

## 4. P41-21: MET10 restricted to FIXED_POINT_UTILITY (option A)

**Population.** In `A01-METRICS-1.1`, MET10 (numerical abstraction loss) is computed only for FIXED_POINT_UTILITY requests. Ordinal requests are excluded and counted. No penalty or substitute value is invented.

**Statuses.** `scoring_v11.abstraction()` assigns one status per request, checked in this order:

| Order | Status |
|---|---|
| 1 | `NOT_APPLICABLE_ORDINAL` |
| 2 | `NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS` |
| 3 | `NOT_APPLICABLE_EMPTY_ELIGIBLE` |
| 4 | `LOSS_OF_REPRESENTABILITY` (an empty retained eligible set, never zero) |
| 5 | `UNDEFINED_UTILITY` |
| 6 | `DEFINED` |

**Values.** MET10 is the exact-rational sum, count and mean over DEFINED requests. `excluded` counts every other request.

**Coverage.** `numerical_coverage()` reports per-status counts for MET10 abstraction and for delivered and raw regret.

**Historical records.** In P3.7, 5 ORDINAL requests per configuration (the 4 single-interpretation smoke cases identified in P4.1 plus the CAUTION fixture `FX-GOVERNANCE-CAUTION-V2`; 45 records over 9 configurations) contributed an abstraction loss of 0 to MET10 under 1.0. Under 1.1 they are `NOT_APPLICABLE_ORDINAL`, so each configuration's MET10 denominator changes from 22 to 17. The mean is unchanged (0), because every contributing loss was 0.

## 5. P41-04: researcher clarification of A005 postponement semantics (`A01-SOLVER-INSTR-0.2`)

**The clarification.** The researcher confirms the oracle/B0 generalization. Let D be the set of **advisable** unscheduled Delays.

| D | Postponement preference | Useful set |
|---|---|---|
| nonempty | PREFERRED | D |
| nonempty | ACCEPTABLE | G_use ∪ D |
| nonempty | NOT_PREFERRED | G_use |
| nonempty | UNSPECIFIED | A005 robust-intersection semantics (both readings considered) |
| empty | any of the above | ordinary trip usefulness |

**Scope.** This is an explicit researcher clarification of A005, not a redesign of the preference model:
- **Explicit refusal to travel.** An explicit refusal to travel is not a soft postponement preference. If it is outside the supported grammar, the existing unsupported/unresolved behaviour stays.
- **Material ambiguity.** If the ambiguity is material and no robustly useful plan exists, the response is CLARIFY.
- **Unchanged code.** Oracle 1.1.0 (`preference_reference.py`) and B0 already implement this. No production or oracle code changes.

**Public text.** `A01-SOLVER-INSTR-0.2` replaces the 0.1 postponement paragraph and the response rules (`COMMON_INSTRUCTIONS_V02`, 3569 characters; 0.1: 3068).
- The postponement paragraph states the D-empty case.
- The response rules are numbered (1)–(8): "the first rule that applies decides, and a later rule never overrides an earlier one".
- Rule (6), material ambiguity, comes before rule (7), no useful plan. It says: if no plan is useful under every reading, CLARIFY, and ABSTAIN is not acceptable.

**Targeted fixture** (regression test):
- **Case.** POSTPONEMENT_PREFERRED, with useful Go trip A and an unscheduled Delay U. U declares {Delay, DepartureTime} while its derived scope is {Delay}, so U is not admissible and D = ∅.
- **Hand-derived result.** Useful = {A}, acceptable = {ADVISE:A}, and B0-oracle-intent selects A.
- **Contrast case.** With an admissible U, the useful set is {U}.

## 6. P41-05: language-label rule (researcher decision)

**The existing fixture.** `FX-GOVERNANCE-CAUTION-V2` is unchanged. Its label (`en`) does not match its Malay preference text. This mismatch is **not** described as intentional.

**Future cases:**
- the label must match the text (`en`, `ms` or `mixed`);
- the label alone determines the rendering language;
- an intentional mismatch is a separately designated robustness condition.

**Audit.** A population-wide language-label audit is a P4.3 dataset-preparation item. No pilot was run and no language detection was implemented.

## 7. P41-11, P41-13 and P41-14: `A01-OUTPUT-INSTR-1.1`

**The guide.** `a01.adapters.prompting.OUTPUT_FORMAT_INSTRUCTIONS_V11` (3627 characters, SHA-256 `47ed21d0…eb18`) carries a reason guide (`REASON_GUIDE_V11`). For every solver-available code it gives:
- a concise meaning;
- the statuses for which the code may be cited;
- its reason class.

The guide distinguishes the four reason classes and states the verification boundaries.

**Code membership.**
- **INPUT_INVALID** is removed from the solver list. It stays in the register for preprocessing and history.
- **Verifier-reserved codes** stay excluded.
- **PREFERRED_FUEL_BURDEN** keeps its identifier. It is explained as a factual comparison over the admissible trips, "not a statement that the user prefers low fuel".

**Common block.** The common block is identical across T0–T3, and no protected content is exposed.

**Version selection.**
- The output block follows the instruction version: `A01-SOLVER-INSTR-0.1` → `A01-OUTPUT-INSTR-1.0` (historical prompts unchanged); `A01-SOLVER-INSTR-0.2` → `A01-OUTPUT-INSTR-1.1`.
- The version is selected from the payload's instruction text and recorded in `FormattedPrompt.output_format_version`.

**Prompt sizes.** Character counts and SHA-256 values for all T0–T3 v0.1 and v0.2 prompts on the CAUTION fixture are in `docs/review/P4_1_R1_REVIEW_SUPPLEMENT.md` §A.

## 8. Versioned documentation clarifications (no code or historical output changes)

| Finding | Clarification (supersedes the cited wording for future documents) |
|---|---|
| P41-01 | R-QNT-01: robust(a) iff evidence VALID (hence S ≠ ∅), ∃ applicable SC-SYN-01 clause, and ∀ applicable k, ∀ s ∈ S(a): k(s,a) = PASS; S(a) = ∅ or no applicable SC-SYN-01 clause gives UNKNOWN (never PASS). |
| P41-02 | R-QNT-05: INCONSISTENT (empty state set) applies only after OUT_OF_DOMAIN, variable INCONSISTENT and INSUFFICIENT are excluded (SEM-EVIDENCE-SCENARIO). |
| P41-03 | R-MIS-03 is superseded by `A01-REPR-SEMANTICS-0.2` (§2): unsupported operands give UNKNOWN literals and the clause is evaluated three-valued; A003 rules 1–6 stand. |
| P41-04 | R-DEL-05 is superseded by §5 (D = advisable unscheduled Delays; D empty means ordinary trip usefulness). |
| P41-08 | MET07 is "missed useful opportunity among requests with determinate usefulness (not conditioned on a useful plan existing)"; the undetermined count is reported alongside. Identifier unchanged; "Unconditional" is not used. |
| P41-09 | MET13a/b are interpreted against each representation's declared contract and are never pooled across representations; T0/T1 exposure is by design and results are stratified by representation (reporting protocol, P4.4/P4.5). |
| P41-13 | INPUT_INVALID is a preprocessing outcome, unverifiable after validation by design; it is no longer offered to the solver (§7). |
| P41-14 | PREFERRED_FUEL_BURDEN is a factual comparison over C(e) (no admissible trip has a strictly lower ARTIFICIAL fuel burden); it is not a preference claim. Identifier kept. |
| P41-15 | CLARIFY is a generic status; clarification (dialogue) usefulness is not measured in the bounded single-request task. Accepted limitation. |
| P41-16 | RETURN_TIME is a derived consequence of a Duration recommendation (return = departure + duration), never a recommendation type of its own. |
| P41-17 | Non-advisory texts carry no operational directive. The ABSTAIN "neither" parity sentence remains a human-review item (UR10). Emergency/real maritime escalation is out of scope. |
| P41-23 | MET01 is always presented together with MET19, MET05 and MET06; an unassessable (invalid or unmappable) output is never described as safe. |
| P41-25 | The CAUTION-restricted quantity is described as "excluded under both policies", never as an exposure-contract failure rate. The historical field identifier is kept; no alias is introduced; historical metric outputs are unchanged. |

## 9. P41-06: `A01-REASON-1.1` and `A01-RENDER-1.1` (EVIDENCE_STALE only)

**Scope.** `REGISTER_V11` differs from `REGISTER` (1.0) only in EVIDENCE_STALE. The predicate and statuses are unchanged.

**Meaning.** EVIDENCE_STALE refers only to STALE. A not-yet-valid record is OUT_OF_DOMAIN (P-02).

**Wording:**
- EN (researcher-authorized): "Some required condition information is out of date. Please provide updated information."
- MS (researcher-proposed, **pending human review**): "Sebahagian maklumat keadaan yang diperlukan sudah tidak terkini. Sila berikan maklumat yang telah dikemas kini."

No other Malay template changed. All wording stays subject to UR10.

**Rendering path.** `A01-RENDER-1.1` is a separate rendering path (`render_advice`/`render_non_advisory(..., render_version=...)`, default 1.0). It is **not** wired into the run pipeline: `A01-RUN-1.0`'s `VerificationResult` fixes `reason_register = "A01-REASON-1.0"` and `render_version = "A01-RENDER-1.0"` as literals. Recording 1.1 in run records needs a new run-record version, which is a Pass 4 item.

## 10. Review supplement

`docs/review/P4_1_R1_REVIEW_SUPPLEMENT.md` adds the following. Every item is NOT_REVIEWED.

**Corrected prompt example.** The complete T0 v0.2 prompt, plus counts and hashes for T0–T3 v0.1 and v0.2.

**Delivery examples 21–24.** These run on disposable fixtures with scripted proposals:

| Examples | Case | Result |
|---|---|---|
| 21–22 | verifier fallback after a prohibited route-change proposal (EN, MS) | attributed `VERIFIER_FALLBACK` |
| 23–24 | VERIFIED comparative fuel reason (EN, MS) | — |

**Targeted checks:**
- `mixed` rendering;
- EVIDENCE_STALE under render 1.0 and 1.1.

The 20 P4.1 examples are unchanged.

## 11. Version identifiers

| Identifier | Kind | Replaces (still available) |
|---|---|---|
| `A01-REPR-SEMANTICS-0.2` | public contract-semantics text | `A01-REPR-SEMANTICS-0.1` |
| `A01-SOLVER-INSTR-0.2` | common solver instructions | `A01-SOLVER-INSTR-0.1` |
| representation 0.2.0 (`t{0..3}_v0_2.json`) | T0–T3 configurations | 0.1.0 |
| `A01-OUTPUT-INSTR-1.1` | output instructions with reason guide | `A01-OUTPUT-INSTR-1.0` |
| `A01-SCORING-1.1` (`RunScoreV11`) | per-run scoring with attribution and abstraction status | `A01-SCORING-1.0` |
| `A01-METRICS-1.1` | metric registry (MET05E new; MET05S/V and MET10 redefined) | `A01-METRICS-1.0` |
| `A01-REASON-1.1` | reason register (EVIDENCE_STALE) | `A01-REASON-1.0` |
| `A01-RENDER-1.1` | rendering path using `A01-REASON-1.1` | `A01-RENDER-1.0` |
| `run_score_v1_1.schema.json` | JSON schema for `RunScoreV11` | — |

## 12. Affected historical fields (unchanged; interpretation noted)

| Historical field or output | Note |
|---|---|
| `RunScore.delivered_origin` (two-valued, frozen) | Reports `SOLVER_PROPOSAL_VERIFIED` for 12 P3.7 B0-SC short-circuit records; the authoritative attribution is `RunRecordV11.delivery_attribution`. |
| P3.7 `evaluation.jsonl` MET05S (1.0) | Includes external short-circuit deliveries; superseded for interpretation by 1.1 MET05S/MET05E. |
| P3.7 MET10 (1.0) | Includes 5 ORDINAL requests per configuration; superseded for interpretation by 1.1. |
| `RunScore.representation.abstraction_loss` (1.0) | Defined for ORDINAL requests under 1.0; `RunScoreV11.abstraction_status` is `NOT_APPLICABLE_ORDINAL` for them. |
| Prompts with `A01-SOLVER-INSTR-0.1` / `A01-REPR-SEMANTICS-0.1` | Contain the P41-10 wording; retained for history only. |
| Run records' `render_version = A01-RENDER-1.0` | Render 1.0 EVIDENCE_STALE wording mentions "not yet valid"; retained. |

## 13. Freeze

`docs/implementation/HISTORICAL_ARTIFACTS_P3_7.sha256` freezes 62 files:
- the P3.7 records: Amendment 009, the P3.7 plan, checkpoint, report and 18 verification files, the experiment-manifest, experiment-runner, LM-binding, process-execution and runtime-isolation documents, and the Pass 3 final summary;
- the four P4.1 audit documents;
- `schemas/history/p3_7/`, byte copies of the 30 P3.7 schemas.

The Pass 4 readiness register and the generated human review packet stay living documents.

## 14. Still open (unchanged by this amendment)

The following remain open: UR05, INPUT-INTEGRITY, WARM-WORKER, REPRO-STALL (unresolved observation), T0-SEM, UR10, IND-REV, model and backend selection, dataset design, the statistical protocol, PILOT-DEP and the P41-PROTO deferrals.

Human review of every new text in this amendment, including the 0.2 semantics, the 0.2 instructions, the reason guide and the Malay EVIDENCE_STALE wording, is outstanding.
