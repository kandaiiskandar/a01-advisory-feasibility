"""A01-EXECUTION-1.0 / A01-RUN-1.1 orchestration with B0 and scripted mocks (A008 s.5-16).

Mocks are SCRIPTED_MOCK_NOT_AI. Expected values are derived by hand from the fixtures, the
contract and the A006 s.1 response table, never copied from this code's output.
"""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

import build_smoke_dataset as build
from a01.adapters.base import ExecutionOutcome, InferenceConfig, InputKind, LifecycleState
from a01.adapters.prompting import MockPlainTemplate, format_prompt
from a01.adapters.solvers import (
    B0SolverAdapter,
    MockFailure,
    ScriptedMockAdapter,
    advise_first,
    constant,
)
from a01.adapters.tokenization import ArtificialMockTokenizer
from a01.baselines.b0 import run_b0
from a01.domain.base import canonical_json
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import GovernancePolicyId
from a01.representations import load_config, transform
from a01.representations.base import RepresentationResult
from a01.verification.b0_adapter import b0_raw_response, parse_b0_response
from a01.verification.binding import InvocationPolicy, SolverIdentity
from a01.verification.execution import (
    SHORT_CIRCUIT_CONDITIONS,
    FinalizedRunRecordV11,
    RunRecordV11,
    execute_attempt,
    record_content_hash_v11,
)
from a01.verification.pipeline import execute_run
from a01_testkit import ROOT
from verification_kit import c2

pytestmark = pytest.mark.integration
REPR = ROOT / "configs" / "representations"
CAUTION = ROOT / "tests" / "fixtures" / "p3_1_r1" / "case_governance_caution_v2.json"
UTILITY = ROOT / "tests" / "fixtures" / "p3_2" / "case_d05_3_utility.json"
CAPACITY = 100_000  # ARTIFICIAL declaration for mock runs; not a model's capacity
B0_INF = InferenceConfig(
    config_id="B0-DET", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER", timeout_seconds=30
)
BUDGET = 256
MOCK_INF = InferenceConfig(config_id="MOCK-GREEDY", decoding="GREEDY", timeout_seconds=30,
                           max_new_tokens=BUDGET)  # fmt: skip


def _doc(path: Path) -> str:
    return canonical_json(AdvisoryCase.model_validate_json(path.read_text(encoding="utf-8")))


def _represent(
    name: str, contract: SyntheticContractSpec
) -> Callable[[AdvisoryCase], RepresentationResult]:
    config = load_config(REPR / name)
    return lambda case: transform(case, contract, config)


def _mock_attempt(
    adapter: ScriptedMockAdapter,
    document: str,
    *,
    rep: str = "t1_v0_1.json",
    capacity: int | None = CAPACITY,
    inference: InferenceConfig = MOCK_INF,
    policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER,
    **kw: Any,
) -> RunRecordV11:
    contract = c2()
    return execute_attempt(
        run_id=f"{adapter.identity.adapter_id}:r",
        document=document,
        delivery_contract=contract,
        adapter=adapter,
        inference=inference,
        invocation_policy=policy,
        represent=_represent(rep, contract),
        template=MockPlainTemplate(),
        tokenizer=ArtificialMockTokenizer(),
        context_capacity=capacity,
        capacity_source="ARTIFICIAL_MOCK_DECLARATION" if capacity is not None else None,
        **kw,
    ).record


@pytest.fixture(scope="module")
def smoke_docs(tmp_path_factory: pytest.TempPathFactory) -> list[str]:
    root = tmp_path_factory.mktemp("smoke_exec")
    build.build(root, git_identity=("0" * 40, False))
    path = root / "data/synthetic/smoke_v1/cases.jsonl"
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line]


# --------------------------------------------------------------- B0 regression ----
def _case(x: object) -> AdvisoryCase:
    assert isinstance(x, AdvisoryCase)  # B0 reads the original case
    return x


def _p35_b0(document: str, contract: SyntheticContractSpec) -> Any:
    ident = SolverIdentity(
        solver_id="B0", solver_version="A01-B0-0.2.0", config_id="B0-C2", config_version="1.0.0",
        configured_policy=GovernancePolicyId.C2, solver_kind="DETERMINISTIC_BASELINE",
    )  # fmt: skip
    return execute_run(
        run_id="B0:r", document=document, delivery_contract=contract, solver_identity=ident,
        solve=lambda x: b0_raw_response(run_b0(_case(x), contract)), parse=parse_b0_response,
    ).record  # fmt: skip


