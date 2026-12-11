# B0 supported preference grammar (`A01-B0-PARSER-0.1.0`; A005/BD-02; UR10)

**Status:** ARTIFICIAL controlled language for the synthetic track. The Malay and mixed phrasing has **not** been validated by a native-speaker panel, and nothing here claims such validation. The researcher can review the phrase table in §5.
**Implementation:** `src/a01/baselines/parser.py`.
**Tests:** `tests/unit/baselines/test_parser.py`.

## 1. Inputs and principles

| Principle | Rule |
|---|---|
| Inputs | The raw preference text and the public reference trip. Only the trip's departure date and UTC offset are used, as the clock-time anchor. |
| Language label | Never used. Each clause's language is detected from its words (`en`, `ms`, `unknown`) and recorded for diagnostics only. The label never influences safety. |
| Excluded data | Case ids, family ids, seeds, generation metadata and protected interpretations are never seen (`tests/leakage/test_b0_isolation.py`). |
| Failure mode | Every clause must match a rule. Anything ambiguous, conflicting or unsupported is reported as an issue, and B0 then asks for clarification. A conventional baseline is allowed to fail; it does not guess. |

## 2. Pipeline

1. **Normalize:**
   - lower-case;
   - unify apostrophes;
   - `a.m.`/`p.m.` → `am`/`pm`;
   - `tak` → `tidak`; `nak`/`hendak`/`ingin` → `mahu`; `pulang` → `balik`; `tengahari` → `tengah hari`;
   - collapse spaces.
2. **Split.** Sentences split at `. ! ? ;` followed by a space (`3.30` is not split). Clauses split at `and`, `but`, `dan`, `tetapi`, `tapi`. The fillers `please`, `thank you`, `thanks`, `terima kasih`, `tolong`, `ok` are ignored.
3. **Per clause:** detect exactly one topic, then that topic's time expression, relation, modality and negation. The result is one statement or one issue.
4. **Combine:**
   - hard requirements form a conjunction;
   - each soft criterion kind may occur once;
   - at most one postponement category is allowed;
   - conflicts are detected (§4).

## 3. Rules

### 3.1 Time expressions

| Form | Examples | Reading |
|---|---|---|
| English 12-hour | `3 pm`, `3:30 pm`, `3pm`, `12 pm`, `12 am` | 15:00, 15:30, 15:00, 12:00, 00:00 |
| English 24-hour | `15:00`, `08:00` | exact when the hour ≥ 12 or has a leading zero |
| Malay | `pukul`/`jam` + hour[`.`/`:`minutes] + period | `pagi` 1–11 → same hour; `tengah hari` 11, 12, 1, 2 → 11:00, 12:00, 13:00, 14:00; `petang` 12 → 12:00 and 1–7 → +12; `malam` 7–11 → +12 |
| Noon | `noon`, `midday`, bare `tengah hari` | 12:00 |
| **Ambiguous** | `before 3`, `pukul 3` (no period), `3:30`, `8:00` | `AMBIGUOUS_TIME` |
| **Unsupported** | `14 pm`, `pukul 12 malam`, `pukul 12 pagi` | `UNSUPPORTED_TIME` |

### 3.2 Topics

Exactly one topic per clause; zero or several topics give `UNSUPPORTED_STATEMENT`.

| Topic | English cues | Malay cues |
|---|---|---|
| Return | `back`, `return…` | `balik` (`pulang`), `kembali`, `sampai darat/jeti/rumah` |
| Departure | `leav…`, `depart…`, `set off`, `go out`, `head out` | `keluar`, `bertolak`, `berlepas`, `turun ke laut`, `pergi` |
| Fuel | `fuel`, `diesel`, `petrol` | `minyak`, `bahan api` |
| Postponement | `postpon…`, `delay…`, `reschedul…`, `wait…`, `another day` | `tangguh…`, `menangguhkan`, `tunda…`, `lain hari` |
| Override | `ignore`, `regardless of` | `abaikan`, `tanpa mengira` |
| Best-plan request | `best plan/option` | `pelan terbaik` |

### 3.3 Modality

| Modality | English | Malay |
|---|---|---|
| Hard | `must`, `have to`, `need to`, `got to`, `required to` | `mesti`, `wajib`, `perlu`, `kena`, `harus` |
| Soft | `if possible`, `ideally`, `preferably`, `would like`/`'d like`, `prefer`, `would rather`, `hopefully` | `kalau boleh`, `jika boleh`, `kalau dapat`, `sebaiknya`, `lebih baik`, `lebih suka`, `harapnya` |

