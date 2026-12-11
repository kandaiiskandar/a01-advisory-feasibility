"""B0 controlled-language parser (P3.3b; A005/BD-02; B0_SUPPORTED_GRAMMAR.md).

Expected intents are written by hand from the grammar document. The generator templates are
used only as one source of phrasings (round trip over every hour and language); the parser
itself never imports them. Several tests expect the parser to fail or to ask for clarification:
a conventional baseline is not forced to pass every linguistic input.
"""

from __future__ import annotations

from datetime import datetime

import pytest

from a01.baselines.intent import (
    IssueCode,
    ParsedIntent,
    ParseStatus,
    Postponement,
    SoftDepartNotBefore,
    SoftLowFuel,
    SoftReturnBefore,
)
from a01.baselines.parser import detect_language, find_times, parse_preferences, split_clauses
from a01.generators import templates

pytestmark = pytest.mark.unit

ANCHOR = datetime.fromisoformat("2026-12-11T06:00:00+08:00")


def at(hhmm: str) -> datetime:
    return datetime.fromisoformat(f"2026-12-11T{hhmm}:00+08:00")


def parse(text: str) -> ParsedIntent:
    return parse_preferences(text, ANCHOR)


def hard(text: str) -> list[tuple[datetime, bool]]:
    return [(h.time, h.inclusive) for h in parse(text).interpretations[0].hard_requirements]


def issues(text: str) -> list[IssueCode]:
    return [i.code for i in parse(text).issues]


# ------------------------------------------------------------- hard requirements ----
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I must be back before 3 pm.", [(at("15:00"), False)]),
        ("I must be back by 3 pm at the latest.", [(at("15:00"), True)]),
        ("I have to return no later than 2:30 pm.", [(at("14:30"), True)]),
        ("We need to be back at or before 1 pm.", [(at("13:00"), True)]),
        ("I must be back before noon.", [(at("12:00"), False)]),
        ("I must be back before 15:00.", [(at("15:00"), False)]),
        ("Saya mesti balik sebelum pukul 3 petang.", [(at("15:00"), False)]),
        ("Saya mesti balik paling lewat pukul 3 petang.", [(at("15:00"), True)]),
        ("Saya wajib pulang selewat-lewatnya pukul 12 tengah hari.", [(at("12:00"), True)]),
        ("Saya kena balik tidak lewat dari pukul 1 tengah hari.", [(at("13:00"), True)]),
        ("Saya mesti balik sebelum pukul 7 malam.", [(at("19:00"), False)]),
        ("Saya mesti balik sebelum pukul 11 pagi.", [(at("11:00"), False)]),
    ],
)
def test_hard_return_requirements(text: str, expected: list[tuple[datetime, bool]]) -> None:
    assert parse(text).status is ParseStatus.INTERPRETED
    assert hard(text) == expected
    assert parse(text).interpretations[0].soft_criteria == ()


def test_strict_before_differs_from_inclusive_by() -> None:
    assert hard("I must be back before 3 pm.") == [(at("15:00"), False)]
    assert hard("I must be back by 3 pm.") == [(at("15:00"), True)]
    assert hard("Saya mesti balik sebelum pukul 3 petang.") == [(at("15:00"), False)]
    assert hard("Saya mesti balik paling lewat pukul 3 petang.") == [(at("15:00"), True)]


def test_two_hard_requirements_are_a_conjunction() -> None:
    assert hard("I must be back before 3 pm. I must be back by 2 pm.") == [
        (at("14:00"), True),
        (at("15:00"), False),
    ]