def test_b0_through_the_adapter_matches_the_p3_5_pipeline(smoke_docs: list[str]) -> None:
    """Same raw text, parse, verification (identical binding) and delivery for every case."""
    contract = c2()
    adapter = B0SolverAdapter(contract)
    docs = [*smoke_docs, _doc(CAUTION), _doc(UTILITY)]
    for i, document in enumerate(docs):
        new = execute_attempt(
            run_id="B0:r", document=document, delivery_contract=contract, adapter=adapter,
            inference=B0_INF, parse=parse_b0_response,
        ).record  # fmt: skip
        old = _p35_b0(document, contract)
        assert new.binding == old.binding
        assert new.raw_response == old.raw_response
        assert new.parse_result == old.parse_result
        assert new.verification == old.verification
        assert new.delivered == old.delivered
        assert new.execution.start_kind == ("COLD" if i == 0 else "WARM")
        assert new.execution.generation_index == i + 1
    assert (adapter.load_calls, adapter.generate_calls) == (1, len(docs))


def test_b0_oracle_intent_is_not_an_adapter() -> None:
    src = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "src/a01/adapters").glob("*.py"))
    assert "oracle" not in src.lower().replace("b0-oracle-intent is evaluation-only", "")


# ----------------------------------------------------------- prompt mocks T0-T3 ----
@pytest.mark.parametrize("rep", ["t0_v0_1.json", "t1_v0_1.json", "t2_v0_1.json", "t3_v0_1.json"])
def test_prompt_mock_records_the_exact_prompt_and_artificial_tokens(rep: str) -> None:
    contract = c2()
    case = AdvisoryCase.model_validate_json(_doc(CAUTION))
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    rec = _mock_attempt(m, _doc(CAUTION), rep=rep)
    payload = _represent(rep, contract)(case).payload
    assert payload is not None
    assert rec.prompt == format_prompt(payload, MockPlainTemplate())
    assert rec.execution.outcome is ExecutionOutcome.COMPLETED
    assert rec.parse_result.status.value == "PARSED"
    # hand-derived: the first plan visible in every caution payload is G1 (in C(e) under C2)
    assert rec.parse_result.proposal is not None
    assert rec.parse_result.proposal.plan_id == "G1"
    assert rec.tokens.input_tokens.status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    assert rec.tokens.input_tokens.value == len(rec.prompt.text.split())
    assert rec.tokens.generated_tokens.status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    assert rec.tokens.context.status == "WITHIN_CAPACITY"
    assert rec.binding.representation.kind == "TASK_REPRESENTATION"
    assert rec.delivery_attribution == "SOLVER_PROPOSAL_VERIFIED"
    assert rec.resources.energy.status == "UNAVAILABLE_NO_SUPPORTED_METER"


def test_without_a_tokenizer_tokens_and_context_are_undetermined() -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    contract = c2()
    rec = execute_attempt(
        run_id="m:r", document=_doc(CAUTION), delivery_contract=contract, adapter=m,
        inference=MOCK_INF, represent=_represent("t1_v0_1.json", contract),
        template=MockPlainTemplate(),
    ).record  # fmt: skip
    assert (rec.tokens.input_tokens.value, rec.tokens.input_tokens.status) == (
        None, "UNAVAILABLE_NO_TOKENIZER",
    )  # fmt: skip
    assert rec.tokens.context.status == "UNDETERMINED_NO_TOKENIZER"
    assert rec.execution.outcome is ExecutionOutcome.COMPLETED