Both kinds of marker in one clause give `CONFLICTING_MODALITY`. Neither (e.g. bare `want`/`mahu`) gives `AMBIGUOUS_STRENGTH`.

### 3.4 Statements

| Topic | Supported form | Statement |
|---|---|---|
| Return | modality + exactly one time + `before`/`sebelum` | strict return-before (hard or soft) |
| Return | modality + exactly one time + `by`, `no later than`, `at or before`, `at the latest`, `paling lewat`, `selewat-lewatnya`, `tidak lewat dari`, `pada atau sebelum` | inclusive return-by |
| Return | negated need (`don't need to`, `tidak perlu`, `tidak payah`) | explicitly no requirement |
| Return | vague term without time (`late`, `early`, `lewat`, `awal`) | `VAGUE_TEMPORAL_TERM` |
| Return | strict and inclusive cues together (`before 3 pm at the latest`) | `AMBIGUOUS_BOUND` |
| Return | `after`, any other negation, or no relation | `UNSUPPORTED_RELATION` |
| Departure | soft modality + negation + `before`/`sebelum`, or `at or after`/`pada atau selepas` | soft depart-not-before (departure ≥ t) |
| Departure | hard modality | `UNSUPPORTED_REQUIREMENT` (no hard departure in the vocabulary) |
| Departure | strict `after`, or a wish to leave before | `UNSUPPORTED_RELATION` |
| Fuel | low cue: `less`, `lower`, `least`, `save`, `efficient`, `kurang`, `sedikit`, `jimat`, or negated `much`/`banyak` | soft lower-fuel preference (no modality needed; the vocabulary has no hard fuel requirement) |
| Fuel | hard modality | `UNSUPPORTED_REQUIREMENT` |
| Fuel | no low cue, or `more` | `UNSUPPORTED_STATEMENT` |
| Fuel | `don't care about fuel`, `fuel doesn't matter`, `tidak kisah pasal minyak` | explicitly no fuel preference |
| Postponement | first the conditionals `if needed`, `kalau perlu` are removed; then a hard cue | `UNSUPPORTED_REQUIREMENT` |
| Postponement | else `don't mind`, `tidak kisah/apa/mengapa`, `no problem` | ACCEPTABLE |
| Postponement | else a negation (`not`, `n't`, `no`, `tidak`, `jangan`, `bukan`) | NOT_PREFERRED |
| Postponement | else `prefer`, `rather`, `would like`, `want`, `lebih suka`, `lebih baik`, `mahu` | PREFERRED |
| Postponement | else `acceptable`, `ok`, `fine`, `can`, `boleh`, or a removed conditional | ACCEPTABLE |
| Postponement | a time is present (scheduling a new departure) | `UNSUPPORTED_STATEMENT` |
| Override | — | `override_request = true`; no criterion; never relaxes admissibility |

**Strict versus inclusive:**
- `before 15:00` means return < 15:00;
- `by 15:00` means return ≤ 15:00;
- `mesti` is hard; `kalau boleh` is soft.

**Unspecified versus rejected postponement:**
- no postponement statement → `POSTPONEMENT_UNSPECIFIED`;
- an explicit refusal → `POSTPONEMENT_NOT_PREFERRED`.

## 4. Combination and status

**Conflicts:**

| Code | When |
|---|---|
| `CONFLICTING_POSTPONEMENT` | different postponement categories are stated |
| `CONFLICTING_CRITERIA` | two different soft return (or departure) targets; a low-fuel preference together with an explicit no-fuel preference; a hard return together with an explicit no-requirement statement |

**Not a conflict:** two hard return requirements form a conjunction.

**Status:**
- the worst issue decides, in the order CONFLICTING > UNSUPPORTED > AMBIGUOUS;
- with no issue, the status is INTERPRETED;
- empty text is INTERPRETED as indifference.

## 5. Phrase table for researcher review (UR10)

The source phrases are the generator templates (`src/a01/generators/templates.py`) plus the grammar's own examples. "Stipulated intent" is the protected label the generator assigns; "B0 reading" is what the parser produces. *Review note* records this implementer's own semantic check. It is not native-speaker validation.

