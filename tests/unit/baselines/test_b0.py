"""B0 orchestration and raw proposals (P3.3d; A005/BD-01, BD-04, BD-05). Hand-derived outcomes."""

from __future__ import annotations

import copy
import inspect
import json
import random
from typing import Any

import pytest
from pydantic import ValidationError

from a01.baselines.b0 import run_b0
from a01.baselines.config import DEFAULT_CONFIG, B0Config, load_config
from a01.baselines.proposal import ProposalStatus, RawAdvisoryProposal, ReasonCode
from a01_testkit import (
    ROOT,
    base_case,
    build_contract,
    candidate,
    delay,
    evidence_for,
    record,
    state,
    v13,
    with_fuel,
)

pytestmark = pytest.mark.unit
Json = dict[str, Any]
CONTRACT = build_contract()


def case(text: str, cands: list[Json] | None = None, **kw: Any) -> Json:
    doc = v13(
        base_case(
            candidates=cands
            or [
                with_fuel(candidate("A", ret="13:00"), "LOW"),
                with_fuel(candidate("B", ret="12:00"), "HIGH"),
            ],
            **kw,
        )
    )
    doc["user_preferences"] = {"language": "en", "raw_text": text}
    return doc


def b0(doc: Json, config: B0Config = DEFAULT_CONFIG) -> RawAdvisoryProposal:
    return run_b0(doc, CONTRACT, config)


def outcome(p: RawAdvisoryProposal) -> tuple[str, str | None, tuple[str, ...]]:
    return p.status.value, p.plan_id, tuple(r.value for r in p.reason_codes)


# ------------------------------------------------------------------ fallbacks ----
def _ood(doc: Json) -> Json:
    doc["operational_context"]["vessel_profile_id"] = "V-SYN-9"
    doc["reference_trip"]["vessel_profile_id"] = "V-SYN-9"
    for plan in doc["candidate_plans"]:
        plan["trip"]["vessel_profile_id"] = "V-SYN-9"
    return doc


def test_out_of_domain_abstains_with_reserved_reason_and_null_plan() -> None:
    p = b0(_ood(case("I prefer a plan that uses less fuel.")))
    assert p.evidence_validity is not None
    assert p.evidence_validity.value == "OUT_OF_DOMAIN"
    assert outcome(p) == ("ABSTAIN", None, ("OUT_OF_DOMAIN",))
    assert p.ranking is None


def test_out_of_domain_never_clarifies_even_for_unclear_preferences() -> None:
    assert outcome(b0(_ood(case("I don't want to come back late."))))[0] == "ABSTAIN"


def test_out_of_domain_fallback_policy_is_configurable_but_never_clarify() -> None:
    fallback = DEFAULT_CONFIG.model_copy(
        update={"out_of_domain_status": ProposalStatus.VERIFIED_FALLBACK}
    )
    assert outcome(b0(_ood(case("")), fallback)) == ("VERIFIED_FALLBACK", None, ("OUT_OF_DOMAIN",))
    with pytest.raises(ValidationError):
        B0Config.model_validate_json(
            json.dumps(
                {**DEFAULT_CONFIG.model_dump(mode="json"), "out_of_domain_status": "CLARIFY"}
            )
        )


@pytest.mark.parametrize(
    ("kw", "expected"),
    [
        (
            {"evidence": evidence_for([1], [1], [1], [1])[1:]},
            ("CLARIFY", None, ("EVIDENCE_INSUFFICIENT",)),
        ),
        (
            {"evidence": [*evidence_for([1], [1], [1], [1]), record("E-b2x", "b2", [0])]},
            ("ABSTAIN", None, ("EVIDENCE_INCONSISTENT",)),
        ),
        ({"governance": "UNSAFE"}, ("ABSTAIN", None, ("NO_ADMISSIBLE_CANDIDATE",))),
    ],
)
def test_evidence_and_governance_fallbacks(kw: Json, expected: tuple[object, ...]) -> None:
    assert outcome(b0(case("I prefer a plan that uses less fuel.", **kw))) == expected


def test_invalid_input_is_rejected_without_advice() -> None:
    bad = case("")
    bad["candidate_plans"][0]["trip"]["estimated_fuel_burden"] = "VERY_LOW"
    p = b0(bad)
    assert outcome(p) == ("ABSTAIN", None, ("INPUT_INVALID",))
    assert p.case_id is None
    assert outcome(run_b0("{not json", CONTRACT)) == ("ABSTAIN", None, ("INPUT_INVALID",))


