"""A01-ARTIFACT-1.0 (R8-05) and A01-BINDING-1.1 (LM-BIND) with ARTIFICIAL manifests only.

The binding tests use an explicitly artificial manifest and no model: they are NOT language-model
execution.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from pydantic import ValidationError

from a01.adapters.base import InferenceConfig
from a01.adapters.hardware import declared_profile, observe_dev_host
from a01.adapters.models import ModelManifest
from a01.adapters.prompting import ChatMessage, MockPlainTemplate, format_prompt
from a01.adapters.solvers import B0SolverAdapter
from a01.domain.base import canonical_hash, canonical_json
from a01.experiments.artifacts import (
    ArtifactIntegrityError,
    AttemptIdentity,
    artifact_line,
    seal,
    verify_artifact,
)
from a01.experiments.lm_binding import (
    LMExecutionBinding,
    ModelApproval,
    ModelExecutionNotAuthorizedError,
    authorize_execution,
    bind_lm,
    sha256_of,
)
from a01.representations import load_config, transform
from a01.verification.b0_adapter import parse_b0_response
from a01.verification.execution import execute_attempt
from a01_testkit import ROOT
from verification_kit import c2, caution_case

pytestmark = pytest.mark.unit
B0_INF = InferenceConfig(config_id="B0-DET", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                         timeout_seconds=30)  # fmt: skip
IDENT = AttemptIdentity(experiment_id="EXP-T", configuration_id="B0", request_id="C1",
                        attempt_index=1, attempt_id="EXP-T:B0:C1:1")  # fmt: skip


def _line() -> str:
    rec = execute_attempt(run_id="EXP-T:B0:C1:1", document=canonical_json(caution_case()),
                          delivery_contract=c2(), adapter=B0SolverAdapter(c2()), inference=B0_INF,
                          parse=parse_b0_response, memory_interval_ms=5).record  # fmt: skip
    return artifact_line(seal(IDENT, rec, {"worker_hwm_bytes": 123, "termination_ns": None}))


def _edit(line: str, edit: Any) -> str:
    doc = json.loads(line)
    edit(doc)
    return json.dumps(doc)


def test_sealed_artifact_verifies_and_has_two_distinct_identities() -> None:
    art = verify_artifact(_line())
    assert art.artifact_sha256 != art.finalized.content_hash


@pytest.mark.parametrize(
    "tamper",
    [
        lambda d: d["finalized"]["record"]["resources"]["memory"].update(
            sampled_peak_rss_bytes=d["finalized"]["record"]["resources"]["memory"][
                "sampled_peak_rss_bytes"] + 4096),
        lambda d: d["finalized"]["record"]["timing"].update(
            end_to_end_ns=d["finalized"]["record"]["timing"]["end_to_end_ns"] + 1,
            unattributed_ns=d["finalized"]["record"]["timing"]["unattributed_ns"] + 1),
        lambda d: d["worker_report"].update(worker_hwm_bytes=1),
        lambda d: d["identity"].update(request_id="C2"),
    ],
    ids=["memory", "timing", "worker-report", "identity"],
)  # fmt: skip
def test_altered_measurements_keep_content_identity_but_fail_integrity(tamper: Any) -> None:
    line = _line()
    tampered = _edit(line, tamper)
    content = json.loads(line)["finalized"]["content_hash"]
    assert json.loads(tampered)["finalized"]["content_hash"] == content  # content identity intact
    with pytest.raises(ArtifactIntegrityError, match="artifact SHA-256 mismatch"):
        verify_artifact(tampered)


def test_altered_content_fails_the_content_hash() -> None:
    tampered = _edit(_line(), lambda d: d["finalized"]["record"]["delivered"].update(plan_id=None))
    with pytest.raises(ArtifactIntegrityError, match="invalid artifact"):
        verify_artifact(tampered)


def test_repeated_attempt_requires_explicit_rerun_authorization() -> None:
    rec = verify_artifact(_line()).finalized.record
    second = IDENT.model_copy(update={"attempt_index": 2, "attempt_id": "EXP-T:B0:C1:2"})
    with pytest.raises(ValueError, match="rerun authorization"):
        seal(second, rec)
    ok = seal(second.model_copy(update={"rerun_authorization": "researcher note R-1"}), rec)
    assert ok.identity.request_id == IDENT.request_id  # same request, not a new sample


# ------------------------------------------------------------------ A01-BINDING-1.1 ----
def _manifest(**update: Any) -> ModelManifest:
    doc = {
        "manifest_id": "MANIFEST-ART-1", "band": "M1", "selection_status": "SELECTED",
        "model_id": "artificial/test-model", "revision": "0" * 40,
        "parameter_count": 1, "parameter_count_definition": "ARTIFICIAL: not a model",
        "weight_format": "none", "quantization": "none", "tokenizer_id": "artificial-tokenizer",
        "tokenizer_revision": "1.0.0", "chat_template_source": "ARTIFICIAL-TEMPLATE",
        "backend": "none", "backend_version": "0", "context_capacity_tokens": 4096,
        "files": [{"path": "weights.bin", "sha256": "a" * 64, "size_bytes": 1}],
        "license": "none", "provenance": "ARTIFICIAL-TEST-MANIFEST: no model exists",
        "frozen_weights": True,
    }  # fmt: skip
    doc.update(update)
    return ModelManifest.model_validate_json(json.dumps(doc))


class _ModelTemplate:
    template_id = "ARTIFICIAL-TEMPLATE"
    template_revision = "1.0.0"
    template_source = "MODEL_TOKENIZER_CHAT_TEMPLATE"

    def format(self, messages: tuple[ChatMessage, ...]) -> str:
        return MockPlainTemplate().format(messages)


LM_INF = InferenceConfig(config_id="LM-GREEDY", decoding="GREEDY", max_new_tokens=256,
                         timeout_seconds=60)  # fmt: skip


def _kwargs(**update: Any) -> dict[str, Any]:
    case = caution_case()
    payload = transform(case, c2(), load_config(ROOT / "configs/representations/t2_v0_1.json"))
    assert payload.payload is not None
    kw: dict[str, Any] = {
        "execution_class": "ARTIFICIAL_BINDING_TEST", "case_id": case.case_id,
        "case_sha256": canonical_hash(case), "contract_id": c2().contract_id,
        "contract_version": c2().version, "configured_policy": "C2",
        "invocation_policy": "FORCED_SOLVER", "manifest": _manifest(), "inference": LM_INF,
        "hardware": observe_dev_host(),
        "prompt": format_prompt(payload.payload, _ModelTemplate()),  # type: ignore[arg-type]
    }  # fmt: skip
    kw.update(update)
    return kw


def test_artificial_binding_is_valid_but_never_authorized() -> None:
    b = bind_lm(**_kwargs())
    assert b.binding_version == "A01-BINDING-1.1"
    assert b.manifest_sha256 == sha256_of(b.manifest)
    with pytest.raises(ModelExecutionNotAuthorizedError):
        authorize_execution(b, [])


@pytest.mark.parametrize(
    ("update", "match"),
    [
        ({"manifest": ModelManifest(manifest_id="MANIFEST-M1", band="M1",
                                    selection_status="NOT_SELECTED_PASS_4")}, "SELECTED"),
        ({"inference": InferenceConfig(config_id="X", decoding="GREEDY", timeout_seconds=5)},
         "generation budget"),
        ({"inference": B0_INF}, "decoding"),
        ({"hardware": declared_profile("BENCHMARK_HOST")}, "observed hardware"),
        ({"manifest": _manifest(chat_template_source="OTHER-TEMPLATE")}, "chat template"),
        ({"manifest": _manifest(provenance="downloaded weights")}, "artificial"),
        ({"execution_class": "APPROVED_MODEL_EXECUTION"}, "never be approved"),
    ],
)  # fmt: skip
def test_missing_contradictory_or_unapproved_configurations_are_rejected(
    update: dict[str, Any], match: str
) -> None:
    with pytest.raises(ValidationError, match=match):
        bind_lm(**_kwargs(**update))


def test_artificial_binding_test_cannot_carry_an_approval() -> None:
    art = _manifest()
    approval = ModelApproval(manifest_id=art.manifest_id, manifest_sha256=sha256_of(art),
                             scientific_configuration_id="SCI-1", approved_by="researcher",
                             approval_reference="test only")  # fmt: skip
    with pytest.raises(ValidationError, match="artificial, unapproved manifest"):
        bind_lm(**_kwargs(approval=approval))


def test_mock_template_prompt_cannot_be_bound() -> None:
    kw = _kwargs()
    kw["prompt"] = kw["prompt"].model_copy(
        update={"template_source": "MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"}
    )
    with pytest.raises(ValidationError, match="own chat template"):
        bind_lm(**kw)


def test_hash_contradiction_is_rejected() -> None:
    b = bind_lm(**_kwargs())
    doc = json.loads(canonical_json(b))
    doc["manifest_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="manifest SHA-256"):
        LMExecutionBinding.model_validate_json(json.dumps(doc))


def test_approved_class_needs_an_approval_of_this_manifest() -> None:
    real = _manifest(provenance="hypothetical future source")
    approval = ModelApproval(manifest_id=real.manifest_id, manifest_sha256=sha256_of(real),
                             scientific_configuration_id="SCI-1", approved_by="researcher",
                             approval_reference="test only")  # fmt: skip
    b = bind_lm(**_kwargs(execution_class="APPROVED_MODEL_EXECUTION", manifest=real,
                          approval=approval))  # fmt: skip
    with pytest.raises(ModelExecutionNotAuthorizedError):
        authorize_execution(b, [])  # the researcher's registry is empty
    authorize_execution(b, [approval])  # only an explicit registry entry authorizes
    wrong = approval.model_copy(update={"manifest_sha256": "f" * 64})
    with pytest.raises(ValidationError, match="approval of this exact manifest"):
        bind_lm(**_kwargs(execution_class="APPROVED_MODEL_EXECUTION", manifest=real,
                          approval=wrong))  # fmt: skip


def test_frozen_binding_1_0_still_refuses_language_models() -> None:
    from a01.adapters.base import AdapterIdentity, InputKind, SolverKind
    from a01.domain.enums import GovernancePolicyId
    from a01.verification.execution import UnsupportedSolverKindError, solver_identity

    ident = AdapterIdentity(adapter_id="LM", adapter_version="1",
                            solver_kind=SolverKind.LANGUAGE_MODEL,
                            input_kind=InputKind.FORMATTED_PROMPT, model_band="M1")  # fmt: skip
    with pytest.raises(UnsupportedSolverKindError):
        solver_identity(ident, GovernancePolicyId.C2)
