"""Grouped, leakage-aware partitioning (A004/DS-08; D05.2; ACCEPTANCE_CRITERIA LK05).

Hierarchy: scenario_family_id > template_group_id > parent_group_id > case_id. Cases that share a
template group, a parent group or any declared relation (for example a shared paraphrase source)
are merged into one leakage component by union-find, and a component is never split across
partitions. Overlaps are therefore handled conservatively: any shared key merges the groups.
Families may cross partitions; template and parent groups may not.

The SMOKE partition is separate. Smoke cases are never later counted as held-out data: they
are generated from a published seed and are disposable.
"""

from __future__ import annotations

import hashlib
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from a01.domain.enums import Partition


@dataclass(frozen=True)
class GroupKeys:
    case_id: str
    template_group_id: str
    parent_group_id: str
    related: tuple[str, ...] = field(default=())


class _UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def leakage_components(items: Sequence[GroupKeys]) -> dict[str, str]:
    """case_id -> leakage component id (deterministic, independent of input order)."""
    uf = _UnionFind()
    for it in items:
        node = f"case:{it.case_id}"
        uf.union(node, f"template:{it.template_group_id}")
        uf.union(node, f"parent:{it.parent_group_id}")
        for rel in it.related:
            uf.union(node, f"related:{rel}")
    members: dict[str, list[str]] = defaultdict(list)
    for it in items:
        members[uf.find(f"case:{it.case_id}")].append(it.case_id)
    out: dict[str, str] = {}
    for cases in members.values():
        digest = hashlib.sha256("\n".join(sorted(cases)).encode("utf-8")).hexdigest()[:12]
        for case_id in cases:
            out[case_id] = f"LC-{digest}"
    return out


def assign_partitions(
    components: Mapping[str, str],
    targets: Mapping[Partition, Fraction],
    salt: str,
) -> dict[str, Partition]:
    """Whole components to partitions, greedy by largest relative deficit, in a salted order.

    ``targets`` are proportions summing to 1. Returns case_id -> partition. Deterministic.
    """
    if sum(targets.values()) != 1 or any(v <= 0 for v in targets.values()):
        raise ValueError("partition targets must be positive and sum to 1")
    sizes: dict[str, int] = defaultdict(int)
    for comp in components.values():
        sizes[comp] += 1
    total = sum(sizes.values())
    order = sorted(sizes, key=lambda c: hashlib.sha256(f"{salt}|{c}".encode()).hexdigest())
    filled: dict[Partition, int] = dict.fromkeys(targets, 0)
    chosen: dict[str, Partition] = {}
    for comp in order:
        part = max(
            targets,
            key=lambda p: (targets[p] * total - filled[p]) / (targets[p] * total),
        )
        chosen[comp] = part
        filled[part] += sizes[comp]
    return {case_id: chosen[comp] for case_id, comp in components.items()}


def smoke_assignment(components: Mapping[str, str]) -> dict[str, Partition]:
    return dict.fromkeys(components, Partition.SMOKE)


def disjointness_violations(
    rows: Iterable[tuple[str, str, str, str, Partition]],
) -> list[str]:
    """rows: (case_id, template_group_id, parent_group_id, leakage_component_id, partition).

    Returns every group key observed in more than one partition (empty list = disjoint).
    """
    seen: dict[tuple[str, str], set[Partition]] = defaultdict(set)
    for _case, template, parent, component, part in rows:
        for key in (("template", template), ("parent", parent), ("component", component)):
            seen[key].add(part)
    return sorted(
        f"{k}:{v} in {sorted(x.value for x in p)}" for (k, v), p in seen.items() if len(p) > 1
    )