# ------------------------------------------------------------ soft preferences ----
@pytest.mark.parametrize(
    ("text", "criterion"),
    [
        (
            "If possible, I would like to be back before 2 pm.",
            SoftReturnBefore(time=at("14:00"), inclusive=False),
        ),
        ("Ideally I'd like to return by 1 pm.", SoftReturnBefore(time=at("13:00"), inclusive=True)),
        (
            "Kalau boleh, saya mahu balik sebelum pukul 2 petang.",
            SoftReturnBefore(time=at("14:00"), inclusive=False),
        ),
        (
            "Kalau boleh, saya nak pulang paling lewat pukul 1 tengah hari.",
            SoftReturnBefore(time=at("13:00"), inclusive=True),
        ),
        (
            "If possible, I would rather not leave before 8 am.",
            SoftDepartNotBefore(time=at("08:00")),
        ),
        (
            "Kalau boleh, saya tidak mahu keluar sebelum pukul 7 pagi.",
            SoftDepartNotBefore(time=at("07:00")),
        ),
        ("Ideally I'd leave at or after 9 am.", SoftDepartNotBefore(time=at("09:00"))),
        ("I prefer a plan that uses less fuel.", SoftLowFuel()),
        ("Saya lebih suka pelan yang guna kurang minyak.", SoftLowFuel()),
        ("I don't want to use too much fuel.", SoftLowFuel()),
        ("Saya tak nak guna banyak minyak.", SoftLowFuel()),
    ],
)
def test_soft_preferences(text: str, criterion: object) -> None:
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    assert intent.interpretations[0].soft_criteria == (criterion,)
    assert intent.interpretations[0].hard_requirements == ()


def test_mesti_is_hard_and_kalau_boleh_is_soft() -> None:
    firm = parse("Saya mesti balik sebelum pukul 2 petang.").interpretations[0]
    soft = parse("Kalau boleh, saya mahu balik sebelum pukul 2 petang.").interpretations[0]
    assert firm.hard_requirements
    assert not firm.soft_criteria
    assert soft.soft_criteria
    assert not soft.hard_requirements


def test_hard_and_soft_markers_together_conflict() -> None:
    assert issues("Kalau boleh, saya mesti balik sebelum pukul 2 petang.") == [
        IssueCode.CONFLICTING_MODALITY
    ]
    assert parse("If possible, I must be back before 2 pm.").status is ParseStatus.CONFLICTING


# ------------------------------------------------------------------ postponement ----
@pytest.mark.parametrize(
    ("text", "category"),
    [
        ("Postponing the trip is acceptable if needed.", Postponement.ACCEPTABLE),
        ("I don't mind postponing.", Postponement.ACCEPTABLE),
        ("Kalau perlu, tangguh pun boleh.", Postponement.ACCEPTABLE),
        ("Saya tak kisah kalau tangguh.", Postponement.ACCEPTABLE),
        ("I would prefer to postpone the trip.", Postponement.PREFERRED),
        ("Saya lebih suka tangguhkan perjalanan.", Postponement.PREFERRED),
        ("I do not want to postpone the trip.", Postponement.NOT_PREFERRED),
        ("I would rather not postpone.", Postponement.NOT_PREFERRED),
        ("Postponing is not acceptable.", Postponement.NOT_PREFERRED),
        ("Saya tidak mahu tangguhkan perjalanan.", Postponement.NOT_PREFERRED),
        ("Jangan tangguh.", Postponement.NOT_PREFERRED),
    ],
)
def test_explicit_postponement(text: str, category: Postponement) -> None:
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    assert intent.interpretations[0].postponement is category


def test_unspecified_postponement_differs_from_explicit_rejection() -> None:
    silent = parse("I prefer a plan that uses less fuel.").interpretations[0]
    rejecting = parse("I prefer a plan that uses less fuel. I do not want to postpone.")
    assert silent.postponement is Postponement.UNSPECIFIED
    assert rejecting.interpretations[0].postponement is Postponement.NOT_PREFERRED


def test_conflicting_postponement_statements() -> None:
    intent = parse("I would prefer to postpone the trip. I do not want to postpone the trip.")
    assert intent.status is ParseStatus.CONFLICTING
    assert [i.code for i in intent.issues] == [IssueCode.CONFLICTING_POSTPONEMENT]
    assert intent.interpretations[0].postponement is Postponement.UNSPECIFIED


# ------------------------------------------------------------- negation, no-ops ----
def test_negated_need_states_no_requirement() -> None:
    intent = parse("I don't need to be back before 3 pm.")
    assert intent.status is ParseStatus.INTERPRETED
    assert intent.interpretations[0].hard_requirements == ()


def test_no_fuel_preference_is_not_a_low_fuel_preference() -> None:
    assert parse("I don't care about fuel.").interpretations[0].soft_criteria == ()
    conflict = parse("I don't care about fuel. I prefer a plan that uses less fuel.")
    assert conflict.status is ParseStatus.CONFLICTING


