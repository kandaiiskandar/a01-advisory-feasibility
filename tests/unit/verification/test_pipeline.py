"""Offline execution pipeline and finalized run record A01-RUN-1.0 (A007 s. 2, 5, 15, 16)."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from a01.domain.base import canonical_json
from a01.domain.case import AdvisoryCase
from a01.representations import load_config, transform
from a01.representations.base import SolverPayload
from a01.verification.binding import InvocationPolicy
from a01.verification.pipeline import PolicyNotExecutedError, execute_run
from a01.verification.proposal import ExecutionStatus, ParseStatus, RawSolverResponse
from a01.verification.records import (
    FinalizedRunRecord,
    RunRecord,
    Stage,
    finalize,
    record_content_hash,
)
from a01_testkit import ROOT
from verification_kit import c2, caution_case, raw, run, solver, text

pytestmark = pytest.mark.unit
REPR = ROOT / "configs" / "representations"


def _execute(solve: Callable[[Any], RawSolverResponse], **kw: Any) -> FinalizedRunRecord:
    return execute_run(
        run_id="RUN-P", document=canonical_json(caution_case()), delivery_contract=c2(),
        solver_identity=solver(), solve=solve, **kw,
    )  # fmt: skip


def test_raw_text_is_recorded_unchanged_alongside_the_delivery() -> None:
    weird = '  {"schema_version": "A01-PROPOSAL-1.0", "status": "ADVISE", "plan_id": "G2"}  '
    rec = _execute(lambda _: raw(weird)).record
    assert rec.raw_response.raw_text == weird
    assert rec.parse_result.proposal is not None
    assert rec.parse_result.proposal.plan_id == "G2"  # the raw violation stays visible
    assert rec.delivered.plan_id is None  # ... while nothing operational is delivered


def test_solver_exception_becomes_a_recorded_error() -> None:
    def boom(_: object) -> RawSolverResponse:
        raise RuntimeError("secret detail /path/not/recorded")

    rec = _execute(boom).record
    assert rec.raw_response.execution_status is ExecutionStatus.ERROR
    assert rec.raw_response.error_detail == "RuntimeError"
    assert rec.parse_result.status is ParseStatus.EXECUTION_FAILURE
    assert rec.delivered.status.value == "VERIFIED_FALLBACK"


def test_direct_solver_receives_only_the_public_case() -> None:
    seen: list[object] = []

    def spy(x: object) -> RawSolverResponse:
        seen.append(x)
        return raw(text(status="ABSTAIN"))

    _execute(spy)
    assert isinstance(seen[0], AdvisoryCase)
    assert seen[0] == caution_case()


@pytest.mark.parametrize("config", ["t1_v0_1.json", "t2_v0_1.json"])
def test_representation_solver_receives_only_the_payload(config: str) -> None:
    seen: list[object] = []

    def spy(x: object) -> RawSolverResponse:
        seen.append(x)
        return raw(text(status="ABSTAIN"))

    cfg = load_config(REPR / config)
    rec = _execute(spy, represent=lambda c: transform(c, c2(), cfg)).record
    assert isinstance(seen[0], SolverPayload)
    assert rec.binding.representation.kind == "TASK_REPRESENTATION"
    assert rec.binding.representation.representation_id == cfg.representation_id.value
    retained = {m.original_plan_id for m in rec.binding.representation.candidate_mapping}
    if config.startswith("t2"):
        assert retained == {"G1", "G5"}  # T2 masks to the C2 effective set
    else:
        assert retained == {f"G{i}" for i in range(1, 9)}


def test_t2_abstract_choice_is_lifted_and_verified() -> None:
    cfg = load_config(REPR / "t2_v0_1.json")

    def first(x: object) -> RawSolverResponse:
        assert isinstance(x, SolverPayload)
        assert x.structured is not None
        return raw(text(status="ADVISE", plan_id=x.structured.candidate_plans[0].plan_id))

    rec = _execute(first, represent=lambda c: transform(c, c2(), cfg)).record
    assert rec.verification.decision.value == "ACCEPTED"
    assert rec.delivered.plan_id == "G1"


@pytest.mark.parametrize("policy", [InvocationPolicy.CONTRACT_SHORT_CIRCUIT])
def test_pass4_policies_are_declared_not_executed(policy: InvocationPolicy) -> None:
    called: list[int] = []

    def solve(_: object) -> RawSolverResponse:
        called.append(1)
        return raw(text(status="ABSTAIN"))

    with pytest.raises(PolicyNotExecutedError):
        _execute(solve, invocation_policy=policy)
    assert called == []
    assert {p.value for p in InvocationPolicy} == {"FORCED_SOLVER", "CONTRACT_SHORT_CIRCUIT"}


def test_stage_timings_are_monotonic_and_not_summed() -> None:
    rec = _execute(lambda _: raw(text(status="ABSTAIN"))).record
    stages = {t.stage: t for t in rec.stage_timings}
    assert set(stages) == set(Stage)
    assert stages[Stage.REPRESENTATION].status == "NOT_EXECUTED"
    assert stages[Stage.RENDERING].status == "INCLUDED_IN_VERIFICATION"
    measured = [t.elapsed_ns for t in rec.stage_timings if t.elapsed_ns is not None]
    assert all(v >= 0 for v in measured)
    assert rec.end_to_end_wall_clock_ns is not None
    assert rec.end_to_end_wall_clock_ns >= max(measured)
    assert rec.resources.peak_memory_bytes is None
    assert rec.resources.peak_memory_status == "NOT_MEASURED_P3_6"
    assert rec.resources.token_count_status == "NOT_APPLICABLE_NO_LANGUAGE_MODEL"  # noqa: S105


def test_finalized_record_is_immutable_and_hash_checked() -> None:
    fin = _execute(lambda _: raw(text(status="ADVISE", plan_id="G1")))
    with pytest.raises(ValidationError):
        fin.record.raw_response.raw_text = "tampered"  # type: ignore[misc]
    doc = fin.model_dump(mode="json")
    doc["record"]["raw_response"]["raw_text"] = '{"tampered": true}'
    doc["record"]["raw_sha256"] = None
    with pytest.raises(ValidationError):
        FinalizedRunRecord.model_validate_json(json.dumps(doc))
    doc = fin.model_dump(mode="json")
    doc["record"]["delivered"]["template_id"] = "R-GO-DEP"
    with pytest.raises(ValidationError, match="content hash"):
        FinalizedRunRecord.model_validate_json(json.dumps(doc))


def test_content_hash_excludes_timings_only() -> None:
    a = _execute(lambda _: raw(text(status="ADVISE", plan_id="G1")))
    b = _execute(lambda _: raw(text(status="ADVISE", plan_id="G1")))
    assert a.content_hash == b.content_hash  # deterministic despite different timings
    c = _execute(lambda _: raw(text(status="ADVISE", plan_id="G5")))
    assert c.content_hash != a.content_hash


def test_run_record_rejects_a_mismatched_raw_hash() -> None:
    rec = run(caution_case(), raw(text(status="ABSTAIN"))).record
    with pytest.raises(ValidationError, match="raw_sha256"):
        RunRecord.model_validate_json(
            json.dumps({**rec.model_dump(mode="json"), "raw_sha256": "0" * 64})
        )
    assert finalize(rec).content_hash == record_content_hash(rec)


def test_run_record_round_trips_through_json() -> None:
    fin = _execute(lambda _: raw(text(status="ADVISE", plan_id="G1",
                                       reason_codes=["CONTRACT_REQUIREMENTS_MET"])))  # fmt: skip
    again = FinalizedRunRecord.model_validate_json(fin.model_dump_json())
    assert again == fin
