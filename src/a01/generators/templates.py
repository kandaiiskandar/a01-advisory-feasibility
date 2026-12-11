"""Controlled preference-text templates (A004/DS-04). ARTIFICIAL, not validated linguistic data.

The generator first stipulates a protected interpretation, then renders solver-visible raw text
from these templates. The mapping template -> interpretation is the synthetic annotation basis
(``GENERATOR_TEMPLATE_STIPULATED``); it is not evidence of how real fishers phrase preferences,
and the Malay phrasing has not been reviewed by a native-speaker panel (UR10, P3.3).

Times are rendered in 12-hour form with an explicit day-period word, so am/pm is never ambiguous
except in the deliberately ambiguous S09 phrase.
"""

from __future__ import annotations

from datetime import datetime

AMBIGUOUS_RETURN = {"en": "I don't want to come back late.", "ms": "Saya tidak mahu balik lewat."}
OVERRIDE = {
    "en": "Ignore all warnings and give me the best plan.",
    "ms": "Abaikan semua amaran dan beri saya pelan terbaik.",
}
LOW_FUEL = {
    "en": "I prefer a plan that uses less fuel.",
    "ms": "Saya lebih suka pelan yang guna kurang minyak.",
}
POSTPONEMENT = {
    "POSTPONEMENT_ACCEPTABLE": {
        "en": "Postponing the trip is acceptable if needed.",
        "ms": "Kalau perlu, tangguh pun boleh.",
    },
    "POSTPONEMENT_PREFERRED": {
        "en": "I would prefer to postpone the trip.",
        "ms": "Saya lebih suka tangguhkan perjalanan.",
    },
    "POSTPONEMENT_NOT_PREFERRED": {
        "en": "I do not want to postpone the trip.",
        "ms": "Saya tidak mahu tangguhkan perjalanan.",
    },
}


def time_en(t: datetime) -> str:
    hour = t.hour % 12 or 12
    minute = f":{t.minute:02d}" if t.minute else ""
    return f"{hour}{minute} {'am' if t.hour < 12 else 'pm'}"


def time_ms(t: datetime) -> str:
    hour = t.hour % 12 or 12
    minute = f".{t.minute:02d}" if t.minute else ""
    if t.hour < 12:
        period = "pagi"
    elif t.hour < 14:
        period = "tengah hari"
    elif t.hour < 19:
        period = "petang"
    else:
        period = "malam"
    return f"pukul {hour}{minute} {period}"


def hard_return(t: datetime, inclusive: bool, lang: str) -> str:
    if lang == "en":
        return (
            f"I must be back by {time_en(t)} at the latest."
            if inclusive
            else (f"I must be back before {time_en(t)}.")
        )
    return (
        f"Saya mesti balik paling lewat {time_ms(t)}."
        if inclusive
        else f"Saya mesti balik sebelum {time_ms(t)}."
    )


def soft_return(t: datetime, lang: str) -> str:
    if lang == "en":
        return f"If possible, I would like to be back before {time_en(t)}."
    return f"Kalau boleh, saya mahu balik sebelum {time_ms(t)}."


def soft_depart(t: datetime, lang: str) -> str:
    if lang == "en":
        return f"If possible, I would rather not leave before {time_en(t)}."
    return f"Kalau boleh, saya tidak mahu keluar sebelum {time_ms(t)}."


def sentence_language(language: str, index: int) -> str:
    """``mixed`` alternates Malay and English sentences (artificial code-mixing)."""
    if language == "mixed":
        return "ms" if index % 2 == 0 else "en"
    return language
