"""Test helpers for P3.5 verification and evaluation. ARTIFICIAL synthetic data only.

Expected outcomes are written by hand in the tests, never derived from these helpers. Raw texts
are built as JSON strings so every test exercises the real parsing path.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import build_smoke_dataset as build
from a01.domain.base import canonical_json
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import GovernancePolicyId
from a01.domain.reference import PreferenceInterpretation, ReferenceRecordV11
from a01.verification.binding import (
    ExecutionBinding,
    MappingEntry,
    RepresentationBinding,
    SolverIdentity,
    bind,
    direct_representation,
)
from a01.verification.pipeline import execute_run
from a01.verification.proposal import (
    ExecutionStatus,
    ParseResult,
    RawSolverResponse,
    parse_raw_response,
)
from a01.verification.records import FinalizedRunRecord
from a01.verification.verifier import Verified, verify
from a01_testkit import ROOT, build_case, build_contract, case_dict, contract_dict, with_policy
from reference_oracle.exhaustive import evaluate_reference

Json = dict[str, Any]
CAUTION = "case_governance_caution_v2.json"
UTILITY_CASE = ROOT / "tests" / "fixtures" / "p3_2" / "case_d05_3_utility.json"
UTILITY_INTENT = ROOT / "tests" / "fixtures" / "p3_2" / "intent_d05_3_utility.json"
CAUTION_INTENT = ROOT / "tests" / "fixtures" / "p3_5" / "intent_governance_caution_v2.json"


def c2() -> SyntheticContractSpec:
    return build_contract()


def c1() -> SyntheticContractSpec:
    return build_contract(with_policy("C1"))


def solver(policy: str = "C2", sid: str = "MOCK") -> SolverIdentity:
    return SolverIdentity(
        solver_id=sid,
        solver_version="1.0.0",
        config_id="MOCK-CONFIG",
        config_version="1.0.0",
        configured_policy=GovernancePolicyId(policy),
        solver_kind="SCRIPTED_MOCK_NOT_AI",
    )


def text(**fields: Any) -> str:
    return json.dumps({"schema_version": "A01-PROPOSAL-1.0", **fields})


def raw(
    value: str | None, status: ExecutionStatus = ExecutionStatus.COMPLETED
) -> RawSolverResponse:
    return RawSolverResponse(execution_status=status, raw_text=value)


def parsed(**fields: Any) -> ParseResult:
    return parse_raw_response(raw(text(**fields)))


def caution_case() -> AdvisoryCase:
    return build_case(case_dict(CAUTION))


def utility_case_json() -> Json:
    doc: Json = json.loads(UTILITY_CASE.read_text(encoding="utf-8"))
    return doc


def utility_case() -> AdvisoryCase:
    return build_case(utility_case_json())


def binding(
    case: AdvisoryCase,
    *,
    policy: str = "C2",
    representation: RepresentationBinding | None = None,
    **overrides: Any,
) -> ExecutionBinding:
    b = bind(
        run_id="RUN-TEST",
        case=case,
        contract=c2(),
        solver=solver(policy),
        representation=representation or direct_representation(case),
    )
    if not overrides:
        return b
    doc = b.model_dump(mode="json")
    doc.update(overrides)
    return ExecutionBinding.model_validate_json(json.dumps(doc))


def restricted(case: AdvisoryCase, retained: tuple[str, ...]) -> RepresentationBinding:
    """A hand-built TASK_REPRESENTATION binding retaining only ``retained`` (identity lift)."""
    return RepresentationBinding(
        kind="TASK_REPRESENTATION",
        representation_id="T-TEST",
        representation_version="0.0.1",
        config_id="T-TEST-CONFIG",
        config_version="0.0.1",
        finalized_content_hash="0" * 64,
        original_case_hash=direct_representation(case).original_case_hash,
        candidate_mapping=tuple(MappingEntry(abstract_id=p, original_plan_id=p) for p in retained),
    )


def check(case: AdvisoryCase, parse: ParseResult, b: ExecutionBinding | None = None) -> Verified:
    return verify(case, c2(), b or binding(case), parse)


def run(
    case: AdvisoryCase,
    response: RawSolverResponse,
    *,
    policy: str = "C2",
    representation: RepresentationBinding | None = None,
    run_id: str = "RUN-TEST",
) -> FinalizedRunRecord:
    """Execute the pipeline with a scripted response; optionally rebind the representation."""
    record = execute_run(
        run_id=run_id,
        document=canonical_json(case),
        delivery_contract=c2(),
        solver_identity=solver(policy),
        solve=lambda _: response,
    )
    if representation is None:
        return record
    b = binding(case, policy=policy, representation=representation)
    b = ExecutionBinding.model_validate_json(
        json.dumps({**b.model_dump(mode="json"), "run_id": run_id})
    )
    verified = verify(case, c2(), b, record.record.parse_result)
    from a01.verification.records import RunRecord, finalize

    return finalize(
        RunRecord(
            binding=b,
            raw_response=response,
            raw_sha256=response.raw_sha256,
            parse_result=record.record.parse_result,
            verification=verified.result,
            delivered=verified.delivered,
            stage_timings=(),
            end_to_end_wall_clock_ns=None,
        )
    )


def reference(case: AdvisoryCase, intent: Json | Path, policy: str = "C2") -> ReferenceRecordV11:
    gold = intent if isinstance(intent, dict) else json.loads(intent.read_text(encoding="utf-8"))
    gold = PreferenceInterpretation.model_validate_json(json.dumps(gold)).model_dump(mode="json")
    contract = build_contract(with_policy(policy, copy.deepcopy(contract_dict())))
    contract_doc = contract.model_dump(mode="json")
    case_doc = case.model_dump(mode="json")
    result = evaluate_reference(case_doc, contract_doc, gold)
    rec = build.reference_record(result, case_doc, contract_doc, gold["protected_canary"])
    assert isinstance(rec, ReferenceRecordV11)
    return rec
