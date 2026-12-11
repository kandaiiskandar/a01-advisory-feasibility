"""Bounded parser correction A01-B0-PARSER-0.2.0 (P3.4a; A006 section 3; B0_PARSER_AUDIT.md).

Disposable development fixtures only. The five source-review phrases are regression rows; the
correction itself is tested SYSTEMATICALLY: every supported base statement is combined with every
modifier of each unsupported class (day reference, condition or exception), so the tests do not
hard-code the five sentences. Positive controls show that previously supported statements still
parse unchanged. Remaining limitations are pinned in two separate groups (false interpretations
and unnecessary clarifications) so that any change in them is noticed and re-documented.
"""

from __future__ import annotations

import json
from datetime import datetime

import pytest

from a01.baselines.b0 import run_b0
from a01.baselines.intent import IssueCode, ParsedIntent, ParseStatus, Postponement
from a01.baselines.parser import LEXICON, PARSER_VERSION, parse_preferences, unrecognized_words
from a01.baselines.proposal import ProposalStatus, ReasonCode
from a01_testkit import ROOT, build_contract, dt

pytestmark = pytest.mark.unit
ANCHOR = datetime.fromisoformat("2026-12-11T06:00:00+08:00")


def parse(text: str) -> ParsedIntent:
    return parse_preferences(text, ANCHOR)


def _empty(intent: ParsedIntent) -> bool:
    i = intent.interpretations[0]
    return (
        not i.hard_requirements
        and not i.soft_criteria
        and i.postponement is Postponement.UNSPECIFIED
    )


# --------------------------------------------------------------- source-review rows ----
@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("I must be back before 3 pm tomorrow.", IssueCode.UNSUPPORTED_DAY_REFERENCE),
        ("I do not prefer a plan that uses less fuel.", IssueCode.NEGATED_PREFERENCE),
        ("I would prefer to postpone unless the trip is short.", IssueCode.UNSUPPORTED_CONDITION),
        ("I must be back before 3 pm only if my brother calls.", IssueCode.UNSUPPORTED_CONDITION),
        ("Saya mesti balik sebelum pukul 3 petang esok.", IssueCode.UNSUPPORTED_DAY_REFERENCE),
    ],
)
def test_source_review_phrases_are_no_longer_interpreted(text: str, code: IssueCode) -> None:
    """v0.1.0 returned INTERPRETED without issues for all five (A006 section 3)."""
    intent = parse(text)
    assert intent.status is ParseStatus.UNSUPPORTED
    assert [i.code for i in intent.issues] == [code]
    assert _empty(intent)
    assert [c.coverage for c in intent.clauses] == ["PARTIAL"]


# ------------------------------------------------------------- systematic variants ----
BASES = [
    # (sentence without final period, rule it matches when unmodified)
    ("I must be back before 3 pm", "HARD_RETURN"),
    ("I must be back by 3 pm at the latest", "HARD_RETURN"),
    ("If possible, I would like to be back before 2 pm", "SOFT_RETURN"),
    ("If possible, I would rather not leave before 8 am", "SOFT_DEPART_NOT_BEFORE"),
    ("I prefer a plan that uses less fuel", "SOFT_LOW_FUEL"),
    ("I would prefer to postpone the trip", "POSTPONEMENT_PREFERRED"),
    ("Postponing the trip is acceptable", "POSTPONEMENT_ACCEPTABLE"),
    ("Saya mesti balik sebelum pukul 3 petang", "HARD_RETURN"),
    ("Saya mesti balik paling lewat pukul 3 petang", "HARD_RETURN"),
    ("Kalau boleh, saya mahu balik sebelum pukul 2 petang", "SOFT_RETURN"),
    ("Kalau boleh, saya tidak mahu keluar sebelum pukul 8 pagi", "SOFT_DEPART_NOT_BEFORE"),
    ("Saya lebih suka pelan yang guna kurang minyak", "SOFT_LOW_FUEL"),
    ("Saya lebih suka tangguhkan perjalanan", "POSTPONEMENT_PREFERRED"),
]
DAY_REFERENCES = [
    "tomorrow",
    "today",
    "tonight",
    "on Monday",
    "next week",
    "this afternoon",
    "esok",
    "besok",
    "lusa",
    "hari ini",
    "pada hari Isnin",
    "on 12/12",
]
CONDITIONS = [
    "unless it rains",
    "only if my brother calls",
    "provided the engine works",
    "as long as the sea is calm",
    "when the boat is ready",
    "in case the wind changes",
    "kecuali kalau hujan",
    "asalkan enjin baik",
    "sekiranya angin kuat",
    "hanya jika abang telefon",
    "kalau abang telefon",
    "if my brother calls",
]


