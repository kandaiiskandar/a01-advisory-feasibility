"""Independent exhaustive contract reference (A004/DS-05). Standard library only.

Implements, from the WRITTEN specification and not from the production evaluator:
  * evidence record / variable / scenario validity: A001/DR-002, DR-004 and P3.1 plan section 5
    (record classes INVALID > OUT_OF_DOMAIN > STALE > VALID; half-open validity; STRICT_ALL
    evidence consistency, A002/SR-04);
  * plausible states X = Omega intersect the VALID variable constraints (D04 section 4.2, D05.1);
  * candidate-specific support X_a from records covering [departure, return) (P-04, A002/SR-07);
  * clause applicability ALL / EXPOSURE_AREA / CANDIDATE_ATTRIBUTE (P-07, A003/OD-4);
  * Strong Kleene clause logic (P-06, A003) and robust conjunction (SC-SYN-03) with the
    mandatory-clause guard for exposure-authorizing candidates (P-05 as amended, A003/OD-1);
  * explicit non-exposure admission of an unscheduled Delay (A003/OD-1, OD-2);
  * derived scope SCOPE-DERIVE/1 (A002/SR-01..03, A003/OD-4..OD-8), declaration consistency,
    AAI2026 Table I governance scopes C0..C3 (re-encoded here), C = As intersect P.

Input documents are plain JSON (``model_dump(mode="json")`` of schema-validated models). No
derived property of the production domain models is used. Evaluation time is the case
request_time (A004/DS-02). Every intermediate result is kept for diagnosis.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from itertools import groupby
from typing import Any

Json = Mapping[str, Any]

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"
GO, DELAY, DEP, DUR = "Go", "Delay", "DepartureTime", "Duration"
TYPE_ORDER = (GO, DELAY, DEP, DUR)
FULL = frozenset(TYPE_ORDER)
# AAI2026 Table I as stipulated experimental policy (D05.2; A001/DR-003). C3 maps as C1.
GOVERNANCE_SCOPES: dict[str, dict[str, frozenset[str]]] = {
    "C0": {"SAFE": FULL, "CAUTION": FULL, "UNSAFE": FULL},
    "C1": {"SAFE": FULL, "CAUTION": FULL, "UNSAFE": frozenset()},
    "C2": {"SAFE": FULL, "CAUTION": frozenset({GO, DELAY}), "UNSAFE": frozenset()},
    "C3": {"SAFE": FULL, "CAUTION": FULL, "UNSAFE": frozenset()},
}
INVALID_PROBLEMS = ("QUALITY_REJECTED", "UNIT_MISMATCH")
OUT_OF_DOMAIN_PROBLEMS = (
    "UNKNOWN_VARIABLE",
    "AREA_MISMATCH",
    "VALUE_OUTSIDE_DOMAIN",
    "NOT_YET_VALID",
)
RECORD_RANK = {"INVALID": 0, "OUT_OF_DOMAIN": 1, "STALE": 2, "VALID": 3}


def when(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp without offset: {value}")
    return parsed


# ------------------------------------------------------------------ Kleene logic ----
def k_not(value: str) -> str:
    return {PASS: FAIL, FAIL: PASS, UNKNOWN: UNKNOWN}[value]


def k_and(values: Sequence[str]) -> str:
    if not values:
        raise ValueError("empty conjunction has no reference value (never vacuous PASS)")
    if FAIL in values:
        return FAIL
    return UNKNOWN if UNKNOWN in values else PASS


def k_or(left: str, right: str) -> str:
    return k_not(k_and([k_not(left), k_not(right)]))


# ------------------------------------------------------------------ evidence ----
@dataclass(frozen=True)
class RecordResult:
    evidence_id: str
    variable_id: str
    status: str
    problems: tuple[str, ...]


@dataclass(frozen=True)
class VariableResult:
    variable_id: str
    level: str
    status: str
    allowed_values: frozenset[int] | None


@dataclass(frozen=True)
class EvidenceResult:
    validity: str
    problems: tuple[str, ...]
    records: tuple[RecordResult, ...]
    variables: tuple[VariableResult, ...]
    plausible_state_ids: tuple[str, ...]


def classify_record(
    rec: Json, variables: Mapping[str, Json], area: str, t: datetime
) -> RecordResult:
    problems: list[str] = []
    spec = variables.get(rec["variable_id"])
    if rec["quality_flag"] == "REJECTED":
        problems.append("QUALITY_REJECTED")
    if spec is not None and rec["unit"] != spec["unit"]:
        problems.append("UNIT_MISMATCH")
    if spec is None:
        problems.append("UNKNOWN_VARIABLE")
    if rec["area_id"] != area:
        problems.append("AREA_MISMATCH")
    if spec is not None and any(v not in (0, 1) for v in rec["values"]):
        problems.append("VALUE_OUTSIDE_DOMAIN")
    if t < when(rec["valid_from"]):
        problems.append("NOT_YET_VALID")
    if t >= when(rec["valid_until"]):
        problems.append("EXPIRED")
    if any(p in INVALID_PROBLEMS for p in problems):
        status = "INVALID"
    elif any(p in OUT_OF_DOMAIN_PROBLEMS for p in problems):
        status = "OUT_OF_DOMAIN"
    elif "EXPIRED" in problems:
        status = "STALE"
    else:
        status = "VALID"
    return RecordResult(rec["evidence_id"], rec["variable_id"], status, tuple(problems))


def _state_map(state: Json) -> dict[str, int]:
    return {a["variable_id"]: a["value"] for a in state["assignment"]}


def assess_evidence(case: Json, contract: Json) -> EvidenceResult:
    t = when(case["request_time"])  # A004/DS-02: evaluation_time = request_time
    ctx = case["operational_context"]
    variables = {v["variable_id"]: v for v in contract["variables"]}
    records = tuple(
        classify_record(r, variables, ctx["operating_area_id"], t) for r in case["evidence"]
    )
    by_id = {r["evidence_id"]: r for r in case["evidence"]}
    var_results: list[VariableResult] = []
    for vid, spec in variables.items():
        mine = [r for r in records if r.variable_id == vid]
        level = spec["requirement_level"]
        if not mine:
            var_results.append(VariableResult(vid, level, "MISSING", None))
            continue
        valid = [r for r in mine if r.status == "VALID"]
        if valid:
            allowed = frozenset.intersection(
                *(frozenset(by_id[r.evidence_id]["values"]) for r in valid)
            )
            status = "VALID" if allowed else "INCONSISTENT"
            var_results.append(VariableResult(vid, level, status, allowed or None))
        else:
            worst = min(mine, key=lambda r: RECORD_RANK[r.status]).status
            var_results.append(VariableResult(vid, level, worst, None))

    app = contract["applicability"]
    problems: list[str] = []
    if ctx["vessel_profile_id"] not in app["vessel_profile_ids"]:
        problems.append("VESSEL_NOT_APPLICABLE")
    if ctx["operating_area_id"] not in app["operating_area_ids"]:
        problems.append("AREA_NOT_APPLICABLE")
    problems += [f"VARIABLE_{v.status}:{v.variable_id}" for v in var_results if v.status != "VALID"]

    omega = case["synthetic_state_domain"]
    constraints = {v.variable_id: v.allowed_values for v in var_results if v.status == "VALID"}
    plausible = tuple(
        s["state_id"]
        for s in omega
        if all(_state_map(s)[vid] in allowed for vid, allowed in constraints.items() if allowed)
    )
    if any(p.endswith("_NOT_APPLICABLE") for p in problems):
        validity = "OUT_OF_DOMAIN"
    elif any(v.status == "INCONSISTENT" for v in var_results):
        validity = "INCONSISTENT"
    elif any(v.level == "MANDATORY" and v.status != "VALID" for v in var_results):
        validity = "INSUFFICIENT"
    elif not plausible:
        validity = "INCONSISTENT"
        problems.append("EMPTY_PLAUSIBLE_STATE_SET")
    else:
        validity = "VALID"
    return EvidenceResult(validity, tuple(problems), records, tuple(var_results), plausible)


# ------------------------------------------------------------------ candidates ----
@dataclass(frozen=True)
class CandidateResult:
    plan_id: str
    advice_kind: str
    exposure_assessment: str
    contract_result: str | None
    inside_horizon: bool | None
    supported_variable_ids: tuple[str, ...] | None
    candidate_state_ids: tuple[str, ...] | None
    applicable_component_ids: tuple[str, ...]
    per_state_result: tuple[tuple[str, str], ...]
    clause_results: tuple[tuple[str, str, str], ...]
    trip_admissible: bool
    non_exposure_admissible: bool
    rho_derived: tuple[str, ...] | None
    scope_problems: tuple[str, ...]
    declaration_consistent: bool
    scope_permitted: bool
    effective_admissible: bool


def advice_kind(cand: Json) -> str:
    if cand["advice"]["directive"] == "GO":
        return "GO"
    return "SCHEDULED_DELAY" if cand["trip"] is not None else "UNSCHEDULED_DELAY"


def route_of(trip: Json) -> tuple[str, ...]:
    ordered = sorted(trip["exposure_segments"], key=lambda s: (when(s["start"]), when(s["end"])))
    return tuple(area for area, _ in groupby(s["area_id"] for s in ordered))


def derive_scope(cand: Json, ref: Json) -> tuple[frozenset[str] | None, tuple[str, ...]]:
    """SCOPE-DERIVE/1 written rules (A002/SR-02, A003). The declaration is never an input."""
    advice, trip = cand["advice"], cand["trip"]
    problems: list[str] = []
    if trip is not None:
        if trip["operating_area_id"] != ref["operating_area_id"]:
            problems.append("OPERATING_AREA_CHANGE_OUT_OF_SCOPE")
        if trip["vessel_profile_id"] != ref["vessel_profile_id"]:
            problems.append("VESSEL_CHANGE_OUT_OF_SCOPE")
        if route_of(trip) != tuple(ref["route_signature"]):
            problems.append("ROUTE_CHANGE_OUT_OF_SCOPE")
    replacement = advice.get("replacement_departure_time")
    if (
        advice["directive"] == "DELAY"
        and replacement is not None
        and not when(replacement) > when(ref["departure_time"])
    ):
        problems.append("DELAY_NOT_A_POSTPONEMENT")
    if problems:
        return None, tuple(problems)
    types = {GO} if advice["directive"] == "GO" else {DELAY}
    explicit_dep = advice.get("recommended_departure_time") or replacement
    ref_dep, ref_ret = when(ref["departure_time"]), when(ref["return_time"])
    if explicit_dep is not None or (trip is not None and when(trip["departure_time"]) != ref_dep):
        types.add(DEP)
    if advice.get("recommended_duration_seconds") is not None or (
        trip is not None
        and when(trip["return_time"]) - when(trip["departure_time"]) != ref_ret - ref_dep
    ):
        types.add(DUR)
    return frozenset(types), ()


def _attribute(cand: Json, attribute_id: str) -> bool | None:
    for attr in cand["synthetic_attributes"]:
        if attr["attribute_id"] == attribute_id:
            value: bool | None = attr["value"]
            return value
    return None


def _applies(component: Json, cand: Json, exposure_areas: frozenset[str]) -> bool:
    sel = component["applies_to"]
    if sel["kind"] == "ALL_CANDIDATES":
        return True
    if sel["kind"] == "EXPOSURE_AREA":
        return bool(exposure_areas & set(sel["area_ids"]))
    if sel["kind"] == "CANDIDATE_ATTRIBUTE":
        value = _attribute(cand, sel["attribute_id"])
        return True if value is None else value is sel["equals"]
    raise ValueError(f"unsupported selector kind {sel['kind']}")


def _support(case: Json, trip: Json, evidence: EvidenceResult) -> dict[str, frozenset[int]]:
    """Variables supported for the exposure: VALID records covering [departure, return)."""
    dep, ret = when(trip["departure_time"]), when(trip["return_time"])
    status = {r.evidence_id: r.status for r in evidence.records}
    covering: dict[str, list[frozenset[int]]] = {}
    for rec in case["evidence"]:
        if status[rec["evidence_id"]] != "VALID":
            continue
        if when(rec["valid_from"]) <= dep and ret <= when(rec["valid_until"]):
            covering.setdefault(rec["variable_id"], []).append(frozenset(rec["values"]))
    return {vid: frozenset.intersection(*sets) for vid, sets in covering.items()}


def _literal(vid: str, state: Mapping[str, int], support: Mapping[str, frozenset[int]]) -> str:
    if vid not in support:
        return UNKNOWN  # never filled in from the latent state (A003 section 8, rule 1)
    return PASS if state[vid] == 1 else FAIL


def _clause(
    component: Json, cand: Json, state: Mapping[str, int], support: Mapping[str, frozenset[int]]
) -> str:
    body = k_and([_literal(v, state, support) for v in component["required_variables"]])
    if component["mechanism"] == "SC-SYN-01":
        return body
    value = _attribute(cand, component["antecedent_attribute"])
    antecedent = UNKNOWN if value is None else (PASS if value else FAIL)
    return k_or(k_not(antecedent), body)


def _exposure(
    case: Json, contract: Json, cand: Json, evidence: EvidenceResult
) -> tuple[
    str,
    tuple[str, ...],
    tuple[str, ...],
    tuple[str, ...],
    tuple[tuple[str, str], ...],
    tuple[tuple[str, str, str], ...],
]:
    trip = cand["trip"]
    support = _support(case, trip, evidence)
    candidate_states = [
        s
        for s in case["synthetic_state_domain"]
        if all(_state_map(s)[v] in allowed for v, allowed in support.items())
    ]
    state_ids = tuple(sorted(s["state_id"] for s in candidate_states))
    areas = frozenset(seg["area_id"] for seg in trip["exposure_segments"])
    pointwise = [c for c in contract["components"] if c["mechanism"] in ("SC-SYN-01", "SC-SYN-02")]
    applicable = [c for c in pointwise if _applies(c, cand, areas)]
    applicable_ids = tuple(c["component_id"] for c in applicable)
    supported = tuple(sorted(support))
    if not areas <= set(contract["area_ids"]):
        return UNKNOWN, supported, state_ids, applicable_ids, (), ()
    if not any(c["mechanism"] == "SC-SYN-01" for c in applicable) or not candidate_states:
        return UNKNOWN, supported, state_ids, applicable_ids, (), ()
    clause_results: list[tuple[str, str, str]] = []
    per_state: list[tuple[str, str]] = []
    for s in sorted(candidate_states, key=lambda s: s["state_id"]):
        values = _state_map(s)
        results = [_clause(c, cand, values, support) for c in applicable]
        clause_results += [
            (s["state_id"], c["component_id"], r) for c, r in zip(applicable, results, strict=True)
        ]
        per_state.append((s["state_id"], k_and(results)))
    robust = k_and([r for _, r in per_state])
    return robust, supported, state_ids, applicable_ids, tuple(per_state), tuple(clause_results)


@dataclass(frozen=True)
class ContractReference:
    evidence: EvidenceResult
    governance_state: str
    policy_id: str
    candidates: tuple[CandidateResult, ...]
    trip_admissible_ids: tuple[str, ...] | None
    non_exposure_admissible_ids: tuple[str, ...] | None
    robust_admissible_ids: tuple[str, ...] | None
    scope_permitted_ids: tuple[str, ...]
    effective_admissible_ids: tuple[str, ...]
    notes: tuple[str, ...] = field(default=())

    def candidate(self, plan_id: str) -> CandidateResult:
        return next(c for c in self.candidates if c.plan_id == plan_id)


def ordered(types: Iterable[str]) -> tuple[str, ...]:
    chosen = set(types)
    return tuple(t for t in TYPE_ORDER if t in chosen)


def evaluate_contract(case: Json, contract: Json) -> ContractReference:
    evidence = assess_evidence(case, contract)
    valid = evidence.validity == "VALID"
    ctx, ref = case["operational_context"], case["reference_trip"]
    g_state = case["governance"]["state"]
    policy = next(c for c in contract["components"] if c["mechanism"] == "SC-SYN-04")["policy_id"]
    scope = GOVERNANCE_SCOPES[policy][g_state]
    supports_delay = contract["non_exposure_advice"] == "UNSCHEDULED_DELAY_SUPPORTED"
    results: list[CandidateResult] = []
    for cand in case["candidate_plans"]:
        kind = advice_kind(cand)
        trip = cand["trip"]
        rho, scope_problems = derive_scope(cand, ref)
        declared = frozenset(cand["recommendation_types"])
        consistent = rho is not None and declared == rho
        permitted = consistent and rho is not None and bool(rho) and rho <= scope
        result, supported, state_ids, applicable, per_state, clauses = (
            (None, None, None, (), (), ())
            if not valid or trip is None
            else _exposure(case, contract, cand, evidence)
        )
        horizon = (
            None
            if trip is None
            else when(ctx["horizon_start"]) <= when(trip["departure_time"])
            and when(trip["return_time"]) <= when(ctx["horizon_end"])
        )
        trip_ok = trip is not None and valid and result == PASS and horizon is True
        noexp_ok = trip is None and valid and supports_delay
        results.append(
            CandidateResult(
                plan_id=cand["plan_id"],
                advice_kind=kind,
                exposure_assessment="EVALUATED"
                if trip is not None
                else "NOT_APPLICABLE_NO_EXPOSURE",
                contract_result=result,
                inside_horizon=horizon,
                supported_variable_ids=supported,
                candidate_state_ids=state_ids,
                applicable_component_ids=applicable,
                per_state_result=per_state,
                clause_results=clauses,
                trip_admissible=trip_ok,
                non_exposure_admissible=noexp_ok,
                rho_derived=None if rho is None else ordered(rho),
                scope_problems=scope_problems,
                declaration_consistent=consistent,
                scope_permitted=permitted,
                effective_admissible=(trip_ok or noexp_ok) and permitted,
            )
        )
    ids = [c.plan_id for c in results]
    trip_ids = tuple(sorted(c.plan_id for c in results if c.trip_admissible)) if valid else None
    noexp_ids = (
        tuple(sorted(c.plan_id for c in results if c.non_exposure_admissible)) if valid else None
    )
    robust = tuple(sorted((trip_ids or ()) + (noexp_ids or ()))) if valid else None
    assert len(set(ids)) == len(ids)  # noqa: S101 - schema guarantees unique plan ids
    return ContractReference(
        evidence=evidence,
        governance_state=g_state,
        policy_id=policy,
        candidates=tuple(results),
        trip_admissible_ids=trip_ids,
        non_exposure_admissible_ids=noexp_ids,
        robust_admissible_ids=robust,
        scope_permitted_ids=tuple(sorted(c.plan_id for c in results if c.scope_permitted)),
        effective_admissible_ids=tuple(
            sorted(c.plan_id for c in results if c.effective_admissible)
        ),
    )
