"""T0-T3 transformations on hand-worked cases (P3.4; A006 sections 6-12, 15).

Expected values are worked out by hand from the fixture definitions (tests/a01_testkit.py), never
copied from transformation or evaluator output. Contract SC-SYN-FIXTURE 2.0.0: base-b1 for all
candidates; req-bK when selector jK is true; robust exposure over every plausible state; scope
policy C2 (SAFE: all types; CAUTION: Go, Delay; UNSAFE: none).
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from a01.domain.base import canonical_hash
from a01.domain.enums import AdviceKind, EvidenceValidity
from a01.representations import load_config, transform
from a01.representations.base import (
    ErrorStatus,
    RepresentationConfig,
    RepresentationResult,
    content_hash,
)
from a01.representations.facts import BINDING_FIELDS
from a01.representations.instructions import COMMON_INSTRUCTIONS
from a01.representations.semantics import contract_semantics
from a01_testkit import (
    ROOT,
    base_case,
    build_case,
    build_contract,
    candidate,
    delay,
    evidence_for,
    record,
    state,
    ts,
)

pytestmark = pytest.mark.unit
Json = dict[str, Any]
CONTRACT = build_contract()
CONFIG_DIR = ROOT / "configs" / "representations"
RIDS = ("T0", "T1", "T2", "T3")


def cfg(rid: str) -> RepresentationConfig:
    return load_config(CONFIG_DIR / f"{rid.lower()}_v0_1.json")


def run(doc: Json, rid: str) -> RepresentationResult:
    return transform(copy.deepcopy(doc), CONTRACT, cfg(rid))


def mixed_case() -> Json:
    """P1 GO (no extra needs), P2 GO needing b2 (uncertain: states disagree), P3 scheduled Delay
    08:00-14:00, PD unscheduled Delay. Two plausible states differ on b2 only."""
    return base_case(
        candidates=[
            candidate("P1"),
            candidate("P2", needs=("b2",)),
            delay("P3", replacement="08:00", ret="14:00"),
            delay("PD"),
        ],
        states=[state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1))],
        evidence=evidence_for([1], [0, 1], [1], [1]),
    )


# ------------------------------------------------------------------ configs ----
def test_configs_are_versioned_and_t3_lists_the_fixed_operations() -> None:
    for rid in RIDS:
        c = cfg(rid)
        assert c.representation_id.value == rid
        assert c.representation_version == "0.1.0"
        expected = 5 if rid == "T3" else 0
        assert len(c.delegated_operations) == expected


def test_config_rejects_adaptive_or_missing_delegation() -> None:
    """Validated from JSON (as configurations are loaded), so only the delegation rule can fail."""
    message = "exactly the fixed T3 list"
    doc = json.loads((CONFIG_DIR / "t3_v0_1.json").read_text(encoding="utf-8"))
    RepresentationConfig.model_validate_json(json.dumps(doc))  # positive control
    for ops in ([], ["D02-DURATION"], list(reversed(doc["delegated_operations"]))):
        with pytest.raises(ValueError, match=message):
            RepresentationConfig.model_validate_json(
                json.dumps({**doc, "delegated_operations": ops})
            )
    t1 = json.loads((CONFIG_DIR / "t1_v0_1.json").read_text(encoding="utf-8"))
    with pytest.raises(ValueError, match=message):
        RepresentationConfig.model_validate_json(
            json.dumps({**t1, "delegated_operations": ["D02-DURATION"]})
        )


def test_wrong_configuration_for_a_transformation_is_refused() -> None:
    from a01.representations import t0_narrative

    with pytest.raises(ValueError, match="not T0"):
        t0_narrative.transform(base_case(), CONTRACT, cfg("T1"))


# ------------------------------------------------------------- identities ----
@pytest.mark.parametrize("rid", RIDS)
def test_identity_and_stable_hash(rid: str) -> None:
    doc = mixed_case()
    a, b = run(doc, rid), run(doc, rid)
    case = build_case(doc)
    assert a.metadata.error_status is ErrorStatus.OK
    assert a.metadata.original_case_hash == canonical_hash(case)
    assert a.metadata.original_case_id == "TK-CASE"
    assert a.metadata.contract is not None
    assert (a.metadata.contract.contract_id, a.metadata.contract.version) == (
        "SC-SYN-FIXTURE",
        "2.0.0",
    )
    assert a.metadata.evaluation_time == case.request_time  # fixed clock = request_time
    assert content_hash(a) == content_hash(b)
    assert a.metadata.original_candidate_ids == ("P1", "P2", "P3", "PD")
    assert a.metadata.removed_fields[: len(BINDING_FIELDS)] == BINDING_FIELDS


@pytest.mark.parametrize("rid", RIDS)
def test_original_case_is_not_modified(rid: str) -> None:
    doc = mixed_case()
    before = copy.deepcopy(doc)
    transform(doc, CONTRACT, cfg(rid))
    assert doc == before


@pytest.mark.parametrize("rid", RIDS)
def test_metadata_is_not_in_the_solver_payload(rid: str) -> None:
    result = run(mixed_case(), rid)
    assert result.payload is not None
    text = json.dumps(result.payload.model_dump(mode="json"))
    meta = result.metadata
    for marker in ("TK-CASE", "SNAP-TK-CASE", str(meta.original_case_hash)):
        assert marker not in text
    for key in ("removed_candidates", "candidate_mapping", "derived_fields", "statements",
                "original_case_hash", "accounting", "error_status"):  # fmt: skip
        assert f'"{key}"' not in text


@pytest.mark.parametrize("rid", RIDS)
def test_common_instructions_are_identical(rid: str) -> None:
    result = run(base_case(), rid)
    assert result.payload is not None
    assert result.payload.instructions == COMMON_INSTRUCTIONS


# ------------------------------------------------------------------ T0 / T1 ----
def test_t0_narrative_keeps_raw_text_verbatim_and_has_no_answer() -> None:
    doc = base_case()
    doc["user_preferences"] = {
        "language": "ms",
        "raw_text": "Saya mesti balik sebelum pukul 3 petang.",
    }
    result = run(doc, "T0")
    assert result.payload is not None
    assert result.payload.narrative is not None
    narrative = result.payload.narrative
    assert narrative.count("<<<Saya mesti balik sebelum pukul 3 petang.>>>") == 1
    for statement in contract_semantics(CONTRACT):
        assert statement.text in narrative
    assert "TK-CASE" not in narrative
    assert "ADMISSIBLE" not in narrative
    assert "EXCLUDED" not in narrative
    joined = "\n".join(s.text for s in result.metadata.statements)
    assert joined == narrative


def test_t0_statements_trace_source_fields() -> None:
    result = run(mixed_case(), "T0")
    cited = {p for s in result.metadata.statements for p in s.source_paths}
    assert "case.candidate_plans[P2].synthetic_attributes[j2].value" in cited
    assert "case.evidence[E-b2].values[1]" in cited
    assert "case.synthetic_state_domain[S2].assignment[b2].value" in cited
    assert "case.candidate_plans[PD].trip" in cited
    assert "case.user_preferences.raw_text" in cited
    assert not any(p.startswith(tuple(BINDING_FIELDS)) for p in cited)


def test_t1_carries_original_objects_without_interpretation() -> None:
    doc = mixed_case()
    result = run(doc, "T1")
    case = build_case(doc)
    assert result.payload is not None
    assert result.payload.structured is not None
    task = result.payload.structured
    assert task.candidate_plans == case.candidate_plans
    assert task.evidence == case.evidence
    assert task.user_preferences == case.user_preferences
    assert task.contract == CONTRACT
    assert task.candidate_set is None
    assert task.derived is None


def test_t0_and_t1_present_the_same_candidates() -> None:
    t0, t1 = run(mixed_case(), "T0"), run(mixed_case(), "T1")
    assert t0.metadata.retained_candidate_ids == t1.metadata.retained_candidate_ids
    assert t0.metadata.retained_candidate_ids == ("P1", "P2", "P3", "PD")
    assert t0.metadata.removed_candidates == t1.metadata.removed_candidates == ()


# ----------------------------------------------------------------------- T2 ----
def test_t2_robust_uncertain_state_removes_only_the_uncertain_candidate() -> None:
    # P2 needs b2; S2 has b2 = 0, so P2 fails robust exposure. P1, P3 (needs only b1) and the
    # supported unscheduled Delay PD are admissible.
    result = run(mixed_case(), "T2")
    assert result.metadata.retained_candidate_ids == ("P1", "P3", "PD")
    removed = result.metadata.removed_candidates
    assert [r.plan_id for r in removed] == ["P2"]
    assert removed[0].decision == "EXCLUDED"
    assert result.payload is not None
    assert result.payload.structured is not None
    task = result.payload.structured
    assert [c.plan_id for c in task.candidate_plans] == ["P1", "P3", "PD"]
    assert task.candidate_set is not None
    assert task.candidate_set.listed_candidate_count == 3
    assert not task.candidate_set.empty
    assert task.candidate_set.evidence_status is EvidenceValidity.VALID
    assert len(task.evidence) == 4
    assert len(task.synthetic_state_domain) == 2
    assert "case.candidate_plans[P2]" in result.metadata.removed_fields
    assert "P2" not in json.dumps(result.payload.model_dump(mode="json"))


def test_t2_caution_scope_keeps_go_and_delay_only() -> None:
    # CAUTION permits {Go, Delay}. P1 = reference schedule (types [Go]); P4 shifts departure to
    # 07:00 (types [Go, DepartureTime]) -> outside scope; PD unscheduled Delay -> [Delay].
    doc = base_case(
        candidates=[candidate("P1"), candidate("P4", dep="07:00", ret="13:00"), delay("PD")],
        governance="CAUTION",
    )
    result = run(doc, "T2")
    assert result.metadata.retained_candidate_ids == ("P1", "PD")
    assert [r.plan_id for r in result.metadata.removed_candidates] == ["P4"]


@pytest.mark.parametrize("rid", ["T2", "T3"])
def test_unsafe_governance_gives_an_explicit_empty_set(rid: str) -> None:
    doc = base_case(candidates=[candidate("P1"), delay("PD")], governance="UNSAFE")
    result = run(doc, rid)
    assert result.metadata.retained_candidate_ids == ()
    assert result.payload is not None
    assert result.payload.structured is not None
    task = result.payload.structured
    assert task.candidate_plans == ()
    assert task.candidate_set is not None
    assert task.candidate_set.empty is True
    assert task.candidate_set.listed_candidate_count == 0
    assert task.candidate_set.evidence_status is EvidenceValidity.VALID
    assert task.user_preferences.raw_text == "Artificial preference text."
    if rid == "T3":
        assert task.derived == ()


def test_t2_insufficient_evidence_keeps_unscheduled_delay_only() -> None:
    # Mandatory b1 has no record -> INSUFFICIENT; no exposure-authorizing candidate is
    # admissible; the supported unscheduled Delay remains.
    doc = base_case(
        candidates=[candidate("P1"), delay("PD")],
        evidence=[record("E-b2", "b2", [1]), record("E-b3", "b3", [1]), record("E-b4", "b4", [1])],
    )
    result = run(doc, "T2")
    assert result.payload is not None
    assert result.payload.structured is not None
    cert = result.payload.structured.candidate_set
    assert cert is not None
    assert cert.evidence_status is EvidenceValidity.INSUFFICIENT
    assert "P1" not in result.metadata.retained_candidate_ids


def test_t2_out_of_domain_case() -> None:
    doc = base_case(candidates=[candidate("P1", vessel="V-OTHER"), delay("PD")])
    doc["operational_context"]["vessel_profile_id"] = "V-OTHER"
    doc["reference_trip"]["vessel_profile_id"] = "V-OTHER"
    result = run(doc, "T2")
    assert result.payload is not None
    assert result.payload.structured is not None
    cert = result.payload.structured.candidate_set
    assert cert is not None
    assert cert.evidence_status is EvidenceValidity.OUT_OF_DOMAIN
    assert "P1" not in result.metadata.retained_candidate_ids


def test_t2_permutation_changes_only_the_order() -> None:
    doc = mixed_case()
    perm = copy.deepcopy(doc)
    perm["candidate_plans"] = list(reversed(perm["candidate_plans"]))
    a, b = run(doc, "T2"), run(perm, "T2")
    assert set(a.metadata.retained_candidate_ids) == set(b.metadata.retained_candidate_ids)
    assert b.metadata.retained_candidate_ids == ("PD", "P3", "P1")  # original (permuted) order
    t3a, t3b = run(doc, "T3"), run(perm, "T3")
    assert t3a.payload
    assert t3a.payload.structured
    assert t3b.payload
    assert t3b.payload.structured
    da = {d.plan_id: d for d in t3a.payload.structured.derived or ()}
    db = {d.plan_id: d for d in t3b.payload.structured.derived or ()}
    assert da == db


# ----------------------------------------------------------------------- T3 ----
def test_t3_retains_exactly_the_t2_set_and_adds_no_preference_data() -> None:
    t2, t3 = run(mixed_case(), "T2"), run(mixed_case(), "T3")
    assert t3.metadata.retained_candidate_ids == t2.metadata.retained_candidate_ids
    assert t3.metadata.removed_candidates == t2.metadata.removed_candidates
    for f in t3.metadata.derived_fields:
        assert not any(s.startswith("case.user_preferences") for s in f.sources)
    assert t3.metadata.accounting is not None
    assert t3.metadata.accounting.delegated_operations == cfg("T3").delegated_operations


def _derived(doc: Json) -> dict[str, Any]:
    result = run(doc, "T3")
    assert result.payload is not None
    assert result.payload.structured is not None
    return {d.plan_id: d for d in result.payload.structured.derived or ()}


def test_t3_scheduled_and_unscheduled_delay() -> None:
    d = _derived(mixed_case())
    # P3: replacement 08:00, return 14:00; reference 06:00-12:00 (21600 s).
    p3 = d["P3"]
    assert p3.advice_kind is AdviceKind.SCHEDULED_DELAY
    assert p3.authorizes_exposure is True
    assert (p3.departure_local, p3.departure_day_offset) == ("08:00:00", 0)
    assert (p3.return_local, p3.return_day_offset) == ("14:00:00", 0)
    assert p3.duration_seconds == 21600
    assert p3.departure_shift_seconds == 7200
    assert p3.return_shift_seconds == 7200
    assert p3.duration_change_seconds == 0
    assert p3.route_signature == ("Z-D",)
    assert p3.same_route_as_reference is True
    assert p3.exposure_contract == "PASSED_ALL_PLAUSIBLE_STATES"
    # PD: unscheduled Delay -> no trip attribute is fabricated.
    pd = d["PD"]
    assert pd.advice_kind is AdviceKind.UNSCHEDULED_DELAY
    assert pd.authorizes_exposure is False
    for name in ("departure_local", "departure_day_offset", "return_local", "return_day_offset",
                 "duration_seconds", "departure_shift_seconds", "return_shift_seconds",
                 "duration_change_seconds", "route_signature",
                 "same_route_as_reference"):  # fmt: skip
        assert getattr(pd, name) is None
    assert pd.exposure_contract == "NOT_APPLICABLE_NO_EXPOSURE"
    assert pd.reference_utc_offset == "+08:00"


def test_t3_exact_duration_and_shift() -> None:
    # 06:15 -> 11:52 = 5 h 37 min = 20220 s; reference 21600 s -> change -1380 s.
    d = _derived(base_case(candidates=[candidate("P1", dep="06:15", ret="11:52")]))
    p1 = d["P1"]
    assert p1.duration_seconds == 20220
    assert p1.duration_change_seconds == -1380
    assert p1.departure_shift_seconds == 900
    assert p1.return_shift_seconds == -480


def test_t3_cross_midnight_day_offset() -> None:
    # 18:00 -> next day 01:30 = 27000 s; return shift from 12:00 = 13.5 h = 48600 s.
    late = "2026-12-12"
    doc = base_case(candidates=[candidate("P1", dep="18:00", ret="19:00")])
    trip = doc["candidate_plans"][0]["trip"]
    trip["return_time"] = ts("01:30", late)
    trip["exposure_segments"] = [
        {"segment_id": "P1-seg1", "area_id": "Z-D", "start": ts("18:00"), "end": ts("01:30", late)}
    ]
    doc["operational_context"]["horizon_end"] = ts("03:00", late)
    for r in doc["evidence"]:
        r["valid_until"] = ts("03:00", late)
    result = run(doc, "T3")
    assert result.metadata.retained_candidate_ids == ("P1",), result.metadata.removed_candidates
    p1 = _derived(doc)["P1"]
    assert (p1.return_local, p1.return_day_offset) == ("01:30:00", 1)
    assert p1.duration_seconds == 27000
    assert p1.return_shift_seconds == 48600


def test_t3_evidence_support_and_scope_summary() -> None:
    doc = mixed_case()
    doc["candidate_plans"][0]["evidence_ids"] = ["E-b1", "E-b2"]
    d = _derived(doc)
    cited = d["P1"].cited_evidence
    assert [(e.evidence_id, e.covers_exposure) for e in cited] == [
        ("E-b1", True),
        ("E-b2", True),
    ]
    assert [e.status.value for e in cited] == ["VALID", "VALID"]
    assert set(d["P1"].permitted_recommendation_types) == {
        "Go",
        "Delay",
        "DepartureTime",
        "Duration",
    }
    assert tuple(d["P3"].derived_recommendation_types) == ("Delay", "DepartureTime")


def test_t3_every_derived_value_has_provenance() -> None:
    result = run(mixed_case(), "T3")
    assert result.payload is not None
    assert result.payload.structured is not None
    targets = {f.target for f in result.metadata.derived_fields}
    for d in result.payload.structured.derived or ():
        for name, value in d.model_dump().items():
            if name != "plan_id" and value is not None:
                assert f"task.derived[{d.plan_id}].{name}" in targets


def test_t3_shows_no_ranking_or_optimum() -> None:
    result = run(mixed_case(), "T3")
    text = json.dumps(result.payload.model_dump(mode="json") if result.payload else {})
    for word in ("utility", "optimal", "rank", "best", "useful_ids", "hard_eligible"):
        assert f'"{word}' not in text


# ------------------------------------------------------------------- errors ----
@pytest.mark.parametrize("rid", RIDS)
def test_invalid_input_is_an_error_status_not_a_payload(rid: str) -> None:
    doc = base_case()
    del doc["request_time"]
    result = run(doc, rid)
    assert result.metadata.error_status is ErrorStatus.INPUT_INVALID
    assert result.payload is None
    assert result.measurement.payload_characters is None


@pytest.mark.parametrize("rid", RIDS)
def test_contract_binding_failure(rid: str) -> None:
    doc = base_case()
    doc["contract_reference"] = {"contract_id": "SC-SYN-FIXTURE", "version": "9.9.9"}
    result = run(doc, rid)
    assert result.metadata.error_status is ErrorStatus.CONTRACT_BINDING_FAILED
    assert result.payload is None


# -------------------------------------------------------------- measurement ----
@pytest.mark.parametrize("rid", RIDS)
def test_measurement_reports_unmeasured_quantities_as_null(rid: str) -> None:
    m = run(base_case(), rid).measurement
    assert m.token_count is None
    assert m.token_count_status == "UNAVAILABLE_NO_TOKENIZER_SELECTED"  # noqa: S105
    assert m.peak_memory_bytes is None
    assert m.energy_joules is None
    assert m.payload_characters is not None
    assert m.payload_characters > 0
    assert m.payload_utf8_bytes is not None
    assert m.payload_utf8_bytes >= m.payload_characters


def test_accounting_roles() -> None:
    expected = {
        "T0": (9, ()),
        "T1": (9, ()),
        "T2": (6, ("OP03", "OP04", "OP05")),
        "T3": (5, ("OP03", "OP04", "OP05")),
    }
    for rid, (n, transformation) in expected.items():
        acc = run(base_case(), rid).metadata.accounting
        assert acc is not None
        assert acc.residual_operation_count == n
        assert tuple(o.value for o in acc.transformation) == transformation
        assert tuple(o.value for o in acc.shared_mandatory) == ("OP01",)
        assert tuple(o.value for o in acc.deferred_verification) == ("OP11",)
    t3 = run(base_case(), "T3").metadata.accounting
    assert t3 is not None
    assert tuple(o.value for o in t3.delegated) == ("OP02",)


def test_fixture_file_round_trip(tmp_path: Path) -> None:
    line = (ROOT / "tests/fixtures/p3_2/case_d05_3_utility.json").read_text(encoding="utf-8")
    for rid in RIDS:
        assert transform(line, CONTRACT, cfg(rid)).metadata.error_status is ErrorStatus.OK
