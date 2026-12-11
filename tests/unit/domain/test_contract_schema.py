"""Contract composition validity (A001/DR-003): unsupported or ambiguous configurations rejected.

Covers CT12 (unsupported contract version) and invalid contract-component rejection.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest
from pydantic import ValidationError

from a01.domain.contract import SUPPORTED_SEMANTICS_VERSION, SyntheticContractSpec
from a01_testkit import Json, build_contract, contract_dict

pytestmark = pytest.mark.unit


def _components(d: Json) -> list[Json]:
    components: list[Json] = d["components"]
    return components


def test_fixture_contract_is_valid_and_visibly_artificial() -> None:
    contract = build_contract()
    assert isinstance(contract, SyntheticContractSpec)
    assert contract.semantics_version == SUPPORTED_SEMANTICS_VERSION == "SC-SYN-COMPOSE/2"
    assert contract.validation_status == "STIPULATED_EXPERIMENTAL_POLICY"
    assert contract.operationally_validated is False
    assert contract.scope_derivation_rule == "SCOPE-DERIVE/1"
    assert contract.evidence_consistency_policy == "STRICT_ALL_EVIDENCE_CONSISTENCY"
    assert contract.supports_unscheduled_delay
    assert "ARTIFICIAL" in contract.synthetic_notice
    assert {c.mechanism for c in contract.components} == {
        "SC-SYN-01",
        "SC-SYN-02",
        "SC-SYN-03",
        "SC-SYN-04",
    }


def _drop(mechanism: str) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        d["components"] = [c for c in _components(d) if c["mechanism"] != mechanism]

    return mutate


def _duplicate(mechanism: str, new_id: str) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        comp = next(c for c in _components(d) if c["mechanism"] == mechanism)
        _components(d).append({**comp, "component_id": new_id})

    return mutate


def _set(key: str, value: object) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        d[key] = value

    return mutate


def _edit_component(component_id: str, key: str, value: object) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        next(c for c in _components(d) if c["component_id"] == component_id)[key] = value

    return mutate


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_drop("SC-SYN-01"), "at least one SC-SYN-01"),
        (_drop("SC-SYN-03"), "exactly one SC-SYN-03"),
        (_drop("SC-SYN-04"), "exactly one SC-SYN-04"),
        (_duplicate("SC-SYN-03", "robust-2"), "exactly one SC-SYN-03"),
        (_duplicate("SC-SYN-04", "scope-2"), "exactly one SC-SYN-04"),
        (_duplicate("SC-SYN-01", "base-b1"), "duplicate component_id"),
        (_edit_component("base-b1", "mechanism", "SC-SYN-05"), "SC-SYN-01"),
        (_edit_component("base-b1", "required_variables", ["b9"]), "undeclared variables"),
        (_edit_component("base-b1", "required_variables", []), "at least 1"),
        (_edit_component("base-b1", "required_variables", ["b1", "b1"]), "duplicate members"),
        (
            _edit_component("req-b2", "applies_to", {"kind": "EXPOSURE_AREA", "area_ids": ["Z-X"]}),
            "undeclared areas",
        ),
        (_edit_component("req-b2", "applies_to", {"kind": "NEARBY"}), "kind"),
        (_edit_component("if-c1-then-b3", "antecedent_attribute", "c9"), "undeclared attribute"),
        (_edit_component("robust", "quantifier", "SOME_STATES"), "ALL_PLAUSIBLE_STATES"),
        (_edit_component("scope", "policy_id", "C9"), "C0"),
        (_set("semantics_version", "SC-SYN-COMPOSE/1"), "SC-SYN-COMPOSE/2"),
        (_set("scope_derivation_rule", "DECLARED_TYPES"), "SCOPE-DERIVE/1"),
        (_set("evidence_consistency_policy", "RELEVANCE_AWARE"), "STRICT_ALL_EVIDENCE"),
        (_set("non_exposure_advice", "ALWAYS"), "UNSCHEDULED_DELAY_SUPPORTED"),
        (_set("non_exposure_advice", None), "UNSCHEDULED_DELAY_SUPPORTED"),
        (_set("selector_attribute_ids", ["j2", "j2"]), "duplicate members"),
        (_set("selector_attribute_ids", ["j2", "j3", "j4", "c1"]), "both condition and selector"),
        (_set("selector_attribute_ids", ["j2", "j3", "j4", "is_admissible"]), "protected"),
        (_set("selector_attribute_ids", ["j2", "j3", "j4", "gold_answer"]), "protected"),
        (_set("selector_attribute_ids", ["j3", "j4"]), "undeclared selector attribute"),
        (
            _edit_component(
                "req-b2",
                "applies_to",
                {"kind": "CANDIDATE_ATTRIBUTE", "attribute_id": "c1", "equals": True},
            ),
            "undeclared selector attribute",
        ),
        (
            _edit_component(
                "req-b2",
                "applies_to",
                {"kind": "CANDIDATE_ATTRIBUTE", "attribute_id": "j2", "equals": 1},
            ),
            "valid boolean",
        ),
        (
            _edit_component(
                "req-b2",
                "applies_to",
                {"kind": "EXPRESSION", "expression": "j2 and not c1"},
            ),
            "kind",
        ),
        (_set("version", "1.0"), "pattern"),
        (_set("operationally_validated", True), "operationally_validated = false"),
        (_set("operationally_validated", 0), "valid boolean"),
        (_set("validation_status", "VALIDATED"), "STIPULATED_EXPERIMENTAL_POLICY"),
        (_set("condition_attribute_ids", ["c1", "c1"]), "duplicate members"),
        (_set("components", []), "at least 1"),
    ],
)
def test_invalid_contract_configuration_rejected(
    mutate: Callable[[Json], None], message: str
) -> None:
    data = contract_dict()
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        build_contract(data)


def test_duplicate_and_non_boolean_variables_rejected() -> None:
    data = contract_dict()
    data["variables"].append(dict(data["variables"][0]))
    with pytest.raises(ValidationError, match="duplicate variable_id"):
        build_contract(data)
    data = contract_dict()
    data["variables"][0]["domain"] = "INTEGER"
    with pytest.raises(ValidationError, match="BOOLEAN"):
        build_contract(data)


def test_operating_area_must_be_declared() -> None:
    data = contract_dict()
    data["applicability"]["operating_area_ids"] = ["OA-UNKNOWN"]
    with pytest.raises(ValidationError, match="operating areas not declared"):
        build_contract(data)


def test_sc_syn_02_is_optional() -> None:
    data = contract_dict()
    data["components"] = [c for c in _components(data) if c["mechanism"] != "SC-SYN-02"]
    contract = build_contract(data)
    assert all(c.mechanism != "SC-SYN-02" for c in contract.components)
