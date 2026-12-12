"""Resource instrumentation ``A01-RESOURCE-1.0`` (A008 s.9-11; RESOURCE_MEASUREMENT_PROTOCOL.md).

Timing
  One monotonic high-resolution timer (``time.perf_counter_ns``). An attempt is a sequence of
  NON-OVERLAPPING stage intervals recorded by :class:`StageClock`; each interval stores its
  offset from the attempt start, so overlap and ordering are checkable. End-to-end wall-clock
  time is measured separately (first to last instruction of the attempt) and is never the sum
  of stages; the unattributed remainder is recorded. Stages measured jointly are labelled
  (rendering and fallback construction happen inside verification).

Memory (process level, CPU)
  * baseline: resident set size (RSS) of this process just before the attempt;
  * sampled peak: maximum RSS over samples taken every ``interval_ms`` by a background thread
    (psutil). Sampling can miss transient peaks shorter than the interval;
  * high-water mark: ``getrusage(RUSAGE_SELF).ru_maxrss`` before and after; it is a process-
    LIFETIME peak, not a per-request peak (an increase shows the attempt raised the lifetime
    peak; no increase shows nothing about the attempt's own peak);
  * child processes: the largest single child RSS seen in any sample, kept separate. A child's
    own high-water mark is available from :func:`measure_child_process` (``os.wait4``);
  * accelerator / unified memory: not measured (no accelerator backend; on unified-memory
    hardware process RSS does not capture accelerator allocations).
  No two memory quantities are ever added; model-file size is never used as runtime memory.

Energy
  Optional :class:`EnergyMeter` interface. No supported meter is available, so every
  observation is UNAVAILABLE with a null value: never zero, never an estimate.
"""

from __future__ import annotations

import os
import resource
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from enum import StrEnum
from typing import Literal, Protocol

import psutil
from pydantic import Field, model_validator

from a01.domain.base import FrozenModel

RESOURCE_VERSION = "A01-RESOURCE-1.0"
TIMER = "time.perf_counter_ns (monotonic)"
Timer = Callable[[], int]


class StageV11(StrEnum):
    PREPROCESSING = "PREPROCESSING"
    SHORT_CIRCUIT_EVALUATION = "SHORT_CIRCUIT_EVALUATION"
    REPRESENTATION = "REPRESENTATION"
    PROMPT_CONSTRUCTION = "PROMPT_CONSTRUCTION"
    TOKENIZATION = "TOKENIZATION"
    MODEL_LOADING = "MODEL_LOADING"
    SOLVER = "SOLVER"
    PARSING = "PARSING"
    VERIFICATION = "VERIFICATION"
    RENDERING = "RENDERING"
    FALLBACK = "FALLBACK"


StageStatus = Literal["MEASURED", "NOT_EXECUTED", "MEASURED_JOINTLY_WITH_VERIFICATION"]


class StageInterval(FrozenModel):
    stage: StageV11
    status: StageStatus
    start_offset_ns: int | None = Field(default=None, ge=0)
    elapsed_ns: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _values_iff_measured(self) -> StageInterval:
        values = (self.elapsed_ns, self.start_offset_ns)
        if self.status == "MEASURED" and None in values:
            raise ValueError("a measured stage records its offset and elapsed time")
        if self.status != "MEASURED" and values != (None, None):
            raise ValueError("an unmeasured stage records no time")
        return self


class TimingRecord(FrozenModel):
    timer: Literal["time.perf_counter_ns (monotonic)"] = "time.perf_counter_ns (monotonic)"
    stages: tuple[StageInterval, ...]
    end_to_end_ns: int = Field(ge=0)
    attributed_ns: int = Field(ge=0, description="Sum of NON-overlapping measured stages.")
    unattributed_ns: int = Field(ge=0, description="End-to-end minus attributed time.")

    @model_validator(mode="after")
    def _non_overlapping(self) -> TimingRecord:
        measured = [s for s in self.stages if s.status == "MEASURED"]
        end = 0
        for s in measured:
            if s.start_offset_ns is None or s.elapsed_ns is None:
                raise ValueError("a measured stage records its offset and elapsed time")
            if s.start_offset_ns < end:
                raise ValueError(f"stage {s.stage.value} overlaps the previous stage")
            end = s.start_offset_ns + s.elapsed_ns
        if end > self.end_to_end_ns:
            raise ValueError("a stage ends after the end-to-end interval")
        if self.attributed_ns != sum(s.elapsed_ns or 0 for s in measured):
            raise ValueError("attributed_ns is the sum of the measured stages")
        if self.unattributed_ns != self.end_to_end_ns - self.attributed_ns:
            raise ValueError("unattributed_ns = end_to_end_ns - attributed_ns")
        return self


