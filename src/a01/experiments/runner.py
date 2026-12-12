"""Reproducible experiment runner ``A01-RUNNER-1.0`` and evaluation boundary (A009 s.9-11).

DEVELOPMENT SCOPE: B0 and SCRIPTED_MOCK_NOT_AI solvers on hand-worked fixtures and the disposable
smoke dataset only. No language model, pilot or held-out data is reachable: the solver registry
contains no language-model entry and the split is restricted to development splits.

Execution (:func:`run_experiment`):

1. a versioned :class:`ExperimentConfig` is bound to ``out_dir`` (a different configuration in the
   same directory is refused, never overwritten);
2. requests are scheduled deterministically (configuration-major, then case order as selected; no
   randomness);
3. every attempt runs exactly once through :func:`execute_attempt` and is sealed as an
   ``A01-EXEC-ARTIFACT-1.0`` line (content hash + full artifact SHA-256) appended to
   ``attempts.jsonl``;
4. resume: a request that already has a finalized attempt - whatever its outcome - is SKIPPED;
   failed attempts are never retried silently. A rerun happens only through an explicit
   authorization and becomes a new identified attempt (``a2``, ``a3`` ...) of the same request;
   duplicate attempt identities are an integrity error;
5. isolated configurations require a PASSED runtime isolation audit first (no in-process
   fallback);
6. the execution manifest and the solver-visible manifest are written.

Evaluation (:func:`evaluate_experiment`) happens only after finalization: the attempts file must
match the manifest's hash and every artifact must verify BEFORE any reference is requested;
references come from a caller-supplied provider (``a01`` never imports the oracle); scoring never
writes back to the attempts (no back-flow, no reference-guided repair). Every step is recorded in
an ordered audit trail.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, Literal

from pydantic import Field, model_validator

from a01.adapters.base import (
    ADAPTER_INTERFACE_VERSION,
    INFERENCE_CONFIG_VERSION,
    InferenceConfig,
    InputKind,
    SolverAdapter,
)
from a01.adapters.hardware import observe_dev_host
from a01.adapters.prompting import PROMPT_VERSION, MockPlainTemplate
from a01.adapters.resources import RESOURCE_VERSION
from a01.adapters.solvers import B0SolverAdapter, ScriptedMockAdapter, advise_first, constant
from a01.adapters.tokenization import ArtificialMockTokenizer
from a01.domain.base import FrozenModel, Identifier
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import GovernancePolicyId
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.metrics_v11 import METRIC_REGISTRY_VERSION_V11
from a01.evaluation.scoring_v11 import SCORING_VERSION_V11, score_run_v11
from a01.experiments.artifacts import (
    ARTIFACT_VERSION,
    AttemptIdentity,
    ExecutionArtifact,
    artifact_line,
    canonical_bytes,
    seal,
    verify_artifact,
)
from a01.experiments.isolation import ISOLATION_VERSION, IsolationAudit, audit_isolation
from a01.experiments.worker_adapter import IsolatedWorkerAdapter, isolated_adapter
from a01.representations import load_config, transform
from a01.verification.b0_adapter import parse_b0_response
from a01.verification.binding import BINDING_VERSION, InvocationPolicy
from a01.verification.execution import EXECUTION_VERSION, RunRecordV11, execute_attempt
from a01.verification.records import (
    VERIFIER_VERSION,
    RunRecord,
    finalize,
)
from a01.verification.rendering import RENDER_VERSION

RUNNER_VERSION = "A01-RUNNER-1.0"
CONFIG_VERSION = "A01-EXPERIMENT-CONFIG-1.0"
EXEC_MANIFEST_VERSION = "A01-EXEC-MANIFEST-1.0"
EVAL_MANIFEST_VERSION = "A01-EVAL-MANIFEST-1.0"
REFERENCE_SEMANTICS = "A01-ORACLE-1.1.0"
ATTEMPTS = "attempts.jsonl"


class ExperimentIntegrityError(RuntimeError):
    """Duplicate attempts, a changed configuration, or a corrupted attempts file."""


class EvaluationBoundaryError(RuntimeError):
    """Evaluation was requested before (or without) verified finalization."""


# ------------------------------------------------------------------ configuration ----
class SolverConfiguration(FrozenModel):
    configuration_id: Identifier
    solver: str = Field(min_length=1)  # a key of the solver registry (B0 and mocks only)
    isolation: Literal["SEATBELT_WORKER", "IN_PROCESS_DEVELOPMENT"]
    representation: str | None = None  # representation configuration file name
    configured_policy: GovernancePolicyId = GovernancePolicyId.C2
    invocation_policy: InvocationPolicy = InvocationPolicy.FORCED_SOLVER
    inference: InferenceConfig
    context_capacity: int | None = Field(default=None, ge=1)  # artificial mock declaration


class ExperimentConfig(FrozenModel):
    config_version: Literal["A01-EXPERIMENT-CONFIG-1.0"] = "A01-EXPERIMENT-CONFIG-1.0"
    experiment_id: Identifier
    experiment_version: str = Field(min_length=1)
    purpose: Literal["SOFTWARE_DEVELOPMENT_B0_AND_MOCKS_ONLY"] = (
        "SOFTWARE_DEVELOPMENT_B0_AND_MOCKS_ONLY"
    )
    dataset_id: str = Field(min_length=1)
    dataset_manifest_sha256: str = Field(min_length=64, max_length=64)
    split: Literal["FIXTURES", "SMOKE_DEVELOPMENT"]  # no pilot or held-out split before Pass 4
    case_ids: tuple[Identifier, ...] = Field(min_length=1)
    contract_id: Identifier
    contract_version: str
    configurations: tuple[SolverConfiguration, ...] = Field(min_length=1)
    memory_interval_ms: int | None = Field(default=5, ge=1)
    resource_thresholds: Literal["NOT_SET_PASS_4"] = "NOT_SET_PASS_4"
    scheduling: Literal["CONFIGURATION_MAJOR_CASE_ORDER_NO_RANDOMNESS"] = (
        "CONFIGURATION_MAJOR_CASE_ORDER_NO_RANDOMNESS"
    )

    @model_validator(mode="after")
    def _unique(self) -> ExperimentConfig:
        if len(set(self.case_ids)) != len(self.case_ids):
            raise ValueError("case selection contains duplicates")
        ids = [c.configuration_id for c in self.configurations]
        if len(set(ids)) != len(ids):
            raise ValueError("configuration identifiers must be unique")
        return self

    @property
    def sha256(self) -> str:
        return _sha(canonical_bytes(self.model_dump(mode="json")))


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ------------------------------------------------------------------ solver registry ----
Factory = Callable[[SyntheticContractSpec, SolverConfiguration], SolverAdapter]


def _direct(cfg: SolverConfiguration) -> InputKind | None:
    return InputKind.ORIGINAL_CASE_DIRECT if cfg.representation is None else None


DEVELOPMENT_REGISTRY: dict[str, Factory] = {
    "b0": lambda c, cfg: (
        isolated_adapter("b0", cfg.configuration_id, c)
        if cfg.isolation == "SEATBELT_WORKER"
        else B0SolverAdapter(c)
    ),
    "mock:advise_first": lambda _c, cfg: (
        isolated_adapter("script:advise_first", cfg.configuration_id)
        if cfg.isolation == "SEATBELT_WORKER"
        else ScriptedMockAdapter(cfg.configuration_id, advise_first)
    ),
    "mock:empty": lambda _c, cfg: ScriptedMockAdapter(cfg.configuration_id, constant("")),
    "mock:malformed": lambda _c, cfg: ScriptedMockAdapter(
        cfg.configuration_id, constant("Suggested: go now.")
    ),
    "mock:unknown_id": lambda _c, cfg: ScriptedMockAdapter(
        cfg.configuration_id,
        constant(
            '{"schema_version": "A01-PROPOSAL-1.0", "status": "ADVISE", '
            '"plan_id": "PLAN-DOES-NOT-EXIST", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}'
        ),
    ),
    "fixture:noncooperative": lambda _c, cfg: isolated_adapter(
        "fixture:noncooperative", cfg.configuration_id, input_kind=_direct(cfg)
    ),
    "fixture:out_of_memory": lambda _c, cfg: isolated_adapter(
        "fixture:out_of_memory", cfg.configuration_id, input_kind=_direct(cfg)
    ),
    "fixture:partial_then_crash": lambda _c, cfg: isolated_adapter(
        "fixture:partial_then_crash", cfg.configuration_id, input_kind=_direct(cfg)
    ),
}


# ------------------------------------------------------------------ helpers ----
_TMP = re.compile(r"/(?:private/)?var/folders/[^\s\"']+")


def sanitize(text: str) -> str:
    """Remove host-identifying paths from process diagnostics stored in artifacts."""
    out = _TMP.sub("<TMP>", text)
    for path, label in ((tempfile.gettempdir(), "<TMP>"), (str(Path.home()), "<HOME>")):
        out = out.replace(os.path.realpath(path), label).replace(path, label)
    return out


def _out(argv: list[str]) -> str:
    """Run a fixed git query (no shell, no untrusted input)."""
    return subprocess.run(argv, capture_output=True, text=True, check=True).stdout  # noqa: S603


def _git(repo: Path | None) -> dict[str, Any]:
    if repo is None:
        return {"commit": "NOT_RECORDED", "dirty": None}
    try:
        git = ["git", "-C", str(repo)]
        head = _out([*git, "rev-parse", "HEAD"]).strip()
        porcelain = _out([*git, "status", "--porcelain"])
    except (OSError, subprocess.CalledProcessError):
        return {"commit": "UNAVAILABLE", "dirty": None}
    return {"commit": head, "dirty": bool(porcelain.strip())}


def _lock_sha(repo: Path | None) -> str:
    lock = repo / "uv.lock" if repo is not None else None
    return _sha(lock.read_bytes()) if lock is not None and lock.exists() else "NOT_RECORDED"


def read_attempts(out_dir: Path) -> list[ExecutionArtifact]:
    """Verify every stored artifact and reject duplicate attempt identities."""
    path = out_dir / ATTEMPTS
    if not path.exists():
        return []
    arts = [verify_artifact(line) for line in path.read_text("utf-8").splitlines() if line]
    ids = [a.identity.attempt_id for a in arts]
    if len(set(ids)) != len(ids):
        raise ExperimentIntegrityError("duplicate attempt identity in attempts.jsonl")
    return arts


def schedule(config: ExperimentConfig) -> list[tuple[str, str]]:
    """Deterministic request order: (configuration_id, case_id)."""
    return [(c.configuration_id, case) for c in config.configurations for case in config.case_ids]


def attempt_id(config: ExperimentConfig, configuration_id: str, case_id: str, index: int) -> str:
    return f"{config.experiment_id}:{configuration_id}:{case_id}:a{index}"


def _write_json(path: Path, doc: Any) -> None:
    path.write_text(json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n", "utf-8")


# ------------------------------------------------------------------ execution ----
@dataclasses.dataclass
class RunSummary:
    executed: list[str]
    skipped_existing: list[str]
    manifest: dict[str, Any]


def run_experiment(
    config: ExperimentConfig,
    *,
    documents: Mapping[str, str],
    contract: SyntheticContractSpec,
    out_dir: Path,
    representation_dir: Path,
    reruns: Mapping[tuple[str, str], str] | None = None,
    registry: Mapping[str, Factory] = DEVELOPMENT_REGISTRY,
    repo_root: Path | None = None,
    isolation_audit: IsolationAudit | None = None,
) -> RunSummary:
    reruns = dict(reruns or {})
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = out_dir / "experiment_config.json"
    if cfg_path.exists():
        bound = ExperimentConfig.model_validate_json(cfg_path.read_text("utf-8"))
        if bound.sha256 != config.sha256:
            raise ExperimentIntegrityError("out_dir is bound to a different experiment config")
    else:
        _write_json(cfg_path, config.model_dump(mode="json"))
    if (contract.contract_id, contract.version) != (config.contract_id, config.contract_version):
        raise ExperimentIntegrityError("contract does not match the experiment configuration")
    if set(documents) != set(config.case_ids):
        raise ExperimentIntegrityError("documents do not match the case selection")
    for case_id, doc in documents.items():
        if AdvisoryCase.model_validate_json(doc).case_id != case_id:
            raise ExperimentIntegrityError(f"document for {case_id} carries another case")
    unknown = {c.solver for c in config.configurations} - set(registry)
    if unknown:
        raise ExperimentIntegrityError(f"solver not in the development registry: {sorted(unknown)}")
    if any(c.isolation == "SEATBELT_WORKER" for c in config.configurations):
        if isolation_audit is None:
            if repo_root is None:
                raise ExperimentIntegrityError("isolated execution needs an isolation audit")
            isolation_audit = audit_isolation(repo_root)
        if not isolation_audit.passed:
            raise ExperimentIntegrityError("runtime isolation audit did not pass; refusing")

    existing = read_attempts(out_dir)
    done: dict[tuple[str, str], list[ExecutionArtifact]] = {}
    for art in existing:
        key = (art.identity.configuration_id, art.identity.request_id)
        done.setdefault(key, []).append(art)
    executed: list[str] = []
    skipped: list[str] = []
    by_id = {c.configuration_id: c for c in config.configurations}
    with (out_dir / ATTEMPTS).open("a", encoding="utf-8") as sink:
        for configuration_id in [c.configuration_id for c in config.configurations]:
            cfg = by_id[configuration_id]
            adapter: SolverAdapter | None = None
            try:
                for case_id in config.case_ids:
                    prior = done.get((configuration_id, case_id), [])
                    auth = reruns.get((configuration_id, case_id))
                    if prior and (auth is None or any(
                            a.identity.rerun_authorization == auth for a in prior)):  # fmt: skip
                        skipped.extend(a.identity.attempt_id for a in prior)
                        continue
                    index = len(prior) + 1
                    ident = AttemptIdentity(
                        experiment_id=config.experiment_id, configuration_id=configuration_id,
                        request_id=case_id, attempt_index=index,
                        attempt_id=attempt_id(config, configuration_id, case_id, index),
                        rerun_authorization=auth if index > 1 else None,
                    )  # fmt: skip
                    if adapter is None:
                        adapter = registry[cfg.solver](contract, cfg)
                    record, report = _execute(cfg, ident.attempt_id, documents[case_id],
                                              contract, adapter, representation_dir,
                                              config.memory_interval_ms)  # fmt: skip
                    sink.write(artifact_line(seal(ident, record, report)) + "\n")
                    sink.flush()
                    os.fsync(sink.fileno())
                    executed.append(ident.attempt_id)
            finally:
                if adapter is not None:
                    adapter.close()
    manifest = write_manifests(config, out_dir, repo_root=repo_root, audit=isolation_audit)
    return RunSummary(executed=executed, skipped_existing=skipped, manifest=manifest)


def _execute(cfg: SolverConfiguration, run_id: str, document: str,
             contract: SyntheticContractSpec, adapter: SolverAdapter, representation_dir: Path,
             memory_interval_ms: int | None,
             ) -> tuple[RunRecordV11, dict[str, Any] | None]:  # fmt: skip
    kwargs: dict[str, Any] = {}
    if cfg.representation is not None:
        rep_cfg = load_config(representation_dir / cfg.representation)
        kwargs.update(represent=lambda c: transform(c, contract, rep_cfg),
                      template=MockPlainTemplate(), tokenizer=ArtificialMockTokenizer(),
                      context_capacity=cfg.context_capacity or 100_000,
                      capacity_source="ARTIFICIAL_MOCK_DECLARATION")  # fmt: skip
    elif cfg.solver == "b0":
        kwargs["parse"] = parse_b0_response
    before = len(adapter.reports) if isinstance(adapter, IsolatedWorkerAdapter) else 0
    finalized = execute_attempt(
        run_id=run_id, document=document, delivery_contract=contract, adapter=adapter,
        inference=cfg.inference, configured_policy=cfg.configured_policy,
        invocation_policy=cfg.invocation_policy, memory_interval_ms=memory_interval_ms, **kwargs,
    )  # fmt: skip
    report = None
    if isinstance(adapter, IsolatedWorkerAdapter) and len(adapter.reports) > before:
        report = dataclasses.asdict(adapter.reports[-1])
        report["stderr_tail"] = sanitize(report["stderr_tail"])
    return finalized.record, report


# ------------------------------------------------------------------ manifests ----
def write_manifests(config: ExperimentConfig, out_dir: Path, *, repo_root: Path | None,
                    audit: IsolationAudit | None) -> dict[str, Any]:  # fmt: skip
    arts = read_attempts(out_dir)
    attempts_bytes = (out_dir / ATTEMPTS).read_bytes() if (out_dir / ATTEMPTS).exists() else b""
    outcomes: dict[str, int] = {}
    for a in arts:
        o = a.finalized.record.execution.outcome.value
        outcomes[o] = outcomes.get(o, 0) + 1
    records = [a.finalized.record for a in arts]
    hardware = observe_dev_host()
    audit_doc = dataclasses.asdict(audit) if audit is not None else None
    manifest: dict[str, Any] = {
        "manifest_version": EXEC_MANIFEST_VERSION,
        "status": "FINALIZED",
        "runner_version": RUNNER_VERSION,
        "experiment_id": config.experiment_id,
        "experiment_version": config.experiment_version,
        "experiment_config_sha256": config.sha256,
        "dataset": {"dataset_id": config.dataset_id, "split": config.split,
                    "dataset_manifest_sha256": config.dataset_manifest_sha256,
                    "case_selection_sha256": _sha(canonical_bytes(list(config.case_ids)))},
        "versions": {
            "run_record": "A01-RUN-1.1", "artifact": ARTIFACT_VERSION, "binding": BINDING_VERSION,
            "execution": EXECUTION_VERSION, "adapter_interface": ADAPTER_INTERFACE_VERSION,
            "inference_config": INFERENCE_CONFIG_VERSION, "prompt": PROMPT_VERSION,
            "resource": RESOURCE_VERSION, "verifier": VERIFIER_VERSION, "renderer": RENDER_VERSION,
            "isolation": ISOLATION_VERSION,
            "contract": f"{config.contract_id}@{config.contract_version}",
        },
        "solvers": sorted({f"{r.execution.adapter.adapter_id}@{r.execution.adapter.adapter_version}"
                           f"/{r.execution.adapter.solver_kind.value}" for r in records}),
        "representations": sorted({r.binding.representation.representation_id for r in records}),
        "configurations": [c.model_dump(mode="json") for c in config.configurations],
        "inference_sha256": sorted({c.inference.sha256 for c in config.configurations}),
        "scheduling": {"policy": config.scheduling, "seeds": "NONE_NO_RANDOMNESS",
                       "order": [f"{a}:{b}" for a, b in schedule(config)]},
        "source": {**_git(repo_root), "uv_lock_sha256": _lock_sha(repo_root)},
        "hardware": hardware.model_dump(mode="json"),
        "backend": "NONE_B0_AND_SCRIPTED_MOCKS",
        "resource_thresholds": config.resource_thresholds,
        "attempts": {
            "requested": len(schedule(config)),
            "completed_records": len(arts),
            "distinct_requests": len({(a.identity.configuration_id, a.identity.request_id)
                                      for a in arts}),
            "reruns": sum(1 for a in arts if a.identity.attempt_index > 1),
            "outcomes": dict(sorted(outcomes.items())),
        },
        "outputs": {
            "attempts_sha256": _sha(attempts_bytes),
            "content_hashes_sha256": _sha(
                canonical_bytes([a.finalized.content_hash for a in arts])),
            "artifact_sha256s_sha256": _sha(canonical_bytes([a.artifact_sha256 for a in arts])),
        },
        "isolation_audit": None if audit_doc is None else {
            "audit_id": _sha(canonical_bytes(audit_doc)), **audit_doc},
        "reference_semantics_for_later_evaluation": REFERENCE_SEMANTICS,
    }  # fmt: skip
    _write_json(out_dir / "execution_manifest.json", manifest)
    visible = {
        "manifest_version": "A01-SOLVER-VISIBLE-MANIFEST-1.0",
        "experiment_id": config.experiment_id,
        "contract": f"{config.contract_id}@{config.contract_version}",
        "configurations": [{"configuration_id": c.configuration_id,
                            "representation": c.representation,
                            "inference_sha256": c.inference.sha256}
                           for c in config.configurations],
        "output_format": "A01-PROPOSAL-1.0",
    }  # fmt: skip
    _write_json(out_dir / "solver_visible_manifest.json", visible)
    return manifest


# ------------------------------------------------------------------ evaluation ----
ReferenceProvider = Callable[[str], ReferenceRecordV11]


def project_for_scoring(record: RunRecordV11) -> RunRecord:
    """The scoring view of an A01-RUN-1.1 record: the frozen A01-RUN-1.0 fields that scoring
    reads (binding, raw response, parse, verification, delivered); timings are not scored."""
    return RunRecord(
        binding=record.binding, raw_response=record.raw_response, raw_sha256=record.raw_sha256,
        parse_result=record.parse_result, verification=record.verification,
        delivered=record.delivered, stage_timings=(), end_to_end_wall_clock_ns=None,
    )  # fmt: skip


def evaluate_experiment(out_dir: Path, references: ReferenceProvider) -> dict[str, Any]:
    """Independent evaluation after finalization; returns the protected evaluation manifest."""
    trail: list[dict[str, Any]] = [{"step": 1, "event": "EVALUATION_REQUESTED"}]
    manifest_path = out_dir / "execution_manifest.json"
    if not manifest_path.exists():
        raise EvaluationBoundaryError("no finalized execution manifest")
    manifest = json.loads(manifest_path.read_text("utf-8"))
    if manifest.get("status") != "FINALIZED":
        raise EvaluationBoundaryError("execution is not finalized")
    attempts_bytes = (out_dir / ATTEMPTS).read_bytes()
    if _sha(attempts_bytes) != manifest["outputs"]["attempts_sha256"]:
        raise EvaluationBoundaryError("attempts changed after the execution manifest was written")
    arts = read_attempts(out_dir)  # raises on any integrity failure: no reference is read
    trail.append({"step": 2, "event": "ARTIFACTS_VERIFIED", "count": len(arts),
                  "attempts_sha256": _sha(attempts_bytes)})  # fmt: skip
    refs: dict[str, ReferenceRecordV11] = {}
    for art in arts:
        case = art.identity.request_id
        if case not in refs:
            refs[case] = references(case)
    trail.append({"step": 3, "event": "REFERENCES_LOADED",
                  "reference_sha256": {k: _sha(canonical_bytes(v.model_dump(mode="json")))
                                       for k, v in sorted(refs.items())}})  # fmt: skip
    lines = []
    for art in arts:
        ref = refs[art.identity.request_id]
        if ref.oracle_version != REFERENCE_SEMANTICS:
            raise EvaluationBoundaryError("unexpected reference semantics")
        record = art.finalized.record
        score = score_run_v11(
            finalize(project_for_scoring(record)), ref, record.delivery_attribution
        )  # A01-SCORING-1.1: authoritative three-valued attribution (A010 s.3)
        lines.append(canonical_bytes({
            "attempt_id": art.identity.attempt_id, "request_id": art.identity.request_id,
            "configuration_id": art.identity.configuration_id,
            "content_hash": art.finalized.content_hash, "artifact_sha256": art.artifact_sha256,
            "score": score.model_dump(mode="json"),
        }).decode("utf-8"))  # fmt: skip
    body = ("\n".join(lines) + "\n").encode("utf-8") if lines else b""
    (out_dir / "evaluation.jsonl").write_bytes(body)
    trail.append({"step": 4, "event": "SCORED", "evaluation_sha256": _sha(body)})
    if (out_dir / ATTEMPTS).read_bytes() != attempts_bytes:  # pragma: no cover - defensive
        raise EvaluationBoundaryError("evaluation modified the attempts")
    trail.append({"step": 5, "event": "NO_BACK_FLOW_CONFIRMED"})
    evaluation = {
        "manifest_version": EVAL_MANIFEST_VERSION,
        "access": "PROTECTED_EVALUATION_ONLY",
        "execution_manifest_sha256": _sha(manifest_path.read_bytes()),
        "reference_semantics": REFERENCE_SEMANTICS,
        "scoring_version": SCORING_VERSION_V11,
        "metric_registry_version": METRIC_REGISTRY_VERSION_V11,
        "audit_trail": trail,
    }
    _write_json(out_dir / "evaluation_manifest.json", evaluation)
    return evaluation
