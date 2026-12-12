"""A01-RESOURCE-1.0, A01-HARDWARE-1.0, A01-MODEL-MANIFEST-1.0 (A008 s.6, s.9-12).

Memory tests use DISPOSABLE NON-MODEL workloads (byte buffers), never a model. Thresholds
below are deliberately loose lower bounds derived from the buffer sizes, not tuned to output.
"""

from __future__ import annotations

import getpass
import json
import os
import socket
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from a01.adapters.hardware import declared_profile, observe_dev_host
from a01.adapters.models import (
    BANDS,
    ModelManifest,
    ModelRegister,
    load_model_register,
    selected_manifests,
)
from a01.adapters.resources import (
    EnergyObservation,
    MemorySampler,
    StageClock,
    StageInterval,
    StageV11,
    TimingRecord,
    UnavailableEnergyMeter,
    measure_child_process,
)
from a01_testkit import ROOT

pytestmark = pytest.mark.unit
MiB = 1024 * 1024
REGISTER = ROOT / "configs" / "models" / "model_register_v0_1.json"


def _fake_timer(ticks: list[int]) -> Iterator[int]:
    yield from ticks


# ------------------------------------------------------------------------ timing ----
def test_stage_clock_records_sequential_stages_and_separate_end_to_end() -> None:
    # t0=0; PREPROCESSING 10..25; SOLVER 30..80; finish at 100 (hand-chosen ticks)
    ticks = iter([0, 10, 25, 30, 80, 100])
    clock = StageClock(timer=lambda: next(ticks))
    with clock.stage(StageV11.PREPROCESSING):
        pass
    with clock.stage(StageV11.SOLVER):
        pass
    clock.skip(StageV11.RENDERING, "MEASURED_JOINTLY_WITH_VERIFICATION")
    rec = clock.finish()
    got = {s.stage: s for s in rec.stages}
    pre = got[StageV11.PREPROCESSING]
    assert (pre.start_offset_ns, pre.elapsed_ns) == (10, 15)
    assert (got[StageV11.SOLVER].start_offset_ns, got[StageV11.SOLVER].elapsed_ns) == (30, 50)
    assert got[StageV11.RENDERING].status == "MEASURED_JOINTLY_WITH_VERIFICATION"
    assert got[StageV11.TOKENIZATION].status == "NOT_EXECUTED"
    assert (rec.end_to_end_ns, rec.attributed_ns, rec.unattributed_ns) == (100, 65, 35)
    assert len(rec.stages) == len(StageV11)


def test_stage_clock_refuses_duplicates_and_non_monotonic_time() -> None:
    clock = StageClock()
    with clock.stage(StageV11.PARSING):
        pass
    with pytest.raises(ValueError, match="twice"), clock.stage(StageV11.PARSING):
        pass
    ticks = iter([100, 200, 300, 50, 60])
    back = StageClock(timer=lambda: next(ticks))
    with back.stage(StageV11.PREPROCESSING):
        pass
    with pytest.raises(ValueError, match="non-monotonic"), back.stage(StageV11.SOLVER):
        pass


def test_timing_record_rejects_overlap_and_inconsistent_sums() -> None:
    a = StageInterval(stage=StageV11.PREPROCESSING, status="MEASURED", start_offset_ns=0,
                      elapsed_ns=50)  # fmt: skip
    b = StageInterval(stage=StageV11.SOLVER, status="MEASURED", start_offset_ns=40,
                      elapsed_ns=10)  # fmt: skip
    with pytest.raises(ValidationError, match="overlaps"):
        TimingRecord(stages=(a, b), end_to_end_ns=100, attributed_ns=60, unattributed_ns=40)
    c = b.model_copy(update={"start_offset_ns": 50})
    TimingRecord(stages=(a, c), end_to_end_ns=100, attributed_ns=60, unattributed_ns=40)
    with pytest.raises(ValidationError):  # end-to-end is not the sum of stages
        TimingRecord(stages=(a, c), end_to_end_ns=100, attributed_ns=100, unattributed_ns=0)
    with pytest.raises(ValidationError):
        TimingRecord(stages=(a, c), end_to_end_ns=55, attributed_ns=60, unattributed_ns=0)
    with pytest.raises(ValidationError):
        StageInterval(stage=StageV11.SOLVER, status="NOT_EXECUTED", elapsed_ns=3)


