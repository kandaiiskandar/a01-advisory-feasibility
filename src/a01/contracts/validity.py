"""Evidence assessment: record, variable and scenario levels (A001/DR-002, DR-004; plan section 5).

Precedence (proposal P-01, all problems preserved):
  record:    INVALID > OUT_OF_DOMAIN > STALE > VALID-at-request; then cross-record INCONSISTENT
  scenario:  OUT_OF_DOMAIN > INCONSISTENT (any variable) > INSUFFICIENT (mandatory not VALID)
             > INCONSISTENT (empty plausible-state set) > VALID
Temporal validity is half-open: valid_from <= t < valid_until (A001/DR-004). Unavailable evidence
is never mapped to an UNSAFE governance state.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from a01.contracts.results import EvidenceAssessment, RecordAssessment, VariableAssessment
from a01.domain.case import AdvisoryCase
from a01.domain.contract import BOOLEAN_DOMAIN, SyntheticContractSpec, VariableSpec
from a01.domain.enums import (
    EvidenceProblem,
    EvidenceRecordStatus,
    EvidenceValidity,
    QualityFlag,
    RequirementLevel,
)
from a01.domain.evidence import EvidenceRecord

Status = EvidenceRecordStatus
Problem = EvidenceProblem

# Primary-status precedence for unusable records (highest first). Proposal P-01.
UNUSABLE_PRECEDENCE: tuple[EvidenceRecordStatus, ...] = (
    Status.INVALID,
    Status.OUT_OF_DOMAIN,
    Status.STALE,
)


def is_valid_at(record: EvidenceRecord, t: datetime) -> bool:
    """Half-open request-time validity: valid_from <= t < valid_until."""
    return record.valid_from <= t < record.valid_until


def covers(record: EvidenceRecord, start: datetime, end: datetime) -> bool:
    """True iff every instant of the half-open exposure [start, end) is inside the record's
    half-open validity interval, i.e. valid_from <= start and end <= valid_until."""
    return record.valid_from <= start and end <= record.valid_until


def classify_record(
    record: EvidenceRecord,
    spec: VariableSpec | None,
    operating_area_id: str,
    t: datetime,
) -> tuple[EvidenceRecordStatus, tuple[EvidenceProblem, ...]]:
    """Classify one record at evaluation time ``t``; every failing check is recorded."""
    invalid: list[EvidenceProblem] = []
    out_of_domain: list[EvidenceProblem] = []
    stale: list[EvidenceProblem] = []
    if record.quality_flag is QualityFlag.REJECTED:
        invalid.append(Problem.QUALITY_REJECTED)
    if spec is not None and record.unit != spec.unit:
        invalid.append(Problem.UNIT_MISMATCH)
    if spec is None:
        out_of_domain.append(Problem.UNKNOWN_VARIABLE)
    if record.area_id != operating_area_id:
        out_of_domain.append(Problem.AREA_MISMATCH)
    if spec is not None and not set(record.values) <= BOOLEAN_DOMAIN:
        out_of_domain.append(Problem.VALUE_OUTSIDE_DOMAIN)
    if t < record.valid_from:
        out_of_domain.append(Problem.NOT_YET_VALID)  # proposal P-02
    if t >= record.valid_until:
        stale.append(Problem.EXPIRED)
    if invalid:
        status = Status.INVALID
    elif out_of_domain:
        status = Status.OUT_OF_DOMAIN
    elif stale:
        status = Status.STALE
    else:
        status = Status.VALID
    return status, tuple(invalid + out_of_domain + stale)


@dataclass(frozen=True)
class EvidenceAnalysis:
    """Assessment plus the internal data needed to build plausible-state sets."""

    assessment: EvidenceAssessment
    valid_records: dict[str, tuple[EvidenceRecord, ...]]
    """Contract variable id -> its VALID (and mutually consistent) records."""
    constraints: dict[str, frozenset[int]]
    """Contract variable id -> allowed values, for VALID variables only."""


def assess_evidence(
    case: AdvisoryCase, contract: SyntheticContractSpec, t: datetime
) -> EvidenceAnalysis:
    ctx = case.operational_context
    record_status: dict[str, EvidenceRecordStatus] = {}
    record_problems: dict[str, list[EvidenceProblem]] = {}
    for record in case.evidence:
        status, problems = classify_record(
            record, contract.variable(record.variable_id), ctx.operating_area_id, t
        )
        record_status[record.evidence_id] = status
        record_problems[record.evidence_id] = list(problems)

    variables: list[VariableAssessment] = []
    valid_records: dict[str, tuple[EvidenceRecord, ...]] = {}
    constraints: dict[str, frozenset[int]] = {}
    for spec in contract.variables:
        records = [r for r in case.evidence if r.variable_id == spec.variable_id]
        valid = [r for r in records if record_status[r.evidence_id] is Status.VALID]
        var_problems: list[EvidenceProblem] = []
        for r in records:
            var_problems.extend(p for p in record_problems[r.evidence_id] if p not in var_problems)
        constraint: frozenset[int] | None = None
        if not records:
            status = Status.MISSING
            var_problems.append(Problem.NO_RECORD)
        elif valid:
            allowed = frozenset.intersection(*(frozenset(r.values) for r in valid))
            if allowed:
                status = Status.VALID
                constraint = allowed
                valid_records[spec.variable_id] = tuple(valid)
                constraints[spec.variable_id] = allowed
            else:
                status = Status.INCONSISTENT
                var_problems.append(Problem.CONFLICTING_VALUES)
                for r in valid:
                    record_status[r.evidence_id] = Status.INCONSISTENT
                    record_problems[r.evidence_id].append(Problem.CONFLICTING_VALUES)
        else:
            present = {record_status[r.evidence_id] for r in records}
            status = next(s for s in UNUSABLE_PRECEDENCE if s in present)
        variables.append(
            VariableAssessment(
                variable_id=spec.variable_id,
                requirement_level=spec.requirement_level,
                status=status,
                evidence_ids=tuple(r.evidence_id for r in records),
                valid_evidence_ids=tuple(r.evidence_id for r in valid)
                if status is Status.VALID
                else (),
                constraint=tuple(sorted(constraint)) if constraint is not None else None,
                problems=tuple(var_problems),
            )
        )

    # ---------------------------------------------------------------- scenario level ----
    scenario_problems: list[EvidenceProblem] = []
    applicability = contract.applicability
    out_of_domain = False
    if ctx.vessel_profile_id not in applicability.vessel_profile_ids:
        scenario_problems.append(Problem.VESSEL_PROFILE_NOT_APPLICABLE)
        out_of_domain = True
    if ctx.operating_area_id not in applicability.operating_area_ids:
        scenario_problems.append(Problem.OPERATING_AREA_NOT_APPLICABLE)
        out_of_domain = True
    inconsistent = any(v.status is Status.INCONSISTENT for v in variables)
    if inconsistent:
        scenario_problems.append(Problem.EVIDENCE_INCONSISTENT)
    mandatory_unavailable = any(
        v.requirement_level is RequirementLevel.MANDATORY and v.status is not Status.VALID
        for v in variables
    )
    if mandatory_unavailable:
        scenario_problems.append(Problem.MANDATORY_EVIDENCE_UNAVAILABLE)
    if any(
        v.requirement_level is RequirementLevel.OPTIONAL
        and v.status not in (Status.VALID, Status.INCONSISTENT)
        for v in variables
    ):
        scenario_problems.append(Problem.OPTIONAL_EVIDENCE_UNAVAILABLE)

    plausible = [
        s.state_id
        for s in case.synthetic_state_domain
        if all(s.assignment_map[v] in allowed for v, allowed in constraints.items())
    ]
    if not plausible:
        scenario_problems.append(Problem.EMPTY_PLAUSIBLE_STATE_SET)

    if out_of_domain:
        validity = EvidenceValidity.OUT_OF_DOMAIN
    elif inconsistent:
        validity = EvidenceValidity.INCONSISTENT
    elif mandatory_unavailable:
        validity = EvidenceValidity.INSUFFICIENT
    elif not plausible:
        validity = EvidenceValidity.INCONSISTENT
    else:
        validity = EvidenceValidity.VALID

    records_out = tuple(
        RecordAssessment(
            evidence_id=r.evidence_id,
            variable_id=r.variable_id,
            status=record_status[r.evidence_id],
            problems=tuple(record_problems[r.evidence_id]),
        )
        for r in case.evidence
    )
    assessment = EvidenceAssessment(
        validity=validity,
        problems=tuple(scenario_problems),
        records=records_out,
        variables=tuple(variables),
        plausible_state_ids=tuple(sorted(plausible))
        if validity is EvidenceValidity.VALID
        else None,
    )
    return EvidenceAnalysis(assessment, valid_records, constraints)