class StageClock:
    """Sequential, non-overlapping stage intervals on one monotonic timer."""

    def __init__(self, timer: Timer = time.perf_counter_ns) -> None:
        self._timer = timer
        self._t0 = timer()
        self._last_end = self._t0
        self._stages: dict[StageV11, StageInterval] = {}

    @contextmanager
    def stage(self, stage: StageV11) -> Iterator[None]:
        if stage in self._stages:
            raise ValueError(f"stage {stage.value} recorded twice")
        start = self._timer()
        if start < self._last_end:
            raise ValueError("non-monotonic timer or overlapping stage")
        try:
            yield
        finally:
            end = self._timer()
            self._stages[stage] = StageInterval(
                stage=stage,
                status="MEASURED",
                start_offset_ns=start - self._t0,
                elapsed_ns=end - start,
            )
            self._last_end = end

    def skip(self, stage: StageV11, status: StageStatus = "NOT_EXECUTED") -> None:
        if status == "MEASURED":
            raise ValueError("a skipped stage is not measured")
        if stage in self._stages:
            raise ValueError(f"stage {stage.value} recorded twice")
        self._stages[stage] = StageInterval(stage=stage, status=status)

    @property
    def recorded(self) -> frozenset[StageV11]:
        return frozenset(self._stages)

    def finish(self) -> TimingRecord:
        e2e = self._timer() - self._t0
        for stage in StageV11:
            if stage not in self._stages:
                self._stages[stage] = StageInterval(stage=stage, status="NOT_EXECUTED")
        ordered = tuple(self._stages[s] for s in StageV11)
        attributed = sum(s.elapsed_ns or 0 for s in ordered)
        return TimingRecord(
            stages=ordered,
            end_to_end_ns=e2e,
            attributed_ns=attributed,
            unattributed_ns=e2e - attributed,
        )


# ------------------------------------------------------------------------ memory ----
def _maxrss_bytes(who: int = resource.RUSAGE_SELF) -> int:
    """ru_maxrss in bytes (macOS reports bytes; Linux reports KiB)."""
    value = resource.getrusage(who).ru_maxrss
    return value if sys.platform == "darwin" else value * 1024


MemoryStatus = Literal["MEASURED", "NOT_MEASURED", "PARTIAL_EXECUTION_FAILED"]


class MemoryObservation(FrozenModel):
    method: Literal["psutil RSS sampling + getrusage ru_maxrss"] = (
        "psutil RSS sampling + getrusage ru_maxrss"
    )
    status: MemoryStatus
    interval_ms: int | None = None
    samples: int = 0
    baseline_rss_bytes: int | None = None
    sampled_peak_rss_bytes: int | None = None
    process_hwm_before_bytes: int | None = None
    process_hwm_after_bytes: int | None = None
    hwm_scope: Literal["PROCESS_LIFETIME"] = "PROCESS_LIFETIME"
    child_processes_observed: int = 0
    largest_child_rss_bytes: int | None = None
    accelerator_memory_bytes: None = None
    accelerator_status: Literal["NOT_MEASURED_NO_ACCELERATOR_BACKEND"] = (
        "NOT_MEASURED_NO_ACCELERATOR_BACKEND"
    )
    caveats: tuple[str, ...] = (
        "sampled peaks can miss transients shorter than the interval",
        "ru_maxrss is a process-lifetime high-water mark, not a per-request peak",
        "process RSS does not include accelerator or unified-memory GPU allocations",
        "values are never summed across processes or kinds",
    )


def not_measured_memory() -> MemoryObservation:
    return MemoryObservation(status="NOT_MEASURED")