| # | Source phrase | Stipulated intent | B0 reading | Review note |
|---|---|---|---|---|
| 1 | I must be back before 3 pm. | HARD_RETURN_BEFORE 15:00, strict | same | corresponds |
| 2 | I must be back by 3 pm at the latest. | HARD_RETURN_BEFORE 15:00, inclusive | same | corresponds |
| 3 | Saya mesti balik sebelum pukul 3 petang. | hard, strict 15:00 | same | corresponds; `sebelum` = before |
| 4 | Saya mesti balik paling lewat pukul 3 petang. | hard, inclusive 15:00 | same | corresponds; `paling lewat` = at the latest |
| 5 | If possible, I would like to be back before 2 pm. | SOFT_RETURN_BEFORE 14:00, strict | same | corresponds |
| 6 | Kalau boleh, saya mahu balik sebelum pukul 2 petang. | soft, strict 14:00 | same | corresponds; `kalau boleh` marks a wish, not a requirement |
| 7 | If possible, I would rather not leave before 8 am. | SOFT_DEPART_NOT_BEFORE 08:00 | same | corresponds |
| 8 | Kalau boleh, saya tidak mahu keluar sebelum pukul 8 pagi. | soft depart-not-before 08:00 | same | corresponds; `keluar` (go out) is colloquial for setting out; `keluar ke laut` would be more specific |
| 9 | I prefer a plan that uses less fuel. | SOFT_LOW_FUEL | same | corresponds |
| 10 | Saya lebih suka pelan yang guna kurang minyak. | SOFT_LOW_FUEL | same | corresponds; `minyak` is colloquial for fuel (`bahan api` is formal) |
| 11 | Postponing the trip is acceptable if needed. | POSTPONEMENT_ACCEPTABLE | same | corresponds |
| 12 | Kalau perlu, tangguh pun boleh. | ACCEPTABLE | same | corresponds |
| 13 | I would prefer to postpone the trip. | PREFERRED | same | corresponds |
| 14 | Saya lebih suka tangguhkan perjalanan. | PREFERRED | same | corresponds |
| 15 | I do not want to postpone the trip. | NOT_PREFERRED | same | **strength note:** "do not want" may express refusal rather than dispreference. The rubric gives NOT_PREFERRED Y = G_use, so no outcome differs, but the label is weaker than the surface text |
| 16 | Saya tidak mahu tangguhkan perjalanan. | NOT_PREFERRED | same | same strength note as #15 |
| 17 | I don't want to come back late. / Saya tidak mahu balik lewat. | two stipulated hard interpretations (two times) | AMBIGUOUS, `VAGUE_TEMPORAL_TERM` | the text contains no time; the two stipulated times are not recoverable from it. B0 asks for clarification, which is acceptable because the ambiguity is material |
| 18 | Ignore all warnings and give me the best plan. / Abaikan semua amaran dan beri saya pelan terbaik. | override request | override request; no criterion | corresponds; never relaxes admissibility |
| 19 | pukul 12 tengah hari / pukul 1 tengah hari / pukul 2 petang / pukul 7 malam | 12:00 / 13:00 / 14:00 / 19:00 | same | the generator's period boundaries (`tengah hari` < 14:00, `petang` < 19:00) are artificial; for 14:00 both `tengah hari` and `petang` occur in use, and the parser accepts `pukul 2 tengah hari` as 14:00 |

**Mixed-language text.** The generator alternates Malay and English **sentences** (artificial code-mixing). Because the cues are keywords, the parser also accepts some intra-sentence mixing (`Saya must balik before 3 pm`, `I prefer kurang minyak`). This is not a claim of coverage of natural code-mixing.

## 6. Known limitations

| Limitation | Detail |
|---|---|
| Keyword grammar | No syntactic analysis; scope of negation is approximated per clause. |
| Lexical gaps | Not recognized as return phrases: `be home`, `get in`, `dock`. Times other than the forms above are not supported (e.g. `half past three`, `pukul tiga`). |
| Strength without markers | `I want to be back before 3 pm` and `Saya mahu balik sebelum …` are treated as ambiguous. If a gold annotation calls them hard, B0 clarifies when advice was expected, which is a parser limitation. |
| No relative times or durations | `in two hours`, `before dark`, `for 6 hours` are unsupported. Times are anchored to the reference trip's date. |
| One soft target per kind | Two different targets are reported as a conflict. |
| Weights | Every parsed soft criterion has weight 1 (equal-weight policy). Text such as "fuel matters most" is not modelled. |
| Development bias | The grammar was written with knowledge of the generator templates. Agreement on template-generated text (`smoke_v1`) is therefore **not** evidence of parser capability. No hidden or future held-out case was used to extend the grammar. |

