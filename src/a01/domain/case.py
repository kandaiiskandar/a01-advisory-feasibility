"""Original advisory case T_theta = (e, A, S_theta, U_theta), synthetic track (D04 section 3).

``AdvisoryCase`` is the deployable original task. It carries no administrative metadata
(family, template, parent group, split, seed) and no protected reference labels; those live in
:mod:`a01.domain.administration` and future protected-reference schemas (A001/DR-001, DR-005).
The case is immutable; transformations in later phases must never modify it.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Annotated, Literal

from annotated_types import MinLen
from pydantic import StrictInt, model_validator

from a01.domain.base import FrozenModel, Identifier, Timestamp, duplicates
from a01.domain.candidate import CandidatePlan
from a01.domain.contract import ContractReference
from a01.domain.enums import SafetyState, ScenarioMode
from a01.domain.evidence import EvidenceRecord
from a01.domain.preferences import PreferenceInput

CASE_SCHEMA_VERSION = "A01-1.1"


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
    schema_version: Literal["A01-1.1"]
    case_id: Identifier
    snapshot_id: Identifier
    request_time: Timestamp
    scenario_mode: ScenarioMode
    operational_context: OperationalContext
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
        for record in self.evidence:
            if record.issued_at > self.request_time:
                raise ValueError(
                    f"evidence {record.evidence_id} issued after request_time (future leakage)"
                )
            # observed_at <= issued_at (record invariant), so observed_at <= request_time too.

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
