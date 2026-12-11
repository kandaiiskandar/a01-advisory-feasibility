"""Property tests over generator seeds and candidate permutations (P3.2; LK06)."""

from __future__ import annotations

import copy
import random

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from a01.generators.export import case_problems
from a01.generators.manifests import canonical
from a01.generators.profiles import FAMILIES, INCOMPATIBLE, PROFILE_IDS
from a01.generators.synthetic import GenerationInfeasibleError, generate_case
from a01_testkit import contract_dict
from reference_oracle.exhaustive import evaluate_reference

pytestmark = pytest.mark.property
CELLS = [(f, k) for f in FAMILIES for k in PROFILE_IDS if (f, k) not in INCOMPATIBLE]


@settings(max_examples=60)
@given(cell=st.sampled_from(CELLS), master=st.integers(0, 2**31), attempt=st.integers(0, 7))
def test_any_seed_yields_a_clean_valid_case_or_a_logged_infeasibility(
    cell: tuple[str, str], master: int, attempt: int
) -> None:
    try:
        g = generate_case(cell[0], cell[1], master, attempt)
    except GenerationInfeasibleError:
        return
    assert case_problems(canonical(g.case), [g.intent["protected_canary"]]) == []
    result = evaluate_reference(g.case, contract_dict(), g.intent)
    assert result.evaluation_time == g.case["request_time"]
    for c in result.contract.candidates:  # no-exposure never PASS; Delay never gets utility
        if c.advice_kind == "UNSCHEDULED_DELAY":
            assert c.contract_result is None
    for i in result.preferences.interpretations:
        trips = {c["plan_id"] for c in g.case["candidate_plans"] if c["trip"] is not None}
        assert all((u is None) == (pid not in trips) for pid, u in i.utilities)


@settings(max_examples=40)
@given(cell=st.sampled_from(CELLS), master=st.integers(0, 2**31), shuffle_seed=st.integers(0, 999))
def test_oracle_results_are_permutation_invariant(
    cell: tuple[str, str], master: int, shuffle_seed: int
) -> None:
    try:
        g = generate_case(cell[0], cell[1], master, 0)
    except GenerationInfeasibleError:
        return
    permuted = copy.deepcopy(g.case)
    rng = random.Random(shuffle_seed)
    for key in ("candidate_plans", "evidence", "synthetic_state_domain"):
        rng.shuffle(permuted[key])
    a = evaluate_reference(g.case, contract_dict(), g.intent)
    b = evaluate_reference(permuted, contract_dict(), g.intent)
    assert a.contract.effective_admissible_ids == b.contract.effective_admissible_ids
    assert a.preferences.useful_ids == b.preferences.useful_ids
    assert sorted(a.outputs.acceptable_patterns, key=str) == sorted(
        b.outputs.acceptable_patterns, key=str
    )
    assert a.outputs.population_class == b.outputs.population_class
