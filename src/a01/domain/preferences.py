"""Raw user preference input (D05.1). No parsing here: B0 parsing is P3.3.

The contract evaluator never reads preference text; safety cannot be overridden by preferences
(D05.1; tested as scenario S11 "user override").
"""

from __future__ import annotations

from pydantic import Field

from a01.domain.base import FrozenModel
from a01.domain.enums import PreferenceLanguage


class PreferenceInput(FrozenModel):
    language: PreferenceLanguage
    raw_text: str = Field(max_length=2000)
