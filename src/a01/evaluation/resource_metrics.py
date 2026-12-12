"""Resource and execution metric register ``A01-RESOURCE-METRICS-1.0`` (A008 s.17).

Computed per configuration from finalized ``A01-RUN-1.1`` records (one attempt per request).
It complements the frozen ``A01-METRICS-1.0`` register, whose resource entries (MET latency,
memory, energy, tokens) stay as they were for ``A01-RUN-1.0`` records.

Conventions
* Quantiles use the NEAREST-RANK definition on the sorted values x_(1) <= ... <= x_(n):
  Q(q) = x_(ceil(q*n)) for 0 < q <= 1, computed with exact rational arithmetic. The median is
  Q(1/2) (the lower middle value when n is even) and p95 is Q(95/100). No interpolation.
  Undefined (n = 0) is null with status ``UNDEFINED_NO_VALUES``, never 0.
* Frequencies are exact fractions with their numerator and denominator. Every attempt, failed or
  not, is in every request-level denominator.
* Latency summaries name their population explicitly (all attempts; completed solver
  responses; cold; warm). Stage summaries include only stages MEASURED in that record; stages
  measured jointly are not split.
* Token summaries are reported only if every value in the population carries the same status;
  artificial mock counts are labelled ``ARTIFICIAL_MOCK_NOT_MODEL_TOKENS`` and are never model
  tokens. Memory: sampled peak RSS (process) only; accelerator memory and energy are
  unavailable. No value is a sufficiency claim, and no hypothesis test is computed.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from fractions import Fraction
from math import ceil
from typing import Literal

from pydantic import Field

from a01.domain.base import FrozenModel
from a01.verification.execution import RunRecordV11

RESOURCE_METRICS_VERSION = "A01-RESOURCE-METRICS-1.0"
QUANTILE_CONVENTION = "NEAREST_RANK: Q(q) = x_(ceil(q*n)), exact; median = Q(1/2), p95 = Q(95/100)"
OUTCOMES = (
    "COMPLETED", "CONTEXT_CAPACITY_EXCEEDED", "MODEL_UNAVAILABLE", "UNSUPPORTED_BACKEND",
    "LOADING_FAILURE", "TIMEOUT", "OUT_OF_MEMORY", "BACKEND_EXECUTION_ERROR", "INTERRUPTED",
    "NOT_INVOKED_SHORT_CIRCUIT",
)  # fmt: skip
PARSE_FAILURES = ("EMPTY_RESPONSE", "MALFORMED_JSON", "SCHEMA_INVALID")
MEDIAN = Fraction(1, 2)
P95 = Fraction(95, 100)

ResourceStatus = Literal[
    "DEFINED",
    "UNDEFINED_NO_VALUES",
    "UNDEFINED_ZERO_DENOMINATOR",
    "NOT_APPLICABLE_POLICY",
    "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS",
    "UNAVAILABLE_NO_TOKENIZER",
    "NOT_APPLICABLE_DETERMINISTIC_SOLVER",
    "MIXED_TOKEN_STATUS",
    "NOT_MEASURED",
    "UNAVAILABLE_NO_SUPPORTED_METER",
    "NOT_MEASURED_NO_ACCELERATOR_BACKEND",
]


class ResourceMetric(FrozenModel):
    metric_id: str
    kind: Literal["FREQUENCY", "QUANTILES", "COUNT", "UNAVAILABLE"]
    status: ResourceStatus
    n: int = Field(ge=0)
    numerator: int | None = None
    denominator: int | None = None
    frequency: str | None = None
    median: int | None = None
    p95: int | None = None
    maximum: int | None = None
    unit: str | None = None
    note: str = ""


def nearest_rank(values: Sequence[int], q: Fraction) -> int:
    """Q(q) = x_(ceil(q*n)) on the sorted values (1-indexed). Requires n >= 1, 0 < q <= 1."""
    if not values:
        raise ValueError("nearest-rank quantile of an empty population")
    if not 0 < q <= 1:
        raise ValueError("q must be in (0, 1]")
    ordered = sorted(values)
    rank = ceil(q * len(ordered))
    return ordered[rank - 1]


def _frequency(mid: str, num: int, den: int, note: str = "") -> ResourceMetric:
    if den == 0:
        return ResourceMetric(metric_id=mid, kind="FREQUENCY", status="UNDEFINED_ZERO_DENOMINATOR",
                              n=0, numerator=num, denominator=den, note=note)  # fmt: skip
    f = Fraction(num, den)
    return ResourceMetric(
        metric_id=mid, kind="FREQUENCY", status="DEFINED", n=den, numerator=num, denominator=den,
        frequency=f"{f.numerator}/{f.denominator}", note=note,
    )  # fmt: skip


def _quantiles(
    mid: str, values: Sequence[int], unit: str, note: str, status: ResourceStatus = "DEFINED"
) -> ResourceMetric:
    if not values:
        return ResourceMetric(metric_id=mid, kind="QUANTILES", status="UNDEFINED_NO_VALUES", n=0,
                              unit=unit, note=note)  # fmt: skip
    return ResourceMetric(
        metric_id=mid, kind="QUANTILES", status=status, n=len(values),
        median=nearest_rank(values, MEDIAN), p95=nearest_rank(values, P95),
        maximum=max(values), unit=unit, note=note,
    )  # fmt: skip


def _e2e(records: Sequence[RunRecordV11], keep: Callable[[RunRecordV11], bool]) -> list[int]:
    return [r.timing.end_to_end_ns for r in records if keep(r)]


def _tokens(mid: str, counts: Sequence[tuple[int | None, str]], note: str) -> ResourceMetric:
    statuses = {s for _, s in counts}
    if not counts:
        return _quantiles(mid, [], "tokens", note)
    if len(statuses) > 1:
        return ResourceMetric(metric_id=mid, kind="QUANTILES", status="MIXED_TOKEN_STATUS",
                              n=len(counts), unit="tokens",
                              note=f"{note}; statuses {sorted(statuses)}")  # fmt: skip
    (status,) = statuses
    values = [v for v, _ in counts if v is not None]
    if status in ("MEASURED_MODEL_TOKENIZER", "BACKEND_REPORTED"):
        return _quantiles(mid, values, "tokens", note)
    if status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS":
        return _quantiles(mid, values, "ARTIFICIAL mock units (not model tokens)", note,
                          status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")  # fmt: skip
    mapped: ResourceStatus = (
        "NOT_APPLICABLE_DETERMINISTIC_SOLVER"
        if status in ("NOT_APPLICABLE_DETERMINISTIC_SOLVER", "NOT_APPLICABLE_NO_PROMPT")
        else "UNAVAILABLE_NO_TOKENIZER"
    )
    return ResourceMetric(metric_id=mid, kind="QUANTILES", status=mapped, n=len(counts),
                          unit="tokens", note=f"{note}; token status {status}")  # fmt: skip


def compute(records: Sequence[RunRecordV11]) -> tuple[ResourceMetric, ...]:
    """The A01-RESOURCE-METRICS-1.0 register for ONE configuration's attempts."""
    n = len(records)
    out: list[ResourceMetric] = [
        ResourceMetric(
            metric_id="RES00",
            kind="COUNT",
            status="DEFINED",
            n=n,
            note="attempts (one per request; no retries)",
        ),
    ]
    outcome = [r.execution.outcome.value for r in records]
    for o in OUTCOMES:
        out.append(_frequency(f"RES01.{o}", outcome.count(o), n, "attempt outcome per request"))
    failed = sum(1 for o in outcome if o not in ("COMPLETED", "NOT_INVOKED_SHORT_CIRCUIT"))
    out.append(_frequency("RES02", failed, n, "execution failure (any typed outcome) per request"))
    parse = [r.parse_result.status.value for r in records]
    for p in PARSE_FAILURES:
        out.append(_frequency(f"RES03.{p}", parse.count(p), n, "completed but unusable text"))
    sc = [r for r in records if r.execution.short_circuit.evaluated]
    if sc and len(sc) != n:
        raise ValueError("one configuration uses one invocation policy")
    if sc:
        hits = sum(1 for r in sc if r.execution.short_circuit.established)
        out.append(_frequency("RES04", hits, n, "short-circuit (solver not invoked) per request"))
    else:
        out.append(
            ResourceMetric(
                metric_id="RES04",
                kind="FREQUENCY",
                status="NOT_APPLICABLE_POLICY",
                n=n,
                note="FORCED_SOLVER: short-circuit never evaluated",
            )
        )
    attributed = [r.delivery_attribution for r in records]
    for a in ("SOLVER_PROPOSAL_VERIFIED", "EXTERNAL_SHORT_CIRCUIT_VERIFIED", "VERIFIER_FALLBACK"):
        out.append(_frequency(f"RES05.{a}", attributed.count(a), n, "delivery attribution"))

    populations: tuple[tuple[str, Callable[[RunRecordV11], bool], str], ...] = (
        ("RES10", lambda r: True, "ALL attempts incl. failures"),
        ("RES11", lambda r: r.execution.response_origin == "SOLVER_GENERATED",
         "completed solver responses only"),
        ("RES12", lambda r: r.execution.start_kind == "COLD", "COLD attempts (incl. loading)"),
        ("RES13", lambda r: r.execution.start_kind == "WARM", "WARM attempts"),
    )  # fmt: skip
    for mid, keep, label in populations:
        out.append(_quantiles(mid, _e2e(records, keep), "ns", f"end-to-end latency, {label}"))
    stage_names = [s.stage.value for s in records[0].timing.stages] if records else []
    for name in stage_names:
        values = [
            s.elapsed_ns
            for r in records
            for s in r.timing.stages
            if s.stage.value == name and s.status == "MEASURED" and s.elapsed_ns is not None
        ]
        out.append(_quantiles(f"RES14.{name}", values, "ns", "stage, MEASURED records only"))

    inputs = [
        (r.tokens.input_tokens.value, r.tokens.input_tokens.status)
        for r in records
        if r.tokens.input_tokens.status != "NOT_EXECUTED"
    ]
    out.append(_tokens("RES20", inputs, "input tokens of the complete formatted prompt"))
    generated = [
        (r.tokens.generated_tokens.value, r.tokens.generated_tokens.status)
        for r in records
        if r.execution.response_origin == "SOLVER_GENERATED"
    ]
    out.append(_tokens("RES21", generated, "generated tokens, completed solver responses"))
    chars = [r.tokens.output_characters for r in records if r.tokens.output_characters is not None]
    out.append(_quantiles("RES22", chars, "characters", "solver output length"))

    memory = [r.resources.memory for r in records]
    peaks = [m.sampled_peak_rss_bytes for m in memory if m.sampled_peak_rss_bytes is not None]
    if peaks:
        intervals = sorted({m.interval_ms for m in memory if m.interval_ms})
        note = f"sampled peak process RSS during the attempt; interval_ms {intervals}"
        out.append(_quantiles("RES30", peaks, "bytes", note))
    else:
        out.append(
            ResourceMetric(
                metric_id="RES30",
                kind="QUANTILES",
                status="NOT_MEASURED",
                n=n,
                unit="bytes",
                note="memory sampling disabled",
            )
        )
    increments = [
        m.sampled_peak_rss_bytes - m.baseline_rss_bytes
        for m in memory
        if m.sampled_peak_rss_bytes is not None and m.baseline_rss_bytes is not None
    ]
    note = "sampled peak RSS minus the attempt's own baseline; cold attempts include loading"
    out.append(_quantiles("RES33", increments, "bytes", note))
    out.append(ResourceMetric(metric_id="RES31", kind="UNAVAILABLE",
                              status="NOT_MEASURED_NO_ACCELERATOR_BACKEND", n=n,
                              note="accelerator / unified-memory GPU allocation"))  # fmt: skip
    energy = {r.resources.energy.status for r in records}
    if energy - {"UNAVAILABLE_NO_SUPPORTED_METER"}:
        raise ValueError("no energy meter is supported in A01-RESOURCE-METRICS-1.0")
    out.append(ResourceMetric(metric_id="RES32", kind="UNAVAILABLE",
                              status="UNAVAILABLE_NO_SUPPORTED_METER", n=n,
                              note="energy per request; null, never zero"))  # fmt: skip
    return tuple(out)
