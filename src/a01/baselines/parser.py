"""B0 controlled-language preference parser: English, Malay and mixed (A005/BD-02).

Deterministic rule-based parsing of the raw preference text into a :class:`ParsedIntent`. The
supported grammar, the source phrases and their interpreted requirements, and the known
limitations are documented in ``docs/implementation/B0_SUPPORTED_GRAMMAR.md`` (UR10: the
Malay phrasing is ARTIFICIAL and not validated by a native-speaker panel).

Inputs: the raw text and the public reference trip (only its departure date and UTC offset
anchor clock times). The declared language label is NOT used for parsing: each clause's
language is detected from its words, and the label never influences safety. The parser never
sees case ids, family ids, seeds, generation metadata or protected interpretations.

Pipeline: normalize -> split into sentences and clauses -> per clause: detect topic, check the
supported-grammar boundary, then time expressions, relation, modality and negation -> one
statement or one issue -> combine statements and detect conflicts. Any issue makes the intent
non-INTERPRETED, and B0 then asks for clarification instead of guessing.

Version 0.2.0 (P3.4, A006 section 3; 0.1.0 is preserved at a3b743b) adds a systematic grammar
boundary. A clause contributes a statement only if it is COMPLETELY covered by the grammar:
  * no day reference (``tomorrow``, ``esok``, weekdays, ...): times are anchored to the reference
    trip's date, so a day reference cannot be represented (UNSUPPORTED_DAY_REFERENCE);
  * no condition or exception other than the supported ones (``if possible``, ``if needed``,
    ``kalau boleh``, ``kalau perlu``, ...): UNSUPPORTED_CONDITION;
  * every word belongs to the closed lexicon of the controlled grammar (UNRECOGNIZED_WORDS);
  * no negation the clause rule cannot represent, e.g. a negated fuel preference or a double
    negation (NEGATED_PREFERENCE).
Keyword recognition alone (``coverage = PARTIAL``) never produces a statement.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Literal

from a01.baselines.intent import (
    ISSUE_STATUS,
    ClauseParse,
    HardReturnBefore,
    IntentInterpretation,
    IssueCode,
    ParsedIntent,
    ParseIssue,
    ParseStatus,
    Postponement,
    SoftDepartNotBefore,
    SoftLowFuel,
    SoftReturnBefore,
)

PARSER_VERSION = "A01-B0-PARSER-0.2.0"

# ------------------------------------------------------------------ normalization ----
_REPLACEMENTS = (
    ("[\u2018\u2019`]", "'"),
    (r"\ba\.m\.?(?=\s|$|[,;!?])", "am"),
    (r"\bp\.m\.?(?=\s|$|[,;!?])", "pm"),
    (r"\bdont\b", "don't"),
    (r"\bwont\b", "won't"),
    (r"\bcant\b", "can't"),
    (r"\btengahari\b", "tengah hari"),
    (r"\btak\b", "tidak"),
    (r"\bx\b(?=\s+(?:mahu|nak|perlu|boleh|kisah))", "tidak"),
    (r"\b(?:nak|hendak|ingin)\b", "mahu"),
    (r"\bpulang\b", "balik"),
    (r"\s+", " "),
)
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?;])\s+")
_CLAUSE_SPLIT = re.compile(r",?\s+\b(?:and|but|dan|tetapi|tapi)\b\s+")
_FILLERS = {"please", "thank you", "thanks", "terima kasih", "tolong", "ok", "okay"}

_MS_WORDS = {
    "saya",
    "kami",
    "mahu",
    "balik",
    "kembali",
    "sebelum",
    "pukul",
    "jam",
    "kalau",
    "jika",
    "boleh",
    "tidak",
    "lebih",
    "suka",
    "tangguh",
    "tangguhkan",
    "menangguhkan",
    "minyak",
    "keluar",
    "bertolak",
    "mesti",
    "wajib",
    "perlu",
    "kena",
    "paling",
    "lewat",
    "pagi",
    "petang",
    "malam",
    "tengah",
    "hari",
    "pun",
    "abaikan",
    "semua",
    "amaran",
    "beri",
    "pelan",
    "terbaik",
    "guna",
    "kurang",
    "yang",
    "perjalanan",
    "selewat-lewatnya",
    "awal",
    "jimat",
    "kisah",
    "jangan",
    "pergi",
    "sebaiknya",
    "baik",
    "apa",
    "selepas",
}
_EN_WORDS = {
    "i",
    "we",
    "must",
    "be",
    "back",
    "before",
    "by",
    "if",
    "possible",
    "would",
    "like",
    "prefer",
    "rather",
    "not",
    "leave",
    "the",
    "trip",
    "postpone",
    "postponing",
    "fuel",
    "less",
    "plan",
    "uses",
    "do",
    "don't",
    "want",
    "to",
    "come",
    "late",
    "ignore",
    "all",
    "warnings",
    "give",
    "me",
    "best",
    "acceptable",
    "needed",
    "latest",
    "at",
    "am",
    "pm",
    "return",
    "have",
    "need",
    "a",
    "that",
    "is",
    "it",
    "after",
    "early",
    "delay",
    "mind",
    "fine",
    "ok",
    "okay",
    "can",
}


def normalize(text: str) -> str:
    out = text.strip().lower()
    for pattern, replacement in _REPLACEMENTS:
        out = re.sub(pattern, replacement, out)
    return out.strip()


def split_clauses(text: str) -> list[str]:
    clauses: list[str] = []
    for sentence in _SENTENCE_SPLIT.split(normalize(text)):
        for clause in _CLAUSE_SPLIT.split(sentence):
            stripped = clause.strip().strip(".!?;,").strip()
            if stripped:
                clauses.append(stripped)
    return clauses


def detect_language(clause: str) -> Literal["en", "ms", "unknown"]:
    tokens = re.findall(r"[a-z'-]+", clause)
    ms = sum(t in _MS_WORDS for t in tokens)
    en = sum(t in _EN_WORDS for t in tokens)
    if ms == en:
        return "unknown"
    return "ms" if ms > en else "en"


# ---------------------------------------------------------------- time expressions ----
@dataclass(frozen=True)
class TimeExpr:
    minutes: int | None
    issue: IssueCode | None


_MS_TIME = re.compile(
    r"\b(?:pukul|jam)\s+(\d{1,2})(?:[.:](\d{2}))?(?:\s+(pagi|tengah hari|petang|malam))?"
)
_EN_TIME = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b")
_H24_TIME = re.compile(r"\b(\d{1,2})[:.](\d{2})\b")
_NOON = re.compile(r"\b(?:noon|midday|tengah hari)\b")
_BARE_HOUR = re.compile(
    r"\b(?:before|by|after|sebelum|lewat|selepas|until|sampai)\s+(\d{1,2})(?:\s+o'clock)?\b"
)
_PERIOD_RULES: dict[str, Callable[[int], int | None]] = {
    "pagi": lambda h: h if 1 <= h <= 11 else None,
    "tengah hari": lambda h: {11: 11, 12: 12, 1: 13, 2: 14}.get(h),
    "petang": lambda h: 12 if h == 12 else (h + 12 if 1 <= h <= 7 else None),
    "malam": lambda h: h + 12 if 7 <= h <= 11 else None,
}


def _minute(hour: int | None, minute: str | None) -> TimeExpr:
    m = int(minute) if minute else 0
    if hour is None or not 0 <= hour <= 23 or m > 59:
        return TimeExpr(None, IssueCode.UNSUPPORTED_TIME)
    return TimeExpr(hour * 60 + m, None)


def find_times(clause: str) -> list[TimeExpr]:
    """All time expressions, left to right. Each matched span is masked before the next rule."""
    found: list[tuple[int, TimeExpr]] = []
    text = clause

    def mask(match: re.Match[str]) -> None:
        nonlocal text
        text = text[: match.start()] + " " * (match.end() - match.start()) + text[match.end() :]

    for m in list(_MS_TIME.finditer(text)):
        hour, minute, period = int(m.group(1)), m.group(2), m.group(3)
        if period is not None:
            expr = _minute(_PERIOD_RULES[period](hour), minute)
        elif 13 <= hour <= 23 or (hour == 0 and minute is not None):
            expr = _minute(hour, minute)
        else:
            expr = TimeExpr(None, IssueCode.AMBIGUOUS_TIME)
        found.append((m.start(), expr))
        mask(m)
    for m in list(_EN_TIME.finditer(text)):
        hour, minute, ampm = int(m.group(1)), m.group(2), m.group(3)
        if not 1 <= hour <= 12:
            expr = TimeExpr(None, IssueCode.UNSUPPORTED_TIME)
        elif ampm == "am":
            expr = _minute(0 if hour == 12 else hour, minute)
        else:
            expr = _minute(12 if hour == 12 else hour + 12, minute)
        found.append((m.start(), expr))
        mask(m)
    for m in list(_H24_TIME.finditer(text)):
        raw_hour, minute = m.group(1), m.group(2)
        hour = int(raw_hour)
        exact = hour >= 12 or raw_hour.startswith("0")
        found.append(
            (
                m.start(),
                _minute(hour, minute) if exact else TimeExpr(None, IssueCode.AMBIGUOUS_TIME),
            )
        )
        mask(m)
    for m in list(_NOON.finditer(text)):
        found.append((m.start(), TimeExpr(12 * 60, None)))
        mask(m)
    for m in list(_BARE_HOUR.finditer(text)):
        found.append((m.start(1), TimeExpr(None, IssueCode.AMBIGUOUS_TIME)))
        mask(m)
    return [expr for _, expr in sorted(found, key=lambda item: item[0])]


# ------------------------------------------------------------------ lexical cues ----
def _has(pattern: str, text: str) -> bool:
    return re.search(pattern, text) is not None


TOPICS = {
    "OVERRIDE": r"\bignore\b|\bregardless of\b|\babaikan\b|\btanpa mengira\b",
    "BEST_PLAN": r"\bbest (?:plan|option)\b|\bpelan terbaik\b",
    "POSTPONE": r"\bpostpon\w*|\bdelay\w*|\breschedul\w*|\banother day\b|\bwait\w*|"
    r"\btangguh\w*|\bmenangguhkan\b|\btunda\w*|\blain hari\b|\bhari lain\b",
    "FUEL": r"\bfuel\b|\bdiesel\b|\bpetrol\b|\bminyak\b|\bbahan api\b",
    "RETURN": r"\bback\b|\breturn\w*|\bbalik\b|\bkembali\b|\bsampai (?:darat|jeti|rumah)\b",
    "DEPART": r"\bleav\w*|\bdepart\w*|\bset off\b|\bgo out\b|\bhead out\b|\bkeluar\b|"
    r"\bbertolak\b|\bberlepas\b|\bturun ke laut\b|\bpergi\b",
}
HARD = (
    r"\bmust\b|\bhave to\b|\bhas to\b|\bneed to\b|\bneeds to\b|\bgot to\b|\brequired to\b|"
    r"\bmesti\b|\bwajib\b|\bperlu\b|\bkena\b|\bharus\b"
)
SOFT = (
    r"\bif possible\b|\bideally\b|\bpreferably\b|\bwould like\b|'d like\b|\bwould prefer\b|"
    r"'d prefer\b|\bprefer\b|\bwould rather\b|'d rather\b|\bhopefully\b|\bif i can\b|"
    r"\bkalau boleh\b|\bjika boleh\b|\bkalau dapat\b|\bjika dapat\b|\bsebaiknya\b|"
    r"\blebih baik\b|\blebih suka\b|\bharapnya\b"
)
NO_NEED = (
    r"\b(?:do not|don't|does not|doesn't) (?:need|have) to\b|\bno need to\b|"
    r"\btidak (?:perlu|payah)\b"
)
NEGATION = r"\bnot\b|n't\b|\bnever\b|\bno\b|\btidak\b|\bjangan\b|\bbukan\b"
INCLUSIVE_BOUND = (
    r"\bby\b|\bno later than\b|\bnot later than\b|\bat the latest\b|\bat latest\b|"
    r"\b(?:at|on) or before\b|\bpaling lewat\b|\bselewat-lewatnya\b|"
    r"\btidak lewat (?:dari|daripada)\b|\bpada atau sebelum\b"
)
STRICT_BOUND = r"\bbefore\b|\bsebelum\b"
AFTER = r"\bafter\b|\bselepas\b|\blepas\b"
AT_OR_AFTER = r"\b(?:at|on) or after\b|\bpada atau selepas\b"
VAGUE = r"\blate\b|\blater\b|\bearly\b|\bearlier\b|\blewat\b|\bawal\b"
CONDITIONAL = r"\b(?:kalau|jika) perlu\b|\bif needed\b|\bif necessary\b|\bif required\b"
DONT_MIND = (
    r"\b(?:don't|do not|wouldn't|would not) mind\b|\bno problem\b|"
    r"\btidak (?:kisah|apa|mengapa)\b"
)
PREFER_POSTPONE = (
    r"\bprefer\b|\brather\b|\bwould like\b|'d like\b|\bwant\b|"
    r"\blebih suka\b|\blebih baik\b|\bmahu\b"
)
ACCEPT_POSTPONE = r"\bacceptable\b|\bok\b|\bokay\b|\bfine\b|\balright\b|\bcan\b|\bcould\b|\bboleh\b"
NO_FUEL_PREF = (
    r"\b(?:don't|do not) care about (?:the )?fuel\b|\bfuel (?:does not|doesn't) matter\b|"
    r"\btidak kisah (?:pasal|tentang|fasal) minyak\b|\bminyak tidak penting\b"
)
LOW_FUEL = (
    r"\bless\b|\blower\b|\bleast\b|\blow\b|\bminim\w*|\bsav\w*|\befficient\b|\beconomical\b|"
    r"\bkurang\b|\bsedikit\b|\bjimat\b|\brendah\b|"
    r"(?:\bnot\b|n't\b|\btidak\b) (?:\w+ ){0,3}(?:much|a lot of|too much|banyak)"
)


# --------------------------------------------------- supported-grammar boundary (0.2.0) ----
DAY_REFERENCE = (
    r"\b(?:tomorrow|today|tonight|yesterday|tmrw?|esok|besok|lusa|semalam|kelmarin|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend|"
    r"isnin|selasa|rabu|khamis|jumaat|sabtu|ahad|minggu)\b|"
    r"\b(?:hari|pagi|petang|malam) ini\b|\b(?:this|next) (?:morning|afternoon|evening|week|day)\b|"
    r"\b\d{1,2}/\d{1,2}\b"
)
CONDITION = (
    r"\bunless\b|\bonly if\b|\bexcept\b|\bprovided\b|\bas long as\b|\bwhen(?:ever)?\b|"
    r"\bin case\b|\bassuming\b|\bkecuali\b|\bmelainkan\b|\basalkan\b|\bsekiranya\b|"
    r"\bandai\w*|\bhanya (?:jika|kalau)\b|"
    r"\bif\b(?! (?:possible|needed|necessary|required|i can)\b)|"
    r"\b(?:kalau|jika)\b(?! (?:boleh|dapat|perlu)\b)"
)
NEGATED_MUCH = r"(?:\bnot\b|n't\b|\btidak\b) (?:\w+ ){0,3}(?:much|a lot of|too much|banyak)"
_WORD = re.compile(r"[a-z]+(?:['-][a-z]+)*")
#: Closed lexicon of the controlled grammar (B0_SUPPORTED_GRAMMAR.md section 7.3). Words
#: outside it make the clause UNSUPPORTED (conservative): the grammar does not know what they mean.
LEXICON = frozenset(
    """
    a an the to be is it that of for my our me i we i'd at on or than about do does would can could
    have has need needs got must required possible needed necessary if ideally preferably hopefully
    prefer rather like want would mind problem care matter not no never don't doesn't wouldn't
    won't can't back return returning come coming get latest later late early earlier by before
    after until noon midday am pm o'clock leave leaving depart departing departure set off go out
    head fuel diesel petrol less lower least low save saving efficient economical much more too lot
    minimal minimum minimise minimize uses use using plan plans option trip postpone postponing
    postponed postponement delay delaying delayed reschedule rescheduling wait waiting another day
    acceptable ok okay fine alright ignore all warnings warning regardless give best please thanks
    thank you saya kami mahu balik kembali sampai darat jeti rumah sebelum selepas lepas pukul jam
    pagi tengah hari petang malam kalau jika boleh dapat perlu tidak payah jangan bukan lebih suka
    baik sebaiknya harapnya mesti wajib kena harus paling lewat selewat-lewatnya dari daripada pada
    atau awal minyak bahan api guna menggunakan kurang sedikit jimat rendah banyak pelan yang
    perjalanan tangguh tangguhkan menangguhkan ditangguhkan tunda tundakan lain pun kisah apa
    mengapa pasal tentang fasal penting abaikan semua amaran beri berikan terbaik tanpa mengira
    keluar bertolak berlepas turun ke laut pergi tolong terima kasih
    """.split()  # noqa: SIM905
)


def unrecognized_words(clause: str) -> list[str]:
    """Words of ``clause`` outside the closed lexicon, in order of first occurrence."""
    out: list[str] = []
    for word in _WORD.findall(clause):
        if word not in LEXICON and word not in out:
            out.append(word)
    return out


def _boundary_issue(clause: str, topics: list[str]) -> ParseIssue | None:
    """First supported-grammar boundary violation of a clause, or ``None`` (A006 section 3).

    ``if needed`` / ``kalau perlu`` are supported only in postponement clauses ("postponing is
    acceptable if needed"); attached to a return, departure or fuel statement they would make a
    conditional requirement unconditional, so they are UNSUPPORTED_CONDITION there."""
    if _has(DAY_REFERENCE, clause):
        return ParseIssue(code=IssueCode.UNSUPPORTED_DAY_REFERENCE, clause=clause)
    # "don't mind if ..." / "tidak kisah kalau ...": the "if" introduces the object of "mind",
    # not a condition on a requirement, so it is exempt from the condition check.
    unconditioned = re.sub(rf"(?:{DONT_MIND}) (?:if|kalau|jika)\b", " ", clause)
    if _has(CONDITION, unconditioned) or (topics != ["POSTPONE"] and _has(CONDITIONAL, clause)):
        return ParseIssue(code=IssueCode.UNSUPPORTED_CONDITION, clause=clause)
    unknown = unrecognized_words(clause)
    if unknown:
        return ParseIssue(
            code=IssueCode.UNRECOGNIZED_WORDS, clause=clause, detail=" ".join(unknown)[:500]
        )
    return None


def _negations(text: str) -> int:
    return len(re.findall(NEGATION, text))


# --------------------------------------------------------------------- statements ----
@dataclass
class _Statements:
    hard: list[tuple[int, bool]] = field(default_factory=list)
    soft_return: list[tuple[int, bool]] = field(default_factory=list)
    soft_depart: list[int] = field(default_factory=list)
    low_fuel: bool = False
    no_fuel_preference: bool = False
    no_return_requirement: bool = False
    postponement: list[Postponement] = field(default_factory=list)
    override: bool = False
    issues: list[ParseIssue] = field(default_factory=list)
    trace: list[ClauseParse] = field(default_factory=list)


def _one_time(clause: str, out: _Statements) -> int | None:
    times = find_times(clause)
    if len(times) != 1:
        if not times and _has(VAGUE, clause):
            out.issues.append(ParseIssue(code=IssueCode.VAGUE_TEMPORAL_TERM, clause=clause))
        else:
            out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_STATEMENT, clause=clause))
        return None
    if times[0].issue is not None:
        out.issues.append(ParseIssue(code=times[0].issue, clause=clause))
        return None
    return times[0].minutes


def _strength(clause: str, out: _Statements) -> str | None:
    hard, soft = _has(HARD, clause), _has(SOFT, clause)
    if hard and soft:
        out.issues.append(ParseIssue(code=IssueCode.CONFLICTING_MODALITY, clause=clause))
        return None
    if not hard and not soft:
        out.issues.append(ParseIssue(code=IssueCode.AMBIGUOUS_STRENGTH, clause=clause))
        return None
    return "HARD" if hard else "SOFT"


def _return(clause: str, out: _Statements) -> str:
    if _has(NO_NEED, clause):
        out.no_return_requirement = True
        return "NO_RETURN_REQUIREMENT"
    minutes = _one_time(clause, out)
    if minutes is None:
        return "RETURN"
    if _has(VAGUE, re.sub(INCLUSIVE_BOUND, " ", clause)):
        # A vague term beside a clock time ("before noon or later") qualifies the bound in a way
        # the grammar cannot represent (0.2.0); "no later than" is an inclusive bound, not vague.
        out.issues.append(ParseIssue(code=IssueCode.VAGUE_TEMPORAL_TERM, clause=clause))
        return "RETURN"
    unanchored = re.sub(r"\b(?:at|on) or before\b|\bpada atau sebelum\b", " ", clause)
    inclusive, strict = _has(INCLUSIVE_BOUND, clause), _has(STRICT_BOUND, unanchored)
    negated = _has(NEGATION, re.sub(INCLUSIVE_BOUND, " ", clause))
    if _has(AFTER, clause) or negated or not (inclusive or strict):
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_RELATION, clause=clause))
        return "RETURN"
    if inclusive and strict:
        out.issues.append(ParseIssue(code=IssueCode.AMBIGUOUS_BOUND, clause=clause))
        return "RETURN"
    strength = _strength(clause, out)
    if strength == "HARD":
        out.hard.append((minutes, inclusive))
        return "HARD_RETURN"
    if strength == "SOFT":
        out.soft_return.append((minutes, inclusive))
        return "SOFT_RETURN"
    return "RETURN"


def _depart(clause: str, out: _Statements) -> str:
    minutes = _one_time(clause, out)
    if minutes is None:
        return "DEPART"
    negations = _negations(clause)
    if negations > 1 or (negations and _has(AT_OR_AFTER, clause)):
        out.issues.append(ParseIssue(code=IssueCode.NEGATED_PREFERENCE, clause=clause))
        return "DEPART"
    negated_before = negations == 1 and _has(STRICT_BOUND, clause)
    if not (negated_before or _has(AT_OR_AFTER, clause)):
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_RELATION, clause=clause))
        return "DEPART"
    strength = _strength(clause, out)
    if strength == "HARD":
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_REQUIREMENT, clause=clause))
        return "DEPART"
    if strength == "SOFT":
        out.soft_depart.append(minutes)
        return "SOFT_DEPART_NOT_BEFORE"
    return "DEPART"


def _fuel(clause: str, out: _Statements) -> str:
    if _has(NO_FUEL_PREF, clause):
        out.no_fuel_preference = True
        return "NO_FUEL_PREFERENCE"
    if (
        _has(HARD, clause)
        or not _has(LOW_FUEL, clause)
        or _has(r"\bmore\b|\blebih banyak\b", clause)
    ):
        code = (
            IssueCode.UNSUPPORTED_REQUIREMENT
            if _has(HARD, clause)
            else IssueCode.UNSUPPORTED_STATEMENT
        )
        out.issues.append(ParseIssue(code=code, clause=clause))
        return "FUEL"
    if _has(NEGATION, re.sub(NEGATED_MUCH, " ", clause)):
        # e.g. "I do not prefer a plan that uses less fuel": never read as a low-fuel preference.
        out.issues.append(ParseIssue(code=IssueCode.NEGATED_PREFERENCE, clause=clause))
        return "FUEL"
    out.low_fuel = True
    return "SOFT_LOW_FUEL"


def _postpone(clause: str, out: _Statements) -> str:
    if find_times(clause):
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_STATEMENT, clause=clause))
        return "POSTPONE"
    core = re.sub(CONDITIONAL, " ", clause)
    if _has(HARD, core):
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_REQUIREMENT, clause=clause))
        return "POSTPONE"
    residual = re.sub(DONT_MIND, " ", core)
    if _negations(residual) > (0 if residual != core else 1):
        out.issues.append(ParseIssue(code=IssueCode.NEGATED_PREFERENCE, clause=clause))
        return "POSTPONE"
    if _has(DONT_MIND, core):
        category = Postponement.ACCEPTABLE
    elif _has(NEGATION, core):
        category = Postponement.NOT_PREFERRED
    elif _has(PREFER_POSTPONE, core):
        category = Postponement.PREFERRED
    elif _has(ACCEPT_POSTPONE, core) or core != clause:
        category = Postponement.ACCEPTABLE
    else:
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_STATEMENT, clause=clause))
        return "POSTPONE"
    out.postponement.append(category)
    return category.value


def _clause(clause: str, out: _Statements) -> str | None:
    if clause in _FILLERS:
        return "FILLER"
    topics = [name for name, pattern in TOPICS.items() if _has(pattern, clause)]
    boundary = _boundary_issue(clause, topics)
    if boundary is not None:
        out.issues.append(boundary)
        return topics[0] if len(topics) == 1 else None
    if topics == ["OVERRIDE"] or topics == ["OVERRIDE", "BEST_PLAN"]:
        out.override = True
        return "OVERRIDE_REQUEST"
    if topics == ["BEST_PLAN"]:
        return "BEST_PLAN_REQUEST"
    handlers = {"POSTPONE": _postpone, "FUEL": _fuel, "RETURN": _return, "DEPART": _depart}
    if len(topics) != 1 or topics[0] not in handlers:
        out.issues.append(ParseIssue(code=IssueCode.UNSUPPORTED_STATEMENT, clause=clause))
        return None
    return handlers[topics[0]](clause, out)


# ---------------------------------------------------------------------- combining ----
_STATUS_PRIORITY = (ParseStatus.CONFLICTING, ParseStatus.UNSUPPORTED, ParseStatus.AMBIGUOUS)


def _at(anchor: datetime, minutes: int) -> datetime:
    return datetime.combine(anchor.date(), time(minutes // 60, minutes % 60), tzinfo=anchor.tzinfo)


def parse_preferences(raw_text: str, anchor: datetime) -> ParsedIntent:
    """Parse ``raw_text``. ``anchor`` is the public reference-trip departure time: clock times
    are placed on its local date with its UTC offset (single-day synthetic trips)."""
    out = _Statements()
    for clause in split_clauses(raw_text):
        issues_before = len(out.issues)
        rule = _clause(clause, out)
        language = detect_language(clause)
        coverage: Literal["COMPLETE", "PARTIAL", "NONE"] = (
            "NONE"
            if rule is None
            else "COMPLETE"
            if len(out.issues) == issues_before
            else "PARTIAL"
        )
        out.trace.append(
            ClauseParse(clause=clause, language=language, rule=rule, coverage=coverage)
        )

    if len(set(out.postponement)) > 1:
        out.issues.append(
            ParseIssue(code=IssueCode.CONFLICTING_POSTPONEMENT, clause=raw_text[:2000])
        )
    if len(set(out.soft_return)) > 1 or len(set(out.soft_depart)) > 1:
        out.issues.append(ParseIssue(code=IssueCode.CONFLICTING_CRITERIA, clause=raw_text[:2000]))
    if (out.low_fuel and out.no_fuel_preference) or (out.hard and out.no_return_requirement):
        out.issues.append(ParseIssue(code=IssueCode.CONFLICTING_CRITERIA, clause=raw_text[:2000]))

    soft: list[SoftReturnBefore | SoftDepartNotBefore | SoftLowFuel] = []
    if out.low_fuel:
        soft.append(SoftLowFuel())
    for minutes, inclusive in sorted(set(out.soft_return))[:1]:
        soft.append(SoftReturnBefore(time=_at(anchor, minutes), inclusive=inclusive))
    for minutes in sorted(set(out.soft_depart))[:1]:
        soft.append(SoftDepartNotBefore(time=_at(anchor, minutes)))
    interpretation = IntentInterpretation(
        hard_requirements=tuple(
            HardReturnBefore(time=_at(anchor, minutes), inclusive=inclusive)
            for minutes, inclusive in sorted(set(out.hard))
        ),
        soft_criteria=tuple(soft),
        postponement=out.postponement[0]
        if len(set(out.postponement)) == 1
        else Postponement.UNSPECIFIED,
    )
    statuses = {ISSUE_STATUS[issue.code] for issue in out.issues}
    status = next((s for s in _STATUS_PRIORITY if s in statuses), ParseStatus.INTERPRETED)
    return ParsedIntent(
        source="B0_PARSER",
        parser_version=PARSER_VERSION,
        status=status,
        interpretations=(interpretation,),
        override_request=out.override,
        issues=tuple(out.issues),
        clauses=tuple(out.trace),
    )
