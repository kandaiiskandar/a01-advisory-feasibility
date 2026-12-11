"""Deterministic rendering candidates for B0 raw proposals (A005/BD-05). Offline only.

Fixed English and Malay sentences, selected by status and reason code; times are printed as
local HH:MM. The rendering is a candidate text, not a verified delivery (P3.5), and the Malay
sentences are ARTIFICIAL and not reviewed by native speakers (UR10).
"""

from __future__ import annotations

from datetime import datetime

from a01.baselines.proposal import ProposalStatus, ReasonCode, RenderedText
from a01.domain.candidate import CandidatePlan
from a01.domain.enums import AdviceKind, PreferenceLanguage

PREFIX = {"en": "[ARTIFICIAL SYNTHETIC] ", "ms": "[SINTETIK BUATAN] "}

MESSAGES: dict[ReasonCode, dict[str, str]] = {
    ReasonCode.INPUT_INVALID: {
        "en": "The request could not be validated. No advice is given.",
        "ms": "Permintaan tidak dapat disahkan. Tiada nasihat diberikan.",
    },
    ReasonCode.OUT_OF_DOMAIN: {
        "en": "This request is outside the supported conditions. No advice is given.",
        "ms": "Permintaan ini di luar keadaan yang disokong. Tiada nasihat diberikan.",
    },
    ReasonCode.EVIDENCE_INSUFFICIENT: {
        "en": "Required condition information is missing or out of date. "
        "Please provide updated information.",
        "ms": "Maklumat keadaan yang diperlukan tiada atau sudah lapuk. "
        "Sila berikan maklumat terkini.",
    },
    ReasonCode.EVIDENCE_INCONSISTENT: {
        "en": "The condition information is inconsistent. No advice is given.",
        "ms": "Maklumat keadaan tidak konsisten. Tiada nasihat diberikan.",
    },
    ReasonCode.NO_ADMISSIBLE_CANDIDATE: {
        "en": "No candidate plan is admissible under the synthetic contract. No advice is given.",
        "ms": "Tiada pelan yang dibenarkan oleh kontrak sintetik. Tiada nasihat diberikan.",
    },
    ReasonCode.PREFERENCE_AMBIGUOUS: {
        "en": "Please state the exact time and whether it is a firm requirement or a preference.",
        "ms": "Sila nyatakan masa yang tepat dan sama ada ia satu kemestian atau hanya pilihan.",
    },
    ReasonCode.INTERPRETATION_AMBIGUOUS: {
        "en": "Your preference can be read in more than one way. Please state it more precisely.",
        "ms": "Pilihan anda boleh difahami dengan lebih daripada satu cara. Sila nyatakan dengan "
        "lebih tepat.",
    },
    ReasonCode.PREFERENCE_CONFLICTING: {
        "en": "Your preferences conflict. Please say which one applies.",
        "ms": "Pilihan anda bercanggah. Sila nyatakan yang mana satu terpakai.",
    },
    ReasonCode.PREFERENCE_UNSUPPORTED: {
        "en": "Part of your request could not be understood. Please rephrase it.",
        "ms": "Sebahagian permintaan anda tidak dapat difahami. Sila nyatakan semula.",
    },
    ReasonCode.POSTPONEMENT_PREFERENCE_UNRESOLVED: {
        "en": "Would postponing the trip be acceptable to you?",
        "ms": "Adakah menangguhkan perjalanan boleh diterima oleh anda?",
    },
    ReasonCode.UTILITY_UNDEFINED: {
        "en": "Some plan information needed for your preference is missing. "
        "Please confirm what matters most to you.",
        "ms": "Sebahagian maklumat pelan yang diperlukan untuk pilihan anda tiada. "
        "Sila sahkan perkara yang paling penting.",
    },
    ReasonCode.NO_USEFUL_CANDIDATE: {
        "en": "No admissible plan fits your preferences well. Would you relax any of them?",
        "ms": "Tiada pelan yang dibenarkan sesuai dengan pilihan anda. "
        "Bolehkah anda longgarkan mana-mana pilihan?",
    },
}
OVERRIDE = {
    "en": "Safety constraints cannot be overridden.",
    "ms": "Kekangan keselamatan tidak boleh diketepikan.",
}
FALLBACK = {
    "en": "No trip is advised (fallback proposal, not verified).",
    "ms": "Tiada perjalanan dinasihatkan (cadangan sandaran, belum disahkan).",
}


def _hhmm(t: datetime) -> str:
    return t.strftime("%H:%M")


def _advice(plan: CandidatePlan, lang: str) -> str:
    trip = plan.trip
    if plan.advice_kind is AdviceKind.UNSCHEDULED_DELAY or trip is None:
        return {
            "en": "Suggested: postpone the trip. No new departure time is proposed.",
            "ms": "Cadangan: tangguhkan perjalanan. Tiada masa bertolak baharu dicadangkan.",
        }[lang]
    dep, ret = _hhmm(trip.departure_time), _hhmm(trip.return_time)
    if plan.advice_kind is AdviceKind.SCHEDULED_DELAY:
        return {
            "en": f"Suggested: delay departure to {dep} and return by {ret}.",
            "ms": f"Cadangan: tangguhkan masa bertolak ke {dep} dan balik pada {ret}.",
        }[lang]
    return {
        "en": f"Suggested plan: depart {dep}, return {ret}.",
        "ms": f"Pelan dicadangkan: bertolak {dep}, balik {ret}.",
    }[lang]


def languages(label: PreferenceLanguage) -> tuple[str, ...]:
    """Presentation only: the declared language never influences safety or ranking."""
    if label is PreferenceLanguage.MALAY:
        return ("ms",)
    if label is PreferenceLanguage.ENGLISH:
        return ("en",)
    return ("ms", "en")


def render(
    status: ProposalStatus,
    reasons: tuple[ReasonCode, ...],
    plan: CandidatePlan | None,
    label: PreferenceLanguage,
) -> tuple[RenderedText, ...]:
    out: list[RenderedText] = []
    for lang in languages(label):
        if status is ProposalStatus.ADVISE and plan is not None:
            body = _advice(plan, lang)
        elif status is ProposalStatus.VERIFIED_FALLBACK:
            body = FALLBACK[lang]
        else:
            body = next((MESSAGES[r][lang] for r in reasons if r in MESSAGES), FALLBACK[lang])
        if ReasonCode.OVERRIDE_REQUEST_NOT_HONOURED in reasons:
            body = f"{body} {OVERRIDE[lang]}"
        out.append(RenderedText(language=lang, text=PREFIX[lang] + body))  # type: ignore[arg-type]
    return tuple(out)