# ------------------------------------------------------------------------ memory ----
def test_sampler_sees_an_in_process_allocation() -> None:
    sampler = MemorySampler(interval_ms=1)
    sampler.start()
    buf = bytearray(96 * MiB)
    for i in range(0, len(buf), 4096):  # touch every page so it is resident
        buf[i] = 1
    import time

    time.sleep(0.05)
    obs = sampler.stop()
    del buf
    assert obs.status == "MEASURED"
    assert obs.samples >= 2
    assert obs.interval_ms == 1
    assert obs.baseline_rss_bytes is not None
    assert obs.sampled_peak_rss_bytes is not None
    assert obs.sampled_peak_rss_bytes - obs.baseline_rss_bytes >= 64 * MiB
    assert obs.process_hwm_after_bytes is not None
    assert obs.process_hwm_before_bytes is not None
    assert obs.process_hwm_after_bytes >= obs.process_hwm_before_bytes
    assert obs.hwm_scope == "PROCESS_LIFETIME"
    assert obs.accelerator_memory_bytes is None
    assert obs.accelerator_status == "NOT_MEASURED_NO_ACCELERATOR_BACKEND"


def test_sampler_rejects_bad_use() -> None:
    with pytest.raises(ValueError, match="interval must be positive"):
        MemorySampler(interval_ms=0)
    with pytest.raises(RuntimeError):
        MemorySampler().stop()


def test_child_process_high_water_mark_is_its_own() -> None:
    code = (
        "import time\nb = bytearray(160 * 1024 * 1024)\n"
        "for i in range(0, len(b), 4096): b[i] = 1\ntime.sleep(0.2)\n"
    )
    obs = measure_child_process([sys.executable, "-I", "-c", code], interval_ms=2)
    assert obs.exit_code == 0
    assert obs.child_hwm_bytes >= 128 * MiB  # its own ru_maxrss covers the 160 MiB buffer
    assert obs.samples >= 1
    assert obs.sampled_peak_rss_bytes is not None
    assert obs.sampled_peak_rss_bytes <= obs.child_hwm_bytes + 16 * MiB
    small = measure_child_process([sys.executable, "-I", "-c", "pass"], interval_ms=2)
    assert small.child_hwm_bytes < obs.child_hwm_bytes  # not the parent's or the other child's


def test_child_process_failure_exit_code_is_recorded() -> None:
    obs = measure_child_process([sys.executable, "-I", "-c", "raise SystemExit(3)"])
    assert obs.exit_code == 3


def test_file_size_is_never_used_as_memory(tmp_path: Path) -> None:
    src = (ROOT / "src" / "a01" / "adapters" / "resources.py").read_text(encoding="utf-8")
    assert "st_size" not in src
    assert "getsize" not in src


# ------------------------------------------------------------------------ energy ----
def test_energy_is_unavailable_never_zero() -> None:
    meter = UnavailableEnergyMeter()
    meter.start()
    obs = meter.stop()
    assert (obs.status, obs.joules, obs.meter) == ("UNAVAILABLE_NO_SUPPORTED_METER", None, None)
    with pytest.raises(ValidationError):
        EnergyObservation(status="UNAVAILABLE_NO_SUPPORTED_METER", joules="0")
    with pytest.raises(ValidationError):
        EnergyObservation(status="MEASURED", joules="1.5")  # unnamed meter


# ---------------------------------------------------------------------- hardware ----
def test_dev_host_is_observed_without_identifying_data() -> None:
    profile = observe_dev_host()
    assert profile.profile_kind == "DEV_HOST"
    assert profile.observation == "OBSERVED_ON_HOST"
    assert profile.os_name
    assert profile.machine
    assert profile.python_version
    assert profile.logical_cores
    assert profile.ram_bytes
    assert profile.ram_bytes > 0
    assert profile.accelerator is None
    text = profile.model_dump_json()
    for secret in {socket.gethostname(), getpass.getuser(), str(Path.home())} - {""}:
        assert secret not in text
    assert "pydantic" in dict(profile.runtime_packages)