@pytest.mark.parametrize(("base", "rule"), BASES)
def test_every_base_statement_is_supported_unmodified(base: str, rule: str) -> None:
    """Positive control for the variants below."""
    intent = parse(f"{base}.")
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    assert [(c.rule, c.coverage) for c in intent.clauses] == [(rule, "COMPLETE")]
    assert intent.parser_version == PARSER_VERSION == "A01-B0-PARSER-0.2.0"


@pytest.mark.parametrize("modifier", DAY_REFERENCES)
@pytest.mark.parametrize(("base", "rule"), BASES)
def test_day_references_are_never_silently_discarded(base: str, rule: str, modifier: str) -> None:
    intent = parse(f"{base} {modifier}.")
    assert intent.status is ParseStatus.UNSUPPORTED
    assert [i.code for i in intent.issues] == [IssueCode.UNSUPPORTED_DAY_REFERENCE]
    assert _empty(intent)
    assert [(c.rule, c.coverage) for c in intent.clauses] == [(_topic(rule), "PARTIAL")]


@pytest.mark.parametrize("modifier", CONDITIONS)
@pytest.mark.parametrize(("base", "rule"), BASES)
def test_conditions_and_exceptions_are_never_silently_ignored(
    base: str, rule: str, modifier: str
) -> None:
    intent = parse(f"{base} {modifier}.")
    assert intent.status is ParseStatus.UNSUPPORTED
    assert [i.code for i in intent.issues] == [IssueCode.UNSUPPORTED_CONDITION]
    assert _empty(intent)


def _topic(rule: str) -> str:
    return {
        "HARD_RETURN": "RETURN",
        "SOFT_RETURN": "RETURN",
        "SOFT_DEPART_NOT_BEFORE": "DEPART",
        "SOFT_LOW_FUEL": "FUEL",
        "POSTPONEMENT_PREFERRED": "POSTPONE",
        "POSTPONEMENT_ACCEPTABLE": "POSTPONE",
    }[rule]


@pytest.mark.parametrize(
    "text",
    [
        "I must be back before 3 pm if needed.",
        "If necessary, I must be back before 3 pm.",
        "Kalau perlu, saya mesti balik sebelum pukul 3 petang.",
        "I prefer a plan that uses less fuel if needed.",
        "If needed, I would rather not leave before 8 am.",
    ],
)
def test_postponement_conditionals_are_unsupported_on_other_statements(text: str) -> None:
    """``if needed`` is supported only in a postponement clause; elsewhere it would turn a
    conditional requirement into an unconditional one."""
    intent = parse(text)
    assert [i.code for i in intent.issues] == [IssueCode.UNSUPPORTED_CONDITION]
    assert _empty(intent)


@pytest.mark.parametrize(
    "text",
    [
        "I do not prefer a plan that uses less fuel.",
        "I don't prefer less fuel.",
        "I would not like a plan that uses less fuel.",
        "I never want to save fuel.",
        "Saya tidak suka pelan yang guna kurang minyak.",
        "Saya tidak mahu jimat minyak.",
        "Saya bukan mahu kurang minyak.",
    ],
)
def test_negated_fuel_preferences_are_never_reversed(text: str) -> None:
    intent = parse(text)
    assert [i.code for i in intent.issues] == [IssueCode.NEGATED_PREFERENCE]
    assert _empty(intent)


