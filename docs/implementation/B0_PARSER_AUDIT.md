# B0 parser audit and bounded correction (P3.4a; A006 §3)

**Scope:** the B0 controlled-language parser only. This is development work on disposable fixtures: no held-out language evaluation and no unrestricted NLU. UR10 (native-speaker review) remains open.
**Versions:** `A01-B0-PARSER-0.1.0` (P3.3, `a3b743b`, preserved) → `A01-B0-PARSER-0.2.0`. B0 `A01-B0-0.1.0` → `A01-B0-0.2.0`; intent `A01-B0-INTENT-0.1` → `0.2`; raw proposal `A01-B0-RAW-0.1` → `0.2`. The decision core, ranking, templates and configuration are unchanged.

## 1. Findings from the source review

Parser 0.1.0 returned `INTERPRETED`, with no issue, for five phrases whose meaning it does not represent:

| # | Phrase | 0.1.0 reading | Defect |
|---|---|---|---|
| 1 | I must be back before 3 pm tomorrow. | hard return before 15:00 **on the reference date** | relative day discarded |
| 2 | I do not prefer a plan that uses less fuel. | soft LOW fuel | negation reversed |
| 3 | I would prefer to postpone unless the trip is short. | postponement PREFERRED | exception ignored |
| 4 | I must be back before 3 pm only if my brother calls. | unconditional hard return | condition ignored |
| 5 | Saya mesti balik sebelum pukul 3 petang esok. | hard return before 15:00 on the reference date | relative day (`esok`) discarded |

**Root cause:** the parser was keyword-driven. A clause whose topic keyword and time it recognized was treated as fully understood, even when other words changed its meaning. The defect is in the method, so it cannot be fixed by listing these five sentences.

## 2. Correction: a systematic grammar boundary

A clause contributes a statement only if it is **completely** covered by the controlled grammar (`ClauseParse.coverage = COMPLETE`). Keyword recognition alone (`PARTIAL`) contributes nothing and records an issue. The boundary checks are listed in `B0_SUPPORTED_GRAMMAR.md` §7.2:
- day references;
- conditions and exceptions, except the supported hedges;
- postponement hedges outside postponement clauses;
- words outside a closed lexicon;
- unrepresentable negations;
- a vague term beside a time.

All new issue codes (`UNSUPPORTED_DAY_REFERENCE`, `UNSUPPORTED_CONDITION`, `NEGATED_PREFERENCE`, `UNRECOGNIZED_WORDS`) map to status `UNSUPPORTED`. One unsupported clause makes the whole intent non-INTERPRETED, so B0 asks for clarification (`CLARIFY`, `PREFERENCE_UNSUPPORTED`) instead of guessing. This is the conservative direction required by A006 §3.

## 3. Tests (`tests/unit/baselines/test_parser_audit.py`)

| Group | Content | Count |
|---|---|---|
| Source-review rows | the five phrases: UNSUPPORTED, the expected issue code, an empty interpretation, PARTIAL coverage | 5 |
| Positive control for the variants | 13 English and Malay base statements (hard/soft return, soft departure, low fuel, postponement preferred/acceptable) parse unmodified | 13 |
| Day references | every base × 12 day references (EN/MS, weekdays, dates) → UNSUPPORTED_DAY_REFERENCE, nothing interpreted, PARTIAL with the right topic | 156 |
| Conditions and exceptions | every base × 12 conditions (EN/MS) → UNSUPPORTED_CONDITION, nothing interpreted | 156 |
| Hedge scope | `if needed` / `kalau perlu` on return, departure or fuel → UNSUPPORTED_CONDITION | 5 |
| Negated fuel | 7 EN/MS negated fuel preferences → NEGATED_PREFERENCE, never reversed | 7 |
| Double or unrepresentable negation | 5 phrases → NEGATED_PREFERENCE | 5 |
| Other | vague term beside a time; unrecognized words listed in `detail`; one unsupported clause blocks the intent; lexicon disjoint from rejected modifiers | 4 |
| B0 decision level | the 0.1.0-advise example now yields CLARIFY, PREFERENCE_UNSUPPORTED, versions 0.2.0 | 1 |
| Positive controls | 12 previously supported statements parse unchanged with COMPLETE coverage (fuel "not too much", "don't mind if", hedged postponement, combined clauses) | 12 |
| UR10 proposed variants (A006 §2) | the six researcher-preferred variants parse with the stated readings | 6 |
| Pinned limitations | §5.1 (3) and §5.2 (7) | 10 |

The expected readings are hand-written from the grammar and the researcher's stated meanings; they are not parser output.

Regression: `tests/unit/baselines/test_parser.py` (P3.3) still passes. One row changed: "What is the tide like?" now reports `UNRECOGNIZED_WORDS` instead of `UNSUPPORTED_STATEMENT`, with the same status (UNSUPPORTED).

## 4. Effect on development data

`scripts/run_b0_development.py` on `smoke_v1` gives the same figures as the frozen P3.3 log (`docs/reports/p3_3_verification/10_b0_development.log`):
- 35/35 B0 acceptable and 35/35 oracle-intent acceptable;
- 32/35 parse matches with gold, 35/35 frozen patterns;
- categories: ACCEPTABLE 32, ACCEPTABLE_WITH_PARSE_DIVERGENCE 3.

`smoke_v1` text comes from the templates the grammar was written for. Unchanged agreement shows only that the boundary does not reject template text; it is **not** evidence of language capability.

## 5. Remaining limitations (pinned by tests; reported separately)

### 5.1 False interpretations (B0 interprets, but the label is wrong or coarser than the meaning)

| Phrase | Reading | Note |
|---|---|---|
| I can not postpone the trip. | POSTPONEMENT_NOT_PREFERRED | inability read as dispreference |
| Postponing the trip is not acceptable. | POSTPONEMENT_NOT_PREFERRED | outright rejection coarsened |
| I do not want to postpone the trip. | POSTPONEMENT_NOT_PREFERRED | possibly stronger opposition (A006 §2) |

All three are decision-equivalent under the ARTIFICIAL rubric: in every case the useful set is G_use. They are still recorded as false interpretations, because a richer future preference model could distinguish them. These rows are not desired behaviour.

No other false interpretation is known on the development fixtures. That does not mean none exist: the grammar has not been tested on natural text.

### 5.2 Unnecessary clarifications (B0 asks although the meaning is representable)

| Phrase | Issue | Cause |
|---|---|---|
| I really must be back before 3 pm. | UNRECOGNIZED_WORDS (`really`) | intensifier outside the lexicon |
| Less fuel would be good. | UNRECOGNIZED_WORDS | evaluative adjective not in the lexicon |
| I would like the plan with the least fuel. | UNRECOGNIZED_WORDS | superlative or `with` construction |
| I need to be home before 3 pm. | UNRECOGNIZED_WORDS (`home`) | `be home` is not a return phrase (P3.3 §6) |
| I need to be back before 3 pm if possible. | CONFLICTING_MODALITY | hard cue plus soft hedge |
| I don't want to come back after 3 pm. | UNSUPPORTED_RELATION | negated "after" relation not modelled |
| I want to be back before 3 pm. | AMBIGUOUS_STRENGTH | no strength marker (P3.3 §6) |

These are conservative: B0 asks instead of advising. A CLARIFY that the reference also accepts is a correct response, but it is **not** a delivered recommendation (A006 §1). It must therefore be counted against advisory availability, not in its favour.

## 6. Not done

- No held-out or natural-text evaluation.
- No paraphrase model.
- No change to `smoke_v1` or its templates.
- No new scenario family.
- No change to the B0 decision, ranking or rendering.
- No claim of native-speaker validity.