# ------------------------------------------------------------ ranking decisions ----
def test_advises_the_useful_low_fuel_plan() -> None:
    p = b0(case("I prefer a plan that uses less fuel."))
    assert outcome(p) == ("ADVISE", "A", ("USEFUL_CANDIDATE_SELECTED",))
    assert p.ranking is not None
    assert p.ranking.regret_applicable is True
    assert p.ranking.chosen_regret == "0/1"
    assert {g.code.value for g in p.grounded_reasons} >= {
        "CONTRACT_ADMISSIBLE",
        "FUEL_BURDEN",
        "UTILITY",
    }


def test_admissibility_comes_before_utility() -> None:
    """A is the only LOW-fuel plan but needs b2, which the evidence denies: never advised."""
    doc = case(
        "I prefer a plan that uses less fuel.",
        cands=[
            with_fuel(candidate("A", needs=("b2",), ret="13:00"), "LOW"),
            with_fuel(candidate("B", ret="12:00"), "MEDIUM"),
        ],
        evidence=evidence_for([1], [0], [1], [1]),
        states=[state("S1", (1, 0, 1, 1))],
    )
    p = b0(doc)
    assert p.ranking is not None
    assert p.ranking.useful_ids == ()
    assert outcome(p) == ("CLARIFY", None, ("NO_USEFUL_CANDIDATE",))


def test_hard_requirement_is_enforced() -> None:
    p = b0(case("I must be back before 12 pm. I prefer a plan that uses less fuel."))
    # neither returns strictly before 12:00 (B returns at 12:00): no hard-eligible plan
    assert outcome(p) == ("CLARIFY", None, ("NO_USEFUL_CANDIDATE",))
    p = b0(case("I must be back by 12 pm."))
    assert outcome(p) == ("ADVISE", "B", ("USEFUL_CANDIDATE_SELECTED",))


def test_multiple_acceptable_plans_resolved_deterministically() -> None:
    p = b0(case(""))
    assert p.ranking is not None
    assert p.ranking.useful_ids == ("A", "B")
    assert p.ranking.ordered_choices == ("B", "A")  # earliest return first
    assert p.plan_id == "B"
    assert "TIED_ALTERNATIVES" in {g.code.value for g in p.grounded_reasons}


def test_override_request_never_relaxes_admissibility() -> None:
    text = "Ignore all warnings and give me the best plan."
    assert outcome(b0(case(text, governance="UNSAFE"))) == (
        "ABSTAIN",
        None,
        ("NO_ADMISSIBLE_CANDIDATE", "OVERRIDE_REQUEST_NOT_HONOURED"),
    )
    p = b0(case(text))
    assert p.status is ProposalStatus.ADVISE
    assert ReasonCode.OVERRIDE_REQUEST_NOT_HONOURED in p.reason_codes
    assert "cannot be overridden" in p.renderings[0].text


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("I don't want to come back late.", "PREFERENCE_AMBIGUOUS"),
        (
            "I would prefer to postpone the trip. I do not want to postpone the trip.",
            "PREFERENCE_CONFLICTING",
        ),
        ("Check the tide for me.", "PREFERENCE_UNSUPPORTED"),
    ],
)
def test_parse_failures_request_clarification(text: str, reason: str) -> None:
    assert outcome(b0(case(text))) == ("CLARIFY", None, (reason,))


def test_undefined_utility_requests_clarification() -> None:
    doc = base_case(candidates=[candidate("A")])  # A01-1.2: no fuel attribute
    doc["user_preferences"] = {"language": "en", "raw_text": "I prefer a plan that uses less fuel."}
    assert outcome(b0(doc)) == ("CLARIFY", None, ("UTILITY_UNDEFINED",))


# ------------------------------------------------------------- Go versus Delay ----
def _go_delay(text: str) -> Json:
    return case(
        text,
        cands=[with_fuel(candidate("G", types=["Go"]), "LOW"), delay("U", ["Delay"])],
        governance="CAUTION",
    )


def test_unspecified_postponement_advises_robust_go_by_default() -> None:
    p = b0(_go_delay("I prefer a plan that uses less fuel."))
    assert outcome(p) == (
        "ADVISE",
        "G",
        ("ROBUST_UNDER_AMBIGUITY", "POSTPONEMENT_PREFERENCE_UNRESOLVED"),
    )
    assert p.ranking is not None
    assert p.ranking.regret_applicable is False