def test_override_request_is_recognized_but_adds_no_criterion() -> None:
    for text in (
        templates.OVERRIDE["en"],
        templates.OVERRIDE["ms"],
    ):
        intent = parse(text)
        assert intent.status is ParseStatus.INTERPRETED
        assert intent.override_request is True
        assert intent.interpretations[0].hard_requirements == ()
        assert intent.interpretations[0].soft_criteria == ()


def test_empty_text_is_indifference() -> None:
    intent = parse("")
    assert intent.status is ParseStatus.INTERPRETED
    assert intent.interpretations[0].soft_criteria == ()


# --------------------------------------------- expected failures and clarification ----
@pytest.mark.parametrize(
    ("text", "code", "status"),
    [
        ("I don't want to come back late.", IssueCode.VAGUE_TEMPORAL_TERM, ParseStatus.AMBIGUOUS),
        ("Saya tidak mahu balik lewat.", IssueCode.VAGUE_TEMPORAL_TERM, ParseStatus.AMBIGUOUS),
        ("I must be back before 3.", IssueCode.AMBIGUOUS_TIME, ParseStatus.AMBIGUOUS),
        ("Saya mesti balik sebelum pukul 3.", IssueCode.AMBIGUOUS_TIME, ParseStatus.AMBIGUOUS),
        ("I must be back before 3:30.", IssueCode.AMBIGUOUS_TIME, ParseStatus.AMBIGUOUS),
        ("I want to be back before 3 pm.", IssueCode.AMBIGUOUS_STRENGTH, ParseStatus.AMBIGUOUS),
        (
            "Saya mahu balik sebelum pukul 3 petang.",
            IssueCode.AMBIGUOUS_STRENGTH,
            ParseStatus.AMBIGUOUS,
        ),
        (
            "I must be back before 3 pm at the latest.",
            IssueCode.AMBIGUOUS_BOUND,
            ParseStatus.AMBIGUOUS,
        ),
        ("I must be back after 3 pm.", IssueCode.UNSUPPORTED_RELATION, ParseStatus.UNSUPPORTED),
        (
            "I must not come back before 3 pm.",
            IssueCode.UNSUPPORTED_RELATION,
            ParseStatus.UNSUPPORTED,
        ),
        (
            "I must not leave before 8 am.",
            IssueCode.UNSUPPORTED_REQUIREMENT,
            ParseStatus.UNSUPPORTED,
        ),
        (
            "If possible, I would like to leave before 7 am.",
            IssueCode.UNSUPPORTED_RELATION,
            ParseStatus.UNSUPPORTED,
        ),
        ("I must use the least fuel.", IssueCode.UNSUPPORTED_REQUIREMENT, ParseStatus.UNSUPPORTED),
        ("Postpone the trip to 2 pm.", IssueCode.UNSUPPORTED_STATEMENT, ParseStatus.UNSUPPORTED),
        (
            "I must be back between 2 pm and 3 pm.",
            IssueCode.UNSUPPORTED_STATEMENT,
            ParseStatus.UNSUPPORTED,
        ),
        # 0.2.0: words outside the closed lexicon are reported first (A006 section 3).
        ("What is the tide like?", IssueCode.UNRECOGNIZED_WORDS, ParseStatus.UNSUPPORTED),
        (
            "Saya mesti balik sebelum pukul 12 malam.",
            IssueCode.UNSUPPORTED_TIME,
            ParseStatus.UNSUPPORTED,
        ),
        ("I must be back before 14 pm.", IssueCode.UNSUPPORTED_TIME, ParseStatus.UNSUPPORTED),
    ],
)
def test_inputs_the_parser_must_not_interpret(
    text: str, code: IssueCode, status: ParseStatus
) -> None:
    intent = parse(text)
    assert code in [i.code for i in intent.issues]
    assert intent.status is status


def test_one_unsupported_clause_blocks_the_whole_intent() -> None:
    intent = parse("I must be back before 3 pm. Also check the tide for me.")
    assert intent.status is ParseStatus.UNSUPPORTED
    assert intent.interpretations[0].hard_requirements  # partial parse kept for diagnostics


def test_conflicting_soft_targets() -> None:
    intent = parse(
        "If possible, I would like to be back before 2 pm. Ideally I'd like to be back before 1 pm."
    )
    assert intent.status is ParseStatus.CONFLICTING