class MemorySampler:
    """Background RSS sampling of this process (and its children) during an attempt."""

    def __init__(self, interval_ms: int = 5) -> None:
        if interval_ms <= 0:
            raise ValueError("the sampling interval must be positive")
        self.interval_ms = interval_ms
        self._proc = psutil.Process()
        self._stop = threading.Event()
        self._peak = 0
        self._child_peak: int | None = None
        self._children: set[int] = set()
        self._samples = 0
        self._thread: threading.Thread | None = None
        self._baseline: int | None = None
        self._hwm_before: int | None = None

    def _sample(self) -> None:
        self._peak = max(self._peak, self._proc.memory_info().rss)
        for child in self._proc.children(recursive=True):
            try:
                rss = child.memory_info().rss
            except psutil.Error:
                continue
            self._children.add(child.pid)
            self._child_peak = rss if self._child_peak is None else max(self._child_peak, rss)
        self._samples += 1

    def _run(self) -> None:
        while not self._stop.is_set():
            self._sample()
            self._stop.wait(self.interval_ms / 1000)

    def start(self) -> None:
        self._baseline = self._proc.memory_info().rss
        self._hwm_before = _maxrss_bytes()
        self._peak = self._baseline
        self._thread = threading.Thread(target=self._run, name="a01-memory-sampler", daemon=True)
        self._thread.start()

    def stop(self, status: MemoryStatus = "MEASURED") -> MemoryObservation:
        if self._thread is None:
            raise RuntimeError("the sampler was not started")
        self._stop.set()
        self._thread.join()
        self._sample()  # final sample after the measured work
        return MemoryObservation(
            status=status,
            interval_ms=self.interval_ms,
            samples=self._samples,
            baseline_rss_bytes=self._baseline,
            sampled_peak_rss_bytes=self._peak,
            process_hwm_before_bytes=self._hwm_before,
            process_hwm_after_bytes=_maxrss_bytes(),
            child_processes_observed=len(self._children),
            largest_child_rss_bytes=self._child_peak,
        )


class ChildMemoryObservation(FrozenModel):
    method: Literal["os.wait4 ru_maxrss of the child + psutil RSS sampling"] = (
        "os.wait4 ru_maxrss of the child + psutil RSS sampling"
    )
    exit_code: int
    child_hwm_bytes: int = Field(ge=0, description="The child's own lifetime high-water mark.")
    sampled_peak_rss_bytes: int | None
    samples: int
    interval_ms: int
    wall_clock_ns: int


def measure_child_process(
    argv: Sequence[str], interval_ms: int = 2, timeout_s: float = 60.0
) -> ChildMemoryObservation:
    """Run a disposable workload in a child process and measure its memory exactly once.

    ``os.wait4`` returns the child's own resource usage, so its ``ru_maxrss`` is the child's
    lifetime high-water mark (independent of this process and of other children).
    """
    start = time.perf_counter_ns()
    proc = subprocess.Popen(list(argv))  # noqa: S603 - fixed argv from trusted callers
    sampler = psutil.Process(proc.pid)
    peak: int | None = None
    samples = 0
    deadline = time.monotonic() + timeout_s
    while True:
        # Non-blocking wait4: reaps the child exactly once and returns ITS OWN rusage.
        pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
        if pid != 0:
            break
        try:
            rss = sampler.memory_info().rss
            peak = rss if peak is None else max(peak, rss)
            samples += 1
        except psutil.Error:
            pass  # exited between wait4 and the sample; wait4 reaps it next
        if time.monotonic() > deadline:
            proc.kill()
            pid, status, usage = os.wait4(proc.pid, 0)
            break
        time.sleep(interval_ms / 1000)
    proc.returncode = os.waitstatus_to_exitcode(status)  # reaped here, not by Popen
    maxrss = usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024
    return ChildMemoryObservation(
        exit_code=proc.returncode,
        child_hwm_bytes=maxrss,
        sampled_peak_rss_bytes=peak,
        samples=samples,
        interval_ms=interval_ms,
        wall_clock_ns=time.perf_counter_ns() - start,
    )


# ------------------------------------------------------------------------ energy ----
EnergyStatus = Literal["MEASURED", "UNAVAILABLE_NO_SUPPORTED_METER"]


class EnergyObservation(FrozenModel):
    status: EnergyStatus
    joules: str | None = Field(default=None, description="Exact decimal string when measured.")
    meter: str | None = None

    @model_validator(mode="after")
    def _value_iff_measured(self) -> EnergyObservation:
        if self.status == "MEASURED" and (self.joules is None or self.meter is None):
            raise ValueError("measured energy names its meter and value")
        if self.status != "MEASURED" and (self.joules is not None or self.meter is not None):
            raise ValueError("unavailable energy is null, never zero or an estimate")
        return self


class EnergyMeter(Protocol):
    @property
    def meter_id(self) -> str: ...

    def start(self) -> None: ...

    def stop(self) -> EnergyObservation: ...


class UnavailableEnergyMeter:
    """The only meter available in P3.6: reports UNAVAILABLE (null), never zero or estimates."""

    meter_id = "NONE"

    def start(self) -> None:
        return None

    def stop(self) -> EnergyObservation:
        return EnergyObservation(status="UNAVAILABLE_NO_SUPPORTED_METER")
