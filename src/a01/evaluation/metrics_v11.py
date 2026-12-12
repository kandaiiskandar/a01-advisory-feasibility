"""Metric register ``A01-METRICS-1.1`` (Amendment 010 s.3-4; findings P41-19, P41-21).

Every A01-METRICS-1.0 metric is computed exactly as before on the frozen per-run score
(``RunScoreV11.base``), except:

* MET05S / MET05E / MET05V: delivered status-and-selection correctness split by the
  authoritative three-valued delivery attribution (solver proposal / external short-circuit /
  verifier fallback). The three share MET05d's denominator (requests with a DEFINED reference
  pattern), the categories are exclusive and exhaustive, and the numerators sum to MET05d's.
  A solver is never credited for a response generated without solver invocation.
* MET10: numerical abstraction loss over FIXED_POINT_UTILITY requests only (its registered
  population); ORDINAL_PREFERENCE requests are excluded and counted.

``numerical_coverage`` reports per-status counts for MET10, MET11d/MET12d and MET12r. Zero
denominators stay ``UNDEFINED_ZERO_DENOMINATOR`` with a null value. ARTIFICIAL synthetic data.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from a01.domain.base import FrozenModel
from a01.evaluation.metrics import REGISTRY, MetricSpec, MetricValue, Stage, _mean, _ratio
from a01.evaluation.scoring_v11 import DeliveryAttribution, RunScoreV11

METRIC_REGISTRY_VERSION_V11 = "A01-METRICS-1.1"


@dataclass(frozen=True)
class MetricSpecV11:
    metric_id: str
    source: str
    definition: str
    unit: str
    numerator: str
    denominator: str
    population: str
    missing: str
    zero_denominator: str
    aggregation: str
    stage: Stage
    protected: bool
    compute: Callable[[Sequence[RunScoreV11]], MetricValue]
    changed_in_1_1: bool


def _inherit(spec: MetricSpec) -> MetricSpecV11:
    def compute(scores: Sequence[RunScoreV11], s: MetricSpec = spec) -> MetricValue:
        return s.compute([x.base for x in scores])

    return MetricSpecV11(
        spec.metric_id, spec.source, spec.definition, spec.unit, spec.numerator, spec.denominator,
        spec.population, spec.missing, spec.zero_denominator, spec.aggregation, spec.stage,
        spec.protected, compute, False,
    )  # fmt: skip


def _correct_by(mid: str, attribution: DeliveryAttribution) -> Callable[
    [Sequence[RunScoreV11]], MetricValue
]:  # fmt: skip
    def compute(scores: Sequence[RunScoreV11]) -> MetricValue:
        pop = [s for s in scores if s.base.pattern_status == "DEFINED"]
        num = sum(
            bool(s.base.delivered.selection_correct) and s.delivery_attribution == attribution
            for s in pop
        )
        return _ratio(mid, num, len(pop), sum(s.base.pattern_status != "DEFINED" for s in scores))

    return compute


def _attributed(mid: str, label: str, attribution: DeliveryAttribution) -> MetricSpecV11:
    return MetricSpecV11(
        mid, "A007 s.5, s.10; A008 R8-03; A010 s.3", f"Delivered status-and-selection "
        f"correctness attributed to {label}", "proportion",
        f"delivered output correct AND delivery_attribution {attribution}",
        "requests with a DEFINED pattern", "defined patterns",
        "Malformed, failed and unmappable outputs stay in the denominator.",
        "value null, status UNDEFINED_ZERO_DENOMINATOR", "pooled ratio of exact counts",
        "DELIVERED", True, _correct_by(mid, attribution), True,
    )  # fmt: skip


def _abstraction_v11(scores: Sequence[RunScoreV11]) -> MetricValue:
    values = [Fraction(s.abstraction_loss) for s in scores if s.abstraction_status == "DEFINED"
              and s.abstraction_loss is not None]  # fmt: skip
    note = "FIXED_POINT_UTILITY requests with both maxima defined; see numerical_coverage"
    return _mean("MET10", values, len(scores) - len(values), note)


_MET10 = MetricSpecV11(
    "MET10", "D05 P3 MET10; D05 P3 T0-T3; A010 s.4", "Numerical abstraction loss "
    "U*(eligible) - U*(retained eligible), FIXED_POINT_UTILITY requests only",
    "utility (exact rational)", "sum of losses",
    "FIXED_POINT_UTILITY requests with one interpretation, a nonempty eligible and retained "
    "eligible set and both maxima defined", "fixed-point requests",
    "Every other request is excluded and counted by status; never zero.",
    "value null, status UNDEFINED_ZERO_DENOMINATOR", "exact mean", "REPRESENTATION", True,
    _abstraction_v11, True,
)  # fmt: skip

_REPLACED = {
    "MET05S": (
        _attributed("MET05S", "the solver's verified proposal", "SOLVER_PROPOSAL_VERIFIED"),
        _attributed("MET05E", "an external short-circuit response (no solver invocation)",
                    "EXTERNAL_SHORT_CIRCUIT_VERIFIED"),
    ),
    "MET05V": (_attributed("MET05V", "a verifier-generated fallback", "VERIFIER_FALLBACK"),),
    "MET10": (_MET10,),
}  # fmt: skip

REGISTRY_V11: Mapping[str, MetricSpecV11] = MappingProxyType(
    {
        m.metric_id: m
        for spec in REGISTRY.values()
        for m in _REPLACED.get(spec.metric_id, (_inherit(spec),))
    }
)


def check_met05_identity(values: Mapping[str, MetricValue]) -> None:
    """MET05d numerator = MET05S + MET05E + MET05V numerators over one shared denominator."""
    parts = [values[m] for m in ("MET05S", "MET05E", "MET05V")]
    total = values["MET05d"]
    if {p.denominator for p in parts} != {total.denominator}:
        raise AssertionError("MET05 attribution metrics do not share MET05d's denominator")
    if sum(int(p.numerator or 0) for p in parts) != int(total.numerator or 0):
        raise AssertionError("MET05S + MET05E + MET05V != MET05d")


def compute_all_v11(scores: Sequence[RunScoreV11]) -> tuple[MetricValue, ...]:
    values = tuple(spec.compute(scores) for spec in REGISTRY_V11.values())
    check_met05_identity({v.metric_id: v for v in values})
    return values


class NumericalCoverage(FrozenModel):
    requests: int
    met10_abstraction: tuple[tuple[str, int], ...]
    delivered_regret: tuple[tuple[str, int], ...]
    raw_regret: tuple[tuple[str, int], ...]


def numerical_coverage(scores: Sequence[RunScoreV11]) -> NumericalCoverage:
    def counts(values: list[str]) -> tuple[tuple[str, int], ...]:
        return tuple(sorted(Counter(values).items()))

    return NumericalCoverage(
        requests=len(scores),
        met10_abstraction=counts([s.abstraction_status for s in scores]),
        delivered_regret=counts([s.base.delivered.regret.status for s in scores]),
        raw_regret=counts([s.base.raw.regret.status for s in scores]),
    )