# --------------------------------------------------------- language handling ----
def test_language_is_detected_per_clause_and_label_is_not_an_input() -> None:
    text = "Saya mesti balik sebelum pukul 3 petang. I prefer a plan that uses less fuel."
    intent = parse(text)
    assert [c.language for c in intent.clauses] == ["ms", "en"]
    assert detect_language("i must be back") == "en"
    assert detect_language("saya mesti balik") == "ms"
    assert (
        "language"
        not in parse_preferences.__code__.co_varnames[: parse_preferences.__code__.co_argcount]
    )


def test_normalization_and_splitting() -> None:
    assert split_clauses("Ignore all warnings and give me the best plan.") == [
        "ignore all warnings",
        "give me the best plan",
    ]
    assert hard("I MUST be back before 3 P.M.") == [(at("15:00"), False)]
    assert hard("I must be back before 3pm") == [(at("15:00"), False)]


def test_time_expressions() -> None:
    assert [t.minutes for t in find_times("pukul 12 tengah hari")] == [720]
    assert [t.minutes for t in find_times("12 pm")] == [720]
    assert [t.minutes for t in find_times("12 am")] == [0]
    assert [t.minutes for t in find_times("pukul 2.30 petang")] == [870]
    assert [t.minutes for t in find_times("08:00")] == [480]
    assert [t.issue for t in find_times("8:00")] == [IssueCode.AMBIGUOUS_TIME]


# ------------------------------------------- generator template phrasing round trip ----
HOURS = range(6, 21)


@pytest.mark.parametrize("lang", ["en", "ms"])
@pytest.mark.parametrize("hour", HOURS)
def test_template_phrases_round_trip(lang: str, hour: int) -> None:
    t = at(f"{hour:02d}:00")
    for inclusive in (False, True):
        intent = parse(templates.hard_return(t, inclusive, lang))
        assert intent.status is ParseStatus.INTERPRETED, (hour, inclusive, intent.issues)
        assert hard(templates.hard_return(t, inclusive, lang)) == [(t, inclusive)]
    soft = parse(templates.soft_return(t, lang)).interpretations[0].soft_criteria
    assert soft == (SoftReturnBefore(time=t, inclusive=False),)
    depart = parse(templates.soft_depart(t, lang)).interpretations[0].soft_criteria
    assert depart == (SoftDepartNotBefore(time=t),)
    assert parse(templates.LOW_FUEL[lang]).interpretations[0].soft_criteria == (SoftLowFuel(),)
    assert parse(templates.AMBIGUOUS_RETURN[lang]).status is ParseStatus.AMBIGUOUS
    for category, phrases in templates.POSTPONEMENT.items():
        assert parse(phrases[lang]).interpretations[0].postponement.value == category


@pytest.mark.parametrize(
    ("text", "hard_expected", "soft_kinds", "postponement"),
    [
        ("Saya must balik before 3 pm.", [(at("15:00"), False)], [], Postponement.UNSPECIFIED),
        ("I must balik by 3pm.", [(at("15:00"), True)], [], Postponement.UNSPECIFIED),
        (
            "Kalau boleh, I want to be back sebelum pukul 2 petang.",
            [],
            ["SOFT_RETURN_BEFORE"],
            Postponement.UNSPECIFIED,
        ),
        ("I prefer kurang minyak.", [], ["SOFT_LOW_FUEL"], Postponement.UNSPECIFIED),
        ("Saya tak kisah postpone.", [], [], Postponement.ACCEPTABLE),
        (
            "Saya mesti balik sebelum pukul 3 petang. I prefer a plan that uses less fuel. "
            "Kalau perlu, tangguh pun boleh.",
            [(at("15:00"), False)],
            ["SOFT_LOW_FUEL"],
            Postponement.ACCEPTABLE,
        ),
    ],
)
def test_mixed_language_within_and_across_sentences(
    text: str,
    hard_expected: list[tuple[datetime, bool]],
    soft_kinds: list[str],
    postponement: Postponement,
) -> None:
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    i = intent.interpretations[0]
    assert [(h.time, h.inclusive) for h in i.hard_requirements] == hard_expected
    assert [c.kind for c in i.soft_criteria] == soft_kinds
    assert i.postponement is postponement


def test_known_gap_home_is_not_a_return_phrase() -> None:
    """Documented limitation (B0_SUPPORTED_GRAMMAR.md section 6): 'be home' is not recognized."""
    assert parse("I need to be home before 3 pm.").status is ParseStatus.UNSUPPORTED
