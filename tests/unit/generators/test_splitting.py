"""Grouped, leakage-aware partitioning (A004/DS-08; LK05)."""

from __future__ import annotations

import random
from fractions import Fraction

import pytest

from a01.domain.enums import Partition
from a01.generators.splitting import (
    GroupKeys,
    assign_partitions,
    disjointness_violations,
    leakage_components,
)

pytestmark = pytest.mark.unit
TARGETS = {
    Partition.DEVELOPMENT: Fraction(3, 10),
    Partition.CALIBRATION: Fraction(2, 10),
    Partition.HELD_OUT: Fraction(5, 10),
}


def _items(n: int = 60) -> list[GroupKeys]:
    rng = random.Random(7)
    return [
        GroupKeys(
            f"C{i:03d}", f"T{rng.randrange(12)}", f"P{i // 3}", ("para-x",) if i in (5, 41) else ()
        )
        for i in range(n)
    ]


def test_shared_keys_merge_components_conservatively() -> None:
    items = [
        GroupKeys("a", "T1", "P1"),
        GroupKeys("b", "T2", "P1"),  # share parent
        GroupKeys("c", "T2", "P2"),  # shares template with b
        GroupKeys("d", "T3", "P3", ("rel",)),
        GroupKeys("e", "T4", "P4", ("rel",)),
        GroupKeys("f", "T5", "P5"),
    ]
    comp = leakage_components(items)
    assert comp["a"] == comp["b"] == comp["c"]
    assert comp["d"] == comp["e"] != comp["a"]
    assert len(set(comp.values())) == 3


def test_components_are_independent_of_input_order() -> None:
    items = _items()
    shuffled = items[:]
    random.Random(3).shuffle(shuffled)
    assert leakage_components(items) == leakage_components(shuffled)


def test_partitions_keep_every_group_disjoint_and_are_deterministic() -> None:
    items = _items()
    comp = leakage_components(items)
    parts = assign_partitions(comp, TARGETS, salt="test")
    assert parts == assign_partitions(dict(reversed(list(comp.items()))), TARGETS, salt="test")
    rows = [
        (i.case_id, i.template_group_id, i.parent_group_id, comp[i.case_id], parts[i.case_id])
        for i in items
    ]
    assert disjointness_violations(rows) == []


def test_disjointness_checker_detects_a_split_group() -> None:
    rows = [
        ("a", "T1", "P1", "LC-1", Partition.DEVELOPMENT),
        ("b", "T1", "P2", "LC-2", Partition.HELD_OUT),
    ]
    assert disjointness_violations(rows) == ["template:T1 in ['DEVELOPMENT', 'HELD_OUT']"]


def test_invalid_targets_are_rejected() -> None:
    with pytest.raises(ValueError, match="sum to 1"):
        assign_partitions({"a": "LC-1"}, {Partition.HELD_OUT: Fraction(1, 2)}, salt="x")
