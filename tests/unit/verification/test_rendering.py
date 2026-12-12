"""Scope-preserving rendering A01-RENDER-1.0 (UR11-A; A006 s. 4; A007 s. 7).

Every derivable scope is rendered and checked: the rendered recommendation types equal the
derived scope, stay within the permission set, existing facts are labelled as such, and Go-only
or unscheduled-Delay advice never states a replacement time or duration.
"""

from __future__ import annotations

import re

import pytest

from a01.contracts.governance import allowed_scope
from a01.domain.candidate import CandidatePlan
from a01.domain.enums import (
    FULL_SCOPE,
    GovernancePolicyId,
    PreferenceLanguage,
    RecommendationType,
    SafetyState,
)
from a01.domain.enums import RecommendationType as T
from a01.verification.proposal import OutputStatus
from a01.verification.rendering import (
    TEMPLATES,
    RenderingError,
    languages,
    render_advice,
    render_non_advisory,
)
from a01_testkit import base_case, build_case, candidate, delay, reference_trip

pytestmark = pytest.mark.unit
EN, MS, MIXED = PreferenceLanguage.ENGLISH, PreferenceLanguage.MALAY, PreferenceLanguage.MIXED
CLOCK = re.compile(r"\d{2}:\d{2}")
REF = build_case(base_case()).reference_trip  # 06:00-12:00, 6 h


def _plan(c: dict[str, object]) -> CandidatePlan:
    return build_case(base_case(candidates=[c])).candidate_plans[0]


# (candidate, derived scope, template id, phrases that must appear in English)
CASES = [
    (candidate("A"), {T.GO}, "R-GO",
     ["Suggested: proceed with your existing trip plan without changing its schedule."]),
    (candidate("B", dep="07:00", ret="13:00"), {T.GO, T.DEPARTURE_TIME}, "R-GO-DEP",
     ["departing at 07:00", "Your existing plan departs at 06:00",
      "The trip duration stays as in your existing plan."]),
    (candidate("B2", rec_dep="06:00"), {T.GO, T.DEPARTURE_TIME}, "R-GO-DEP",
     ["departing at 06:00 (the same departure time as your existing plan)"]),
    (candidate("C", ret="11:00"), {T.GO, T.DURATION}, "R-GO-DUR",
     ["at your existing departure time", "trip duration of 5 h 00 min (return at 11:00)",
      "Your existing plan departs at 06:00 with a duration of 6 h 00 min."]),
    (candidate("D", dep="07:00", ret="12:30"), {T.GO, T.DEPARTURE_TIME, T.DURATION},
     "R-GO-DEP-DUR", ["departing at 07:00 with a trip duration of 5 h 30 min (return at 12:30)"]),
    (delay("U", ["Delay"]), {T.DELAY}, "R-DELAY-UNSCHEDULED",
     ["Suggested: postpone the trip.", "authorizes no trip",
      "proposes no new departure time or duration"]),
    (delay("S", replacement="09:00", ret="15:00"), {T.DELAY, T.DEPARTURE_TIME}, "R-DELAY-DEP",
     ["Suggested: delay departure to 09:00.", "Your existing plan departs at 06:00",
      "The trip duration stays as in your existing plan."]),
    (delay("S2", replacement="09:00", ret="14:00"), {T.DELAY, T.DEPARTURE_TIME, T.DURATION},
     "R-DELAY-DEP-DUR",
     ["delay departure to 09:00, with a trip duration of 5 h 00 min (return at 14:00)"]),
]  # fmt: skip


def test_every_derivable_scope_has_exactly_one_template() -> None:
    assert set(TEMPLATES) == {frozenset(scope) for _, scope, _, _ in CASES}
    assert len(TEMPLATES) == 7
    for scope, template in TEMPLATES.items():
        assert template.rendered_types == scope


@pytest.mark.parametrize(("cand", "scope", "template", "phrases"), CASES)
def test_each_template_renders_only_its_scope(
    cand: dict[str, object], scope: set[RecommendationType], template: str, phrases: list[str]
) -> None:
    plan = _plan(cand)
    out = render_advice(plan, frozenset(scope), FULL_SCOPE, REF, (), EN)
    assert out.template_id == template
    assert out.rendered_types == frozenset(scope)
    (en,) = out.renderings
    for phrase in phrases:
        assert phrase in en.text
    assert en.text.startswith("[ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] ")
    new = {c.recommendation_type for c in out.conditions if c.basis == "NEW_RECOMMENDATION"}
    assert new <= set(scope)


@pytest.mark.parametrize("cand", [candidate("A"), delay("U", ["Delay"])])
def test_go_only_and_unscheduled_delay_state_no_time_or_duration(cand: dict[str, object]) -> None:
    plan = _plan(cand)
    scope = frozenset({T.GO}) if cand["plan_id"] == "A" else frozenset({T.DELAY})
    out = render_advice(plan, scope, FULL_SCOPE, REF, (), MIXED)
    for r in out.renderings:
        assert not CLOCK.search(r.text)
        assert " h " not in r.text
        assert " jam " not in r.text
    assert all(c.basis != "NEW_RECOMMENDATION" for c in out.conditions)


def test_go_only_is_rendered_under_caution_c2() -> None:
    permitted = allowed_scope(GovernancePolicyId.C2, SafetyState.CAUTION)
    out = render_advice(_plan(candidate("A")), frozenset({T.GO}), permitted, REF, (), EN)
    assert out.renderings[0].text.endswith(
        "Suggested: proceed with your existing trip plan without changing its schedule."
    )


