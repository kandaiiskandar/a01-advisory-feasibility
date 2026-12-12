"""A009 s.13: the human review packet is generated, current and entirely NOT_REVIEWED."""

from __future__ import annotations

import re

import pytest

import build_human_review_packet as packet

pytestmark = pytest.mark.unit


def test_packet_is_current() -> None:
    assert packet.OUT.read_text(encoding="utf-8") == packet.build()


def test_every_decision_is_not_reviewed_and_no_item_is_pre_accepted() -> None:
    text = packet.OUT.read_text(encoding="utf-8")
    rows = [x for x in text.splitlines() if x.startswith("| ") and not x.startswith("| ID")]
    decided = [x for x in rows if " | NOT_REVIEWED | |" in x]
    assert len([x for x in text.splitlines() if x.startswith("| R-")]) == 44
    assert all("| NOT_REVIEWED | |" in x for x in text.splitlines() if x.startswith("| R-"))
    assert decided
    for word in ("| ACCEPT |", "| CORRECTION_REQUIRED |", "| UNCERTAIN |"):
        assert word not in text
    assert len(re.findall(r"^Decision: NOT_REVIEWED", text, flags=re.M)) == 6  # 4 payloads + 2
