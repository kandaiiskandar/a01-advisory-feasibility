"""Finite plausible-state sets (D05.1 X = Omega intersect X_j; A001/DR-003 step 2; plan section 6).

Scenario set:   X   = Omega intersect AND_{v VALID} {x : x_v in allowed_v}
Candidate set:  X_a = Omega intersect AND_{v supported for a} {x : x_v in allowed_v(a)}
A variable is *supported for a* iff it is VALID and at least one of its VALID records covers a's
half-open exposure [departure, return). No widening or evolution model is applied (proposal P-04):
an unsupported variable makes every clause that reads it UNKNOWN for that candidate.
Because covering records are a subset of the VALID records, X is a subset of X_a.
"""

from __future__ import annotations

from collections.abc import Mapping

from a01.contracts.validity import EvidenceAnalysis, covers
from a01.domain.candidate import CandidatePlan
from a01.domain.case import AdvisoryCase, SyntheticState


def filter_states(
    states: tuple[SyntheticState, ...], constraints: Mapping[str, frozenset[int]]
) -> tuple[SyntheticState, ...]:
    return tuple(
        s
        for s in states
        if all(s.assignment_map[v] in allowed for v, allowed in constraints.items())
    )


def supported_constraints(
    analysis: EvidenceAnalysis, candidate: CandidatePlan
) -> dict[str, frozenset[int]]:
    """Allowed values for each variable supported over the candidate's exposure."""
    result: dict[str, frozenset[int]] = {}
    for variable_id, records in analysis.valid_records.items():
        covering = [
            r for r in records if covers(r, candidate.departure_time, candidate.return_time)
        ]
        if covering:
            result[variable_id] = frozenset.intersection(*(frozenset(r.values) for r in covering))
    return result


def scenario_states(case: AdvisoryCase, analysis: EvidenceAnalysis) -> tuple[SyntheticState, ...]:
    return filter_states(case.synthetic_state_domain, analysis.constraints)


def candidate_states(
    case: AdvisoryCase, constraints: Mapping[str, frozenset[int]]
) -> tuple[SyntheticState, ...]:
    return filter_states(case.synthetic_state_domain, constraints)
