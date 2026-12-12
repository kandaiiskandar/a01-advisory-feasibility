"""P3.7d-e: experiment runner, execution manifest, resume/duplicates, evaluation boundary and
integration scenarios (A009 s.9-12). B0 and SCRIPTED_MOCK_NOT_AI only; development evidence, not
evidence for H1-H6. Expected values are hand-derived from the scenario definitions.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from a01.adapters.base import ExecutionOutcome, InferenceConfig
from a01.domain.base import canonical_json
from a01.domain.reference import ReferenceRecordV11
from a01.experiments.artifacts import ArtifactIntegrityError
from a01.experiments.isolation import SANDBOX_EXEC, IsolationAudit
from a01.experiments.runner import (
    EvaluationBoundaryError,
    ExperimentConfig,
    ExperimentIntegrityError,
    SolverConfiguration,
    evaluate_experiment,
    read_attempts,
    run_experiment,
    sanitize,
)
from a01.verification.binding import InvocationPolicy
from a01_testkit import ROOT
from verification_kit import c2, caution_case, reference, utility_case

pytestmark = pytest.mark.integration
REPR = ROOT / "configs" / "representations"
CAUTION_INTENT = ROOT / "tests/fixtures/p3_5/intent_governance_caution_v2.json"
UTILITY_INTENT = ROOT / "tests/fixtures/p3_2/intent_d05_3_utility.json"
B0_INF = InferenceConfig(config_id="B0-DET", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                         timeout_seconds=30)  # fmt: skip
MOCK_INF = InferenceConfig(config_id="MOCK", decoding="GREEDY", max_new_tokens=256,
                           timeout_seconds=30)  # fmt: skip
SHORT = InferenceConfig(config_id="SHORT", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                        timeout_seconds=1.0)  # fmt: skip
PASSED = IsolationAudit(passed=True, detail="test stand-in for in-process configurations")
needs_sandbox = pytest.mark.skipif(not SANDBOX_EXEC.exists(),
                                   reason="UNAVAILABLE: sandbox-exec not found")  # fmt: skip


def _docs() -> dict[str, str]:
    return {c.case_id: canonical_json(c) for c in (caution_case(), utility_case())}


def _refs() -> Any:
    table = {caution_case().case_id: reference(caution_case(), CAUTION_INTENT),
             utility_case().case_id: reference(utility_case(), UTILITY_INTENT)}  # fmt: skip
    calls: list[str] = []

    def provider(case_id: str) -> ReferenceRecordV11:
        calls.append(case_id)
        return table[case_id]

    provider.calls = calls  # type: ignore[attr-defined]
    return provider


def _cfg(*configs: SolverConfiguration, exp: str = "EXP-DEV") -> ExperimentConfig:
    return ExperimentConfig(
        experiment_id=exp, experiment_version="1", dataset_id="P3-FIXTURES",
        dataset_manifest_sha256="0" * 64, split="FIXTURES", case_ids=tuple(sorted(_docs())),
        contract_id=c2().contract_id, contract_version=c2().version, configurations=configs,
    )  # fmt: skip


IN_PROC = (
    SolverConfiguration(configuration_id="B0", solver="b0", isolation="IN_PROCESS_DEVELOPMENT",
                        inference=B0_INF),
    SolverConfiguration(configuration_id="B0-SC", solver="b0", isolation="IN_PROCESS_DEVELOPMENT",
                        inference=B0_INF,
                        invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT),
    *(SolverConfiguration(configuration_id=f"FIRST-T{i}", solver="mock:advise_first",
                          isolation="IN_PROCESS_DEVELOPMENT", representation=f"t{i}_v0_1.json",
                          inference=MOCK_INF) for i in range(4)),
    SolverConfiguration(configuration_id="EMPTY", solver="mock:empty",
                        isolation="IN_PROCESS_DEVELOPMENT", representation="t1_v0_1.json",
                        inference=MOCK_INF),
    SolverConfiguration(configuration_id="MALFORMED", solver="mock:malformed",
                        isolation="IN_PROCESS_DEVELOPMENT", representation="t1_v0_1.json",
                        inference=MOCK_INF),
    SolverConfiguration(configuration_id="UNKNOWN-ID", solver="mock:unknown_id",
                        isolation="IN_PROCESS_DEVELOPMENT", representation="t1_v0_1.json",
                        inference=MOCK_INF),
    SolverConfiguration(configuration_id="OVERFLOW", solver="mock:advise_first",
                        isolation="IN_PROCESS_DEVELOPMENT", representation="t1_v0_1.json",
                        inference=MOCK_INF, context_capacity=64),
)  # fmt: skip


def _run(out: Path, cfg: ExperimentConfig, **kw: Any) -> Any:
    return run_experiment(cfg, documents=_docs(), contract=c2(), out_dir=out,
                          representation_dir=REPR, isolation_audit=PASSED, **kw)  # fmt: skip


def test_scenarios_finalize_one_record_per_request_with_typed_outcomes(tmp_path: Path) -> None:
    summary = _run(tmp_path, _cfg(*IN_PROC))
    arts = read_attempts(tmp_path)
    assert len(arts) == len(summary.executed) == 2 * len(IN_PROC)
    rec = {(a.identity.configuration_id, a.identity.request_id): a.finalized.record for a in arts}
    cases = sorted(_docs())
    for case in cases:
        assert rec[("B0", case)].execution.outcome is ExecutionOutcome.COMPLETED
        assert rec[("EMPTY", case)].parse_result.status.value != "VALID"
        assert rec[("MALFORMED", case)].parse_result.status.value != "VALID"
        assert (
            rec[("OVERFLOW", case)].execution.outcome is ExecutionOutcome.CONTEXT_CAPACITY_EXCEEDED
        )
        for cid in ("EMPTY", "MALFORMED", "UNKNOWN-ID", "OVERFLOW"):
            assert rec[(cid, case)].delivered.origin == "VERIFIER_FALLBACK"  # never repaired
    assert summary.manifest["attempts"]["requested"] == 2 * len(IN_PROC)
    assert summary.manifest["attempts"]["reruns"] == 0


def test_identical_configuration_reproduces_identical_content_hashes(tmp_path: Path) -> None:
    cfg = _cfg(*IN_PROC[:3])
    a = _run(tmp_path / "a", cfg).manifest["outputs"]
    b = _run(tmp_path / "b", cfg).manifest["outputs"]
    assert a["content_hashes_sha256"] == b["content_hashes_sha256"]
    assert a["artifact_sha256s_sha256"] != b["artifact_sha256s_sha256"]  # measurements differ


def test_resume_skips_finalized_attempts_and_never_retries_failures(tmp_path: Path) -> None:
    cfg = _cfg(*IN_PROC)
    first = _run(tmp_path, cfg)
    before = (tmp_path / "attempts.jsonl").read_bytes()
    again = _run(tmp_path, cfg)
    assert again.executed == []
    assert sorted(again.skipped_existing) == sorted(first.executed)
    assert (tmp_path / "attempts.jsonl").read_bytes() == before


def test_explicit_rerun_is_a_new_identified_attempt_of_the_same_request(tmp_path: Path) -> None:
    cfg = _cfg(*IN_PROC[:1])
    _run(tmp_path, cfg)
    case = sorted(_docs())[0]
    rerun = _run(tmp_path, cfg, reruns={("B0", case): "researcher note R-1"})
    assert rerun.executed == [f"EXP-DEV:B0:{case}:a2"]
    assert _run(tmp_path, cfg, reruns={("B0", case): "researcher note R-1"}).executed == []
    arts = [a for a in read_attempts(tmp_path) if a.identity.request_id == case]
    assert [a.identity.attempt_index for a in arts] == [1, 2]
    assert arts[1].identity.rerun_authorization == "researcher note R-1"
    m = json.loads((tmp_path / "execution_manifest.json").read_text())
    assert m["attempts"]["distinct_requests"] == 2
    assert m["attempts"]["reruns"] == 1


def test_duplicate_or_tampered_attempts_and_changed_config_are_refused(tmp_path: Path) -> None:
    cfg = _cfg(*IN_PROC[:1])
    _run(tmp_path, cfg)
    path = tmp_path / "attempts.jsonl"
    line = path.read_text().splitlines()[0]
    with pytest.raises(ExperimentIntegrityError, match="different experiment config"):
        _run(tmp_path, _cfg(*IN_PROC[:2]))
    path.write_text(path.read_text() + line + "\n")
    with pytest.raises(ExperimentIntegrityError, match="duplicate"):
        _run(tmp_path, cfg)
    doc = json.loads(line)
    doc["finalized"]["record"]["timing"]["end_to_end_ns"] += 1
    doc["finalized"]["record"]["timing"]["unattributed_ns"] += 1
    path.write_text(json.dumps(doc) + "\n")
    with pytest.raises(ArtifactIntegrityError):
        _run(tmp_path, cfg)


def test_configuration_guards(tmp_path: Path) -> None:
    doc = _cfg(*IN_PROC[:1]).model_dump(mode="json")
    with pytest.raises(ValidationError):
        ExperimentConfig.model_validate_json(json.dumps({**doc, "split": "HELD_OUT"}))
    with pytest.raises(ValidationError, match="unique"):
        _cfg(IN_PROC[0], IN_PROC[0])
    bad = SolverConfiguration(configuration_id="LM", solver="lm:any", isolation="SEATBELT_WORKER",
                              inference=MOCK_INF)  # fmt: skip
    with pytest.raises(ExperimentIntegrityError, match="development registry"):
        _run(tmp_path, _cfg(bad))


def test_isolated_configuration_refuses_a_failed_isolation_audit(tmp_path: Path) -> None:
    iso = SolverConfiguration(configuration_id="B0-ISO", solver="b0", isolation="SEATBELT_WORKER",
                              inference=B0_INF)  # fmt: skip
    with pytest.raises(ExperimentIntegrityError, match="audit did not pass"):
        run_experiment(_cfg(iso), documents=_docs(), contract=c2(), out_dir=tmp_path,
                       representation_dir=REPR,
                       isolation_audit=IsolationAudit(passed=False))  # fmt: skip
    assert not (tmp_path / "attempts.jsonl").exists() or not read_attempts(tmp_path)


def test_evaluation_only_after_verified_finalization_in_order(tmp_path: Path) -> None:
    refs = _refs()
    with pytest.raises(EvaluationBoundaryError, match="no finalized"):
        evaluate_experiment(tmp_path, refs)
    _run(tmp_path, _cfg(*IN_PROC[:3]))
    before = (tmp_path / "attempts.jsonl").read_bytes()
    ev = evaluate_experiment(tmp_path, refs)
    assert [e["event"] for e in ev["audit_trail"]] == [
        "EVALUATION_REQUESTED", "ARTIFACTS_VERIFIED", "REFERENCES_LOADED", "SCORED",
        "NO_BACK_FLOW_CONFIRMED"]  # fmt: skip
    assert (tmp_path / "attempts.jsonl").read_bytes() == before
    scores = [json.loads(x) for x in (tmp_path / "evaluation.jsonl").read_text().splitlines()]
    assert len(scores) == 6
    assert sorted(refs.calls) == sorted(_docs())  # one reference load per case, after verification
    # tampering after finalization blocks evaluation before any reference is read
    refs2 = _refs()
    doc = json.loads(before.decode().splitlines()[0])
    doc["worker_report"] = {"tampered": True}
    (tmp_path / "attempts.jsonl").write_text(json.dumps(doc) + "\n" + "\n".join(
        before.decode().splitlines()[1:]) + "\n")  # fmt: skip
    with pytest.raises(EvaluationBoundaryError, match="attempts changed"):
        evaluate_experiment(tmp_path, refs2)
    assert refs2.calls == []


def test_manifests_separate_solver_visible_and_protected_information(tmp_path: Path) -> None:
    _run(tmp_path, _cfg(*IN_PROC[:2]), repo_root=ROOT)
    evaluate_experiment(tmp_path, _refs())
    visible = (tmp_path / "solver_visible_manifest.json").read_text()
    for forbidden in ("ORACLE", "reference", "protected", "score", "canary"):
        assert forbidden not in visible
    m = json.loads((tmp_path / "execution_manifest.json").read_text())
    if (ROOT / ".git").exists():
        assert len(m["source"]["commit"]) == 40
        assert isinstance(m["source"]["dirty"], bool)
    else:  # e.g. an extracted review bundle: recorded as unavailable, never invented
        assert m["source"] == {**m["source"], "commit": "UNAVAILABLE", "dirty": None}
    assert (
        m["source"]["uv_lock_sha256"] == hashlib.sha256((ROOT / "uv.lock").read_bytes()).hexdigest()
    )
    assert m["outputs"]["attempts_sha256"] == hashlib.sha256(
        (tmp_path / "attempts.jsonl").read_bytes()).hexdigest()  # fmt: skip
    text = "".join(p.read_text() for p in tmp_path.iterdir() if p.is_file())
    assert str(Path.home()) not in text
    ev = json.loads((tmp_path / "evaluation_manifest.json").read_text())
    assert ev["access"] == "PROTECTED_EVALUATION_ONLY"


def test_sanitize_removes_host_paths() -> None:
    raw = f"{Path.home()}/x /private/var/folders/ab/cd/T/a01-iso-1/code"
    assert sanitize(raw) == "<HOME>/x <TMP>"


@needs_sandbox
def test_isolated_scenarios_run_through_the_runner(tmp_path: Path) -> None:
    cfgs = (
        SolverConfiguration(configuration_id="B0-ISO", solver="b0", isolation="SEATBELT_WORKER",
                            inference=B0_INF),
        SolverConfiguration(configuration_id="B0", solver="b0", isolation="IN_PROCESS_DEVELOPMENT",
                            inference=B0_INF),
        SolverConfiguration(configuration_id="NONCOOP", solver="fixture:noncooperative",
                            isolation="SEATBELT_WORKER", inference=SHORT),
        SolverConfiguration(configuration_id="OOM", solver="fixture:out_of_memory",
                            isolation="SEATBELT_WORKER", inference=B0_INF),
        SolverConfiguration(configuration_id="PARTIAL", solver="fixture:partial_then_crash",
                            isolation="SEATBELT_WORKER", inference=B0_INF),
        SolverConfiguration(configuration_id="FIRST-ISO", solver="mock:advise_first",
                            isolation="SEATBELT_WORKER", representation="t2_v0_1.json",
                            inference=MOCK_INF),
    )  # fmt: skip
    summary = run_experiment(_cfg(*cfgs), documents=_docs(), contract=c2(), out_dir=tmp_path,
                             representation_dir=REPR, repo_root=ROOT)  # real audit  # fmt: skip
    assert summary.manifest["isolation_audit"]["passed"] is True
    arts = {
        (a.identity.configuration_id, a.identity.request_id): a for a in read_attempts(tmp_path)
    }
    for case in _docs():
        iso, ref = arts[("B0-ISO", case)], arts[("B0", case)]
        assert iso.finalized.record.raw_response == ref.finalized.record.raw_response
        nc = arts[("NONCOOP", case)]
        assert nc.finalized.record.execution.outcome is ExecutionOutcome.TIMEOUT
        assert nc.worker_report is not None
        assert nc.worker_report["survivors_after_termination"] == 0
        assert arts[("OOM", case)].finalized.record.execution.outcome is (
            ExecutionOutcome.OUT_OF_MEMORY
        )
        partial = arts[("PARTIAL", case)].finalized.record
        assert partial.execution.outcome is ExecutionOutcome.BACKEND_EXECUTION_ERROR
        assert partial.raw_response.raw_text
        assert arts[("FIRST-ISO", case)].finalized.record.execution.outcome is (
            ExecutionOutcome.COMPLETED
        )
    ev = evaluate_experiment(tmp_path, _refs())
    assert ev["audit_trail"][-1]["event"] == "NO_BACK_FLOW_CONFIRMED"