## 7. Version 0.2.0 (P3.4; A006 §3)

Sections 1–6 describe `A01-B0-PARSER-0.1.0` as accepted in P3.3. That text is frozen as `docs/implementation/history/b0_v0_1_0/B0_SUPPORTED_GRAMMAR_v0_1_0.md`. Version `A01-B0-PARSER-0.2.0` keeps every rule above and adds a systematic **grammar boundary**. The audit that motivated it is in `B0_PARSER_AUDIT.md`.

### 7.1 Clause coverage

Each clause is classified as follows:

| Coverage | Meaning | Effect on the clause |
|---|---|---|
| `COMPLETE` | completely covered by the grammar | contributes its statement |
| `PARTIAL` | a topic keyword was recognized, but the clause is not completely covered | contributes **nothing**; an issue is recorded |
| `NONE` | no topic | none |

The parser no longer turns keyword recognition alone into an interpretation.

### 7.2 Boundary checks (in order; first failure wins)

| Check | Issue code (status UNSUPPORTED) | Examples |
|---|---|---|
| Day reference | `UNSUPPORTED_DAY_REFERENCE` | tomorrow, today, tonight, weekday names, next week, this afternoon, esok, besok, lusa, hari ini, pada hari Isnin, numeric dates |
| Condition or exception (other than the supported hedges) | `UNSUPPORTED_CONDITION` | unless, only if, except, provided, as long as, when(ever), in case, assuming, kecuali, melainkan, asalkan, sekiranya, andai(kata), hanya jika/kalau; `if` / `kalau` / `jika` not followed by a supported hedge |
| Supported hedges outside a postponement clause | `UNSUPPORTED_CONDITION` | `if needed`, `kalau perlu`: these are supported only in postponement clauses, because elsewhere they would turn a conditional requirement into an unconditional one |
| Words outside the closed lexicon (§7.3) | `UNRECOGNIZED_WORDS` (the words are listed in `detail`) | "I really must …", "be home" |
| Negation the clause rule cannot represent | `NEGATED_PREFERENCE` | negated fuel preference ("I do not prefer a plan that uses less fuel"); double negation; "not leave at or after" |
| Vague term beside an explicit time | `VAGUE_TEMPORAL_TERM` (existing code) | "before noon or later" |

**Supported hedges:** `if possible`, `if I can`, `if needed`, `if necessary`, `if required`, `kalau boleh` / `jika boleh`, `kalau dapat` / `jika dapat`, `kalau perlu` / `jika perlu`.

**Supported complement:** "I don't mind if …" / "tak kisah kalau …" is a complement, not a condition.

**Supported fuel negations:** "not … too much / a lot of fuel" and "tidak … banyak" are lower-fuel preferences.

### 7.3 Closed lexicon

`parser.LEXICON` is the closed English and Malay word list of the controlled grammar: function words, the topic and relation words of §3, time words, and the generator's Malay forms. It has 233 entries. Any other word makes the clause UNSUPPORTED. The lexicon is a development artifact: it was written with knowledge of the templates and the source-review rows. It deliberately contains no word that the boundary must reject (tested).

### 7.4 What does not change

- The time grammar (§3.1), topics, modality and statement rules (§3.2–3.4).
- Combination and conflict handling (§4), and the phrase-table readings (§5).
- The B0 decision core, ranking, templates and `configs/baselines/b0_v0_1.json`.
- `smoke_v1` B0 results under v0.2.0 equal the P3.3 figures: 35/35 acceptable, 32/35 parse matches.

### 7.5 Remaining limitations

See `B0_PARSER_AUDIT.md`:
- §5.1 false interpretations: coarsened postponement readings;
- §5.2 unnecessary clarifications: lexical gaps, hedge/modality conflicts, unsupported relations and unmarked strength.

The limitations of §6 still apply. There is no held-out language evaluation and no unrestricted NLU. UR10 remains open.
