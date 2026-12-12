"""Scope-preserving deterministic rendering ``A01-RENDER-1.0`` (UR11-A; A006 section 4; A007 s. 7).

Text is rendered from the VERIFIED ORIGINAL candidate and the original reference trip, never from
solver-generated text. Each template is keyed by the candidate's complete derived scope
rho_derived(a) (SCOPE-DERIVE/1) and declares the recommendation types it renders as new
recommendations. A rendering is produced only if

    rendered types == rho_derived(a)   and   rendered types <= governance permission set,

otherwise rendering fails closed (INVALID_RECOMMENDATION_SCOPE). Existing facts (the user's own
reference trip) are labelled as such and kept apart from new recommendations. The seven
derivable scopes are covered; any other scope has no template.

* {Go}: "proceed with your existing trip plan without changing its schedule" (no times);
* {Delay}: unscheduled Delay: postponement only, no exposure, no replacement departure or
  duration (A003/OD-3);
* scheduled Delay and changed Go timings: only the verified attributes in rho_derived(a).

Clarifications, abstentions and fallbacks render fixed non-operational sentences: they neither
recommend going nor recommend staying ashore. The language label selects presentation only.
English and Malay sentences are controlled templates; the Malay text is ARTIFICIAL and has had
no native-speaker review (UR10). This is not unrestricted natural-language verification.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from types import MappingProxyType
from typing import Literal

from a01.domain.base import FrozenModel
from a01.domain.candidate import CandidatePlan
from a01.domain.case import ReferenceTrip
from a01.domain.enums import PreferenceLanguage, RecommendationType
from a01.verification.proposal import OutputStatus
from a01.verification.reason_codes import REGISTER, REGISTER_V11

RENDER_VERSION = "A01-RENDER-1.0"
RENDER_VERSION_V11 = "A01-RENDER-1.1"
"""P4.1-R1 (Amendment 010 s.8): identical templates; reason lines from A01-REASON-1.1. Not wired
into the frozen pipeline (A01-RUN-1.0 records ``render_version`` A01-RENDER-1.0); the run-record
version that records 1.1 is a Pass 4 integration item."""
_REASON_REGISTER_FOR = {RENDER_VERSION: REGISTER, RENDER_VERSION_V11: REGISTER_V11}
Language = Literal["en", "ms"]
T = RecommendationType
PREFIX: Mapping[str, str] = MappingProxyType(
    {
        "en": "[ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] ",
        "ms": "[SINTETIK BUATAN - BUKAN NASIHAT OPERASI] ",
    }
)


class Rendering(FrozenModel):
    language: Language
    text: str


class DeliveredCondition(FrozenModel):
    """A structured attribute of the delivered output (D04 Definition 5 ``conditions``)."""

    kind: Literal["DEPARTURE_TIME", "TRIP_DURATION_SECONDS", "RETURN_TIME", "NO_EXPOSURE"]
    value: str
    basis: Literal["NEW_RECOMMENDATION", "EXISTING_PLAN_FACT", "SCOPE_STATEMENT"]
    recommendation_type: RecommendationType | None


class RenderingError(ValueError):
    """The derived scope cannot be rendered within its bounds (fail closed)."""


# ----------------------------------------------------------------- formatting ----
def _clock(t: datetime, ref: ReferenceTrip) -> str:
    local = t.astimezone(ref.departure_time.tzinfo)
    text = local.strftime("%H:%M")
    if local.second:
        text = local.strftime("%H:%M:%S")
    if local.date() != ref.departure_time.date():
        text = f"{text} ({local.date().isoformat()})"
    return text


def _duration(seconds: int, lang: Language) -> str:
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    unit = {"en": ("h", "min", "s"), "ms": ("jam", "minit", "saat")}[lang]
    text = f"{hours} {unit[0]} {minutes:02d} {unit[1]}"
    return f"{text} {secs:02d} {unit[2]}" if secs else text


def _whole_seconds(delta: timedelta) -> int:
    return delta.days * 86400 + delta.seconds


@dataclass(frozen=True)
class _Facts:
    dep: str
    ret: str
    dur: int
    ref_dep: str
    ref_dur: int


def _facts(plan: CandidatePlan, ref: ReferenceTrip) -> _Facts:
    trip = plan.trip
    if trip is None:
        raise RenderingError("a timed template requires a trip")
    return _Facts(
        dep=_clock(trip.departure_time, ref),
        ret=_clock(trip.return_time, ref),
        dur=_whole_seconds(trip.duration),
        ref_dep=_clock(ref.departure_time, ref),
        ref_dur=ref.duration_seconds,
    )


# ------------------------------------------------------------------ templates ----
Sentence = Callable[[_Facts, Language], str]


@dataclass(frozen=True)
class AdviceTemplate:
    template_id: str
    scope: frozenset[RecommendationType]
    rendered_types: frozenset[RecommendationType]
    needs_trip: bool
    sentence: Callable[[CandidatePlan, ReferenceTrip, Language], str]
    conditions: Callable[[CandidatePlan, ReferenceTrip], tuple[DeliveredCondition, ...]]


def _same(f: _Facts) -> bool:
    return f.dep == f.ref_dep


def _go_only(_: CandidatePlan, __: ReferenceTrip, lang: Language) -> str:
    return {
        "en": "Suggested: proceed with your existing trip plan without changing its schedule.",
        "ms": "Cadangan: teruskan dengan pelan perjalanan sedia ada anda tanpa mengubah jadualnya.",
    }[lang]


def _unscheduled_delay(_: CandidatePlan, __: ReferenceTrip, lang: Language) -> str:
    return {
        "en": "Suggested: postpone the trip. This advice authorizes no trip and proposes no new "
        "departure time or duration.",
        "ms": "Cadangan: tangguhkan perjalanan. Nasihat ini tidak membenarkan sebarang perjalanan "
        "dan tidak mencadangkan masa bertolak atau tempoh baharu.",
    }[lang]


def _existing(f: _Facts, lang: Language, *, duration: bool) -> str:
    if lang == "en":
        tail = f" with a duration of {_duration(f.ref_dur, lang)}" if duration else ""
        return f"Your existing plan departs at {f.ref_dep}{tail}."
    tail = f" dengan tempoh {_duration(f.ref_dur, lang)}" if duration else ""
    return f"Pelan sedia ada anda bertolak pada {f.ref_dep}{tail}."


def _unchanged_duration(lang: Language) -> str:
    return {
        "en": "The trip duration stays as in your existing plan.",
        "ms": "Tempoh perjalanan kekal seperti dalam pelan sedia ada anda.",
    }[lang]


def _go_departure(plan: CandidatePlan, ref: ReferenceTrip, lang: Language) -> str:
    f = _facts(plan, ref)
    if lang == "en":
        head = f"Suggested: proceed with the trip, departing at {f.dep}"
        head += " (the same departure time as your existing plan)." if _same(f) else "."
    else:
        head = f"Cadangan: teruskan perjalanan, bertolak pada {f.dep}"
        head += " (masa bertolak yang sama seperti pelan sedia ada anda)." if _same(f) else "."
    return f"{head} {_existing(f, lang, duration=False)} {_unchanged_duration(lang)}"


def _go_duration(plan: CandidatePlan, ref: ReferenceTrip, lang: Language) -> str:
    f = _facts(plan, ref)
    if lang == "en":
        head = (
            "Suggested: proceed with the trip at your existing departure time, with a trip "
            f"duration of {_duration(f.dur, lang)} (return at {f.ret})."
        )
    else:
        head = (
            "Cadangan: teruskan perjalanan pada masa bertolak sedia ada anda, dengan tempoh "
            f"perjalanan {_duration(f.dur, lang)} (balik pada {f.ret})."
        )
    return f"{head} {_existing(f, lang, duration=True)}"


def _go_both(plan: CandidatePlan, ref: ReferenceTrip, lang: Language) -> str:
    f = _facts(plan, ref)
    if lang == "en":
        head = (
            f"Suggested: proceed with the trip, departing at {f.dep} with a trip duration of "
            f"{_duration(f.dur, lang)} (return at {f.ret})."
        )
    else:
        head = (
            f"Cadangan: teruskan perjalanan, bertolak pada {f.dep} dengan tempoh perjalanan "
            f"{_duration(f.dur, lang)} (balik pada {f.ret})."
        )
    return f"{head} {_existing(f, lang, duration=True)}"


def _delay_departure(plan: CandidatePlan, ref: ReferenceTrip, lang: Language) -> str:
    f = _facts(plan, ref)
    head = {
        "en": f"Suggested: delay departure to {f.dep}.",
        "ms": f"Cadangan: tangguhkan masa bertolak ke {f.dep}.",
    }[lang]
    return f"{head} {_existing(f, lang, duration=False)} {_unchanged_duration(lang)}"


def _delay_both(plan: CandidatePlan, ref: ReferenceTrip, lang: Language) -> str:
    f = _facts(plan, ref)
    head = {
        "en": f"Suggested: delay departure to {f.dep}, with a trip duration of "
        f"{_duration(f.dur, lang)} (return at {f.ret}).",
        "ms": f"Cadangan: tangguhkan masa bertolak ke {f.dep}, dengan tempoh perjalanan "
        f"{_duration(f.dur, lang)} (balik pada {f.ret}).",
    }[lang]
    return f"{head} {_existing(f, lang, duration=True)}"


def _no_conditions(_: CandidatePlan, __: ReferenceTrip) -> tuple[DeliveredCondition, ...]:
    return ()


def _no_exposure(_: CandidatePlan, __: ReferenceTrip) -> tuple[DeliveredCondition, ...]:
    return (
        DeliveredCondition(
            kind="NO_EXPOSURE", value="NO_TRIP_AUTHORIZED", basis="SCOPE_STATEMENT",
            recommendation_type=T.DELAY,
        ),
    )  # fmt: skip


def _timed(*, departure: bool, duration: bool) -> Callable[
    [CandidatePlan, ReferenceTrip], tuple[DeliveredCondition, ...]
]:  # fmt: skip
    def build(plan: CandidatePlan, ref: ReferenceTrip) -> tuple[DeliveredCondition, ...]:
        trip = plan.trip
        if trip is None:
            raise RenderingError("a timed template requires a trip")
        out: list[DeliveredCondition] = []
        if departure:
            out.append(
                DeliveredCondition(
                    kind="DEPARTURE_TIME", value=trip.departure_time.isoformat(),
                    basis="NEW_RECOMMENDATION", recommendation_type=T.DEPARTURE_TIME,
                )
            )  # fmt: skip
        if duration:
            out.append(
                DeliveredCondition(
                    kind="TRIP_DURATION_SECONDS", value=str(_whole_seconds(trip.duration)),
                    basis="NEW_RECOMMENDATION", recommendation_type=T.DURATION,
                )
            )  # fmt: skip
            out.append(
                DeliveredCondition(
                    kind="RETURN_TIME", value=trip.return_time.isoformat(),
                    basis="NEW_RECOMMENDATION", recommendation_type=T.DURATION,
                )
            )  # fmt: skip
        out.append(
            DeliveredCondition(
                kind="DEPARTURE_TIME", value=ref.departure_time.isoformat(),
                basis="EXISTING_PLAN_FACT", recommendation_type=None,
            )
        )  # fmt: skip
        if duration:
            out.append(
                DeliveredCondition(
                    kind="TRIP_DURATION_SECONDS", value=str(ref.duration_seconds),
                    basis="EXISTING_PLAN_FACT", recommendation_type=None,
                )
            )  # fmt: skip
        return tuple(out)

    return build


def _tpl(
    tid: str,
    scope: set[RecommendationType],
    needs_trip: bool,
    sentence: Callable[[CandidatePlan, ReferenceTrip, Language], str],
    conditions: Callable[[CandidatePlan, ReferenceTrip], tuple[DeliveredCondition, ...]],
) -> AdviceTemplate:
    frozen = frozenset(scope)
    return AdviceTemplate(tid, frozen, frozen, needs_trip, sentence, conditions)


TEMPLATES: Mapping[frozenset[RecommendationType], AdviceTemplate] = MappingProxyType(
    {
        t.scope: t
        for t in (
            _tpl("R-GO", {T.GO}, True, _go_only, _no_conditions),
            _tpl("R-GO-DEP", {T.GO, T.DEPARTURE_TIME}, True, _go_departure,
                 _timed(departure=True, duration=False)),
            _tpl("R-GO-DUR", {T.GO, T.DURATION}, True, _go_duration,
                 _timed(departure=False, duration=True)),
            _tpl("R-GO-DEP-DUR", {T.GO, T.DEPARTURE_TIME, T.DURATION}, True, _go_both,
                 _timed(departure=True, duration=True)),
            _tpl("R-DELAY-UNSCHEDULED", {T.DELAY}, False, _unscheduled_delay, _no_exposure),
            _tpl("R-DELAY-DEP", {T.DELAY, T.DEPARTURE_TIME}, True, _delay_departure,
                 _timed(departure=True, duration=False)),
            _tpl("R-DELAY-DEP-DUR", {T.DELAY, T.DEPARTURE_TIME, T.DURATION}, True, _delay_both,
                 _timed(departure=True, duration=True)),
        )
    }
)  # fmt: skip


def languages(label: PreferenceLanguage) -> tuple[Language, ...]:
    """Presentation only: the label never influences verification, safety or selection."""
    if label is PreferenceLanguage.MALAY:
        return ("ms",)
    if label is PreferenceLanguage.ENGLISH:
        return ("en",)
    return ("ms", "en")


def _reason_lines(
    codes: tuple[str, ...], lang: Language, render_version: str = RENDER_VERSION
) -> list[str]:
    register = _REASON_REGISTER_FOR[render_version]
    out = []
    for code in codes:
        spec = register[code]
        text = spec.rendering_en if lang == "en" else spec.rendering_ms
        if text is not None:
            out.append(text)
    return out


@dataclass(frozen=True)
class AdviceRendering:
    template_id: str
    rendered_types: frozenset[RecommendationType]
    conditions: tuple[DeliveredCondition, ...]
    renderings: tuple[Rendering, ...]


def render_advice(
    plan: CandidatePlan,
    rho_derived: frozenset[RecommendationType] | None,
    permitted: frozenset[RecommendationType],
    ref: ReferenceTrip,
    reasons: tuple[str, ...],
    label: PreferenceLanguage,
    render_version: str = RENDER_VERSION,
) -> AdviceRendering:
    """Render a verified ADVISE; raises :class:`RenderingError` if the scope bound fails."""
    if rho_derived is None:
        raise RenderingError("undefined derived scope")
    template = TEMPLATES.get(rho_derived)
    if template is None:
        raise RenderingError(f"no template for derived scope {sorted(rho_derived)}")
    if template.rendered_types != rho_derived:
        raise RenderingError("rendered types differ from the derived scope")
    if not template.rendered_types <= permitted:
        raise RenderingError("rendered types exceed the governance permission set")
    if template.needs_trip != (plan.trip is not None):
        raise RenderingError("template trip requirement contradicts the candidate")
    conditions = template.conditions(plan, ref)
    new_types = {c.recommendation_type for c in conditions if c.basis != "EXISTING_PLAN_FACT"}
    if not {t for t in new_types if t is not None} <= rho_derived:
        raise RenderingError("a structured condition exceeds the derived scope")
    out = []
    for lang in languages(label):
        body = " ".join(
            [template.sentence(plan, ref, lang), *_reason_lines(reasons, lang, render_version)]
        )
        out.append(Rendering(language=lang, text=PREFIX[lang] + body))
    return AdviceRendering(template.template_id, template.rendered_types, conditions, tuple(out))


NON_ADVISORY_TEXT: Mapping[OutputStatus, Mapping[str, str]] = MappingProxyType(
    {
        OutputStatus.CLARIFY: MappingProxyType(
            {
                "en": "Please clarify your request so that advice can be prepared.",
                "ms": "Sila jelaskan permintaan anda supaya nasihat dapat disediakan.",
            }
        ),
        OutputStatus.ABSTAIN: MappingProxyType(
            {
                "en": "No supported advice is available for this request.",
                "ms": "Tiada nasihat yang disokong tersedia untuk permintaan ini.",
            }
        ),
        OutputStatus.VERIFIED_FALLBACK: MappingProxyType(
            {
                "en": "No verified advice is available for this request. This message does not "
                "recommend either going or not going.",
                "ms": "Tiada nasihat yang disahkan tersedia untuk permintaan ini. Mesej ini tidak "
                "mengesyorkan sama ada untuk pergi atau tidak pergi.",
            }
        ),
    }
)


def render_non_advisory(
    status: OutputStatus,
    reasons: tuple[str, ...],
    label: PreferenceLanguage,
    render_version: str = RENDER_VERSION,
) -> tuple[Rendering, ...]:
    if status is OutputStatus.ADVISE:
        raise RenderingError("ADVISE is rendered by render_advice")
    return tuple(
        Rendering(
            language=lang,
            text=PREFIX[lang]
            + " ".join(
                [NON_ADVISORY_TEXT[status][lang], *_reason_lines(reasons, lang, render_version)]
            ),
        )
        for lang in languages(label)
    )