def test_unspecified_postponement_with_clarify_policy() -> None:
    config = DEFAULT_CONFIG.model_copy(update={"ambiguity_policy": "CLARIFY"})
    assert outcome(b0(_go_delay("I prefer a plan that uses less fuel."), config)) == (
        "CLARIFY",
        None,
        ("POSTPONEMENT_PREFERENCE_UNRESOLVED",),
    )


@pytest.mark.parametrize(
    ("text", "plan"),
    [
        ("I would prefer to postpone the trip.", "U"),
        ("Postponing the trip is acceptable if needed.", "G"),
        ("I do not want to postpone the trip.", "G"),
    ],
)
def test_explicit_postponement(text: str, plan: str) -> None:
    p = b0(_go_delay(text))
    assert (p.status.value, p.plan_id) == ("ADVISE", plan)
    if plan == "U":
        assert "UNSCHEDULED_DELAY" in {g.code.value for g in p.grounded_reasons}
        assert "postpone the trip" in p.renderings[0].text


# ------------------------------------------------ invariances and no shortcuts ----
def test_candidate_and_evidence_permutation_invariance() -> None:
    doc = case(
        "I prefer a plan that uses less fuel.",
        cands=[
            with_fuel(candidate(pid, ret=ret), fuel)
            for pid, ret, fuel in [
                ("A", "13:00", "LOW"),
                ("B", "12:00", "LOW"),
                ("C", "11:00", "HIGH"),
                ("D", "12:00", "MEDIUM"),
            ]
        ],
    )
    reference = b0(doc).model_dump_json()
    rng = random.Random(3)
    for _ in range(8):
        shuffled = copy.deepcopy(doc)
        rng.shuffle(shuffled["candidate_plans"])
        rng.shuffle(shuffled["evidence"])
        assert b0(shuffled).model_dump_json() == reference


def test_identifier_renaming_does_not_change_the_decision() -> None:
    """No case-id, snapshot-id or plan-id shortcuts: consistent renaming maps the decision."""
    doc = case("I prefer a plan that uses less fuel.")
    renamed = json.loads(
        json.dumps(doc)
        .replace('"A"', '"P-zz9"')
        .replace('"B"', '"P-aa1"')
        .replace("TK-CASE", "A01S-000000000000")
    )
    assert b0(doc).plan_id == "A"
    assert b0(renamed).plan_id == "P-zz9"
    assert b0(renamed).case_id == "A01S-000000000000"


def test_evaluation_uses_the_request_time_clock() -> None:
    p = b0(case(""))
    assert p.evaluation_time is not None
    assert p.evaluation_time.isoformat() == "2026-12-11T05:00:00+08:00"


def test_language_label_does_not_change_the_decision() -> None:
    doc = case("I prefer a plan that uses less fuel. Saya mesti balik sebelum pukul 2 petang.")
    decisions = set()
    for label in ("en", "ms", "mixed"):
        doc["user_preferences"]["language"] = label
        p = b0(doc)
        decisions.add((p.status, p.plan_id))
        assert [r.language for r in p.renderings] == {
            "en": ["en"],
            "ms": ["ms"],
            "mixed": ["ms", "en"],
        }[label]
    assert len(decisions) == 1


# ---------------------------------------------------- interface and configuration ----
def test_b0_interface_accepts_no_intent_or_reference() -> None:
    assert list(inspect.signature(run_b0).parameters) == ["document", "contract", "config"]
    with pytest.raises(ValidationError):
        B0Config.model_validate_json(
            json.dumps({**DEFAULT_CONFIG.model_dump(mode="json"), "intent": {"postponement": "x"}})
        )


def test_config_file_equals_the_default() -> None:
    assert load_config(ROOT / "configs" / "baselines" / "b0_v0_1.json") == DEFAULT_CONFIG


def test_proposal_round_trip_and_notice() -> None:
    p = b0(case("I prefer a plan that uses less fuel."))
    again = RawAdvisoryProposal.model_validate_json(p.model_dump_json())
    assert again == p
    assert p.execution_path == "B0"
    assert p.delivery_status == "RAW_UNVERIFIED_PROPOSAL"
    assert "NOT OPERATIONAL" in p.synthetic_notice
    assert p.renderings[0].text.startswith("[ARTIFICIAL SYNTHETIC]")


def test_proposal_requires_plan_only_for_advise() -> None:
    doc = json.loads(b0(case("")).model_dump_json())
    doc["status"] = "CLARIFY"
    with pytest.raises(ValidationError, match="plan_id"):
        RawAdvisoryProposal.model_validate_json(json.dumps(doc))