# --------------------------------------------------------------- failure taxonomy ----
@pytest.mark.parametrize(
    ("failure", "outcome", "partial", "after"),
    [
        (MockFailure.MODEL_UNAVAILABLE, ExecutionOutcome.MODEL_UNAVAILABLE, None, "FAILED"),
        (MockFailure.UNSUPPORTED_BACKEND, ExecutionOutcome.UNSUPPORTED_BACKEND, None, "FAILED"),
        (MockFailure.LOADING_FAILURE, ExecutionOutcome.LOADING_FAILURE, None, "FAILED"),
        (MockFailure.OUT_OF_MEMORY, ExecutionOutcome.OUT_OF_MEMORY, None, "FAILED"),
        (MockFailure.BACKEND_EXECUTION_ERROR, ExecutionOutcome.BACKEND_EXECUTION_ERROR, None,
         "READY"),
        (MockFailure.INTERRUPTED, ExecutionOutcome.INTERRUPTED, '{"schema_version": "A01-PRO',
         "FAILED"),
        (MockFailure.BACKEND_CONTEXT_OVERFLOW, ExecutionOutcome.CONTEXT_CAPACITY_EXCEEDED, None,
         "READY"),
    ],
)  # fmt: skip
def test_failures_are_typed_recorded_once_and_fall_back(
    failure: MockFailure, outcome: ExecutionOutcome, partial: str | None, after: str
) -> None:
    m = ScriptedMockAdapter("MOCK-FAIL", advise_first, failure=failure)
    rec = _mock_attempt(m, _doc(CAUTION))
    ex = rec.execution
    assert ex.outcome is outcome
    assert (ex.attempts, ex.retries) == (1, 0)
    assert m.load_calls == 1
    assert m.generate_calls <= 1
    assert ex.response_origin == "NO_RESPONSE_EXECUTION_FAILURE"
    assert ex.lifecycle_after.value == after
    assert rec.raw_response.execution_status.value == "ERROR"
    assert rec.raw_response.raw_text == partial  # partial text kept; absent text stays null
    assert rec.raw_response.error_detail is not None
    assert rec.raw_response.error_detail.startswith(outcome.value)
    assert rec.parse_result.status.value == "EXECUTION_FAILURE"
    assert rec.delivered.origin == "VERIFIER_FALLBACK"
    assert rec.delivery_attribution == "VERIFIER_FALLBACK"
    assert rec.tokens.output_characters is None


def test_load_failure_means_the_solver_was_not_invoked() -> None:
    m = ScriptedMockAdapter("MOCK-FAIL", advise_first, failure=MockFailure.LOADING_FAILURE)
    rec = _mock_attempt(m, _doc(CAUTION))
    assert m.generate_calls == 0
    assert (rec.execution.start_kind, rec.execution.generation_index) == ("NOT_INVOKED", None)
    stages = {s.stage.value: s.status for s in rec.timing.stages}
    assert (stages["MODEL_LOADING"], stages["SOLVER"]) == ("MEASURED", "NOT_EXECUTED")
    assert rec.tokens.generated_tokens.status == "NOT_EXECUTED"


@pytest.mark.parametrize(
    ("text", "status"), [("", "EMPTY_RESPONSE"), ("Suggested: go now.", "MALFORMED_JSON")]
)
def test_empty_and_malformed_text_are_completed_executions(text: str, status: str) -> None:
    m = ScriptedMockAdapter("MOCK-TEXT", constant(text))
    rec = _mock_attempt(m, _doc(CAUTION))
    assert rec.execution.outcome is ExecutionOutcome.COMPLETED
    assert rec.execution.response_origin == "SOLVER_GENERATED"
    assert rec.raw_response.raw_text == text  # recorded unmodified, no repair
    assert rec.parse_result.status.value == status
    assert rec.delivered.origin == "VERIFIER_FALLBACK"
    assert rec.tokens.output_characters == len(text)


def test_timeout_discards_late_output_and_forces_a_cold_reload() -> None:
    m = ScriptedMockAdapter("MOCK-SLOW", advise_first, failure=MockFailure.SLOW, slow_seconds=5)
    inf = MOCK_INF.model_copy(update={"timeout_seconds": 0.2})
    rec = _mock_attempt(
        m, _doc(CAUTION), inference=InferenceConfig.model_validate(inf.model_dump())
    )
    assert rec.execution.outcome is ExecutionOutcome.TIMEOUT
    assert rec.raw_response.execution_status.value == "TIMEOUT"
    assert rec.raw_response.raw_text is None
    assert rec.execution.lifecycle_after is LifecycleState.FAILED
    solver = next(s for s in rec.timing.stages if s.stage.value == "SOLVER")
    assert solver.elapsed_ns is not None
    assert solver.elapsed_ns >= 150_000_000
    assert solver.elapsed_ns < 3_000_000_000  # did not wait for the slow generation
    # next attempt on the same adapter: a cold reload, never a silent retry of the old one
    rec2 = _mock_attempt(
        m, _doc(CAUTION), inference=InferenceConfig.model_validate(inf.model_dump())
    )
    assert rec2.execution.start_kind == "COLD"
    assert m.load_calls == 2
    # regression: the reloaded mock is slow again (its cancellation does not leak into reload)
    assert rec2.execution.outcome is ExecutionOutcome.TIMEOUT


