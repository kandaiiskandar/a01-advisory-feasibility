# Hardware profile specification `A01-HARDWARE-1.0` (A008 §12)

**Code:** `src/a01/adapters/hardware.py`.
**Schema:** `schemas/hardware_profile.schema.json`.

## 1. Three distinct profiles

| Profile | Status in P3.6 | Purpose |
|---|---|---|
| `DEV_HOST` | OBSERVED_ON_HOST | the machine on which development runs execute. Its measurements describe the infrastructure only. |
| `BENCHMARK_HOST` | DECLARED_UNSPECIFIED_PASS_4 (every value null) | the machine for measured experiments. To be fixed in Pass 4. |
| `TARGET_EDGE_PROFILE` | DECLARED_UNSPECIFIED_PASS_4 (every value null) | the intended low-resource deployment class. To be fixed in Pass 4. |

- The development host is not assumed to represent either of the other two. No result measured on DEV_HOST is a benchmark or edge result.
- Only DEV_HOST may be observed in P3.6 (validator). A declared profile with any value is rejected.

## 2. Fields

| Field | DEV_HOST source |
|---|---|
| `observed_at` | UTC time of observation |
| `os_name`, `os_release`, `os_version`, `machine` | `platform.system/release/mac_ver or version/machine` |
| `cpu_brand`, `cpu_brand_method` | `sysctl -n machdep.cpu.brand_string` (Darwin) or `/proc/cpuinfo` model name (Linux). The method is recorded; null if it is unavailable. |
| `physical_cores`, `logical_cores`, `ram_bytes` | psutil |
| `accelerator`, `accelerator_status` | null, `NOT_PROBED_NO_ACCELERATOR_BACKEND` (no accelerator backend is installed) |
| `python_version`, `python_implementation`, `runtime_packages` | platform and package metadata (pydantic, psutil) |
| `notes` | "development host only…". On Apple silicon, also a note that RSS does not capture GPU allocations in unified memory. |

**Privacy.**
- No host name, user name, path, serial number or network identifier is collected.
- A test compares the serialized profile against the actual host name, user name and home path.

## 3. Observed DEV_HOST (P3.6 development runs)

| Field | Value |
|---|---|
| OS | Darwin, release 25.2.0, version 26.2 |
| Machine | arm64 |
| CPU | Apple M3 Pro, 11 physical and 11 logical cores |
| RAM | 38 654 705 664 bytes |
| Python | CPython 3.12.16 |
| Packages | pydantic 2.14.4, psutil 7.2.2 |

The verification log `docs/reports/p3_6_verification/15_execution_development.log` records the profile at run time.
