"""A01-ADAPTER-1.0: lifecycle, inference configuration, request and result invariants (A008 s.5)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from a01.adapters.base import (
    AdapterError,
    ExecutionOutcome,
    GenerationRequest,
    GenerationResult,
    InferenceConfig,
    InputKind,
    LifecycleError,
    LifecycleState,
    LoadingFailureError,
    ModelUnavailableError,
)
from a01.adapters.solvers import (
    B0SolverAdapter,
    MockFailure,
    ScriptedMockAdapter,
    advise_first,
    constant,
)
from a01.baselines.b0 import run_b0
from a01.baselines.decision import B0_VERSION
from a01.domain.base import canonical_json
from a01.verification.b0_adapter import b0_raw_response
from verification_kit import c2, caution_case, utility_case

pytestmark = pytest.mark.unit


def _inference(**kw: object) -> InferenceConfig:
    base: dict[str, object] = {
        "config_id": "TEST",
        "decoding": "GREEDY",
        "timeout_seconds": 5.0,
        "max_new_tokens": 64,
    }
    base.update(kw)
    return InferenceConfig.model_validate(base)


def _prompt_request(text: str = "x") -> GenerationRequest:
    return GenerationRequest(
        input_kind=InputKind.FORMATTED_PROMPT, prompt_text=text, inference=_inference()
    )


# ----------------------------------------------------------------- inference config ----
def test_inference_config_forbids_hidden_constraints_and_retries() -> None:
    cfg = _inference()
    assert (cfg.constrained_decoding, cfg.structured_output_grammar, cfg.retry_policy) == (
        "NONE", "NONE", "NO_RETRY",
    )  # fmt: skip
    for field, value in (
        ("constrained_decoding", "JSON_GRAMMAR"),
        ("structured_output_grammar", "A01-PROPOSAL-1.0"),
        ("retry_policy", "RETRY_ON_PARSE_FAILURE"),
    ):
        with pytest.raises(ValidationError):
            _inference(**{field: value})


def test_sampling_must_declare_temperature_and_seed() -> None:
    with pytest.raises(ValidationError):
        _inference(decoding="SAMPLING", temperature="0.7")
    with pytest.raises(ValidationError):
        _inference(decoding="GREEDY", temperature="0.7")
    assert _inference(decoding="SAMPLING", temperature="0.7", seed=1).seed == 1


def test_inference_hash_is_deterministic_and_sensitive() -> None:
    assert _inference().sha256 == _inference().sha256
    assert _inference().sha256 != _inference(max_new_tokens=65).sha256
    with pytest.raises(ValidationError):
        _inference(timeout_seconds=0)


# ----------------------------------------------------------------------- requests ----
def test_request_carries_exactly_one_public_input() -> None:
    case = caution_case()
    inf = _inference()
    GenerationRequest(input_kind=InputKind.ORIGINAL_CASE_DIRECT, case=case, inference=inf)
    for bad in (
        {"input_kind": InputKind.ORIGINAL_CASE_DIRECT, "prompt_text": "x"},
        {"input_kind": InputKind.FORMATTED_PROMPT, "case": case},
        {"input_kind": InputKind.FORMATTED_PROMPT, "case": case, "prompt_text": "x"},
        {"input_kind": InputKind.FORMATTED_PROMPT},
    ):
        with pytest.raises(ValidationError):
            GenerationRequest(inference=inf, **bad)


def test_request_has_no_channel_for_protected_or_verifier_data() -> None:
    assert set(GenerationRequest.model_fields) == {
        "input_kind", "case", "prompt_text", "inference",
    }  # fmt: skip


def test_generation_result_token_count_iff_reported() -> None:
    GenerationResult(raw_text="x", generated_tokens_status="UNAVAILABLE_NO_TOKENIZER")
    with pytest.raises(ValidationError):
        GenerationResult(raw_text="x", generated_tokens=3)
    with pytest.raises(ValidationError):
        GenerationResult(raw_text="x", generated_tokens_status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")


# ---------------------------------------------------------------------- lifecycle ----
def test_lifecycle_load_generate_close() -> None:
    m = ScriptedMockAdapter("MOCK", constant("hello"))
    assert m.state is LifecycleState.UNLOADED
    with pytest.raises(LifecycleError):
        m.generate(_prompt_request())
    m.load()
    m.load()  # idempotent when READY: no second load
    assert (m.state, m.load_calls) == (LifecycleState.READY, 1)
    out = m.generate(_prompt_request())
    assert (out.raw_text, out.generated_tokens, m.generate_calls) == ("hello", 1, 1)
    assert out.generated_tokens_status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    m.close()
    assert m.state.value == "CLOSED"
    with pytest.raises(LifecycleError):
        m.load()
    with pytest.raises(LifecycleError):
        m.generate(_prompt_request())


def test_input_kind_mismatch_is_refused() -> None:
    m = ScriptedMockAdapter("MOCK", constant("x"))
    m.load()
    with pytest.raises(LifecycleError):
        m.generate(
            GenerationRequest(
                input_kind=InputKind.ORIGINAL_CASE_DIRECT,
                case=caution_case(),
                inference=_inference(),
            )
        )


@pytest.mark.parametrize(
    ("failure", "error", "outcome"),
    [
        (MockFailure.MODEL_UNAVAILABLE, ModelUnavailableError, ExecutionOutcome.MODEL_UNAVAILABLE),
        (MockFailure.UNSUPPORTED_BACKEND, AdapterError, ExecutionOutcome.UNSUPPORTED_BACKEND),
        (MockFailure.LOADING_FAILURE, LoadingFailureError, ExecutionOutcome.LOADING_FAILURE),
    ],
)
def test_load_failures_are_typed_and_leave_failed_state(
    failure: MockFailure, error: type[AdapterError], outcome: ExecutionOutcome
) -> None:
    m = ScriptedMockAdapter("MOCK", constant("x"), failure=failure)
    with pytest.raises(error) as exc:
        m.load()
    assert exc.value.outcome is outcome
    assert m.state is LifecycleState.FAILED
    with pytest.raises(LifecycleError):
        m.generate(_prompt_request())
    m.reset_after_failure()
    assert m.state.value == "UNLOADED"


def test_untyped_load_exception_becomes_loading_failure() -> None:
    class Broken(ScriptedMockAdapter):
        def _load(self) -> None:
            raise OSError("disk")

    m = Broken("MOCK", constant("x"))
    with pytest.raises(LoadingFailureError) as exc:
        m.load()
    assert exc.value.detail == "OSError"
    assert m.state is LifecycleState.FAILED


# -------------------------------------------------------------------- B0 adapter ----
@pytest.mark.parametrize("case_fn", [caution_case, utility_case])
def test_b0_adapter_text_is_byte_identical_to_p3_5(case_fn: object) -> None:
    case = case_fn()  # type: ignore[operator]
    contract = c2()
    b0 = B0SolverAdapter(contract)
    b0.load()
    out = b0.generate(
        GenerationRequest(
            input_kind=InputKind.ORIGINAL_CASE_DIRECT,
            case=case,
            inference=_inference(decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER"),
        )
    )
    assert out.raw_text == b0_raw_response(run_b0(case, contract)).raw_text
    assert out.raw_text == canonical_json(run_b0(case, contract))
    assert out.generated_tokens is None
    assert out.generated_tokens_status == "NOT_APPLICABLE_DETERMINISTIC_SOLVER"
    assert b0.identity.adapter_version == "A01-B0-0.2.0" == B0_VERSION
    assert b0.identity.model_band == "B0"


def test_advise_first_reads_only_the_visible_input() -> None:
    req = _prompt_request('Candidate plan Q7: blah\n"plan_id": "ignored-later"')
    assert '"plan_id": "ignored-later"' in advise_first(req)  # structured form wins
    assert '"Q7"' in advise_first(_prompt_request("Candidate plan Q7: blah"))
    assert '"ABSTAIN"' in advise_first(_prompt_request("no candidates"))