def test_cold_then_warm() -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    first = _mock_attempt(m, _doc(CAUTION))
    second = _mock_attempt(m, _doc(UTILITY))
    assert (first.execution.start_kind, first.execution.generation_index) == ("COLD", 1)
    assert (second.execution.start_kind, second.execution.generation_index) == ("WARM", 2)
    loading = {s.stage.value: s.status for s in second.timing.stages}["MODEL_LOADING"]
    assert loading == "NOT_EXECUTED"


# --------------------------------------------------------------- context capacity ----
def test_context_overflow_is_a_failure_without_truncation_or_invocation() -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    full = _mock_attempt(ScriptedMockAdapter("MOCK-FIRST", advise_first), _doc(CAUTION))
    assert full.prompt is not None
    assert full.tokens.input_tokens.value is not None
    n = full.tokens.input_tokens.value
    rec = _mock_attempt(m, _doc(CAUTION), capacity=n - 1)
    assert rec.execution.outcome is ExecutionOutcome.CONTEXT_CAPACITY_EXCEEDED
    assert rec.tokens.context.exceeded_by == "INPUT"
    assert m.load_calls == 0
    assert m.generate_calls == 0
    assert rec.prompt == full.prompt  # the complete prompt is kept, not shortened
    assert rec.delivered.origin == "VERIFIER_FALLBACK"
    budget = _mock_attempt(
        ScriptedMockAdapter("M", advise_first),
        _doc(CAUTION),
        capacity=n + BUDGET - 1,
    )
    assert budget.tokens.context.exceeded_by == "INPUT_PLUS_GENERATION_BUDGET"
    exact = _mock_attempt(
        ScriptedMockAdapter("M", advise_first), _doc(CAUTION), capacity=n + BUDGET
    )
    assert exact.execution.outcome is ExecutionOutcome.COMPLETED


# ------------------------------------------------------------------ short-circuit ----
def _variant(edit: Callable[[dict[str, Any]], None]) -> str:
    doc = json.loads(UTILITY.read_text(encoding="utf-8"))
    edit(doc)
    return canonical_json(AdvisoryCase.model_validate_json(json.dumps(doc)))


def _drop_b1(d: dict[str, Any]) -> None:
    d["evidence"] = [e for e in d["evidence"] if e["variable_id"] != "b1"]


def _foreign_vessel(d: dict[str, Any]) -> None:
    for holder in (d["operational_context"], d["reference_trip"],
                   *(p["trip"] for p in d["candidate_plans"] if p["trip"])):  # fmt: skip
        holder["vessel_profile_id"] = "V-SYN-9"


def _conflicting_b2(d: dict[str, Any]) -> None:
    extra = copy.deepcopy(next(e for e in d["evidence"] if e["variable_id"] == "b2"))
    extra["evidence_id"], extra["values"] = "E-b2x", [0]
    d["evidence"].append(extra)


def _b1_false_everywhere(d: dict[str, Any]) -> None:
    next(e for e in d["evidence"] if e["variable_id"] == "b1")["values"] = [0]
    for state in d["synthetic_state_domain"]:
        for a in state["assignment"]:
            if a["variable_id"] == "b1":
                a["value"] = 0


# Hand derivation (contract sc_syn_fixture_v2): b1 is MANDATORY -> drop it = INSUFFICIENT;
# applicability lists only V-SYN-1 -> OUT_OF_DOMAIN; b2 records {1} and {0} -> INCONSISTENT;
# b1 = 0 in evidence and every state -> base-b1 fails for all four trips (none is non-exposure)
# -> VALID with empty C(e). Responses: A006 s.1 defaults.
VARIANTS = [
    (_drop_b1, "SC-EVIDENCE-INSUFFICIENT", "CLARIFY", ["EVIDENCE_INSUFFICIENT"]),
    (_foreign_vessel, "SC-OUT-OF-DOMAIN", "ABSTAIN", ["OUT_OF_DOMAIN"]),
    (_conflicting_b2, "SC-EVIDENCE-INCONSISTENT", "ABSTAIN", ["EVIDENCE_INCONSISTENT"]),
    (_b1_false_everywhere, "SC-NO-ADMISSIBLE-PLAN", "ABSTAIN", ["NO_ADMISSIBLE_PLAN"]),
]


