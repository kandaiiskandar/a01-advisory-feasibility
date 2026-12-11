"""Build the disposable A01-SYN smoke dataset (P3.2e; A004/DS-03..DS-09). ARTIFICIAL.

generate (a01.generators) -> strict schema validation -> independent oracle (reference_oracle)
-> independent family invariant -> public-export validation -> bounded retry (every attempt
logged) -> grouped partitioning (all SMOKE) -> deterministic export -> three manifests.

Outputs (DR20: payloads stay outside Git, ``*.manifest.json`` is committed):
  <root>/data/synthetic/smoke_v1/                public, solver-visible cases
  <root>/data/administrative/smoke_v1/           administrative metadata and generation log
  <root>/data/protected_references/smoke_v1/     protected gold interpretations and references

``--output-root DIR`` writes the same tree under DIR (used by the determinism test). No timestamp
is written, so a rebuild from the same source, configuration and seed is byte-identical. This
script never calls the production contract evaluator (see compare_production_oracle.py).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # the oracle is a top-level package outside the wheel
    sys.path.insert(0, str(ROOT))

from a01.domain.administration import CaseAdministration, SourceProvenance  # noqa: E402
from a01.domain.artifacts import (  # noqa: E402
    AccessClassification,
    ArtifactCounts,
    ArtifactKind,
    ArtifactManifest,
    ContractIdentity,
    GeneratorIdentity,
    Purpose,
)
from a01.domain.contract import SyntheticContractSpec  # noqa: E402
from a01.domain.enums import Partition, Track  # noqa: E402
from a01.domain.reference import ReferenceRecord, ReferenceRecordV11  # noqa: E402
from a01.generators.export import case_problems, validate_public_lines  # noqa: E402
from a01.generators.manifests import (  # noqa: E402
    canonical,
    file_entry,
    json_bytes,
    jsonl_bytes,
    manifest_bytes,
    sha256_bytes,
    source_identity,
)
from a01.generators.profiles import GOVERNANCE, INCOMPATIBLE, measure  # noqa: E402
from a01.generators.splitting import GroupKeys, leakage_components, smoke_assignment  # noqa: E402
from a01.generators.synthetic import (  # noqa: E402
    GENERATOR_NAME,
    GENERATOR_VERSION,
    GeneratedCase,
    GenerationInfeasibleError,
    generate_case,
)
from reference_oracle import LEGACY_ORACLE_VERSION  # noqa: E402
from reference_oracle.exhaustive import OracleResult, evaluate_reference  # noqa: E402
from reference_oracle.family_invariants import check_family  # noqa: E402

CONFIG = Path("configs/generation/smoke_v1.json")
REFERENCE_SEMANTICS = LEGACY_ORACLE_VERSION
"""smoke_v1 is frozen (A005): it is rebuilt only with the P3.2 reference semantics it was made
with, so its payload hashes stay reproducible. New datasets use the current oracle semantics."""
SOURCE_FILES = (
    *(
        f"src/a01/generators/{n}.py"
        for n in (
            "__init__",
            "export",
            "manifests",
            "profiles",
            "splitting",
            "synthetic",
            "templates",
        )
    ),
    *(
        f"src/a01/domain/{n}.py"
        for n in (
            "administration",
            "artifacts",
            "base",
            "candidate",
            "case",
            "contract",
            "enums",
            "evidence",
            "preferences",
            "reference",
        )
    ),
    *(
        f"reference_oracle/{n}.py"
        for n in (
            "__init__",
            "contract_reference",
            "exhaustive",
            "family_invariants",
            "outputs",
            "preference_reference",
        )
    ),
    "scripts/build_smoke_dataset.py",
    "configs/contracts/sc_syn_fixture_v2.json",
)
LIMITATIONS = (
    "ARTIFICIAL synthetic smoke data: contract-relative conformance only; no maritime meaning, "
    "no operational safety claim, independent operational reference NOT_APPLICABLE.",
    "Disposable: generated from the master seed published in D05 Pass 3; never held-out data.",
    "Preference text is template-generated and not reviewed by native speakers (UR10 open).",
    "Complexity profiles are provisional (D05.2); n_e, n_o, d, b and l are not measured; the K3 "
    "clause target 7-10 is unattainable with the frozen five-component contract (A004 NQ-5).",
)


@dataclass(frozen=True)
class Accepted:
    generated: GeneratedCase
    result: OracleResult


def _frac(value: Fraction | None) -> str | None:
    return None if value is None else f"{value.numerator}/{value.denominator}"


def reference_record(
    r: OracleResult, case: dict[str, Any], contract: dict[str, Any], canary: str
) -> ReferenceRecord:
    """A01-REF-1.0 for the legacy P3.2 semantics; A01-REF-1.1 (A005) for current semantics."""
    c, pref, out = r.contract, r.preferences, r.outputs
    valid = c.evidence.validity == "VALID"
    doc = {
        "schema_version": "A01-REF-1.0",
        "case_id": r.case_id,
        "oracle_version": r.oracle_version,
        "rubric_version": "A01-RUBRIC-1.0",
        "case_schema_version": case["schema_version"],
        "contract_id": contract["contract_id"],
        "contract_version": contract["version"],
        "evaluation_clock": "REQUEST_TIME",
        "evaluation_time": r.evaluation_time,
        "governance_state": c.governance_state,
        "governance_policy_id": c.policy_id,
        "evidence_validity": c.evidence.validity,
        "evidence_problems": list(c.evidence.problems),
        "plausible_state_ids": list(c.evidence.plausible_state_ids) if valid else None,
        "trip_admissible_ids": c.trip_admissible_ids,
        "non_exposure_admissible_ids": c.non_exposure_admissible_ids,
        "robust_admissible_ids": c.robust_admissible_ids,
        "scope_permitted_ids": c.scope_permitted_ids,
        "effective_admissible_ids": c.effective_admissible_ids,
        "candidates": [
            {
                "plan_id": x.plan_id,
                "advice_kind": x.advice_kind,
                "exposure_assessment": x.exposure_assessment,
                "contract_result": x.contract_result,
                "inside_horizon": x.inside_horizon,
                "supported_variable_ids": x.supported_variable_ids,
                "candidate_state_ids": x.candidate_state_ids,
                "applicable_component_ids": x.applicable_component_ids,
                "trip_admissible": x.trip_admissible,
                "non_exposure_admissible": x.non_exposure_admissible,
                "rho_derived": x.rho_derived,
                "scope_problems": x.scope_problems,
                "declaration_consistent": x.declaration_consistent,
                "scope_permitted": x.scope_permitted,
                "effective_admissible": x.effective_admissible,
            }
            for x in c.candidates
        ],
        "utility_mode": pref.utility_mode,
        "interpretations": [
            {
                "interpretation_id": i.interpretation_id,
                "hard_eligible_ids": i.hard_eligible_ids,
                "candidate_utilities": [
                    {"plan_id": pid, "hard_status": dict(i.hard_status)[pid], "utility": _frac(u)}
                    for pid, u in i.utilities
                ],
                "optimal_utility": _frac(i.optimal_utility),
                "useful_trip_ids": i.useful_trip_ids,
                "delay_usefulness": i.delay_usefulness,
                "useful_ids": i.useful_ids,
            }
            for i in pref.interpretations
        ],
        "material_ambiguity": pref.material_ambiguity,
        "useful_ids": pref.useful_ids,
        "regret_defined": pref.regret_defined,
        "pattern_status": out.pattern_status,
        "acceptable_patterns": [{"status": s, "plan_id": p} for s, p in out.acceptable_patterns],
        "population_class": out.population_class,
        "independent_operational_reference": "NOT_APPLICABLE",
        "pattern_scope_note": "STATUS_AND_PLAN_ONLY_REASON_CODES_DEFERRED_UR11",
        "protected_canary": canary,
    }
    if r.oracle_version == LEGACY_ORACLE_VERSION:
        return ReferenceRecord.model_validate_json(json.dumps(doc))
    doc["schema_version"] = "A01-REF-1.1"
    doc["postponement_ambiguity"] = pref.postponement_ambiguity
    doc["required_reason"] = out.required_reason
    return ReferenceRecordV11.model_validate_json(json.dumps(doc))


def _git(root: Path) -> tuple[str, bool]:
    try:
        head = subprocess.run(  # noqa: S603 - constant arguments only
            ["git", "-C", str(root), "rev-parse", "HEAD"],  # noqa: S607 - fixed argv, no shell
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        dirty = bool(
            subprocess.run(  # noqa: S603 - constant arguments only
                ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"],  # noqa: S607
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        )
    except (OSError, subprocess.CalledProcessError):
        return "0" * 40, True
    return head, dirty


class FrozenDatasetError(RuntimeError):
    """Refusal to overwrite the frozen in-tree smoke_v1 artifacts (A005)."""


def build(output_root: Path, git_identity: tuple[str, bool] | None = None) -> dict[str, Any]:
    config = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))
    if output_root.resolve() == ROOT.resolve() and any(
        (ROOT / d / f"smoke_v1.{k}.manifest.json").exists() for k, d in config["outputs"].items()
    ):
        raise FrozenDatasetError(
            "smoke_v1 is frozen (A005): its committed manifests are historical records. "
            "Rebuild into another --output-root and compare the payload hashes."
        )
    contract_path = ROOT / config["contract_path"]
    contract = SyntheticContractSpec.model_validate_json(contract_path.read_text(encoding="utf-8"))
    contract_doc = contract.model_dump(mode="json")
    log: list[dict[str, Any]] = []
    cells: list[dict[str, Any]] = []
    accepted: list[Accepted] = []
    for family in config["families"]:
        for profile in config["profiles"]:
            cell: dict[str, Any] = {
                "scenario_family_id": family,
                "complexity_profile_id": profile,
                "governance_state": GOVERNANCE[(family, profile)],
            }
            if (family, profile) in INCOMPATIBLE:
                cells.append(
                    cell
                    | {
                        "status": "INCOMPATIBLE",
                        "reason": INCOMPATIBLE[(family, profile)],
                        "case_id": None,
                        "attempts": 0,
                    }
                )
                continue
            outcome = None
            for attempt in range(config["max_attempts_per_cell"]):
                entry: dict[str, Any] = {
                    "scenario_family_id": family,
                    "complexity_profile_id": profile,
                    "attempt": attempt,
                }
                try:
                    g = generate_case(family, profile, config["master_seed"], attempt)
                except GenerationInfeasibleError as exc:
                    log.append(entry | {"outcome": "REJECTED", "reason": str(exc), "case_id": None})
                    continue
                entry |= {"seed": g.seed, "case_id": g.case["case_id"]}
                problems = case_problems(canonical(g.case), [g.intent["protected_canary"]])
                if problems:
                    log.append(
                        entry
                        | {
                            "outcome": "REJECTED",
                            "reason": "EXPORT_INVALID: " + "; ".join(problems),
                        }
                    )
                    continue
                result = evaluate_reference(g.case, contract_doc, g.intent, REFERENCE_SEMANTICS)
                ok, detail = check_family(family, result, g.case, g.intent)
                if not ok:
                    log.append(
                        entry | {"outcome": "REJECTED", "reason": f"INVARIANT_FAILED: {detail}"}
                    )
                    continue
                if result.outputs.pattern_status != "DEFINED":
                    log.append(
                        entry
                        | {
                            "outcome": "REJECTED",
                            "reason": f"PATTERNS_{result.outputs.pattern_status}",
                        }
                    )
                    continue
                log.append(entry | {"outcome": "ACCEPTED", "reason": detail})
                accepted.append(Accepted(g, result))
                outcome = g.case["case_id"]
                break
            cells.append(
                cell
                | {
                    "status": "GENERATED" if outcome else "FAILED_AFTER_MAX_ATTEMPTS",
                    "reason": None,
                    "case_id": outcome,
                    "attempts": sum(
                        1
                        for e in log
                        if e["scenario_family_id"] == family
                        and e["complexity_profile_id"] == profile
                    ),
                }
            )
    if len(accepted) > config["maximum_cases"]:
        raise SystemExit(f"{len(accepted)} cases exceed the authorized maximum")

    keys = [
        GroupKeys(
            a.generated.case["case_id"], a.generated.template_group_id, a.generated.parent_group_id
        )
        for a in accepted
    ]
    components = leakage_components(keys)
    partitions = smoke_assignment(components)
    accepted.sort(key=lambda a: a.generated.case["case_id"])

    public_cases, admins, intents, references, checks = [], [], [], [], []
    for a in accepted:
        g, r = a.generated, a.result
        cid = g.case["case_id"]
        plausible = (
            len(r.contract.evidence.plausible_state_ids)
            if r.contract.evidence.validity == "VALID"
            else None
        )
        admin = CaseAdministration(
            schema_version="A01-ADMIN-1.1",
            case_id=cid,
            track=Track.SYN,
            scenario_family_id=g.family,
            template_group_id=g.template_group_id,
            parent_group_id=g.parent_group_id,
            complexity_profile_id=g.profile,
            source_provenance=SourceProvenance(
                kind="SYNTHETIC_GENERATOR", generator_version=GENERATOR_VERSION, seed=g.seed
            ),
            partition=partitions[cid],
            leakage_component_id=components[cid],
            measured_complexity=measure(g.case, g.intent, contract_doc, g.profile, plausible),
        )
        public_cases.append(g.case)
        admins.append(admin.model_dump(mode="json"))
        intents.append(g.intent)
        references.append(
            reference_record(r, g.case, contract_doc, g.intent["protected_canary"]).model_dump(
                mode="json"
            )
        )
        checks.append(
            {
                "case_id": cid,
                "scenario_family_id": g.family,
                "invariant": "PASS",
                "detail": check_family(g.family, r, g.case, g.intent)[1],
                "governance_state": g.governance,
                "role_plan": list(g.role_plan),
            }
        )

    dirs = {k: output_root / v for k, v in config["outputs"].items()}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    payloads = {
        ("public", "cases.jsonl"): jsonl_bytes(public_cases),
        ("administrative", "case_administration.jsonl"): jsonl_bytes(admins),
        ("administrative", "generation_log.jsonl"): jsonl_bytes(log),
        ("administrative", "cells.json"): json_bytes(cells),
        ("protected", "preference_interpretations.jsonl"): jsonl_bytes(intents),
        ("protected", "references.jsonl"): jsonl_bytes(references),
        ("protected", "invariant_checks.jsonl"): jsonl_bytes(checks),
    }
    for (kind, name), data in payloads.items():
        (dirs[kind] / name).write_bytes(data)

    lines = payloads[("public", "cases.jsonl")].decode("utf-8").splitlines()
    leaks = validate_public_lines(lines, [i["protected_canary"] for i in intents])
    if leaks:
        raise SystemExit(f"public export rejected: {leaks}")

    head, dirty = git_identity or _git(ROOT)
    source = source_identity(ROOT, SOURCE_FILES, head, dirty)
    contract_identity = ContractIdentity(
        contract_id=contract.contract_id,
        version=contract.version,
        sha256=sha256_bytes(contract_path.read_bytes()),
    )
    config_sha = sha256_bytes((ROOT / CONFIG).read_bytes())
    rejected = sum(1 for e in log if e["outcome"] == "REJECTED")
    n_parents = len({a.generated.parent_group_id for a in accepted})
    n_templates = len({a.generated.template_group_id for a in accepted})
    n_components = len(set(components.values()))
    common: dict[str, Any] = {
        "schema_version": "A01-ARTIFACT-1.0",
        "artifact_version": config["config_version"],
        "dataset_track": Track.SYN,
        "purpose": Purpose.SMOKE,
        "case_schema_version": "A01-1.3",
        "contract": contract_identity,
        "evaluation_clock": "REQUEST_TIME",
        "generator": GeneratorIdentity(name=GENERATOR_NAME, version=GENERATOR_VERSION),
        "source_identity": source,
        "limitations": LIMITATIONS,
    }
    specs = {
        "public": (
            ArtifactKind.PUBLIC_DATASET,
            AccessClassification.PUBLIC_SOLVER_VISIBLE,
            "A01-SYN-SMOKE-PUBLIC",
            ArtifactCounts(cases=len(accepted)),
            False,
        ),
        "administrative": (
            ArtifactKind.ADMINISTRATIVE_METADATA,
            AccessClassification.ADMINISTRATIVE,
            "A01-SYN-SMOKE-ADMIN",
            ArtifactCounts(
                cases=len(accepted),
                parent_groups=n_parents,
                template_groups=n_templates,
                leakage_components=n_components,
                rejected_attempts=rejected,
            ),
            True,
        ),
        "protected": (
            ArtifactKind.PROTECTED_REFERENCE,
            AccessClassification.PROTECTED,
            "A01-SYN-SMOKE-PROTECTED",
            ArtifactCounts(cases=len(accepted)),
            True,
        ),
    }
    manifests: dict[str, ArtifactManifest] = {}
    for kind, (akind, access, aid, counts, secret) in specs.items():
        names = sorted(n for (k, n) in payloads if k == kind)
        manifest = ArtifactManifest(
            **common,
            artifact_id=aid,
            artifact_kind=akind,
            access_classification=access,
            generation_config_sha256=config_sha if secret else None,
            random_seed=config["master_seed"] if secret else None,
            files=tuple(file_entry(dirs[kind], n) for n in names),
            counts=counts,
        )
        manifests[kind] = manifest
        (dirs[kind] / f"smoke_v1.{kind}.manifest.json").write_bytes(manifest_bytes(manifest))
    return {
        "cases": len(accepted),
        "cells": cells,
        "rejected_attempts": rejected,
        "leakage_components": n_components,
        "partitions": sorted({p.value for p in partitions.values()}),
        "manifests": {k: sha256_bytes(manifest_bytes(m)) for k, m in manifests.items()},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    summary = build(args.output_root)
    status: dict[str, int] = {}
    for cell in summary["cells"]:
        status[cell["status"]] = status.get(cell["status"], 0) + 1
    print(
        f"cases={summary['cases']} cells={status} rejected_attempts={summary['rejected_attempts']} "
        f"leakage_components={summary['leakage_components']} partitions={summary['partitions']}"
    )
    assert Partition.SMOKE.value in summary["partitions"]  # noqa: S101
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
