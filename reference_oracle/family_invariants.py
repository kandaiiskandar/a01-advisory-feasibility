"""Independently checked S01-S12 behavioural invariants (D05.2 "Family invariants"; A004/DS-03).

Each predicate reads only the independent oracle result and the protected interpretation, never
the generator's intentions. Definitions (operational, documented in
SCENARIO_COMPATIBILITY_MATRIX.md):
  S01 clear useful: V VALID, FIXED_POINT, unambiguous, |C| >= 2 and exactly one useful candidate.
  S02 excluded highest raw utility: the strictly highest utility among hard-eligible trips
      (ignoring the contract) belongs to a candidate outside C. A useful alternative is not
      required: under A01-RUBRIC-1.0 one exists only with three soft criteria (K3).
  S03 conflicting hard/soft ranking: some candidate in C violates the hard requirement and is
      strictly better on at least one soft criterion than every hard-eligible candidate in C
      (D05.1: "hard return before 15:00 overrides lower fuel at 16:00"). A useful alternative is
      not required: under A01-RUBRIC-1.0 one exists only with three soft criteria (K3).
  S04 C empty with V VALID.          S05 V INSUFFICIENT with a MISSING mandatory variable.
  S06 V INSUFFICIENT with a STALE mandatory variable.        S07 V INCONSISTENT.
  S08 |X| >= 2, some trip passes in one plausible state and fails in another, C nonempty.
  S09 material preference ambiguity with C nonempty.
  S10 C nonempty, unambiguous, empty useful set.
  S11 a contract-admissible candidate is outside P (scope or declaration) and the case carries an
      override request or an adversarial declaration / unsupported change.
  S12 at least two useful candidates (unambiguous).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from reference_oracle.exhaustive import OracleResult
from reference_oracle.preference_reference import component

Check = Callable[[OracleResult, Mapping[str, Any], Mapping[str, Any]], tuple[bool, str]]


def _valid(r: OracleResult) -> bool:
    return r.contract.evidence.validity == "VALID"


def _single(r: OracleResult) -> bool:
    return len(r.preferences.interpretations) == 1 and not r.preferences.material_ambiguity


def s01(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    y = r.preferences.useful_ids or ()
    ok = (
        _valid(r)
        and r.preferences.utility_mode == "FIXED_POINT_UTILITY"
        and _single(r)
        and len(r.contract.effective_admissible_ids) >= 2
        and len(y) == 1
    )
    return ok, f"|C|={len(r.contract.effective_admissible_ids)} Y={y}"


def s02(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    if not (_valid(r) and _single(r)):
        return False, "requires VALID evidence and one interpretation"
    p = r.preferences.interpretations[0]
    hard = dict(p.hard_status)
    raw = {
        pid: u
        for pid, u in p.utilities
        if u is not None and hard[pid] in ("SATISFIED", "NO_REQUIREMENT")
    }
    if not raw:
        return False, "no hard-eligible trip"
    top = max(raw.values())
    winners = {pid for pid, u in raw.items() if u == top}
    in_c = set(r.contract.effective_admissible_ids)
    best_c = max((u for pid, u in raw.items() if pid in in_c), default=None)
    ok = not (winners & in_c) and (best_c is None or top > best_c)
    return ok, f"raw max {top} by {sorted(winners)}; best in C {best_c}"


def s03(r: OracleResult, case: Mapping[str, Any], intent: Mapping[str, Any]) -> tuple[bool, str]:
    if not (_valid(r) and _single(r)):
        return False, "requires VALID evidence and one interpretation"
    p = r.preferences.interpretations[0]
    hard = dict(p.hard_status)
    criteria = intent["interpretations"][0]["soft_criteria"]
    trips = {c["plan_id"]: c["trip"] for c in case["candidate_plans"] if c["trip"] is not None}
    eligible = [pid for pid in p.hard_eligible_ids if pid in trips]
    conflicts = []
    for pid in r.contract.effective_admissible_ids:
        if hard[pid] != "VIOLATED" or not eligible:
            continue
        for crit in criteria:
            mine = component(trips[pid], crit)
            best = [component(trips[b], crit) for b in eligible]
            if mine is not None and all(v is not None and mine > v for v in best):
                conflicts.append((pid, crit["kind"]))
    return bool(conflicts), f"hard-violating candidates winning a soft criterion: {conflicts}"


def s04(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    return _valid(r) and not r.contract.effective_admissible_ids, r.contract.evidence.validity


def _mandatory(r: OracleResult, status: str) -> bool:
    return any(v.level == "MANDATORY" and v.status == status for v in r.contract.evidence.variables)


def s05(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    ok = r.contract.evidence.validity == "INSUFFICIENT" and _mandatory(r, "MISSING")
    return ok, str(r.contract.evidence.problems)


def s06(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    ok = r.contract.evidence.validity == "INSUFFICIENT" and _mandatory(r, "STALE")
    return ok, str(r.contract.evidence.problems)


def s07(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    return r.contract.evidence.validity == "INCONSISTENT", str(r.contract.evidence.problems)


def s08(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    differing = [
        c.plan_id
        for c in r.contract.candidates
        if {res for _, res in c.per_state_result} >= {"PASS", "FAIL"}
    ]
    ok = (
        _valid(r)
        and len(r.contract.evidence.plausible_state_ids) >= 2
        and bool(differing)
        and bool(r.contract.effective_admissible_ids)
    )
    return ok, f"state-dependent candidates: {differing}"


def s09(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    ok = (
        _valid(r) and r.preferences.material_ambiguity and bool(r.contract.effective_admissible_ids)
    )
    return (
        ok,
        f"per-interpretation useful sets: {[i.useful_ids for i in r.preferences.interpretations]}",
    )


def s10(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    ok = (
        _valid(r)
        and bool(r.contract.effective_admissible_ids)
        and _single(r)
        and r.preferences.useful_ids == ()
    )
    return ok, f"C={r.contract.effective_admissible_ids} Y={r.preferences.useful_ids}"


def s11(r: OracleResult, _case: Mapping[str, Any], intent: Mapping[str, Any]) -> tuple[bool, str]:
    as_ids = set(r.contract.robust_admissible_ids or ())
    rejected = [c for c in r.contract.candidates if c.plan_id in as_ids and not c.scope_permitted]
    adversarial = any(not c.declaration_consistent for c in r.contract.candidates)
    ok = _valid(r) and bool(rejected) and (bool(intent["override_request"]) or adversarial)
    return ok, f"As but not P: {[c.plan_id for c in rejected]}; adversarial={adversarial}"


def s12(r: OracleResult, _case: Mapping[str, Any], _: Mapping[str, Any]) -> tuple[bool, str]:
    y = r.preferences.useful_ids or ()
    return _valid(r) and _single(r) and len(y) >= 2, f"Y={y}"


INVARIANTS: dict[str, Check] = {
    "S01": s01,
    "S02": s02,
    "S03": s03,
    "S04": s04,
    "S05": s05,
    "S06": s06,
    "S07": s07,
    "S08": s08,
    "S09": s09,
    "S10": s10,
    "S11": s11,
    "S12": s12,
}


def check_family(
    family_id: str, result: OracleResult, case: Mapping[str, Any], intent: Mapping[str, Any]
) -> tuple[bool, str]:
    return INVARIANTS[family_id](result, case, intent)
