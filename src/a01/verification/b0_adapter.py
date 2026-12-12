"""B0 adapter: provisional ``A01-B0-RAW-0.2`` proposal -> common ``A01-PROPOSAL-1.0`` (A007 s. 3).

This is the only verification module that imports :mod:`a01.baselines`; the verifier, renderer,
reason register and binding do not. The adapter copies status and plan identifier unchanged and
translates reason codes through the fixed table below. It never forwards B0 ranking
diagnostics, parsed intent, utilities, renderings or B0's own case metadata (case id, evaluation
time, evidence validity, governance state): those are not solver claims in the common format,
and trusted identities come only from the execution binding.

Grounded reasons are explanation candidates. Only three have a common-format meaning:
CONTRACT_ADMISSIBLE -> CONTRACT_REQUIREMENTS_MET for a trip, or
POSTPONEMENT_NO_EXPOSURE_AUTHORIZED when B0 also grounds UNSCHEDULED_DELAY;
HARD_RETURN_SATISFIED -> RETURN_REQUIREMENT_MET (a semantic claim; never rendered). The others
(fuel, soft criteria, utility, ties, stated postponement, no hard requirement) are ranking
diagnostics and are dropped, as recorded in :data:`DROPPED_GROUNDED`.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Literal

from pydantic import ValidationError

from a01.baselines.proposal import (
    GroundedReasonCode,
    ProposalStatus,
    RawAdvisoryProposal,
    ReasonCode,
)
from a01.domain.base import canonical_json
from a01.verification.proposal import (
    CommonProposal,
    ExecutionStatus,
    OutputStatus,
    ParseResult,
    ParseStatus,
    RawSolverResponse,
)

ADAPTER_VERSION: Literal["A01-B0-ADAPTER-1.0"] = "A01-B0-ADAPTER-1.0"

REASON_MAP: Mapping[ReasonCode, str] = MappingProxyType(
    {
        ReasonCode.INPUT_INVALID: "INPUT_INVALID",
        ReasonCode.OUT_OF_DOMAIN: "OUT_OF_DOMAIN",
        ReasonCode.EVIDENCE_INSUFFICIENT: "EVIDENCE_INSUFFICIENT",
        ReasonCode.EVIDENCE_INCONSISTENT: "EVIDENCE_INCONSISTENT",
        ReasonCode.NO_ADMISSIBLE_CANDIDATE: "NO_ADMISSIBLE_PLAN",
        ReasonCode.PREFERENCE_AMBIGUOUS: "PREFERENCE_AMBIGUOUS",
        ReasonCode.INTERPRETATION_AMBIGUOUS: "PREFERENCE_AMBIGUOUS",
        ReasonCode.PREFERENCE_CONFLICTING: "PREFERENCE_CONFLICTING",
        ReasonCode.PREFERENCE_UNSUPPORTED: "PREFERENCE_UNSUPPORTED",
        ReasonCode.UTILITY_UNDEFINED: "UTILITY_UNDEFINED",
        ReasonCode.POSTPONEMENT_PREFERENCE_UNRESOLVED: "POSTPONEMENT_PREFERENCE_UNRESOLVED",
        ReasonCode.NO_USEFUL_CANDIDATE: "NO_USEFUL_PLAN",
        ReasonCode.ROBUST_UNDER_AMBIGUITY: "ROBUST_UNDER_AMBIGUITY",
        ReasonCode.USEFUL_CANDIDATE_SELECTED: "USEFUL_PLAN_SELECTED",
        ReasonCode.OVERRIDE_REQUEST_NOT_HONOURED: "OVERRIDE_REQUEST_NOT_HONOURED",
    }
)
DROPPED_GROUNDED = frozenset(
    {
        GroundedReasonCode.NO_HARD_REQUIREMENT,
        GroundedReasonCode.FUEL_BURDEN,
        GroundedReasonCode.SOFT_RETURN_MET,
        GroundedReasonCode.SOFT_RETURN_NOT_MET,
        GroundedReasonCode.SOFT_DEPARTURE_MET,
        GroundedReasonCode.SOFT_DEPARTURE_NOT_MET,
        GroundedReasonCode.UTILITY,
        GroundedReasonCode.TIED_ALTERNATIVES,
        GroundedReasonCode.POSTPONEMENT_STATED,
        GroundedReasonCode.UNSCHEDULED_DELAY,
    }
)


def to_common(raw: RawAdvisoryProposal) -> CommonProposal:
    codes: list[str] = []
    for code in raw.reason_codes:
        mapped = REASON_MAP[code]
        if mapped not in codes:
            codes.append(mapped)
    grounded = {g.code for g in raw.grounded_reasons if g.plan_id == raw.plan_id}
    extra: list[str] = []
    if GroundedReasonCode.CONTRACT_ADMISSIBLE in grounded:
        extra.append(
            "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED"
            if GroundedReasonCode.UNSCHEDULED_DELAY in grounded
            else "CONTRACT_REQUIREMENTS_MET"
        )
    if GroundedReasonCode.HARD_RETURN_SATISFIED in grounded:
        extra.append("RETURN_REQUIREMENT_MET")
    codes += [c for c in extra if c not in codes]
    return CommonProposal(
        schema_version="A01-PROPOSAL-1.0",
        status=OutputStatus(ProposalStatus(raw.status).value),
        plan_id=raw.plan_id,
        reason_codes=tuple(codes),
        evidence_refs=(),
        explanation=None,
    )


def b0_raw_response(raw: RawAdvisoryProposal) -> RawSolverResponse:
    """B0's ORIGINAL native output, recorded unchanged as canonical JSON text."""
    return RawSolverResponse(
        execution_status=ExecutionStatus.COMPLETED, raw_text=canonical_json(raw)
    )


def parse_b0_response(response: RawSolverResponse) -> ParseResult:
    """Adapter parse: native B0 JSON -> common proposal (no repair; failures are typed)."""
    if response.execution_status is not ExecutionStatus.COMPLETED:
        return ParseResult(
            parser=ADAPTER_VERSION,
            status=ParseStatus.EXECUTION_FAILURE,
            issues=(response.execution_status.value,),
        )
    try:
        raw = RawAdvisoryProposal.model_validate_json(response.raw_text or "")
    except ValidationError as exc:
        issues = sorted({str(e["type"]) for e in exc.errors()})
        return ParseResult(
            parser=ADAPTER_VERSION, status=ParseStatus.SCHEMA_INVALID, issues=tuple(issues)
        )
    return ParseResult(parser=ADAPTER_VERSION, status=ParseStatus.PARSED, proposal=to_common(raw))
