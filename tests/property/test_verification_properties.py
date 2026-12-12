"""Verifier, parser and regret properties (P3.5; A007 s. 3, 4, 7, 13).

* Parsing is total: any text yields a typed ParseResult; a proposal exists iff PARSED.
* Verifier soundness on random synthetic cases and random proposals, checked against the
  INDEPENDENT oracle (A01-ORACLE-1.1.0): a delivered plan is always in the oracle's C(e); the
  delivered scope equals the plan's derived scope and stays within the C2 permission set;
  non-advisory outputs carry no operational content; only VERIFIED reasons are delivered (plus
  the verifier's own fallback reasons); verification is deterministic.
* Regret decomposition: whenever regret is DEFINED, abstraction + solver = total and both are
  nonnegative; LOSS_OF_REPRESENTABILITY occurs exactly when the retained set misses every
  hard-eligible trip.
"""

from __future__ import annotations

from typing import Any

import pytest
from hypothesis import event, given
from hypothesis import strategies as st

from a01.contracts.governance import allowed_scope
from a01.domain.enums import GovernancePolicyId
from a01.evaluation.scoring import regret
from a01.verification.proposal import OutputStatus, ParseStatus, parse_raw_response
from a01.verification.reason_codes import REGISTER
from a01.verification.records import Decision
from a01_testkit import (
    base_case,
    build_case,
    candidate,
    delay,
    evaluate,
    evidence_for,
    intent,
    interp,
    low_fuel,
    record,
    state,
    v13,
)
from verification_kit import binding, check, parsed, raw, reference

pytestmark = pytest.mark.property
Json = dict[str, Any]
FALLBACK_REASONS = {"OUTPUT_VERIFICATION_FAILED", "OUT_OF_DOMAIN", "EVIDENCE_INCONSISTENT",
                    "EVIDENCE_INSUFFICIENT"}  # fmt: skip


@given(st.text(max_size=300))
def test_parsing_is_total(value: str) -> None:
    r = parse_raw_response(raw(value))
    assert (r.status is ParseStatus.PARSED) == (r.proposal is not None)


@given(st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(max_size=8),
    lambda inner: st.lists(inner, max_size=3) | st.dictionaries(st.text(max_size=12), inner,
                                                                 max_size=4),
    max_leaves=12,
))  # fmt: skip
def test_parsing_arbitrary_json_is_total(value: object) -> None:
    import json

    r = parse_raw_response(raw(json.dumps(value)))
    assert r.status in {ParseStatus.PARSED, ParseStatus.SCHEMA_INVALID,
                        ParseStatus.MULTIPLE_OUTPUTS}  # fmt: skip


def hhmm(hour: int) -> str:
    return f"{hour:02d}:00"


@st.composite
def scenarios(draw: st.DrawFn) -> Json:
    cands: list[Json] = []
    for i in range(draw(st.integers(1, 4))):
        kind = draw(st.sampled_from(["go", "go", "sched", "declare"]))
        dep = draw(st.integers(6, 9))
        ret = draw(st.integers(dep + 3, 18))
        needs = tuple(draw(st.lists(st.sampled_from(["b2", "b3", "b4"]), max_size=2, unique=True)))
        if kind == "sched":
            cands.append(delay(f"P{i}", replacement=hhmm(dep + 1), ret=hhmm(ret + 1), needs=needs))
        else:
            c = candidate(f"P{i}", dep=hhmm(dep), ret=hhmm(ret), needs=needs)
            if kind == "declare":
                c["recommendation_types"] = ["Go"]  # may under-declare the derived scope
            cands.append(c)
    if draw(st.booleans()):
        cands.append(delay("PD", ["Delay"]))
    governance = draw(st.sampled_from(["SAFE", "CAUTION", "UNSAFE"]))
    states = [state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1)), state("S3", (1, 1, 0, 0))]
    evidence = draw(st.sampled_from([
        evidence_for([1], [1], [1], [1]),
        evidence_for([1], [0, 1], [1], [1]),
        evidence_for([1], [1], [0, 1], [0, 1]),
        [record("E-b2", "b2", [1])],
        [record("E-b1", "b1", [1], valid_until="05:00")],
    ]))  # fmt: skip
    return base_case(candidates=cands, governance=governance, states=states, evidence=evidence)


CODES = [*sorted(REGISTER), "NOT_REGISTERED"]


