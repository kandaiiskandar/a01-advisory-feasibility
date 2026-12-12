"""Model register and model manifests ``A01-MODEL-MANIFEST-1.0`` (A008 s.6).

The provisional bands are labels for a FUTURE comparison, not validated capability levels:

    B0      conventional deterministic solver          (implemented; no model)
    M-MOCK  infrastructure testing only                (scripted; not AI)
    M1      approximately 0.5B frozen parameters       (NOT SELECTED; Pass 4)
    M2      approximately 1.5B frozen parameters       (NOT SELECTED; Pass 4)
    M3      approximately 3B frozen parameters         (NOT SELECTED; Pass 4)
    M4      approximately 7-8B reference model         (NOT SELECTED; Pass 4)

A manifest for a language model is either ``NOT_SELECTED_PASS_4`` (every actual field null: no
invented identifier, revision, count, hash, licence or capacity) or ``SELECTED`` (every
required field present, including the files' SHA-256 and the definition of the counted
parameters). Selection, download and execution require separate authorization.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from a01.domain.base import FrozenModel, Identifier

MODEL_MANIFEST_VERSION = "A01-MODEL-MANIFEST-1.0"
MODEL_REGISTER_VERSION = "A01-MODEL-REGISTER-0.1"
BANDS = ("B0", "M-MOCK", "M1", "M2", "M3", "M4")


class FileHash(FrozenModel):
    path: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    size_bytes: int = Field(ge=0)


class ModelManifest(FrozenModel):
    manifest_version: Literal["A01-MODEL-MANIFEST-1.0"] = "A01-MODEL-MANIFEST-1.0"
    manifest_id: Identifier
    band: Literal["M1", "M2", "M3", "M4"]
    selection_status: Literal["NOT_SELECTED_PASS_4", "SELECTED"]
    model_id: str | None = None
    revision: str | None = None
    parameter_count: int | None = Field(default=None, gt=0)
    parameter_count_definition: str | None = None
    weight_format: str | None = None
    quantization: str | None = None
    tokenizer_id: str | None = None
    tokenizer_revision: str | None = None
    chat_template_source: str | None = None
    backend: str | None = None
    backend_version: str | None = None
    context_capacity_tokens: int | None = Field(default=None, gt=0)
    files: tuple[FileHash, ...] = ()
    license: str | None = None
    provenance: str | None = None
    frozen_weights: bool | None = None

    _REQUIRED = (
        "model_id", "revision", "parameter_count", "parameter_count_definition",
        "weight_format", "quantization", "tokenizer_id", "tokenizer_revision",
        "chat_template_source", "backend", "backend_version", "context_capacity_tokens",
        "license", "provenance", "frozen_weights",
    )  # fmt: skip

    @model_validator(mode="after")
    def _no_invented_values(self) -> ModelManifest:
        values = [getattr(self, f) for f in self._REQUIRED]
        if self.selection_status == "NOT_SELECTED_PASS_4":
            if any(v is not None for v in values) or self.files:
                raise ValueError("an unselected model manifest carries no model information")
        else:
            missing = [f for f, v in zip(self._REQUIRED, values, strict=True) if v is None]
            if missing or not self.files:
                raise ValueError(f"a SELECTED manifest needs {missing or ['files']}")
            if self.frozen_weights is not True:
                raise ValueError("A01 compares frozen-weight models only")
        return self


class BandEntry(FrozenModel):
    band: Literal["B0", "M-MOCK", "M1", "M2", "M3", "M4"]
    solver_kind: Literal["DETERMINISTIC_BASELINE", "SCRIPTED_MOCK_NOT_AI", "LANGUAGE_MODEL"]
    nominal_scale: str
    capability_status: Literal["NOT_A_VALIDATED_CAPABILITY_LEVEL"] = (
        "NOT_A_VALIDATED_CAPABILITY_LEVEL"
    )
    manifest: ModelManifest | None

    @model_validator(mode="after")
    def _manifest_only_for_models(self) -> BandEntry:
        is_model = self.solver_kind == "LANGUAGE_MODEL"
        if is_model != (self.manifest is not None):
            raise ValueError("a language-model band has a manifest; others do not")
        if self.manifest is not None and self.manifest.band != self.band:
            raise ValueError("manifest band differs from its entry")
        return self


class ModelRegister(FrozenModel):
    register_version: Literal["A01-MODEL-REGISTER-0.1"]
    status: Literal["PROVISIONAL_BANDS_FINAL_REGISTER_PASS_4"]
    notice: str
    bands: tuple[BandEntry, ...]

    @model_validator(mode="after")
    def _all_bands_once(self) -> ModelRegister:
        if tuple(b.band for b in self.bands) != BANDS:
            raise ValueError(f"the register lists exactly the bands {BANDS} in order")
        return self


def load_model_register(path: Path) -> ModelRegister:
    return ModelRegister.model_validate_json(path.read_text(encoding="utf-8"))


def selected_manifests(register: ModelRegister) -> tuple[ModelManifest, ...]:
    return tuple(
        b.manifest
        for b in register.bands
        if b.manifest is not None and b.manifest.selection_status == "SELECTED"
    )


def register_json(register: ModelRegister) -> str:
    return json.dumps(register.model_dump(mode="json"), indent=2) + "\n"
