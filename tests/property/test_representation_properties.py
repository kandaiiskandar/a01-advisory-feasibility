"""T0-T3 structural properties on random synthetic cases (P3.4; A006 sections 9-11, 15).

Random candidates (random J(a) needs, schedules, scheduled/unscheduled Delays), random plausible
state domains and evidence (possibly uncertain or inconsistent), random governance and random
gold interpretations. The transformations receive only the public case and contract; the
independent oracle is evaluated afterwards and only by this test. Checked:

* T2 lists exactly the production effective admissible set, in original order; T3 lists the T2
  set; T0/T1 list every candidate;
* against the independent oracle: no false admission or false restriction for T2/T3, and no
  loss of representability;
* no preservation defect (coverage, raw text, mapping, independently recomputed T3 values,
  explicit empty set) and no leakage problem for any representation;
* permuting candidates changes neither the T2 set nor any T3 derived value.
"""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest
from hypothesis import event, given
from hypothesis import strategies as st

from a01.evaluation.preservation import evaluate_preservation
from a01.evaluation.representation_leakage import payload_problems
from a01.representations import load_config, transform
from a01.representations.base import RepresentationConfig
from a01_testkit import (
    ROOT,
    base_case,
    build_case,
    build_contract,
    candidate,
    delay,
    intent,
    interp,
    low_fuel,
    oracle,
    record,
    soft_return,
    state,
)
from run_representations_development import reference_view

pytestmark = pytest.mark.property
Json = dict[str, Any]
CONTRACT = build_contract()
CONFIGS: dict[str, RepresentationConfig] = {
    rid: load_config(ROOT / "configs" / "representations" / f"{rid.lower()}_v0_1.json")
    for rid in ("T0", "T1", "T2", "T3")
}
NEEDS = st.lists(st.sampled_from(["b2", "b3", "b4"]), unique=True, max_size=3).map(tuple)


def hhmm(hour: int) -> str:
    return f"{hour:02d}:00"


@st.composite
def scenarios(draw: st.DrawFn) -> tuple[Json, Json]:
    cands: list[Json] = []
    for i in range(draw(st.integers(1, 4))):
        dep = draw(st.integers(6, 9))
        ret = draw(st.integers(dep + 2, 19))
        if draw(st.integers(0, 4)) == 0:
            cands.append(delay(f"P{i}", replacement=hhmm(dep), ret=hhmm(ret), needs=draw(NEEDS)))
        else:
            cands.append(candidate(f"P{i}", needs=draw(NEEDS), dep=hhmm(dep), ret=hhmm(ret)))
    if draw(st.booleans()):
        cands.append(delay("PD"))
    rest = st.tuples(st.integers(0, 1), st.integers(0, 1), st.integers(0, 1))
    tails = draw(st.lists(rest, min_size=1, max_size=3, unique=True))
    bits = [(1, *t) for t in tails]  # b1 = 1 except, rarely, in the first state
    if draw(st.integers(0, 5)) == 0:
        bits[0] = (0, *bits[0][1:])
    states = [state(f"S{k + 1}", b) for k, b in enumerate(bits)]
    evidence = []
    for v in range(4):
        values = sorted({b[v] for b in bits})
        if draw(st.integers(0, 6)) == 0:
            continue  # missing record -> possibly INSUFFICIENT
        if draw(st.integers(0, 8)) == 0:
            values = [1 - values[0]]  # contradicts the state domain -> possibly INCONSISTENT
        evidence.append(record(f"E-b{v + 1}", f"b{v + 1}", values))
    governance = draw(st.sampled_from(["SAFE", "SAFE", "CAUTION", "UNSAFE"]))
    doc = base_case(candidates=cands, states=states, evidence=evidence, governance=governance)
    hard = (hhmm(draw(st.integers(10, 20))), draw(st.booleans())) if draw(st.booleans()) else None
    soft: list[Json] = []
    if draw(st.booleans()):
        soft.append(low_fuel(draw(st.integers(1, 3))))
    if draw(st.booleans()):
        soft.append(soft_return(hhmm(draw(st.integers(10, 20))), False, draw(st.integers(1, 3))))
    gold = intent("TK-CASE", interp("I1", hard, tuple(soft)))
    return doc, gold


@given(scenarios())
def test_representations_preserve_the_admissible_set(scenario: tuple[Json, Json]) -> None:
    doc, gold = scenario
    case = build_case(doc)
    results = {rid: transform(copy.deepcopy(doc), CONTRACT, cfg) for rid, cfg in CONFIGS.items()}
    ref = reference_view(oracle(doc, gold))  # evaluated only after every transformation
    event(f"evidence={ref.evidence_validity}")
    event(f"empty={not ref.effective_admissible_ids}")
    all_ids = tuple(c.plan_id for c in case.candidate_plans)
    for rid, result in results.items():
        assert result.payload is not None, result.metadata.error_detail
        report = evaluate_preservation(case, CONTRACT, result, ref)
        assert report.defects == (), (rid, report.coverage_problems, report.mapping_problems,
                                      report.derived_problems)  # fmt: skip
        assert payload_problems(result.payload, result.metadata, case, CONTRACT, []) == []
        if rid in ("T0", "T1"):
            assert result.metadata.retained_candidate_ids == all_ids
        else:
            kept = result.metadata.retained_candidate_ids
            assert kept == tuple(p for p in all_ids if p in ref.effective_admissible_ids)
            assert report.false_admissions == ()
            assert report.false_restrictions == ()
            assert not report.loss_of_representability
    assert results["T3"].metadata.retained_candidate_ids == (
        results["T2"].metadata.retained_candidate_ids
    )


@given(scenarios(), st.randoms(use_true_random=False))
def test_permutation_invariance(scenario: tuple[Json, Json], rnd: Any) -> None:
    doc, _ = scenario
    perm = copy.deepcopy(doc)
    rnd.shuffle(perm["candidate_plans"])
    a = transform(copy.deepcopy(doc), CONTRACT, CONFIGS["T3"])
    b = transform(perm, CONTRACT, CONFIGS["T3"])
    assert set(a.metadata.retained_candidate_ids) == set(b.metadata.retained_candidate_ids)
    assert a.payload is not None
    assert b.payload is not None
    assert a.payload.structured is not None
    assert b.payload.structured is not None
    da = {
        d.plan_id: json.dumps(d.model_dump(mode="json")) for d in a.payload.structured.derived or ()
    }
    db = {
        d.plan_id: json.dumps(d.model_dump(mode="json")) for d in b.payload.structured.derived or ()
    }
    assert da == db