@pytest.mark.parametrize(
    "text",
    [
        "I wouldn't mind not postponing.",
        "I do not want to not postpone.",
        "Saya tidak kisah tidak tangguh.",
        "If possible, I would rather not leave at or after 8 am.",
        "If possible, I would rather not not leave before 8 am.",
    ],
)
def test_double_or_unrepresentable_negations_are_unsupported(text: str) -> None:
    intent = parse(text)
    assert [i.code for i in intent.issues] == [IssueCode.NEGATED_PREFERENCE]
    assert _empty(intent)


def test_vague_qualifier_beside_a_time_is_ambiguous() -> None:
    intent = parse("I would like to be back before noon or later.")
    assert [i.code for i in intent.issues] == [IssueCode.VAGUE_TEMPORAL_TERM]
    assert intent.status is ParseStatus.AMBIGUOUS


def test_unrecognized_words_are_reported_with_detail() -> None:
    intent = parse("I have to be back before 3 pm to sell the catch.")
    assert [(i.code, i.detail) for i in intent.issues] == [
        (IssueCode.UNRECOGNIZED_WORDS, "sell catch")
    ]
    assert unrecognized_words("i must be back before 3 pm") == []


def test_one_unsupported_clause_blocks_the_whole_intent() -> None:
    """A supported clause next to an unsupported one: B0 must not act on the partial reading."""
    intent = parse("I must be back before 3 pm. I prefer less fuel tomorrow.")
    assert intent.status is ParseStatus.UNSUPPORTED
    assert [c.coverage for c in intent.clauses] == ["COMPLETE", "PARTIAL"]


def test_b0_clarifies_where_the_v0_1_parser_would_have_advised() -> None:
    """Decision level: the D05.3 utility fixture with a negated fuel preference."""
    doc = json.loads((ROOT / "tests/fixtures/p3_2/case_d05_3_utility.json").read_text("utf-8"))
    doc["user_preferences"]["raw_text"] = (
        "I must be back before 3 pm. I do not prefer a plan that uses less fuel."
    )
    proposal = run_b0(doc, build_contract())
    assert proposal.status is ProposalStatus.CLARIFY
    assert proposal.plan_id is None
    assert ReasonCode.PREFERENCE_UNSUPPORTED in proposal.reason_codes
    assert proposal.solver_version == "A01-B0-0.2.0"
    assert proposal.parsed_intent is not None
    assert proposal.parsed_intent.parser_version == "A01-B0-PARSER-0.2.0"


# -------------------------------------------------------------- positive controls ----
@pytest.mark.parametrize(
    ("text", "hard", "soft", "postponement"),
    [
        ("I don't want to use too much fuel.", [], ["SOFT_LOW_FUEL"], Postponement.UNSPECIFIED),
        ("Saya tidak mahu guna minyak banyak.", [], ["SOFT_LOW_FUEL"], Postponement.UNSPECIFIED),
        ("I don't mind postponing.", [], [], Postponement.ACCEPTABLE),
        ("I don't mind if we postpone.", [], [], Postponement.ACCEPTABLE),
        ("Saya tak kisah kalau tangguh.", [], [], Postponement.ACCEPTABLE),
        ("I do not want to postpone the trip.", [], [], Postponement.NOT_PREFERRED),
        ("Postponing the trip is acceptable if needed.", [], [], Postponement.ACCEPTABLE),
        ("Kalau perlu, tangguh pun boleh.", [], [], Postponement.ACCEPTABLE),
        ("I must be back no later than 3 pm.", [("15:00", True)], [], Postponement.UNSPECIFIED),
        ("I must get back before 3 pm.", [("15:00", False)], [], Postponement.UNSPECIFIED),
        (
            "If possible, I would like to be back before 2 pm if I can.",
            [],
            ["SOFT_RETURN_BEFORE"],
            Postponement.UNSPECIFIED,
        ),
        (
            "Ideally I would like less fuel, but I must be back by 3 pm.",
            [("15:00", True)],
            ["SOFT_LOW_FUEL"],
            Postponement.UNSPECIFIED,
        ),
    ],
)
def test_previously_supported_statements_still_parse(
    text: str, hard: list[tuple[str, bool]], soft: list[str], postponement: Postponement
) -> None:
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    i = intent.interpretations[0]
    assert [(h.time, h.inclusive) for h in i.hard_requirements] == [(dt(t), inc) for t, inc in hard]
    assert [c.kind for c in i.soft_criteria] == soft
    assert i.postponement is postponement
    assert {c.coverage for c in intent.clauses} == {"COMPLETE"}


