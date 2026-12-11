"""Case-contract binding (layer L2): CT12 and malformed configurations raise, never default."""

from __future__ import annotations

import json
from datetime import datetime, timedelta

import pytest
from pydantic import ValidationError

from a01.contracts.clock import FixedClock
from a01.contracts.errors import (
    ContractBindingError,
    ContractMismatchError,
    UnsupportedContractVersionError,
)
from a01.contracts.registry import SUPPORTED_SEMANTICS_VERSIONS, check_supported
from a01.domain.contract import SyntheticContractSpec
from a01_testkit import (
    HISTORICAL_CONTRACT_PATH,
    HISTORICAL_FIXTURES,
    base_case,
    build_case,
    build_contract,
    candidate,
    case_dict,
    delay,
    evaluate,
    state,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("field", "value"),
    [("version", "1.0.0"), ("contract_id", "SC-SYN-OTHER")],
)
def test_ct12_case_referencing_other_contract_fails(field: str, value: str) -> None:
    data = case_dict("case_d05_2_robust_v2.json")
    data["contract_reference"][field] = value
    with pytest.raises(ContractMismatchError):
        evaluate(data)


def test_ct12_unsupported_semantics_version_fails_at_registry() -> None:
    assert frozenset({"SC-SYN-COMPOSE/2"}) == SUPPORTED_SEMANTICS_VERSIONS
    unvalidated = SyntheticContractSpec.model_construct(  # bypasses validation deliberately
        **{**build_contract().__dict__, "semantics_version": "SC-SYN-COMPOSE/1"}
    )
    with pytest.raises(UnsupportedContractVersionError):
        check_supported(unvalidated)


@pytest.mark.parametrize(
    ("states", "message"),
    [
        ([{"state_id": "S1", "assignment": [{"variable_id": "b1", "value": 1}]}], "missing"),
        (
            [
                {
                    "state_id": "S1",
                    "assignment": [
                        *state("S1", (1, 1, 1, 1))["assignment"],
                        {"variable_id": "b9", "value": 1},
                    ],
                }
            ],
            "unknown",
        ),
        ([state("S1", (1, 1, 2, 1))], "non-Boolean"),
    ],
)
def test_state_domain_must_match_contract_variables(states: list[object], message: str) -> None:
    with pytest.raises(ContractBindingError, match=message):
        evaluate(base_case(states=states))  # type: ignore[arg-type]


def test_candidate_attributes_must_match_contract() -> None:
    missing = candidate("P1")
    missing["synthetic_attributes"] = []
    with pytest.raises(ContractBindingError, match="missing"):
        evaluate(base_case(candidates=[missing]))
    extra = candidate("P1")
    extra["synthetic_attributes"].append({"attribute_id": "c9", "value": True})
    with pytest.raises(ContractBindingError, match="unknown"):
        evaluate(base_case(candidates=[extra]))


def test_evaluation_time_must_not_precede_request() -> None:
    case = build_case(base_case())
    with pytest.raises(ContractBindingError, match="precede"):
        evaluate(case, at=case.request_time - timedelta(microseconds=1))


def test_fixed_clock_requires_timezone() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        FixedClock(datetime(2026, 12, 11, 5, 0))  # noqa: DTZ001 - deliberately naive


@pytest.mark.parametrize("attribute_id", ["j2", "j3", "j4"])
def test_selector_attributes_must_be_definite(attribute_id: str) -> None:
    """A003/OD-4: a selector attribute is a definite immutable Boolean, never unknown."""
    cand = candidate("P1")
    next(a for a in cand["synthetic_attributes"] if a["attribute_id"] == attribute_id)["value"] = (
        None
    )
    with pytest.raises(ContractBindingError, match="definite values"):
        evaluate(base_case(candidates=[cand]))


def test_condition_attribute_may_be_unknown() -> None:
    evaluate(base_case(candidates=[candidate("P1", c1=None)]))


def test_unscheduled_delay_must_declare_contract_attributes_too() -> None:
    d = delay("D1")
    d["synthetic_attributes"] = []
    with pytest.raises(ContractBindingError, match="missing"):
        evaluate(base_case(candidates=[d]))


def test_historical_p3_1_artifacts_are_preserved_but_not_accepted() -> None:
    """Historical v1 contract and A01-1.1 fixtures stay byte-identical (see test_historical_
    artifacts) but are rejected by the frozen R1 models, with explicit version errors."""
    v1 = json.loads(HISTORICAL_CONTRACT_PATH.read_text(encoding="utf-8"))
    with pytest.raises(ValidationError, match=r"SC-SYN-COMPOSE/2"):
        build_contract(v1)
    old_case = json.loads((HISTORICAL_FIXTURES / "case_d05_2_robust.json").read_text())
    with pytest.raises(ValidationError, match=r"A01-1\.2"):
        build_case(old_case)
