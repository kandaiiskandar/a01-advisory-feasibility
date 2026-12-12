"""Leakage controls for the public (solver-visible) export (A004/DS-07; LK01-LK10).

Positive control: a clean generated case passes. Negative controls: each deliberate contamination
must be detected. These are STATIC file checks; they do not establish runtime isolation, which
needs runtime access-denial testing before any held-out evaluation (REFERENCE_ISOLATION_DESIGN.md).
"""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from typing import Any

import pytest

from a01.domain.case import AdvisoryCase
from a01.generators import templates
from a01.generators.export import case_problems, dataset_rule_problems
from a01.generators.manifests import canonical
from a01.generators.synthetic import generate_case

pytestmark = pytest.mark.leakage
SEED = 20261211
Json = dict[str, Any]


@pytest.fixture(scope="module")
def clean() -> tuple[Json, Json]:
    g = generate_case("S09", "K3", SEED, 0)
    return g.case, g.intent


def test_positive_control_clean_case_passes(clean: tuple[Json, Json]) -> None:
    case, gold = clean
    assert case_problems(canonical(case), [gold["protected_canary"]]) == []


def _set_text(text: str) -> Callable[[Json], None]:
    def mutate(c: Json) -> None:
        c["user_preferences"]["raw_text"] += " " + text

    return mutate


def _rename_plan(c: Json) -> None:
    c["candidate_plans"][0]["plan_id"] = "P-useful"


def _family_case_id(c: Json) -> None:
    c["case_id"] = "A01S-S09K3000000"


def _two_segments(c: Json) -> None:
    from datetime import datetime

    trip = next(x["trip"] for x in c["candidate_plans"] if x["trip"] is not None)
    seg = trip["exposure_segments"][0]
    dep, ret = (datetime.fromisoformat(trip[k]) for k in ("departure_time", "return_time"))
    mid = (dep + (ret - dep) / 2).isoformat()
    trip["exposure_segments"] = [
        seg | {"end": mid},
        seg | {"segment_id": seg["segment_id"] + "b", "start": mid},
    ]


def _future_evidence(c: Json) -> None:
    c["evidence"][0]["issued_at"] = c["request_time"][:11] + "06:00:00+08:00"


NEGATIVE: dict[str, tuple[Callable[[Json], None], str]] = {
    "LK01 canary in text": (_set_text("CANARY-0000000000000000"), "canary"),
    "LK01 gold label in text": (_set_text("POSTPONEMENT_ACCEPTABLE"), "PROTECTED_VOCABULARY"),
    "LK03 family label": (_set_text("S09"), "PROTECTED_VOCABULARY"),
    "LK03 profile label": (_set_text("K3"), "PROTECTED_VOCABULARY"),
    "LK03 partition label": (_set_text("HELD_OUT"), "PROTECTED_VOCABULARY"),
    "LK03 population class": (_set_text("B_RESTRICTED_CHOICE"), "PROTECTED_VOCABULARY"),
    "LK03 group id": (_set_text("TG-S01"), "PROTECTED_VOCABULARY"),
    "LK01 answer word": (_set_text("the useful plan"), "PROTECTED_VOCABULARY"),
    "LK04 semantic plan id": (_rename_plan, "NON_OPAQUE_ID"),
    "LK04 semantic case id": (_family_case_id, "NON_OPAQUE_ID"),
    "DS-01 two segments": (_two_segments, "NOT_SINGLE_CONTINUOUS_SEGMENT"),
    # The case model itself already forbids issued_at > request_time (G3, model-enforced).
    "LK09 future evidence": (_future_evidence, "SCHEMA_INVALID"),
}


@pytest.mark.parametrize("name", list(NEGATIVE))
def test_deliberate_contamination_is_detected(clean: tuple[Json, Json], name: str) -> None:
    case, gold = clean
    mutate, code = NEGATIVE[name]
    bad = copy.deepcopy(case)
    mutate(bad)
    problems = case_problems(canonical(bad), [gold["protected_canary"]])
    assert any(code in p for p in problems), problems


