"""B0 ranking and decisions versus the independent oracle (P3.3; A005/BD-06, BD-07).

Random synthetic cases and random structured interpretations (1-2 interpretations, optional hard
requirement, random weighted soft criteria, random postponement, optional unscheduled Delay,
random governance, absent fuel attributes) are given to the evaluation-only B0-ORACLE-INTENT
path and to the oracle with the current semantics A01-ORACLE-1.1.0. This isolates ranking and
output construction from parsing. Checked:

* every intermediate the two compute independently agrees: hard status, exact utilities, feasible
  optimum, useful sets, material and postponement ambiguity, regret applicability;
* the B0 output (under both ambiguity policies) is one of the oracle's acceptable patterns, and an
  undefined useful set leads B0 to CLARIFY with UTILITY_UNDEFINED;
* candidate permutation does not change the B0 proposal.
"""

from __future__ import annotations

import json
import random
from typing import Any

import pytest
from hypothesis import event, given
from hypothesis import strategies as st

from a01.baselines.config import DEFAULT_CONFIG
from a01.baselines.ranking import rank
from a01.domain.reference import PreferenceInterpretation
from a01.evaluation.b0_oracle_intent import intent_from_gold, run_b0_oracle_intent
from a01_testkit import (
    base_case,
    build_case,
    build_contract,
    candidate,
    delay,
    evaluate,
    intent,
    interp,
    low_fuel,
    oracle,
    soft_depart,
    soft_return,
    v13,
)

pytestmark = pytest.mark.property
Json = dict[str, Any]
CONTRACT = build_contract()
FUEL = st.sampled_from(["LOW", "MEDIUM", "HIGH", None])
POSTPONEMENT = st.sampled_from(
    [
        "POSTPONEMENT_ACCEPTABLE",
        "POSTPONEMENT_PREFERRED",
        "POSTPONEMENT_NOT_PREFERRED",
        "POSTPONEMENT_UNSPECIFIED",
    ]
)


def hhmm(hour: int) -> str:
    return f"{hour:02d}:00"


@st.composite
def trips(draw: st.DrawFn) -> list[Json]:
    out = []
    n = draw(st.integers(1, 4))
    for i in range(n):
        dep = draw(st.integers(6, 9))
        ret = draw(st.integers(dep + 3, 20))
        reference = draw(st.booleans()) and i == 0
        plan = candidate(
            f"P{i}",
            dep="06:00" if reference else hhmm(dep),
            ret="12:00" if reference else hhmm(ret),
        )
        fuel = draw(FUEL)
        if fuel is not None:
            plan["trip"]["estimated_fuel_burden"] = fuel
        out.append(plan)
    return out


@st.composite
def interpretation(draw: st.DrawFn, iid: str) -> Json:
    hard = None
    if draw(st.booleans()):
        hard = (hhmm(draw(st.integers(9, 21))), draw(st.booleans()))
    soft: list[Json] = []
    if draw(st.booleans()):
        soft.append(low_fuel(draw(st.integers(1, 5))))
    if draw(st.booleans()):
        soft.append(
            soft_return(
                hhmm(draw(st.integers(9, 21))), draw(st.booleans()), draw(st.integers(1, 5))
            )
        )
    if draw(st.booleans()):
        soft.append(soft_depart(hhmm(draw(st.integers(6, 10))), draw(st.integers(1, 5))))
    return interp(iid, hard, tuple(soft), draw(POSTPONEMENT))


@st.composite
def scenarios(draw: st.DrawFn) -> tuple[Json, Json]:
    cands = draw(trips())
    if draw(st.booleans()):
        cands.append(delay("PD"))
    governance = draw(st.sampled_from(["SAFE", "SAFE", "CAUTION", "UNSAFE"]))
    doc = v13(base_case(candidates=cands, governance=governance))
    n = draw(st.integers(1, 2))
    gold = intent("TK-CASE", *(draw(interpretation(f"I{k + 1}")) for k in range(n)))
    return doc, gold


@given(scenarios())
def test_b0_oracle_intent_agrees_with_the_independent_oracle(scenario: tuple[Json, Json]) -> None:
    doc, gold_doc = scenario
    ref = oracle(doc, gold_doc)
    case = build_case(doc)
    gold = PreferenceInterpretation.model_validate_json(json.dumps(gold_doc))
    evaluation = evaluate(case)
    if ref.contract.evidence.validity == "VALID" and ref.contract.effective_admissible_ids:
        ranking = rank(
            case,
            evaluation,
            intent_from_gold(gold).interpretations,
            DEFAULT_CONFIG.tau,
            DEFAULT_CONFIG.delta,
        )
        assert ranking.admissible_ids == ref.contract.effective_admissible_ids
        assert ranking.utility_mode == ref.preferences.utility_mode
        for mine, theirs in zip(
            ranking.interpretations, ref.preferences.interpretations, strict=True
        ):
            assert mine.hard_status == dict(theirs.hard_status)
            assert mine.utility == dict(theirs.utilities)
            assert mine.eligible_ids == theirs.hard_eligible_ids
            assert mine.optimum == theirs.optimal_utility
            assert mine.useful_trip_ids == theirs.useful_trip_ids
            assert mine.useful_ids == theirs.useful_ids
            assert mine.delay_status == theirs.delay_usefulness
        assert ranking.useful_ids == ref.preferences.useful_ids
        assert ranking.material_ambiguity == ref.preferences.material_ambiguity
        assert ranking.postponement_unresolved == ref.preferences.postponement_ambiguity
        assert ranking.regret_applicable == ref.preferences.regret_defined
    for policy in ("ADVISE_ROBUST", "CLARIFY"):
        config = DEFAULT_CONFIG.model_copy(update={"ambiguity_policy": policy})
        proposal = run_b0_oracle_intent(case, CONTRACT, gold, config)
        event(f"{policy}: {proposal.status.value} {ref.preferences.utility_mode}")
        if ref.preferences.material_ambiguity:
            kind = "postponement" if ref.preferences.postponement_ambiguity else "interpretations"
            event(f"material ambiguity ({kind})")
        assert proposal.execution_path == "B0_ORACLE_INTENT_DIAGNOSTIC"
        if ref.outputs.pattern_status == "DEFINED":
            assert (proposal.status.value, proposal.plan_id) in set(ref.outputs.acceptable_patterns)
            if ref.outputs.required_reason is not None:
                assert ref.outputs.required_reason in {r.value for r in proposal.reason_codes}
        else:
            assert ref.outputs.pattern_status == "UNDEFINED_INDETERMINATE"
            assert (proposal.status.value, [r.value for r in proposal.reason_codes][:1]) == (
                "CLARIFY",
                ["UTILITY_UNDEFINED"],
            )
        if proposal.plan_id is not None:
            assert proposal.plan_id in ref.contract.effective_admissible_ids


@given(scenarios(), st.randoms(use_true_random=False))
def test_b0_oracle_intent_is_permutation_invariant(
    scenario: tuple[Json, Json], rnd: random.Random
) -> None:
    doc, gold_doc = scenario
    gold = PreferenceInterpretation.model_validate_json(json.dumps(gold_doc))
    first = run_b0_oracle_intent(build_case(doc), CONTRACT, gold).model_dump_json()
    shuffled = json.loads(json.dumps(doc))
    rnd.shuffle(shuffled["candidate_plans"])
    assert run_b0_oracle_intent(build_case(shuffled), CONTRACT, gold).model_dump_json() == first
