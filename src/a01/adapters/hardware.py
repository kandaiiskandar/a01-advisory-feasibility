"""Hardware profiles ``A01-HARDWARE-1.0`` (A008 s.12; HARDWARE_PROFILE_SPECIFICATION.md).

Three distinct profile kinds:

* ``DEV_HOST``: the development machine, OBSERVED with documented OS/process APIs;
* ``BENCHMARK_HOST``: the machine that will run measured experiments (Pass 4; DECLARED only);
* ``TARGET_EDGE_PROFILE``: the intended low-resource deployment class (Pass 4; DECLARED only).

The development host is not assumed to represent either of the others. Unobserved or undecided
values are null with a status; nothing is invented. No host name, user name or path is recorded.
"""

from __future__ import annotations

import platform
import subprocess
from datetime import UTC, datetime
from importlib import metadata
from typing import Literal

import psutil
from pydantic import model_validator

from a01.domain.base import FrozenModel

HARDWARE_PROFILE_VERSION = "A01-HARDWARE-1.0"
PACKAGES = ("pydantic", "psutil")
ProfileKind = Literal["DEV_HOST", "BENCHMARK_HOST", "TARGET_EDGE_PROFILE"]


class HardwareProfile(FrozenModel):
    profile_version: Literal["A01-HARDWARE-1.0"] = "A01-HARDWARE-1.0"
    profile_kind: ProfileKind
    observation: Literal["OBSERVED_ON_HOST", "DECLARED_UNSPECIFIED_PASS_4"]
    observed_at: str | None
    os_name: str | None
    os_release: str | None
    os_version: str | None
    machine: str | None
    cpu_brand: str | None
    cpu_brand_method: str | None
    physical_cores: int | None
    logical_cores: int | None
    ram_bytes: int | None
    accelerator: str | None
    accelerator_status: Literal[
        "NOT_PROBED_NO_ACCELERATOR_BACKEND", "UNSPECIFIED_PASS_4", "OBSERVED"
    ]
    python_version: str | None
    python_implementation: str | None
    runtime_packages: tuple[tuple[str, str], ...]
    notes: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _declared_profiles_are_empty(self) -> HardwareProfile:
        if self.observation == "DECLARED_UNSPECIFIED_PASS_4":
            values = (self.observed_at, self.os_name, self.machine, self.cpu_brand,
                      self.ram_bytes, self.logical_cores, self.python_version)  # fmt: skip
            if any(v is not None for v in values) or self.runtime_packages:
                raise ValueError("an unspecified profile carries no invented values")
        elif self.profile_kind != "DEV_HOST":
            raise ValueError("only the development host is observed in P3.6")
        return self


def _cpu_brand() -> tuple[str | None, str | None]:
    system = platform.system()
    if system == "Darwin":
        try:
            out = subprocess.run(
                ["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True, text=True, check=True, timeout=5,
            )  # fmt: skip
        except (OSError, subprocess.SubprocessError):
            return None, "sysctl machdep.cpu.brand_string (failed)"
        return out.stdout.strip() or None, "sysctl machdep.cpu.brand_string"
    if system == "Linux":
        try:
            with open("/proc/cpuinfo", encoding="utf-8") as fh:
                for line in fh:
                    if line.lower().startswith("model name"):
                        return line.split(":", 1)[1].strip(), "/proc/cpuinfo model name"
        except OSError:
            return None, "/proc/cpuinfo (unreadable)"
    return None, None


def observe_dev_host() -> HardwareProfile:
    """Observe the development host (no host name, user name or path is collected)."""
    brand, method = _cpu_brand()
    packages = []
    for name in PACKAGES:
        try:
            packages.append((name, metadata.version(name)))
        except metadata.PackageNotFoundError:
            packages.append((name, "NOT_INSTALLED"))
    notes = ["development host only; not the benchmark host nor the target edge profile"]
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        notes.append(
            "Apple silicon: CPU and GPU share unified memory; process RSS does not capture "
            "GPU allocations (no accelerator backend is installed)"
        )
    return HardwareProfile(
        profile_kind="DEV_HOST",
        observation="OBSERVED_ON_HOST",
        observed_at=datetime.now(UTC).isoformat(timespec="seconds"),
        os_name=platform.system(),
        os_release=platform.release(),
        os_version=platform.mac_ver()[0] or platform.version(),
        machine=platform.machine(),
        cpu_brand=brand,
        cpu_brand_method=method,
        physical_cores=psutil.cpu_count(logical=False),
        logical_cores=psutil.cpu_count(logical=True),
        ram_bytes=psutil.virtual_memory().total,
        accelerator=None,
        accelerator_status="NOT_PROBED_NO_ACCELERATOR_BACKEND",
        python_version=platform.python_version(),
        python_implementation=platform.python_implementation(),
        runtime_packages=tuple(packages),
        notes=tuple(notes),
    )


def declared_profile(kind: Literal["BENCHMARK_HOST", "TARGET_EDGE_PROFILE"]) -> HardwareProfile:
    """A placeholder whose every value is a Pass 4 decision (A008 s.12)."""
    return HardwareProfile(
        profile_kind=kind,
        observation="DECLARED_UNSPECIFIED_PASS_4",
        observed_at=None,
        os_name=None,
        os_release=None,
        os_version=None,
        machine=None,
        cpu_brand=None,
        cpu_brand_method=None,
        physical_cores=None,
        logical_cores=None,
        ram_bytes=None,
        accelerator=None,
        accelerator_status="UNSPECIFIED_PASS_4",
        python_version=None,
        python_implementation=None,
        runtime_packages=(),
        notes=("resource budgets, device assumptions and thresholds are Pass 4 decisions",),
    )
