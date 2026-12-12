"""P3.7a-b: OS-enforced solver isolation and process-level termination (A009 s.5-7).

These tests execute REAL sandboxed worker processes. If the platform mechanism is unavailable
they are skipped with the reason UNAVAILABLE: an unavailable isolation check is never a pass.
"""

from __future__ import annotations

import json
from pathlib import Path

import psutil
import pytest

from a01.adapters.base import ExecutionOutcome, InferenceConfig, InputKind, LifecycleState
from a01.adapters.solvers import B0SolverAdapter
from a01.domain.base import canonical_json
from a01.experiments.isolation import (
    DENIAL_PROBES,
    MAX_OUTPUT_BYTES,
    POSITIVE_PROBES,
    SANDBOX_EXEC,
    audit_isolation,
)
from a01.experiments.worker_adapter import isolated_adapter
from a01.verification.b0_adapter import parse_b0_response
from a01.verification.execution import execute_attempt
from a01_testkit import ROOT
from verification_kit import c2, caution_case, utility_case_json

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not SANDBOX_EXEC.exists(), reason="UNAVAILABLE: sandbox-exec not found"),
]
B0_INF = InferenceConfig(config_id="B0-DET", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                         timeout_seconds=30)  # fmt: skip
SHORT = InferenceConfig(config_id="SHORT", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                        timeout_seconds=1.0)  # fmt: skip
DIRECT = InputKind.ORIGINAL_CASE_DIRECT


def _docs() -> list[str]:
    fixtures = sorted((ROOT / "tests" / "fixtures" / "p3_6").glob("case_*.json"))
    return [canonical_json(caution_case()), json.dumps(utility_case_json()),
            *(p.read_text(encoding="utf-8") for p in fixtures)]  # fmt: skip


@pytest.fixture(scope="module")
def audit():  # type: ignore[no-untyped-def]
    return audit_isolation(ROOT)


def test_every_prohibited_access_is_denied_inside_the_sandbox(audit) -> None:  # type: ignore[no-untyped-def]
    assert set(audit.denial) == set(DENIAL_PROBES)
    assert {k: v for k, v in audit.denial.items() if v != "DENIED"} == {}


def test_positive_controls_read_approved_input_and_write_own_output(audit) -> None:  # type: ignore[no-untyped-def]
    assert audit.positive == dict.fromkeys(POSITIVE_PROBES, "ALLOWED")
    assert audit.passed is True


def test_misconfigured_isolation_is_detected_negative_control() -> None:
    bad = audit_isolation(ROOT, extra_read=[str(ROOT)])
    assert bad.passed is False
    leaked = {k for k, v in bad.denial.items() if v == "ALLOWED"}
    assert {"read_repository", "read_protected_reference", "read_administrative_metadata"} <= leaked


def test_isolated_b0_is_identical_to_in_process_b0_through_the_pipeline() -> None:
    contract = c2()
    iso = isolated_adapter("b0", "B0-ISOLATED", contract)
    ref = B0SolverAdapter(contract)
    try:
        for i, doc in enumerate(_docs()):
            kw = {"document": doc, "delivery_contract": contract, "inference": B0_INF,
                      "parse": parse_b0_response}  # fmt: skip
            a = execute_attempt(run_id=f"ISO:{i}", adapter=iso, **kw).record  # type: ignore[arg-type]
            b = execute_attempt(run_id=f"ISO:{i}", adapter=ref, **kw).record  # type: ignore[arg-type]
            assert a.execution.outcome is ExecutionOutcome.COMPLETED
            assert a.raw_response.raw_text == b.raw_response.raw_text
            # bindings differ only in the solver identity (isolated vs in-process adapter)
            assert a.verification.decision == b.verification.decision
            assert a.verification.rejection_codes == b.verification.rejection_codes
            assert a.delivered.model_dump(exclude={"binding_sha256"}) == b.delivered.model_dump(
                exclude={"binding_sha256"}
            )
        assert all(r.exit_status == "EXITED" and r.exit_code == 0 for r in iso.reports)
        assert all(r.worker_hwm_bytes and r.worker_hwm_bytes > 0 for r in iso.reports)
    finally:
        iso.close()
    assert iso.stage is None


def _group_alive(pids: set[int]) -> set[int]:
    return {p for p in pids if psutil.pid_exists(p)
            and psutil.Process(p).status() != psutil.STATUS_ZOMBIE}  # fmt: skip


