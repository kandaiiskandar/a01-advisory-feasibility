# Resource measurement protocol `A01-RESOURCE-1.0` (A008 §§9–11, 17)

**Code:**
- `src/a01/adapters/resources.py` (instrumentation);
- `src/a01/evaluation/resource_metrics.py` (register `A01-RESOURCE-METRICS-1.0`).

**Scope of P3.6 values:**
- Every value measured in P3.6 is a development-host (DEV_HOST) observation of deterministic or scripted software, not of a model.
- The values describe the software infrastructure only. They are not benchmark results, edge-device results or model resource requirements.

## 1. Timing

1. **Timer.** One monotonic, high-resolution timer: `time.perf_counter_ns`, recorded in every `TimingRecord`.
2. **Stages** (`StageV11`), in order:
   - PREPROCESSING, SHORT_CIRCUIT_EVALUATION;
   - REPRESENTATION, PROMPT_CONSTRUCTION, TOKENIZATION;
   - MODEL_LOADING, SOLVER, PARSING, VERIFICATION;
   - RENDERING, FALLBACK.

   Each `StageInterval` has a status:
   - `MEASURED`: start offset and elapsed time;
   - `NOT_EXECUTED`: both null;
   - `MEASURED_JOINTLY_WITH_VERIFICATION`.

   **Joint stages:** rendering and fallback construction run inside the common verifier, so they are recorded as MEASURED_JOINTLY_WITH_VERIFICATION and their time is part of VERIFICATION.
3. **No overlap.**
   - Stages are sequential.
   - The validator rejects overlapping intervals, a stage ending after the end-to-end interval, an `attributed_ns` that is not the sum of the measured stages, and `unattributed_ns ≠ end_to_end_ns − attributed_ns`.
   - `StageClock` refuses a duplicate stage and non-monotonic time.
4. **End-to-end time** is measured separately, from the attempt's first instruction to its last. It is never the sum of stages; the unattributed remainder is recorded.
5. **Cold vs warm.**
   - COLD: the adapter was not READY, so MODEL_LOADING is measured.
   - WARM: an already loaded adapter.
   - NOT_INVOKED: short-circuited.
   - RES12 and RES13 report them separately.
   - A cold attempt after a failure (timeout, OOM, interruption) reloads.
   - A failed load (MODEL_UNAVAILABLE, UNSUPPORTED_BACKEND, LOADING_FAILURE) is NOT_INVOKED, because the solver was never called. Its loading time is in RES14.MODEL_LOADING and RES10, not in RES12.
6. The content hash of a run record excludes timing and resources, so identical content gives identical hashes across runs.

## 2. Memory (CPU process level)

| Quantity | Method | Meaning and limits |
|---|---|---|
| baseline | psutil RSS just before the attempt | the process's resident set at the start |
| sampled peak | background thread, psutil RSS every `interval_ms` plus one final sample | can miss transient peaks shorter than the interval. Development runs use 5 ms; the interval is recorded per observation and in RES30's note. |
| peak increment (RES33) | sampled peak − baseline | the attempt's own increase. A lower bound. Not a model footprint. |
| process high-water mark | `getrusage(RUSAGE_SELF).ru_maxrss` before and after | PROCESS-LIFETIME peak. An increase shows the attempt raised the lifetime peak; no increase says nothing about the attempt's own peak. Normalized to bytes (macOS reports bytes, Linux KiB). |
| child processes | largest single child RSS in any sample, and the count | kept separate, never added to the parent. `measure_child_process` gives a child's own high-water mark via `os.wait4`. |
| accelerator / unified memory | not measured | `NOT_MEASURED_NO_ACCELERATOR_BACKEND`. On unified-memory hardware (Apple silicon DEV_HOST), process RSS does not capture GPU allocations. |

Rules:
- Memory quantities are never added together.
- Model-file size is never used as runtime memory (test `test_file_size_is_never_used_as_memory`).
- Load memory and per-request memory are distinguished by start kind: a COLD attempt's increment includes loading.
- A failed attempt's observation has status `PARTIAL_EXECUTION_FAILED`.

The instruments are tested on disposable non-model workloads:
- an in-process allocation the sampler must see (`test_sampler_sees_an_in_process_allocation`);
- a child process whose own high-water mark must exceed its allocation (`test_child_process_high_water_mark_is_its_own`);
- a failing child whose exit code is recorded.

## 3. Energy

- `EnergyMeter` is an optional interface (`meter_id`, `start`, `stop`).
- No supported meter is available, so `UnavailableEnergyMeter` returns `UNAVAILABLE_NO_SUPPORTED_METER` with null joules: never zero, never estimated.
- A MEASURED observation requires an exact decimal value and a named meter (validator).
- RES32 refuses any other status in this register version.

## 4. Resource metric register `A01-RESOURCE-METRICS-1.0`

Computed per configuration over all its attempts. `METRIC_REGISTER.md` §7 lists the metrics. Conventions:

- **Denominators** are all attempts, one per request. Failures, short-circuits and fallbacks stay in.
- **Frequencies** are exact `numerator/denominator`. A zero denominator is UNDEFINED_ZERO_DENOMINATOR.
- **Quantiles** use the nearest rank:
  - Q(q) = x_(⌈q·n⌉) of the ascending sample;
  - median = Q(1/2), the lower middle for even n;
  - p95 = Q(95/100);
  - the maximum is also given.

  Every reported quantile is an observed value. An empty population is UNDEFINED_NO_VALUES, never 0.
- **Token metrics** carry the token status. A mix of statuses is MIXED_TOKEN_STATUS with no value. Artificial mock counts are labelled.
- **Excluded:** no hypothesis test, confidence interval, sufficiency threshold or efficiency claim is computed.