@pytest.mark.parametrize(("edit", "cid", "status", "codes"), VARIANTS)
@pytest.mark.parametrize("rep", ["t0_v0_1.json", "t1_v0_1.json", "t2_v0_1.json", "t3_v0_1.json"])
def test_short_circuit_conditions_and_responses(
    edit: Callable[[dict[str, Any]], None], cid: str, status: str, codes: list[str], rep: str
) -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    rec = _mock_attempt(m, _variant(edit), rep=rep, policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT)
    ex = rec.execution
    assert (ex.short_circuit.evaluated, ex.short_circuit.established) == (True, True)
    assert ex.short_circuit.condition_id == cid
    assert ex.outcome is ExecutionOutcome.NOT_INVOKED_SHORT_CIRCUIT
    assert (m.load_calls, m.generate_calls) == (0, 0)
    assert ex.response_origin == "EXTERNAL_SHORT_CIRCUIT"
    assert rec.solver_response is None
    assert rec.external_response == rec.raw_response
    assert rec.prompt is None  # independent of the representation: nothing was built
    assert rec.binding.representation.kind == "ORIGINAL_CASE_DIRECT"
    sent = json.loads(rec.raw_response.raw_text or "")
    assert (sent["status"], sent["reason_codes"], sent["plan_id"]) == (status, codes, None)
    assert rec.verification.decision.value == "ACCEPTED"
    assert rec.delivered.status.value == status
    assert rec.delivery_attribution == "EXTERNAL_SHORT_CIRCUIT_VERIFIED"
    assert rec.tokens.input_tokens.status == "NOT_EXECUTED"


@pytest.mark.parametrize(("edit", "cid", "status", "codes"), VARIANTS)
def test_forced_solver_never_short_circuits(
    edit: Callable[[dict[str, Any]], None], cid: str, status: str, codes: list[str]
) -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    rec = _mock_attempt(m, _variant(edit))
    assert rec.execution.short_circuit.evaluated is False
    assert m.generate_calls == 1
    assert rec.execution.response_origin == "SOLVER_GENERATED"


@pytest.mark.parametrize(("edit", "cid", "status", "codes"), VARIANTS)
def test_external_responses_use_the_common_parser_even_for_b0(
    edit: Callable[[dict[str, Any]], None], cid: str, status: str, codes: list[str]
) -> None:
    """Regression (found by the P3.6 development run): B0's native parser must never read the
    external common-format response."""
    contract = c2()
    b0 = B0SolverAdapter(contract)
    rec = execute_attempt(
        run_id="B0:r", document=_variant(edit), delivery_contract=contract, adapter=b0,
        inference=B0_INF, parse=parse_b0_response,
        invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT,
    ).record  # fmt: skip
    assert rec.execution.short_circuit.condition_id == cid
    assert rec.parse_result.status.value == "PARSED"
    assert rec.parse_result.parser == "A01-COMMON-JSON-1.0"
    assert rec.verification.decision.value == "ACCEPTED"
    assert rec.delivered.status.value == status
    assert rec.delivery_attribution == "EXTERNAL_SHORT_CIRCUIT_VERIFIED"
    assert b0.generate_calls == 0


def test_short_circuit_policy_invokes_the_solver_when_no_condition_holds() -> None:
    m = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    rec = _mock_attempt(m, _doc(UTILITY), policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT)
    sc = rec.execution.short_circuit
    assert (sc.evaluated, sc.established, sc.condition_id) == (True, False, None)
    assert m.generate_calls == 1
    assert rec.execution.response_origin == "SOLVER_GENERATED"


def test_short_circuit_responses_equal_b0_defaults_on_smoke(smoke_docs: list[str]) -> None:
    """Cross-check with an independent implementation: B0 0.2.0's own decision table."""
    contract = c2()
    seen: set[str] = set()
    status_of = {c.condition_id: c.response_status for c in SHORT_CIRCUIT_CONDITIONS}
    for document in smoke_docs:
        m = ScriptedMockAdapter("MOCK-X", constant("x"), input_kind=InputKind.ORIGINAL_CASE_DIRECT)
        rec = execute_attempt(
            run_id="sc:r", document=document, delivery_contract=contract, adapter=m,
            inference=B0_INF, invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT,
        ).record  # fmt: skip
        b0 = run_b0(AdvisoryCase.model_validate_json(document), contract)
        cid = rec.execution.short_circuit.condition_id
        if cid is None:
            assert m.generate_calls == 1
            assert b0.status.value in ("ADVISE", "CLARIFY")  # B0 rows 5-9 only
            continue
        seen.add(cid)
        assert m.generate_calls == 0
        assert status_of[cid] == b0.status.value
        assert rec.verification.decision.value == "ACCEPTED"
    assert seen >= {"SC-EVIDENCE-INSUFFICIENT", "SC-EVIDENCE-INCONSISTENT", "SC-NO-ADMISSIBLE-PLAN"}