def test_non_cooperative_worker_and_descendants_are_terminated() -> None:
    contract = c2()
    nc = isolated_adapter("fixture:noncooperative", "NONCOOP", input_kind=DIRECT)
    good = isolated_adapter("b0", "B0-AFTER", contract)
    doc = canonical_json(caution_case())
    try:
        for i in range(2):
            rec = execute_attempt(run_id=f"NC:{i}", document=doc, delivery_contract=contract,
                                  adapter=nc, inference=SHORT).record  # fmt: skip
            assert rec.execution.outcome is ExecutionOutcome.TIMEOUT
            assert rec.execution.start_kind == "COLD"  # failed worker never reused
            assert rec.execution.lifecycle_after is LifecycleState.FAILED
            assert rec.delivered.origin == "VERIFIER_FALLBACK"
        for r in nc.reports:
            assert r.exit_status == "KILLED_BY_ORCHESTRATOR"
            assert r.signal_sequence == ["SIGTERM", "SIGKILL"]  # SIGTERM was ignored
            assert r.descendants_observed >= 1
            assert r.survivors_after_termination == 0
            assert r.termination_ns is not None
            assert r.cleanup_ns is not None
        after = execute_attempt(run_id="AFTER", document=doc, delivery_contract=contract,
                                adapter=good, inference=B0_INF,
                                parse=parse_b0_response).record  # fmt: skip
        assert after.execution.outcome is ExecutionOutcome.COMPLETED
    finally:
        nc.close()
        good.close()
    stray = [p for p in psutil.process_iter(["cmdline"])
             if any(c.endswith("worker_main.py") for c in (p.info["cmdline"] or []))]  # fmt: skip
    assert _group_alive({p.pid for p in stray}) == set()


@pytest.mark.parametrize(
    ("solver", "outcome", "partial"),
    [
        ("fixture:partial_then_crash", ExecutionOutcome.BACKEND_EXECUTION_ERROR,
         '{"schema_version": "A01-PROPOSAL-1.0", "sta'),
        ("fixture:out_of_memory", ExecutionOutcome.OUT_OF_MEMORY, None),
        ("fixture:flood", ExecutionOutcome.INTERRUPTED, None),
        ("fixture:unknown", ExecutionOutcome.UNSUPPORTED_BACKEND, None),
    ],
)  # fmt: skip
def test_worker_failures_are_typed_with_partial_output(
    solver: str, outcome: ExecutionOutcome, partial: str | None
) -> None:
    contract = c2()
    ad = isolated_adapter(solver, "FAIL", input_kind=DIRECT)
    try:
        rec = execute_attempt(run_id="F:0", document=canonical_json(caution_case()),
                              delivery_contract=contract, adapter=ad,
                              inference=B0_INF).record  # fmt: skip
    finally:
        ad.close()
    assert rec.execution.outcome is outcome
    assert (rec.execution.attempts, rec.execution.retries) == (1, 0)
    if partial is not None:
        assert rec.raw_response.raw_text == partial
    if solver == "fixture:flood":
        report = ad.reports[-1]
        assert report.output_truncated
        assert report.exit_status == "OUTPUT_LIMIT"
        assert len((rec.raw_response.raw_text or "").encode()) <= MAX_OUTPUT_BYTES
    assert rec.delivered.origin == "VERIFIER_FALLBACK"


def test_attempt_directories_are_removed_and_never_shared() -> None:
    contract = c2()
    ad = isolated_adapter("b0", "B0-CLEAN", contract)
    try:
        for i in range(2):
            execute_attempt(run_id=f"C:{i}", document=canonical_json(caution_case()),
                            delivery_contract=contract, adapter=ad, inference=B0_INF,
                            parse=parse_b0_response)  # fmt: skip
        assert ad.stage is not None
        assert sorted(p.name for p in Path(ad.stage.root).iterdir()) == ["code"]
    finally:
        ad.close()


def test_descendant_that_left_the_process_group_is_killed_individually() -> None:
    contract = c2()
    ad = isolated_adapter("fixture:noncooperative_escape", "ESCAPE", input_kind=DIRECT)
    try:
        rec = execute_attempt(run_id="ESC:0", document=canonical_json(caution_case()),
                              delivery_contract=contract, adapter=ad,
                              inference=SHORT).record  # fmt: skip
    finally:
        ad.close()
    assert rec.execution.outcome is ExecutionOutcome.TIMEOUT
    report = ad.reports[-1]
    assert report.descendants_observed >= 1
    assert report.survivors_after_termination == 0
    stray = [p for p in psutil.process_iter(["cmdline"])
             if any(c.endswith("worker_main.py") for c in (p.info["cmdline"] or []))]  # fmt: skip
    assert _group_alive({p.pid for p in stray}) == set()
