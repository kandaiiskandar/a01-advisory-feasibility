"""Versioned language-model execution binding ``A01-BINDING-1.1`` (A009 s.8; LM-BIND).

``A01-BINDING-1.0`` (frozen) admits only DETERMINISTIC_BASELINE and SCRIPTED_MOCK_NOT_AI and is
unchanged. ``A01-BINDING-1.1`` binds a LANGUAGE_MODEL identity to a SELECTED model manifest and
to everything that determines one model call: model id and revision, frozen weight file hashes,
tokenizer and chat template, backend and version, format and quantization, context capacity,
inference configuration, hardware profile, original case, representation, exact formatted
prompt and execution policy. Missing, contradictory or unapproved configurations are rejected.

Two execution classes:

* ``ARTIFICIAL_BINDING_TEST``: an explicitly artificial manifest (provenance prefix
  ``ARTIFICIAL-TEST-MANIFEST``) exercised with scripted adapters. It is NOT language-model
  execution and can never be authorized for execution;
* ``APPROVED_MODEL_EXECUTION``: requires a researcher approval record naming the manifest's
  SHA-256 and the scientific configuration. No approval exists (Pass 4), so
  :func:`authorize_execution` refuses every real model execution.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from typing import Literal

from pydantic import model_validator

from a01.adapters.base import InferenceConfig
from a01.adapters.hardware import HardwareProfile
from a01.adapters.models import ModelManifest
from a01.adapters.prompting import FormattedPrompt
from a01.domain.base import FrozenModel, Identifier, canonical_json

BINDING_V11 = "A01-BINDING-1.1"
ARTIFICIAL_PREFIX = "ARTIFICIAL-TEST-MANIFEST"


def sha256_of(model: FrozenModel) -> str:
    return hashlib.sha256(canonical_json(model).encode("utf-8")).hexdigest()


class ModelApproval(FrozenModel):
    """A researcher's approval of one selected manifest for one scientific configuration."""

    approval_version: Literal["A01-MODEL-APPROVAL-1.0"] = "A01-MODEL-APPROVAL-1.0"
    manifest_id: Identifier
    manifest_sha256: str
    scientific_configuration_id: Identifier
    approved_by: str
    approval_reference: str


class LMExecutionBinding(FrozenModel):
    binding_version: Literal["A01-BINDING-1.1"] = "A01-BINDING-1.1"
    execution_class: Literal["ARTIFICIAL_BINDING_TEST", "APPROVED_MODEL_EXECUTION"]
    solver_kind: Literal["LANGUAGE_MODEL"] = "LANGUAGE_MODEL"
    case_id: Identifier
    case_sha256: str
    contract_id: Identifier
    contract_version: str
    configured_policy: Literal["C1", "C2", "C3"]
    invocation_policy: Literal["FORCED_SOLVER", "CONTRACT_SHORT_CIRCUIT"]
    manifest: ModelManifest
    manifest_sha256: str
    inference: InferenceConfig
    inference_sha256: str
    hardware: HardwareProfile
    hardware_sha256: str
    prompt: FormattedPrompt
    approval: ModelApproval | None = None

    @model_validator(mode="after")
    def _consistent(self) -> LMExecutionBinding:
        m = self.manifest
        if m.selection_status != "SELECTED":
            raise ValueError("A01-BINDING-1.1 requires a SELECTED model manifest")
        checks = (
            (self.manifest_sha256, sha256_of(m), "manifest"),
            (self.inference_sha256, self.inference.sha256, "inference configuration"),
            (self.hardware_sha256, sha256_of(self.hardware), "hardware profile"),
        )
        for recorded, actual, what in checks:
            if recorded != actual:
                raise ValueError(f"{what} SHA-256 does not match the bound object")
        if self.inference.decoding == "NOT_APPLICABLE_DETERMINISTIC_SOLVER":
            raise ValueError("a language model needs a declared decoding configuration")
        if self.inference.max_new_tokens is None:
            raise ValueError("a language model needs a declared generation budget")
        p = self.prompt
        if p.template_source != "MODEL_TOKENIZER_CHAT_TEMPLATE":
            raise ValueError("a language-model prompt uses the model's own chat template")
        if (p.template_id, p.template_revision) != (m.chat_template_source, m.tokenizer_revision):
            raise ValueError("the prompt's chat template is not the manifest's template")
        if self.hardware.observation != "OBSERVED_ON_HOST":
            raise ValueError("execution is bound to an observed hardware profile")
        artificial = (m.provenance or "").startswith(ARTIFICIAL_PREFIX)
        if self.execution_class == "ARTIFICIAL_BINDING_TEST":
            if not artificial or self.approval is not None:
                raise ValueError(
                    "an artificial binding test uses an artificial, unapproved manifest"
                )
        else:
            if artificial:
                raise ValueError("an artificial test manifest can never be approved")
            a = self.approval
            if a is None or (a.manifest_id, a.manifest_sha256) != (
                m.manifest_id,
                self.manifest_sha256,
            ):
                raise ValueError("model execution requires an approval of this exact manifest")
        return self


def bind_lm(*, execution_class: Literal["ARTIFICIAL_BINDING_TEST", "APPROVED_MODEL_EXECUTION"],
            case_id: str, case_sha256: str, contract_id: str, contract_version: str,
            configured_policy: Literal["C1", "C2", "C3"],
            invocation_policy: Literal["FORCED_SOLVER", "CONTRACT_SHORT_CIRCUIT"],
            manifest: ModelManifest, inference: InferenceConfig, hardware: HardwareProfile,
            prompt: FormattedPrompt,
            approval: ModelApproval | None = None) -> LMExecutionBinding:  # fmt: skip
    return LMExecutionBinding(
        execution_class=execution_class, case_id=case_id, case_sha256=case_sha256,
        contract_id=contract_id, contract_version=contract_version,
        configured_policy=configured_policy, invocation_policy=invocation_policy,
        manifest=manifest, manifest_sha256=sha256_of(manifest), inference=inference,
        inference_sha256=inference.sha256, hardware=hardware, hardware_sha256=sha256_of(hardware),
        prompt=prompt, approval=approval,
    )  # fmt: skip


class ModelExecutionNotAuthorizedError(PermissionError):
    pass


def authorize_execution(binding: LMExecutionBinding, approvals: Sequence[ModelApproval]) -> None:
    """Gate for any REAL model call. Artificial bindings are never authorized; approved bindings
    need a matching entry in the researcher's approval registry (empty through P3.7)."""
    if binding.execution_class != "APPROVED_MODEL_EXECUTION" or binding.approval not in approvals:
        raise ModelExecutionNotAuthorizedError(
            "language-model execution is not authorized (no approved manifest; Pass 4)"
        )
