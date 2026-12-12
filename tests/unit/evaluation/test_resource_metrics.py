"""A01-RESOURCE-METRICS-1.0: nearest-rank quantiles and per-request frequencies (A008 s.17)."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest

from a01.adapters.base import InferenceConfig
from a01.adapters.prompting import MockPlainTemplate
from a01.adapters.solvers import B0SolverAdapter, MockFailure, ScriptedMockAdapter, advise_first
from a01.adapters.tokenization import ArtificialMockTokenizer
from a01.domain.base import canonical_json
from a01.domain.case import AdvisoryCase
from a01.evaluation.resource_metrics import MEDIAN, P95, compute, nearest_rank
from a01.representations import load_config, transform
from a01.verification.b0_adapter import parse_b0_response
from a01.verification.binding import InvocationPolicy
from a01.verification.execution import RunRecordV11, execute_attempt
from a01_testkit import ROOT
from verification_kit import c2

pytestmark = pytest.mark.unit
CAUTION = ROOT / "tests" / "fixtures" / "p3_1_r1" / "case_governance_caution_v2.json"


# ---------------------------------------------------------------- nearest rank ----
@pytest.mark.parametrize(
    ("values", "q", "expected"),
    [
        # n=1: every quantile is the value
        ([7], MEDIAN, 7), ([7], P95, 7),
        # n=4 sorted [1,2,3,4]: median rank ceil(2)=2 -> 2 (lower middle); p95 rank ceil(3.8)=4
        ([4, 1, 3, 2], MEDIAN, 2), ([4, 1, 3, 2], P95, 4),
        # n=5 sorted [10..50]: median rank ceil(2.5)=3 -> 30; p95 rank ceil(4.75)=5 -> 50
        ([50, 10, 40, 20, 30], MEDIAN, 30), ([50, 10, 40, 20, 30], P95, 50),
        # n=20 values 1..20: p95 rank ceil(19)=19 -> 19 (not the maximum)
        (list(range(1, 21)), P95, 19), (list(range(1, 21)), MEDIAN, 10),
        # n=21: p95 rank ceil(19.95)=20
        (list(range(1, 22)), P95, 20),
        # ties
        ([5, 5, 5, 9], MEDIAN, 5), ([5, 5, 5, 9], Fraction(3, 4), 5),
        ([5, 5, 5, 9], Fraction(1), 9),
    ],
)  # fmt: skip
def test_nearest_rank_hand_values(values: list[int], q: Fraction, expected: int) -> None:
    assert nearest_rank(values, q) == expected


def test_nearest_rank_domain() -> None:
    with pytest.raises(ValueError, match="empty population"):
        nearest_rank([], MEDIAN)
    for q in (Fraction(0), Fraction(11, 10)):
        with pytest.raises(ValueError, match=r"q must be in"):
            nearest_rank([1], q)


# ----------------------------------------------------------------- frequencies ----
def _doc(path: Path) -> str:
    return canonical_json(AdvisoryCase.model_validate_json(path.read_text(encoding="utf-8")))


def _mock(failure: MockFailure | None, capacity: int = 100_000) -> RunRecordV11:
    contract = c2()
    cfg = load_config(ROOT / "configs" / "representations" / "t1_v0_1.json")
    return execute_attempt(
        run_id="m:r", document=_doc(CAUTION), delivery_contract=contract,
        adapter=ScriptedMockAdapter("M", advise_first, failure=failure),
        inference=InferenceConfig(config_id="G", decoding="GREEDY", timeout_seconds=30,
                                  max_new_tokens=8),
        represent=lambda c: transform(c, contract, cfg), template=MockPlainTemplate(),
        tokenizer=ArtificialMockTokenizer(), context_capacity=capacity,
        capacity_source="ARTIFICIAL_MOCK_DECLARATION",
    ).record  # fmt: skip


def test_mixed_batch_frequencies_keep_failures_in_denominators() -> None:
    # hand composition: 2 completed, 1 OOM, 1 backend error, 1 context exceeded (capacity 10)
    records = [_mock(None), _mock(None), _mock(MockFailure.OUT_OF_MEMORY),
               _mock(MockFailure.BACKEND_EXECUTION_ERROR), _mock(None, capacity=10)]  # fmt: skip
    m = {x.metric_id: x for x in compute(records)}
    assert m["RES00"].n == 5
    assert (m["RES01.COMPLETED"].numerator, m["RES01.COMPLETED"].denominator) == (2, 5)
    assert m["RES01.OUT_OF_MEMORY"].frequency == "1/5"
    assert m["RES01.CONTEXT_CAPACITY_EXCEEDED"].frequency == "1/5"
    assert m["RES01.TIMEOUT"].frequency == "0/1"
    assert m["RES01.TIMEOUT"].denominator == 5
    assert m["RES02"].frequency == "3/5"
    assert m["RES04"].status == "NOT_APPLICABLE_POLICY"
    assert m["RES05.SOLVER_PROPOSAL_VERIFIED"].frequency == "2/5"
    assert m["RES05.VERIFIER_FALLBACK"].frequency == "3/5"
    assert m["RES10"].n == 5
    assert m["RES11"].n == 2
    assert m["RES20"].status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    assert m["RES20"].n == 5
    assert m["RES21"].status == "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS"
    assert m["RES21"].n == 2
    assert m["RES30"].status == "NOT_MEASURED"
    assert (m["RES31"].status, m["RES32"].status) == (
        "NOT_MEASURED_NO_ACCELERATOR_BACKEND", "UNAVAILABLE_NO_SUPPORTED_METER",
    )  # fmt: skip
    for metric in m.values():
        if metric.status == "UNAVAILABLE_NO_SUPPORTED_METER":
            assert metric.median is None
            assert metric.frequency is None


def test_quantile_values_follow_the_convention_on_real_records() -> None:
    records = [_mock(None) for _ in range(5)]
    m = {x.metric_id: x for x in compute(records)}
    e2e = sorted(r.timing.end_to_end_ns for r in records)
    assert (m["RES10"].median, m["RES10"].p95, m["RES10"].maximum) == (e2e[2], e2e[4], e2e[4])
    # every _mock call builds a fresh adapter, so all five attempts are COLD
    assert (m["RES12"].n, m["RES13"].n, m["RES13"].status) == (5, 0, "UNDEFINED_NO_VALUES")


def test_b0_tokens_are_not_applicable_and_short_circuit_frequency() -> None:
    contract = c2()
    b0 = B0SolverAdapter(contract)
    inf = InferenceConfig(config_id="D", decoding="NOT_APPLICABLE_DETERMINISTIC_SOLVER",
                          timeout_seconds=30)  # fmt: skip
    recs = [execute_attempt(run_id="b:r", document=_doc(CAUTION), delivery_contract=contract,
                            adapter=b0, inference=inf, parse=parse_b0_response,
                            invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT).record
            for _ in range(2)]  # fmt: skip
    m = {x.metric_id: x for x in compute(recs)}
    assert m["RES20"].status == "NOT_APPLICABLE_DETERMINISTIC_SOLVER"
    assert m["RES21"].status == "NOT_APPLICABLE_DETERMINISTIC_SOLVER"
    assert m["RES04"].frequency == "0/1"
    assert m["RES04"].denominator == 2


def test_empty_population_is_undefined_not_zero() -> None:
    m = {x.metric_id: x for x in compute([])}
    assert m["RES02"].status == "UNDEFINED_ZERO_DENOMINATOR"
    assert m["RES02"].frequency is None
    assert m["RES10"].status == "UNDEFINED_NO_VALUES"
    assert m["RES10"].median is None