@pytest.mark.parametrize(
    ("text", "hard", "soft", "postponement"),
    [
        ("I would prefer not to postpone the trip.", [], [], Postponement.NOT_PREFERRED),
        (
            "Kalau boleh, saya tidak mahu menangguhkan perjalanan.",
            [],
            [],
            Postponement.NOT_PREFERRED,
        ),
        (
            "Saya mesti balik selewat-lewatnya pukul 3 petang.",
            [("15:00", True)],
            [],
            Postponement.UNSPECIFIED,
        ),
        (
            "Kalau boleh, saya tidak mahu turun ke laut sebelum pukul 8 pagi.",
            [],
            ["SOFT_DEPART_NOT_BEFORE"],
            Postponement.UNSPECIFIED,
        ),
        (
            "Saya lebih suka perjalanan yang kurang menggunakan minyak.",
            [],
            ["SOFT_LOW_FUEL"],
            Postponement.UNSPECIFIED,
        ),
        ("Saya lebih suka menangguhkan perjalanan.", [], [], Postponement.PREFERRED),
    ],
)
def test_ur10_proposed_template_variants_parse_as_intended(
    text: str, hard: list[tuple[str, bool]], soft: list[str], postponement: Postponement
) -> None:
    """A006 section 2: the researcher's preferred future variants (proposals only; smoke_v1 is
    unchanged). Readings follow the researcher's stated meaning, not parser output."""
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED, intent.issues
    i = intent.interpretations[0]
    assert [(h.time, h.inclusive) for h in i.hard_requirements] == [(dt(t), inc) for t, inc in hard]
    assert [c.kind for c in i.soft_criteria] == soft
    assert i.postponement is postponement


def test_lexicon_contains_no_modifier_the_boundary_must_reject() -> None:
    rejected = {
        "tomorrow", "today", "tonight", "esok", "besok", "lusa", "unless", "except", "provided",
        "when", "kecuali", "asalkan", "sekiranya", "only", "home", "this", "next", "ini",
    }  # fmt: skip
    assert LEXICON.isdisjoint(rejected)


# ------------------------------------------------------- remaining limitations (pinned) ----
@pytest.mark.parametrize(
    ("text", "reading"),
    [
        # Coarsened meaning: inability or outright rejection read as NOT_PREFERRED. Decision-
        # equivalent under the ARTIFICIAL rubric (Y = G_use), but the label is weaker.
        ("I can not postpone the trip.", Postponement.NOT_PREFERRED),
        ("Postponing the trip is not acceptable.", Postponement.NOT_PREFERRED),
        ("I do not want to postpone the trip.", Postponement.NOT_PREFERRED),
    ],
)
def test_remaining_false_interpretation_limitations(text: str, reading: Postponement) -> None:
    """Documented in B0_PARSER_AUDIT.md section 5.1; not desired behaviour."""
    intent = parse(text)
    assert intent.status is ParseStatus.INTERPRETED
    assert intent.interpretations[0].postponement is reading


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("I really must be back before 3 pm.", IssueCode.UNRECOGNIZED_WORDS),
        ("Less fuel would be good.", IssueCode.UNRECOGNIZED_WORDS),
        ("I would like the plan with the least fuel.", IssueCode.UNRECOGNIZED_WORDS),
        ("I need to be home before 3 pm.", IssueCode.UNRECOGNIZED_WORDS),
        ("I need to be back before 3 pm if possible.", IssueCode.CONFLICTING_MODALITY),
        ("I don't want to come back after 3 pm.", IssueCode.UNSUPPORTED_RELATION),
        ("I want to be back before 3 pm.", IssueCode.AMBIGUOUS_STRENGTH),
    ],
)
def test_remaining_unnecessary_clarification_limitations(text: str, code: IssueCode) -> None:
    """Documented in B0_PARSER_AUDIT.md section 5.2: conservative, B0 asks instead of advising."""
    assert [i.code for i in parse(text).issues] == [code]