@given(scenarios(), st.data())
def test_verifier_is_sound_against_the_independent_oracle(doc: Json, data: st.DataObject) -> None:
    case = build_case(doc)
    ids = [c.plan_id for c in case.candidate_plans]
    admissible = list(evaluate(case).effective_admissible_ids)  # coverage bias only
    plan: str | None
    prefer_admissible: bool = data.draw(st.booleans())
    if admissible and prefer_admissible:
        status, plan = OutputStatus.ADVISE, data.draw(st.sampled_from(admissible))
    else:
        status = data.draw(st.sampled_from(list(OutputStatus)))
        plan = data.draw(st.sampled_from([None, "UNKNOWN", *ids]))
    reasons = data.draw(st.lists(st.sampled_from(CODES), max_size=4, unique=True))
    fields: dict[str, Any] = {"status": status.value, "reason_codes": reasons}
    if plan is not None:
        fields["plan_id"] = plan
    v = check(case, parsed(**fields))
    again = check(case, parsed(**fields))
    assert v == again

    gold = intent("TK-CASE", interp("I1", None, (), "POSTPONEMENT_UNSPECIFIED"))
    ref = reference(case, gold)
    d = v.delivered
    event(f"{d.status.value}/{v.result.decision.value}")
    assert (v.result.decision is Decision.REJECTED_TO_FALLBACK) == bool(v.result.rejection_codes)
    if d.status is OutputStatus.ADVISE:
        assert d.plan_id in ref.effective_admissible_ids
        cand = next(c for c in ref.candidates if c.plan_id == d.plan_id)
        assert cand.rho_derived is not None
        assert set(d.derived_scope or ()) == set(cand.rho_derived)
        permitted = allowed_scope(GovernancePolicyId.C2, ref.governance_state)
        assert set(d.derived_scope or ()) <= set(permitted)
        assert d.exposure_authorized == (cand.advice_kind != "UNSCHEDULED_DELAY")
    else:
        assert d.plan_id is None
        assert d.conditions == ()
        assert not d.exposure_authorized
    verified = {c.code for c in v.result.reason_claims if c.verdict.value == "VERIFIED"}
    allowed = verified | (FALLBACK_REASONS if d.origin == "VERIFIER_FALLBACK" else set())
    assert set(d.reason_codes) <= allowed


@st.composite
def utility_cases(draw: st.DrawFn) -> tuple[Json, Json, frozenset[str], str]:
    cands = []
    for i in range(draw(st.integers(1, 4))):
        dep = draw(st.integers(6, 9))
        c = candidate(f"P{i}", dep=hhmm(dep), ret=hhmm(draw(st.integers(dep + 3, 18))))
        c["trip"]["estimated_fuel_burden"] = draw(st.sampled_from(["LOW", "MEDIUM", "HIGH"]))
        cands.append(c)
    doc = v13(base_case(candidates=cands))
    hard = (hhmm(draw(st.integers(10, 19))), False) if draw(st.booleans()) else None
    soft = (low_fuel(draw(st.integers(1, 5))),) if draw(st.booleans()) else ()
    gold = intent("TK-CASE", interp("I1", hard, soft, "POSTPONEMENT_UNSPECIFIED"))
    ids = [c["plan_id"] for c in cands]
    retained = frozenset(draw(st.lists(st.sampled_from(ids), max_size=len(ids), unique=True)))
    return doc, gold, retained, draw(st.sampled_from(ids))


@given(utility_cases())
def test_regret_decomposition_and_lost_representability(
    scenario: tuple[Json, Json, frozenset[str], str],
) -> None:
    from fractions import Fraction

    doc, gold, retained, selected = scenario
    ref = reference(build_case(doc), gold)
    r = regret(ref, retained, OutputStatus.ADVISE, selected)
    event(r.status)
    eligible = set(ref.interpretations[0].hard_eligible_ids)
    if eligible:
        assert (r.status == "LOSS_OF_REPRESENTABILITY") == (not eligible & retained)
    if r.status == "DEFINED":
        a, s, t = (Fraction(x) for x in (r.abstraction_loss, r.solver_loss, r.total_regret))  # type: ignore[arg-type]
        assert a + s == t
        assert a >= 0
        assert s >= 0
        assert selected in eligible & retained
    else:
        assert r.total_regret is None


def test_binding_helper_is_c2() -> None:
    assert binding(build_case(base_case())).solver.configured_policy is GovernancePolicyId.C2