def test_planted_protected_canary_is_detected(clean: tuple[Json, Json]) -> None:
    case, gold = clean
    bad = copy.deepcopy(case)
    bad["snapshot_id"] = gold["protected_canary"]
    assert "PROTECTED_CANARY_PRESENT" in case_problems(canonical(bad), [gold["protected_canary"]])


@pytest.mark.parametrize(
    "key", ["scenario_family_id", "useful_ids", "partition", "interpretations"]
)
def test_protected_keys_are_rejected_by_the_strict_schema(
    clean: tuple[Json, Json], key: str
) -> None:
    case, _ = clean
    bad = copy.deepcopy(case) | {key: "x"}
    problems = case_problems(canonical(bad))
    assert problems
    assert problems[0].startswith("SCHEMA_INVALID")


def test_public_case_schema_has_no_protected_fields() -> None:
    fields = json.dumps(AdvisoryCase.model_json_schema())
    for word in (
        "scenario_family",
        "complexity_profile",
        "partition",
        "useful",
        "acceptable_patterns",
        "interpretations",
        "population_class",
        "protected_canary",
        "seed",
        "utility",
    ):
        assert word not in fields, word


def test_dataset_rules_accept_the_clean_case(clean: tuple[Json, Json]) -> None:
    assert dataset_rule_problems(clean[0]) == []


def test_dataset_rule_detects_future_evidence_independently_of_the_model(
    clean: tuple[Json, Json],
) -> None:
    bad = copy.deepcopy(clean[0])
    _future_evidence(bad)
    assert any(p.startswith("EVIDENCE_ISSUED_AFTER_REQUEST") for p in dataset_rule_problems(bad))


def test_lk07_paraphrase_renderings_share_one_interpretation() -> None:
    """The protected interpretation is stipulated before rendering: the same draw rendered in
    any language maps to the same gold record (template level only; no paraphrase model)."""
    from datetime import datetime

    t = datetime.fromisoformat("2026-12-11T15:00:00+08:00")
    renders = {lang: templates.hard_return(t, False, lang) for lang in ("en", "ms")}
    assert renders["en"] == "I must be back before 3 pm."
    assert renders["ms"] == "Saya mesti balik sebelum pukul 3 petang."


def test_lk08_no_gold_intent_in_transformation(clean: tuple[Json, Json]) -> None:
    """LK08 (activated in P3.4, A006 section 14): every T0-T3 transformation receives only the
    public case and contract; its payload carries no protected interpretation, canary, family or
    case identifier (positive control), and a payload with the gold interpretation injected is
    detected (negative control). Full controls: tests/leakage/test_representation_isolation.py.
    """
    from a01.evaluation.representation_leakage import payload_problems
    from a01.representations import load_config, transform
    from a01_testkit import ROOT, build_contract

    case_doc, gold = clean
    contract = build_contract()
    case = AdvisoryCase.model_validate_json(canonical(case_doc))
    canary = [gold["protected_canary"]]
    for rid in ("t0", "t1", "t2", "t3"):
        cfg = load_config(ROOT / "configs" / "representations" / f"{rid}_v0_1.json")
        result = transform(canonical(case_doc), contract, cfg)
        assert result.payload is not None, result.metadata.error_detail
        assert payload_problems(result.payload, result.metadata, case, contract, canary) == []
        text = result.payload.solver_text()
        for interpretation in gold["interpretations"]:
            assert interpretation["interpretation_id"] not in text
        doc = result.payload.model_dump(mode="json")
        doc["gold_interpretation"] = gold["interpretations"]
        assert payload_problems(json.dumps(doc), result.metadata, case, contract, canary) != []


@pytest.mark.skip(
    reason="LK10 UNTESTED (A009): not a genuine held-out tuning control until the scientific "
    "protocol is executed; through P3.7 no experiment, held-out split or test-set tuning exists"
)
def test_lk10_no_test_tuning() -> None:  # pragma: no cover
    raise AssertionError