@pytest.mark.parametrize(
    ("cand", "scope"),
    [
        (candidate("B", dep="07:00", ret="13:00"), {T.GO, T.DEPARTURE_TIME}),
        (candidate("C", ret="11:00"), {T.GO, T.DURATION}),
        (delay("S", replacement="09:00", ret="15:00"), {T.DELAY, T.DEPARTURE_TIME}),
    ],
)
def test_scope_outside_permission_set_is_never_rendered(
    cand: dict[str, object], scope: set[RecommendationType]
) -> None:
    permitted = allowed_scope(GovernancePolicyId.C2, SafetyState.CAUTION)
    with pytest.raises(RenderingError, match="exceed"):
        render_advice(_plan(cand), frozenset(scope), permitted, REF, (), EN)


def test_unsafe_permits_nothing() -> None:
    permitted = allowed_scope(GovernancePolicyId.C2, SafetyState.UNSAFE)
    with pytest.raises(RenderingError):
        render_advice(_plan(candidate("A")), frozenset({T.GO}), permitted, REF, (), EN)


@pytest.mark.parametrize(
    "scope",
    [None, frozenset({T.DELAY, T.DURATION}), frozenset({T.GO, T.DELAY}), frozenset()],
)
def test_undefined_or_underivable_scope_fails_closed(
    scope: frozenset[RecommendationType] | None,
) -> None:
    with pytest.raises(RenderingError):
        render_advice(_plan(candidate("A")), scope, FULL_SCOPE, REF, (), EN)


def test_template_trip_requirement_must_match_the_candidate() -> None:
    with pytest.raises(RenderingError):
        render_advice(_plan(delay("U", ["Delay"])), frozenset({T.GO}), FULL_SCOPE, REF, (), EN)


def test_existing_plan_facts_are_labelled() -> None:
    out = render_advice(
        _plan(candidate("D", dep="07:00", ret="12:30")),
        frozenset({T.GO, T.DEPARTURE_TIME, T.DURATION}), FULL_SCOPE, REF, (), EN,
    )  # fmt: skip
    facts = [(c.kind, c.value) for c in out.conditions if c.basis == "EXISTING_PLAN_FACT"]
    assert facts == [
        ("DEPARTURE_TIME", "2026-12-11T06:00:00+08:00"),
        ("TRIP_DURATION_SECONDS", "21600"),
    ]
    new = [(c.kind, c.value) for c in out.conditions if c.basis == "NEW_RECOMMENDATION"]
    assert new == [
        ("DEPARTURE_TIME", "2026-12-11T07:00:00+08:00"),
        ("TRIP_DURATION_SECONDS", "19800"),
        ("RETURN_TIME", "2026-12-11T12:30:00+08:00"),
    ]


def test_next_day_times_carry_the_date() -> None:
    ref = build_case(base_case(reference=reference_trip("06:00", "12:00"))).reference_trip
    plan = _plan(candidate("D", dep="18:00", ret="19:00"))
    out = render_advice(
        plan, frozenset({T.GO, T.DEPARTURE_TIME, T.DURATION}), FULL_SCOPE, ref, (), EN
    )
    assert "18:00" in out.renderings[0].text
    assert "(2026" not in out.renderings[0].text  # same day: no date


def test_language_label_selects_presentation_only() -> None:
    plan = _plan(candidate("A"))
    scope = frozenset({T.GO})
    en = render_advice(plan, scope, FULL_SCOPE, REF, (), EN)
    ms = render_advice(plan, scope, FULL_SCOPE, REF, (), MS)
    mixed = render_advice(plan, scope, FULL_SCOPE, REF, (), MIXED)
    assert [r.language for r in mixed.renderings] == ["ms", "en"]
    assert en.conditions == ms.conditions == mixed.conditions
    assert en.template_id == ms.template_id
    assert ms.renderings[0].text.startswith("[SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan:")
    assert languages(MIXED) == ("ms", "en")


def test_verified_reasons_are_rendered_from_the_register() -> None:
    out = render_advice(
        _plan(candidate("A")), frozenset({T.GO}), FULL_SCOPE, REF,
        ("CONTRACT_REQUIREMENTS_MET",), EN,
    )  # fmt: skip
    assert "satisfies every requirement of the synthetic contract" in out.renderings[0].text


@pytest.mark.parametrize(
    "status", [OutputStatus.CLARIFY, OutputStatus.ABSTAIN, OutputStatus.VERIFIED_FALLBACK]
)
def test_non_advisory_text_has_no_operational_recommendation(status: OutputStatus) -> None:
    for r in render_non_advisory(status, (), MIXED):
        assert not CLOCK.search(r.text)
        lowered = r.text.lower()
        for word in ("suggested", "cadangan:", "depart", "postpone", "tangguh"):
            assert word not in lowered


def test_semantic_reasons_have_no_rendering() -> None:
    (r,) = render_non_advisory(OutputStatus.CLARIFY, ("NO_USEFUL_PLAN",), EN)
    assert r.text.endswith("Please clarify your request so that advice can be prepared.")


def test_non_advisory_renderer_refuses_advise() -> None:
    with pytest.raises(RenderingError):
        render_non_advisory(OutputStatus.ADVISE, (), EN)