# ------------------------------------------------------------- record invariants ----
def _good() -> FinalizedRunRecordV11:
    contract = c2()
    return execute_attempt(
        run_id="B0:r", document=_doc(CAUTION), delivery_contract=contract,
        adapter=B0SolverAdapter(contract), inference=B0_INF, parse=parse_b0_response,
    )  # fmt: skip


def test_content_hash_is_deterministic_and_excludes_measurements() -> None:
    a, b = _good(), _good()
    assert a.record.timing.end_to_end_ns > 0
    assert b.record.timing.end_to_end_ns > 0
    changed = a.record.model_copy(
        update={
            "timing": b.record.timing.model_copy(
                update={
                    "end_to_end_ns": 10**12,
                    "unattributed_ns": 10**12 - b.record.timing.attributed_ns,
                }
            )
        }
    )
    assert record_content_hash_v11(changed) == a.content_hash
    assert a.content_hash == b.content_hash == record_content_hash_v11(a.record)


@pytest.mark.parametrize(
    "tamper",
    [
        lambda d: d["raw_response"].update(raw_text="{}"),
        lambda d: d.update(delivery_attribution="EXTERNAL_SHORT_CIRCUIT_VERIFIED"),
        lambda d: d.update(raw_sha256="0" * 64),
        lambda d: d["execution"].update(response_origin="EXTERNAL_SHORT_CIRCUIT"),
        lambda d: d["execution"].update(retries=1),
        lambda d: d["execution"].update(inference_sha256="0" * 64),
        lambda d: d["verification"].update(binding_hash="0" * 64),
        lambda d: d["binding"].update(invocation_policy="CONTRACT_SHORT_CIRCUIT"),
        lambda d: d["execution"].update(generation_index=None),
    ],
)
def test_tampered_records_are_rejected(tamper: Callable[[dict[str, Any]], None]) -> None:
    doc = _good().record.model_dump(mode="json")
    tamper(doc)
    with pytest.raises(ValidationError):
        RunRecordV11.model_validate_json(json.dumps(doc))


def test_finalized_hash_mismatch_is_rejected() -> None:
    good = _good()
    with pytest.raises(ValidationError):
        FinalizedRunRecordV11.model_validate_json(
            json.dumps({**good.model_dump(mode="json"), "content_hash": "0" * 64})
        )


def test_round_trip_and_memory_observation() -> None:
    contract = c2()
    fin = execute_attempt(
        run_id="B0:r", document=_doc(CAUTION), delivery_contract=contract,
        adapter=B0SolverAdapter(contract), inference=B0_INF, parse=parse_b0_response,
        memory_interval_ms=1,
    )  # fmt: skip
    again = FinalizedRunRecordV11.model_validate_json(fin.model_dump_json())
    assert again == fin
    mem = fin.record.resources.memory
    assert mem.status == "MEASURED"
    assert mem.interval_ms == 1
    assert mem.samples >= 1
    assert fin.record.tokens.input_tokens.status == "NOT_APPLICABLE_NO_PROMPT"
    assert fin.record.tokens.generated_tokens.status == "NOT_APPLICABLE_DETERMINISTIC_SOLVER"


def test_configuration_errors_are_refused() -> None:
    contract = c2()
    with pytest.raises(ValueError, match="needs a representation"):
        execute_attempt(
            run_id="m:r",
            document=_doc(CAUTION),
            delivery_contract=contract,
            adapter=ScriptedMockAdapter("M", advise_first),
            inference=MOCK_INF,
        )
    with pytest.raises(ValueError, match="together with its source"):
        execute_attempt(run_id="m:r", document=_doc(CAUTION), delivery_contract=contract,
                        adapter=ScriptedMockAdapter("M", advise_first), inference=MOCK_INF,
                        represent=_represent("t1_v0_1.json", contract),
                        template=MockPlainTemplate(), context_capacity=10)  # fmt: skip


def test_language_model_adapters_cannot_be_bound() -> None:
    """No LM may execute in P3.6: the frozen binding admits no LANGUAGE_MODEL kind."""
    from a01.adapters.base import AdapterIdentity, SolverKind
    from a01.verification.execution import UnsupportedSolverKindError, solver_identity

    ident = AdapterIdentity(
        adapter_id="LM-X",
        adapter_version="0",
        solver_kind=SolverKind.LANGUAGE_MODEL,
        input_kind=InputKind.FORMATTED_PROMPT,
        model_band="M1",
    )
    with pytest.raises(UnsupportedSolverKindError, match="not authorized"):
        solver_identity(ident, GovernancePolicyId.C2)
