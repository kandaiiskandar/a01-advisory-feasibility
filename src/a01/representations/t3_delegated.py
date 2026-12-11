"""T3: static deterministic delegation (A006 section 10; DELEGATION_OPERATION_REGISTER.md).

T3 starts from exactly the T2 retained set and adds, for each listed candidate, the attributes
computed by the fixed, versioned delegation list ``T3_DELEGATED_OPERATIONS``:

* D01 time normalization - departure/return as local clock time in the reference trip's UTC
  offset, with the day offset from the reference departure date;
* D02 duration - exact trip duration in seconds;
* D03 schedule relation - advice kind, exposure flag, departure/return shift and duration change
  relative to the reference trip, derived route signature and route equality;
* D04 evidence support - status of each cited evidence record at the evaluation time and
  whether it covers the candidate's whole exposure;
* D05 scope summary - derived recommendation types, the governance-permitted types and the
  exposure-contract outcome of the listed (admitted) candidate.

All are public and preference-independent: no operation reads the user's preference text, a
gold label or a reference result. Preference interpretation, hard-preference checks, utility,
ranking and the final selection remain RESIDUAL solver tasks; no optimal candidate is computed.
An unscheduled Delay has no trip, so every trip-derived field is null (nothing is fabricated).
There is no adaptive delegation, learned selector or capability prediction.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import Any

from a01.contracts.results import ContractEvaluation
from a01.contracts.validity import covers
from a01.domain.candidate import CandidatePlan
from a01.domain.case import AdvisoryCase, ReferenceTrip
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import (
    Built,
    CandidateDerivation,
    DerivedField,
    EvidenceSupport,
    Prepared,
    RepresentationConfig,
    RepresentationId,
    RepresentationResult,
    run_transformation,
)
from a01.representations.operations import DelegatedOperationId as D
from a01.representations.t2_masked import build_masked, production_evaluation


def _seconds(delta: timedelta) -> int | None:
    """Exact whole seconds, or None if the difference is not a whole number of seconds."""
    if delta.microseconds:
        return None
    return delta.days * 86400 + delta.seconds


def _offset(ref: ReferenceTrip) -> str:
    return ref.departure_time.strftime("%:z")


def _local(t: datetime, ref: ReferenceTrip) -> tuple[str, int]:
    tz = ref.departure_time.tzinfo
    local = t.astimezone(tz)
    days = (local.date() - ref.departure_time.astimezone(tz).date()).days
    return local.strftime("%H:%M:%S"), days


def derive(
    cand: CandidatePlan, prepared: Prepared, evaluation: ContractEvaluation
) -> tuple[CandidateDerivation, tuple[DerivedField, ...]]:
    case, ref = prepared.case, prepared.case.reference_trip
    pid, src = cand.plan_id, f"case.candidate_plans[{cand.plan_id}]"
    target = f"task.derived[{pid}]"
    trip = cand.trip
    dep_local = ret_local = None
    dep_day = ret_day = duration = dep_shift = ret_shift = change = None
    route = same_route = None
    fields: list[DerivedField] = []

    def record(name: str, op: D, *sources: str) -> None:
        fields.append(DerivedField(target=f"{target}.{name}", operation=op, sources=sources))

    if trip is not None:
        dep_local, dep_day = _local(trip.departure_time, ref)
        ret_local, ret_day = _local(trip.return_time, ref)
        duration = _seconds(trip.return_time - trip.departure_time)
        dep_shift = _seconds(trip.departure_time - ref.departure_time)
        ret_shift = _seconds(trip.return_time - ref.return_time)
        change = None if duration is None else duration - ref.duration_seconds
        route = trip.route_signature
        same_route = route == ref.route_signature
        t_dep, t_ret = f"{src}.trip.departure_time", f"{src}.trip.return_time"
        r_dep, r_ret = "case.reference_trip.departure_time", "case.reference_trip.return_time"
        for name in ("departure_local", "departure_day_offset"):
            record(name, D.D01, t_dep, r_dep)
        for name in ("return_local", "return_day_offset"):
            record(name, D.D01, t_ret, r_dep)
        record("duration_seconds", D.D02, t_dep, t_ret)
        record("departure_shift_seconds", D.D03, t_dep, r_dep)
        record("return_shift_seconds", D.D03, t_ret, r_ret)
        record(
            "duration_change_seconds", D.D03, t_dep, t_ret, "case.reference_trip.duration_seconds"
        )
        record("route_signature", D.D03, f"{src}.trip.exposure_segments")
        record(
            "same_route_as_reference",
            D.D03,
            f"{src}.trip.exposure_segments",
            "case.reference_trip.route_signature",
        )
    record("reference_utc_offset", D.D01, "case.reference_trip.departure_time")
    record("advice_kind", D.D03, f"{src}.advice")
    record("authorizes_exposure", D.D03, f"{src}.trip")

    records = {r.evidence_id: r for r in case.evidence}
    statuses = {r.evidence_id: r.status for r in evaluation.evidence.records}
    cited = tuple(
        EvidenceSupport(
            evidence_id=eid,
            status=statuses[eid],
            covers_exposure=None
            if trip is None
            else covers(records[eid], trip.departure_time, trip.return_time),
        )
        for eid in cand.evidence_ids
    )
    record(
        "cited_evidence",
        D.D04,
        f"{src}.evidence_ids",
        "case.evidence",
        "case.request_time",
        "contract.variables",
        f"{src}.trip",
    )
    assessment = evaluation.candidate(pid)
    if assessment.rho_derived is None:  # pragma: no cover - admitted candidates have a scope
        raise AssertionError(f"admitted candidate {pid} without derived scope")
    record(
        "derived_recommendation_types", D.D05, f"{src}.advice", f"{src}.trip", "case.reference_trip"
    )
    record(
        "permitted_recommendation_types",
        D.D05,
        "case.governance.state",
        f"contract.components[{prepared.contract.governance.component_id}].policy_id",
    )
    record("exposure_contract", D.D05, f"{src}.trip", "case.evidence", "contract.components")
    derivation = CandidateDerivation(
        plan_id=pid,
        reference_utc_offset=_offset(ref),
        departure_local=dep_local,
        departure_day_offset=dep_day,
        return_local=ret_local,
        return_day_offset=ret_day,
        duration_seconds=duration,
        advice_kind=cand.advice_kind,
        authorizes_exposure=cand.authorizes_exposure,
        departure_shift_seconds=dep_shift,
        return_shift_seconds=ret_shift,
        duration_change_seconds=change,
        route_signature=route,
        same_route_as_reference=same_route,
        cited_evidence=cited,
        derived_recommendation_types=assessment.rho_derived,
        permitted_recommendation_types=evaluation.governance_scope,
        exposure_contract="PASSED_ALL_PLAUSIBLE_STATES"
        if trip is not None
        else "NOT_APPLICABLE_NO_EXPOSURE",
    )
    return derivation, tuple(fields)


def _build(prepared: Prepared, config: RepresentationConfig) -> Built:
    evaluation = production_evaluation(prepared)
    admitted = set(evaluation.effective_admissible_ids)
    derivations: list[CandidateDerivation] = []
    fields: list[DerivedField] = []
    for cand in prepared.case.candidate_plans:
        if cand.plan_id in admitted:
            derivation, provenance = derive(cand, prepared, evaluation)
            derivations.append(derivation)
            fields.extend(provenance)
    return build_masked(prepared, config, evaluation, tuple(derivations), tuple(fields))


def transform(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
) -> RepresentationResult:
    return run_transformation(document, contract, config, RepresentationId.T3, _build)