@pytest.mark.parametrize("kind", ["BENCHMARK_HOST", "TARGET_EDGE_PROFILE"])
def test_declared_profiles_invent_nothing(kind: str) -> None:
    profile = declared_profile(kind)  # type: ignore[arg-type]
    assert profile.observation == "DECLARED_UNSPECIFIED_PASS_4"
    assert profile.ram_bytes is None
    assert profile.cpu_brand is None
    assert not profile.runtime_packages
    with pytest.raises(ValidationError):
        profile.model_copy(update={"ram_bytes": 8 * 1024**3}).model_validate(
            {**profile.model_dump(), "ram_bytes": 8 * 1024**3}
        )
    with pytest.raises(ValidationError):  # only DEV_HOST is observed in P3.6
        observe_dev_host().model_validate({**observe_dev_host().model_dump(), "profile_kind": kind})


# ---------------------------------------------------------------- model register ----
def test_register_lists_the_provisional_bands_and_selects_nothing() -> None:
    reg = load_model_register(REGISTER)
    assert tuple(b.band for b in reg.bands) == BANDS == ("B0", "M-MOCK", "M1", "M2", "M3", "M4")
    assert selected_manifests(reg) == ()
    for entry in reg.bands:
        assert entry.capability_status == "NOT_A_VALIDATED_CAPABILITY_LEVEL"
        if entry.manifest is not None:
            m = entry.manifest
            assert m.selection_status == "NOT_SELECTED_PASS_4"
            assert m.model_id is None
            assert m.files == ()
            assert m.context_capacity_tokens is None
    assert {b.band for b in reg.bands if b.manifest is not None} == {"M1", "M2", "M3", "M4"}


def test_register_file_contains_no_invented_model_identity() -> None:
    doc = json.loads(REGISTER.read_text(encoding="utf-8"))
    text = json.dumps(doc).lower()
    for vendor_hint in ("huggingface", "gguf", "safetensors", "qwen", "llama", "phi", "gemma"):
        assert vendor_hint not in text


def test_unselected_manifest_with_values_is_rejected() -> None:
    with pytest.raises(ValidationError):
        ModelManifest(manifest_id="X", band="M1", selection_status="NOT_SELECTED_PASS_4",
                      model_id="invented/model")  # fmt: skip


def _selected(**kw: object) -> dict[str, object]:
    doc: dict[str, object] = {
        "manifest_id": "X", "band": "M2", "selection_status": "SELECTED",
        "model_id": "ARTIFICIAL-TEST-ID", "revision": "r", "parameter_count": 1,
        "parameter_count_definition": "test", "weight_format": "test", "quantization": "none",
        "tokenizer_id": "t", "tokenizer_revision": "r", "chat_template_source": "t",
        "backend": "b", "backend_version": "1", "context_capacity_tokens": 10,
        "files": [{"path": "w.bin", "sha256": "0" * 64, "size_bytes": 1}],
        "license": "test", "provenance": "test", "frozen_weights": True,
    }  # fmt: skip
    doc.update(kw)
    return doc


def _j(**kw: object) -> str:
    return json.dumps(_selected(**kw))


def test_selected_manifest_requires_every_field() -> None:
    """Validation of the schema only: ARTIFICIAL values, not a model."""
    ModelManifest.model_validate_json(_j())
    for field in ("model_id", "revision", "tokenizer_id", "context_capacity_tokens", "license"):
        with pytest.raises(ValidationError):
            ModelManifest.model_validate_json(_j(**{field: None}))
    with pytest.raises(ValidationError):
        ModelManifest.model_validate_json(_j(files=[]))
    with pytest.raises(ValidationError):
        ModelManifest.model_validate_json(_j(frozen_weights=False))
    with pytest.raises(ValidationError):
        ModelManifest.model_validate_json(
            _j(files=[{"path": "w", "sha256": "xyz", "size_bytes": 1}])
        )


def test_register_band_order_and_manifest_placement_are_enforced() -> None:
    doc = json.loads(REGISTER.read_text(encoding="utf-8"))
    swapped = {**doc, "bands": [doc["bands"][1], doc["bands"][0], *doc["bands"][2:]]}
    with pytest.raises(ValidationError):
        ModelRegister.model_validate_json(json.dumps(swapped))
    bad = json.loads(json.dumps(doc))
    bad["bands"][0]["manifest"] = bad["bands"][2]["manifest"]
    with pytest.raises(ValidationError):
        ModelRegister.model_validate_json(json.dumps(bad))
    assert os.environ.get("A01_ALLOW_MODEL_DOWNLOAD") is None
