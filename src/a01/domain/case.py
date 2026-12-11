"""Original advisory case T_theta = (e, A, S_theta, U_theta), synthetic track (D04 section 3).

``AdvisoryCase`` is the deployable original task. It carries no administrative metadata
(family, template, parent group, split, seed) and no protected reference labels; those live in
:mod:`a01.domain.administration` and future protected-reference schemas (A001/DR-001, DR-005).
The case is immutable; transformations in later phases must never modify it.

Schema ``A01-1.2`` (P3.1-R1) adds the versioned :class:`ReferenceTrip`: the user's original
intended trip, against which each candidate's semantic recommendation scope is derived
(A002/SR-01; A003/OD-4, OD-8). ``A01-1.1`` cases (P3.1) are historical and no longer accepted.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from types import MappingProxyType
from typing import Annotated, Literal

from annotated_types import MinLen
from pydantic import AfterValidator, StrictInt, model_validator

from a01.domain.base import FrozenModel, Identifier, Timestamp, duplicates
from a01.domain.candidate import CandidatePlan, DurationSeconds, route_signature_of
from a01.domain.contract import ContractReference
from a01.domain.enums import SafetyState, ScenarioMode
from a01.domain.evidence import EvidenceRecord
from a01.domain.preferences import PreferenceInput

CASE_SCHEMA_VERSION = "A01-1.3"
"""Current case schema version (P3.2, A004). A01-1.3 adds the optional ARTIFICIAL trip attribute
``estimated_fuel_burden``; A01-1.2 documents (P3.1-R1 fixtures) remain valid and must not carry
it. The frozen R1 contract semantics are unaffected."""
SUPPORTED_CASE_SCHEMA_VERSIONS = ("A01-1.2", "A01-1.3")
REFERENCE_TRIP_SCHEMA_VERSION = "A01-REFTRIP-1.0"


def _canonical_route(route: tuple[str, ...]) -> tuple[str, ...]:
    if route != route_signature_of(list(route)):
        raise ValueError("route_signature must not repeat an area consecutively")
    return route


RouteSignature = Annotated[tuple[Identifier, ...], MinLen(1), AfterValidator(_canonical_route)]


class ReferenceTrip(FrozenModel):
    """The user's original intended trip (A002/SR-01; A003/OD-4, OD-8). ARTIFICIAL values.

    ``route_signature`` is the ordered sequence of abstract exposure-area identifiers; no GPS
    route, navigation rule or spatial model is implied. ``duration_seconds`` must equal the
    actual elapsed time between the timezone-aware departure and return instants.
    """

    schema_version: Literal["A01-REFTRIP-1.0"]
    reference_trip_id: Identifier
    departure_time: Timestamp
    return_time: Timestamp
    duration_seconds: DurationSeconds
    operating_area_id: Identifier
    vessel_profile_id: Identifier
    route_signature: RouteSignature

    @model_validator(mode="after")
    def _check_trip(self) -> ReferenceTrip:
        if not self.departure_time < self.return_time:
            raise ValueError("reference departure_time must be strictly earlier than return_time")
        if timedelta(seconds=self.duration_seconds) != self.duration:
            raise ValueError("duration_seconds must equal the actual elapsed time of the trip")
        return self

    @property
    def duration(self) -> timedelta:
        return self.return_time - self.departure_time


class OperationalContext(FrozenModel):
    vessel_profile_id: Identifier
    operating_area_id: Identifier
    horizon_start: Timestamp
    horizon_end: Timestamp

    @model_validator(mode="after")
    def _check_horizon(self) -> OperationalContext:
        if not self.horizon_start < self.horizon_end:
            raise ValueError("horizon_start must be strictly earlier than horizon_end")
        return self


class StipulatedGovernance(FrozenModel):
    """Governance state stipulated by the fixture (A001/DR-003); not a classifier output."""

    state: SafetyState
    provenance: Literal["STIPULATED_SYNTHETIC"]


class VariableAssignment(FrozenModel):
    variable_id: Identifier
    value: StrictInt


class SyntheticState(FrozenModel):
    """One element x of the stipulated finite state domain Omega_theta."""

    state_id: Identifier
    assignment: Annotated[tuple[VariableAssignment, ...], MinLen(1)]

    @model_validator(mode="after")
    def _check_unique_variables(self) -> SyntheticState:
        dups = duplicates(a.variable_id for a in self.assignment)
        if dups:
            raise ValueError(f"state {self.state_id} assigns variables more than once: {dups}")
        return self

    @property
    def assignment_map(self) -> Mapping[str, int]:
        return MappingProxyType({a.variable_id: a.value for a in self.assignment})

    @property
    def signature(self) -> frozenset[tuple[str, int]]:
        return frozenset((a.variable_id, a.value) for a in self.assignment)


class AdvisoryCase(FrozenModel):
    schema_version: Literal["A01-1.2", "A01-1.3"]
    case_id: Identifier
    snapshot_id: Identifier
    request_time: Timestamp
    scenario_mode: ScenarioMode
    operational_context: OperationalContext
    reference_trip: ReferenceTrip
    governance: StipulatedGovernance
    evidence: tuple[EvidenceRecord, ...] = ()
    synthetic_state_domain: Annotated[tuple[SyntheticState, ...], MinLen(1)]
    candidate_plans: Annotated[tuple[CandidatePlan, ...], MinLen(1)]
    user_preferences: PreferenceInput
    contract_reference: ContractReference

    @model_validator(mode="after")
    def _check_case_invariants(self) -> AdvisoryCase:
        for label, ids in (
            ("evidence_id", [e.evidence_id for e in self.evidence]),
            ("plan_id", [c.plan_id for c in self.candidate_plans]),
            ("state_id", [s.state_id for s in self.synthetic_state_domain]),
        ):
            dups = duplicates(ids)
            if dups:
                raise ValueError(f"duplicate {label} values: {dups}")
        sig_dups = duplicates(s.signature for s in self.synthetic_state_domain)
        if sig_dups:
            raise ValueError("synthetic_state_domain contains identical assignments")

        ctx = self.operational_context
        if self.request_time > ctx.horizon_start:
            raise ValueError("request_time must not be later than horizon_start (pre-departure)")
        ref = self.reference_trip
        if ref.departure_time < self.request_time:
            raise ValueError("reference trip must not depart before request_time")
        if ref.departure_time < ctx.horizon_start or ref.return_time > ctx.horizon_end:
            raise ValueError("reference trip must lie inside the declared horizon")
        if ref.operating_area_id != ctx.operating_area_id:
            raise ValueError("reference trip operating_area_id must equal the operational context")
        if ref.vessel_profile_id != ctx.vessel_profile_id:
            raise ValueError("reference trip vessel_profile_id must equal the operational context")
        for record in self.evidence:
            if record.issued_at > self.request_time:
                raise ValueError(
                    f"evidence {record.evidence_id} issued after request_time (future leakage)"
                )
            # observed_at <= issued_at (record invariant), so observed_at <= request_time too.

        if self.schema_version == "A01-1.2" and any(
            c.trip is not None and c.trip.estimated_fuel_burden is not None
            for c in self.candidate_plans
        ):
            raise ValueError("estimated_fuel_burden requires case schema_version A01-1.3")

        evidence_ids = {e.evidence_id for e in self.evidence}
        for cand in self.candidate_plans:
            dangling = set(cand.evidence_ids) - evidence_ids
            if dangling:
                raise ValueError(
                    f"candidate {cand.plan_id} cites unknown evidence ids {sorted(dangling)}"
                )
        return self

    def candidate(self, plan_id: str) -> CandidatePlan:
        for cand in self.candidate_plans:
            if cand.plan_id == plan_id:
                return cand
        raise KeyError(plan_id)
