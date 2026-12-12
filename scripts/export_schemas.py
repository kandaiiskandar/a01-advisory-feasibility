"""Generate JSON Schema artifacts from the canonical Pydantic models (A001/DR-005).

Usage:
    uv run --locked python scripts/export_schemas.py           # (re)write schemas/*.schema.json
    uv run --locked python scripts/export_schemas.py --check   # exit 1 if any file is stale

The Pydantic models are the source of truth; never edit the generated files by hand.
Constraints that JSON Schema cannot express are listed in schemas/README.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel

from a01.adapters.base import AdapterIdentity, InferenceConfig
from a01.adapters.hardware import HardwareProfile
from a01.adapters.models import ModelRegister
from a01.baselines.proposal import RawAdvisoryProposal
from a01.contracts.results import ContractEvaluation
from a01.domain.administration import CaseAdministration
from a01.domain.artifacts import ArtifactManifest
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.reference import PreferenceInterpretation, ReferenceRecord, ReferenceRecordV11
from a01.evaluation.metrics import MetricValue
from a01.evaluation.resource_metrics import ResourceMetric
from a01.evaluation.scoring import RunScore
from a01.evaluation.scoring_v11 import RunScoreV11
from a01.experiments.artifacts import ExecutionArtifact
from a01.experiments.lm_binding import LMExecutionBinding, ModelApproval
from a01.experiments.runner import ExperimentConfig
from a01.representations.base import RepresentationConfig, RepresentationResult, SolverPayload
from a01.verification.binding import ExecutionBinding
from a01.verification.execution import FinalizedRunRecordV11
from a01.verification.proposal import CommonProposal, RawSolverResponse
from a01.verification.records import (
    DeliveredOutput,
    FinalizedRunRecord,
    VerificationResult,
)

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"
DIALECT = "https://json-schema.org/draft/2020-12/schema"

Mode = Literal["validation", "serialization"]
SCHEMAS: dict[str, tuple[type[BaseModel], Mode, str]] = {
    "case.schema.json": (
        AdvisoryCase,
        "validation",
        "Deployable original advisory case (solver-facing source; no administrative or "
        "protected reference fields).",
    ),
    "case_administration.schema.json": (
        CaseAdministration,
        "validation",
        "Administrative case metadata (A001/DR-001). NEVER solver-facing.",
    ),
    "contract.schema.json": (
        SyntheticContractSpec,
        "validation",
        "ARTIFICIAL synthetic contract SC-SYN (A001/DR-003). Not a maritime safety standard.",
    ),
    "contract_evaluation.schema.json": (
        ContractEvaluation,
        "serialization",
        "Result of synthetic contract evaluation (serialized form).",
    ),
    "artifact_manifest.schema.json": (
        ArtifactManifest,
        "validation",
        "External artifact manifest A01-ARTIFACT-1.0 (A004/DS-06). Contains no execution "
        "timestamps; public manifests carry no seed or configuration hash.",
    ),
    "preference_interpretation.schema.json": (
        PreferenceInterpretation,
        "validation",
        "PROTECTED gold preference interpretation (A004/DS-04). NEVER solver-facing. ARTIFICIAL "
        "rubric labels, not validated fisher preferences.",
    ),
    "reference_record.schema.json": (
        ReferenceRecord,
        "validation",
        "PROTECTED independent oracle reference record (A004/DS-05). NEVER solver-facing. "
        "Contract-relative synthetic reference; independent operational reference NOT_APPLICABLE.",
    ),
    "reference_record_v1_1.schema.json": (
        ReferenceRecordV11,
        "validation",
        "PROTECTED independent oracle reference record A01-REF-1.1 (A005; semantics "
        "A01-ORACLE-1.1.0). NEVER solver-facing. A01-REF-1.0 remains frozen for smoke_v1.",
    ),
    "b0_raw_proposal.schema.json": (
        RawAdvisoryProposal,
        "serialization",
        "PROVISIONAL B0 raw advisory proposal A01-B0-RAW-0.2 (A005/BD-05). Unverified, offline, "
        "ARTIFICIAL synthetic output; the final common output schema and delivery verification "
        "are P3.5. Not operational maritime advice.",
    ),
    "representation_config.schema.json": (
        RepresentationConfig,
        "validation",
        "Versioned deployable T0-T3 representation configuration A01-REPR-CONFIG (A006). "
        "T3 lists exactly the fixed delegation operations; no adaptive delegation.",
    ),
    "solver_payload.schema.json": (
        SolverPayload,
        "serialization",
        "Solver-facing T0-T3 payload A01-REPR-PAYLOAD-0.1 (A006). Contains no administrative "
        "metadata, hashes, family labels or protected reference data. ARTIFICIAL synthetic task.",
    ),
    "representation_result.schema.json": (
        RepresentationResult,
        "serialization",
        "T0-T3 transformation result (A006): solver payload, SEPARATE administrative metadata "
        "(A01-REPR-META-0.1; never solver-facing) and observed measurement.",
    ),
    "common_proposal.schema.json": (
        CommonProposal,
        "validation",
        "Common solver-neutral advisory proposal A01-PROPOSAL-1.0 (A007 s.3). The ONLY fields a "
        "solver may emit: no trusted hashes, snapshot, contract or administrative metadata, and "
        "no operational fields. ARTIFICIAL synthetic research output; not operational advice.",
    ),
    "raw_solver_response.schema.json": (
        RawSolverResponse,
        "validation",
        "Unchanged raw solver output A01-RAW-RESPONSE-1.0 (A007 s.5); never overwritten.",
    ),
    "execution_binding.schema.json": (
        ExecutionBinding,
        "validation",
        "Trusted execution envelope A01-BINDING-1.0 (A007 s.3), built by the pipeline, never by "
        "the solver: case and snapshot identity, contract, request-time clock, solver identity, "
        "representation identity and lift mapping.",
    ),
    "verification_result.schema.json": (
        VerificationResult,
        "serialization",
        "Common verifier result A01-VERIFIER-1.0 under rejection policy A01-REJECT-1.0 (A007 "
        "s.4, s.8). Delivery enforcement only; not a quality or usefulness judgement.",
    ),
    "delivered_output.schema.json": (
        DeliveredOutput,
        "serialization",
        "Final SIMULATED delivered output A01-DELIVERED-1.0 (A007 s.7). ARTIFICIAL synthetic; "
        "never operational maritime advice.",
    ),
    "run_record.schema.json": (
        FinalizedRunRecord,
        "serialization",
        "Finalized offline run record A01-RUN-1.0 (A007 s.15): raw response, parse result, "
        "binding, verification, delivered output, stage timings. Finalized BEFORE any protected "
        "reference is read.",
    ),
    "run_score.schema.json": (
        RunScore,
        "serialization",
        "EVALUATION-ONLY independent run score A01-SCORING-1.0 (A007 s.9-13), computed from a "
        "finalized run record and the PROTECTED A01-REF-1.1 reference. Never solver-facing.",
    ),
    "run_score_v1_1.schema.json": (
        RunScoreV11,
        "serialization",
        "EVALUATION-ONLY run score A01-SCORING-1.1 (Amendment 010 s.3-4): the frozen "
        "A01-SCORING-1.0 score plus the three-valued delivery attribution and the "
        "fixed-point-only abstraction status. Never solver-facing.",
    ),
    "metric_value.schema.json": (
        MetricValue,
        "serialization",
        "EVALUATION-ONLY metric value A01-METRICS-1.0 (A007 s.14): exact rational numerator, "
        "denominator and value with explicit status for undefined or unavailable values.",
    ),
    "run_record_v1_1.schema.json": (
        FinalizedRunRecordV11,
        "serialization",
        "Finalized instrumented attempt record A01-RUN-1.1 (A008 s.5-16): adapter identity, "
        "inference configuration, invocation policy and short-circuit record, prompt and token "
        "counts with status, solver versus external response, parse, verification, delivery "
        "attribution, non-overlapping stage timings, memory and energy observations. The "
        "content hash excludes timings and resources. Finalized BEFORE any reference is read.",
    ),
    "adapter_identity.schema.json": (
        AdapterIdentity,
        "validation",
        "Solver adapter identity A01-ADAPTER-1.0 (A008 s.5). Scripted mocks are NOT AI.",
    ),
    "inference_config.schema.json": (
        InferenceConfig,
        "validation",
        "Declared inference configuration A01-INFERENCE-1.0 (A008 s.5): no constrained "
        "decoding, no structured-output grammar, no retries in this version.",
    ),
    "model_register.schema.json": (
        ModelRegister,
        "validation",
        "Provisional model bands and model manifests A01-MODEL-REGISTER-0.1 / "
        "A01-MODEL-MANIFEST-1.0 (A008 s.6). Bands are not validated capability levels; no model "
        "is selected in P3.6.",
    ),
    "hardware_profile.schema.json": (
        HardwareProfile,
        "validation",
        "Hardware profile A01-HARDWARE-1.0 (A008 s.12): DEV_HOST observed; BENCHMARK_HOST and "
        "TARGET_EDGE_PROFILE declared only (Pass 4). No host name, user name or path.",
    ),
    "resource_metric.schema.json": (
        ResourceMetric,
        "serialization",
        "EVALUATION-ONLY resource metric A01-RESOURCE-METRICS-1.0 (A008 s.17): exact "
        "frequencies and nearest-rank quantiles with explicit unavailable statuses.",
    ),
    "experiment_config.schema.json": (
        ExperimentConfig,
        "validation",
        "A01-EXPERIMENT-CONFIG-1.0 (A009). DEVELOPMENT ONLY: B0 and scripted mocks; fixture and "
        "smoke splits; resource thresholds NOT_SET_PASS_4.",
    ),
    "execution_artifact.schema.json": (
        ExecutionArtifact,
        "validation",
        "A01-EXEC-ARTIFACT-1.0 (A009/R8-05): finalized A01-RUN-1.1 record with content hash "
        "(excludes measurements) and full artifact SHA-256 (includes measurements).",
    ),
    "lm_execution_binding.schema.json": (
        LMExecutionBinding,
        "validation",
        "A01-BINDING-1.1 (A009/LM-BIND). Tested with ARTIFICIAL manifests only; real model "
        "execution requires a researcher approval (Pass 4). A01-BINDING-1.0 is unchanged.",
    ),
    "model_approval.schema.json": (
        ModelApproval,
        "validation",
        "A01-MODEL-APPROVAL-1.0 (A009): researcher approval of one selected model manifest. "
        "No approval exists through P3.7.",
    ),
}


def render(model: type[BaseModel], mode: Mode, description: str) -> str:
    schema: dict[str, Any] = model.model_json_schema(mode=mode)
    schema = {
        "$schema": DIALECT,
        "$comment": "GENERATED by scripts/export_schemas.py from the Pydantic models; do not edit.",
        **schema,
        "description": description,
    }
    return json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def expected_files() -> dict[str, str]:
    return {name: render(*spec) for name, spec in SCHEMAS.items()}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    check = "--check" in args
    stale: list[str] = []
    for name, text in expected_files().items():
        path = SCHEMA_DIR / name
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append(name)
            if not check:
                path.write_text(text, encoding="utf-8")
    if check:
        for name in stale:
            print(f"STALE  schemas/{name}")
        print(f"{len(SCHEMAS)} schemas checked, {len(stale)} stale")
        return 1 if stale else 0
    print(f"{len(SCHEMAS)} schemas generated ({len(stale)} changed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
