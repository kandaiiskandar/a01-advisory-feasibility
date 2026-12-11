"""Reference trip and structured advice at schema level (L1): A002/SR-01..03; A003/OD-5, OD-8.

Malformed objects and internally contradictory advice components are schema errors. Relations
to the reference trip (mismatch, route/area/vessel change) are NOT schema errors; they are
candidate-level outcomes tested in tests/unit/contracts/test_semantic_scope.py.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from a01_testkit import (
    Json,
    base_case,
    build_case,
    candidate,
    delay,
    reference_trip,
    ts,
)

pytestmark = pytest.mark.unit


def _set(path: list[Any], value: Any) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        node: Any = d
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value

    return mutate


def _drop(key: str) -> Callable[[Json], None]:
    def mutate(d: Json) -> None:
        del d[key]

    return mutate


# ------------------------------------------------------------ reference trip (OD-8) ----
@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_drop("reference_trip"), "reference_trip"),
        (_set(["reference_trip"], None), "reference_trip"),
        (_set(["reference_trip"], {}), "Field required"),
        (_set(["reference_trip", "schema_version"], "A01-REFTRIP-2.0"), "A01-REFTRIP-1.0"),
        (_set(["reference_trip", "duration_seconds"], 21599), "actual elapsed time"),
        (_set(["reference_trip", "duration_seconds"], 21601), "actual elapsed time"),
        (_set(["reference_trip", "duration_seconds"], 0), "greater than or equal to 1"),
        (_set(["reference_trip", "duration_seconds"], True), "valid integer"),
        (_set(["reference_trip", "duration_seconds"], "21600"), "valid integer"),
        (_set(["reference_trip", "return_time"], ts("06:00")), "strictly earlier"),
        (_set(["reference_trip", "operating_area_id"], "OA-SYN-2"), "operating_area_id must"),
        (_set(["reference_trip", "vessel_profile_id"], "V-SYN-2"), "vessel_profile_id must"),
        (_set(["reference_trip", "route_signature"], []), "at least 1"),
        (_set(["reference_trip", "route_signature"], ["Z-D", "Z-D"]), "consecutively"),
        (_set(["reference_trip", "route_signature"], "Z-D"), "tuple"),
    ],
)
def test_invalid_reference_trip_rejected(mutate: Callable[[Json], None], message: str) -> None:
    data = base_case()
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        build_case(data)


def test_reference_trip_departing_before_request_rejected() -> None:
    ref = reference_trip("04:00", "12:00")  # internally consistent; request_time is 05:00
    with pytest.raises(ValidationError, match="before request_time"):
        build_case(base_case(reference=ref))


def test_reference_trip_outside_horizon_rejected() -> None:
    ref = reference_trip("06:00", "21:00")  # consistent duration, ends after horizon_end 20:00
    with pytest.raises(ValidationError, match="inside the declared horizon"):
        build_case(base_case(reference=ref))
    data = base_case(reference=reference_trip("05:30", "12:00"))  # after request, before horizon
    with pytest.raises(ValidationError, match="inside the declared horizon"):
        build_case(data)


def test_reference_route_may_revisit_an_area_non_consecutively() -> None:
    build_case(base_case(reference=reference_trip(route=("Z-D", "Z-A", "Z-D"))))


def test_reference_duration_uses_actual_instants_across_offsets() -> None:
    """OD-8: 2026-12-10T22:00Z is 06:00+08:00; elapsed time to 12:00+08:00 is 6 h."""
    ref = reference_trip()
    ref["departure_time"] = "2026-12-10T22:00:00Z"
    case = build_case(base_case(reference=ref))
    assert case.reference_trip.duration_seconds == 21600
    ref["duration_seconds"] = 21600 + 8 * 3600  # a wall-clock-naive computation would give this
    with pytest.raises(ValidationError, match="actual elapsed time"):
        build_case(base_case(reference=ref))


# ------------------------------------------------------------ advice consistency (OD-5) ----
def _cand(**changes: Any) -> Json:
    cand = candidate("P1")
    for dotted, value in changes.items():
        node: Any = cand
        keys = dotted.split("__")
        for key in keys[:-1]:
            node = node[key]
        node[keys[-1]] = value
    return cand


@pytest.mark.parametrize(
    ("cand", "message"),
    [
        (_cand(trip=None), "GO advice requires a trip"),
        (_cand(advice__recommended_departure_time=ts("07:00")), "contradicts trip.departure"),
        (_cand(advice__recommended_duration_seconds=3600), "contradicts the trip's elapsed"),
        (_cand(advice__recommended_duration_seconds=0), "greater than or equal to 1"),
        (_cand(advice__recommended_duration_seconds=-60), "greater than or equal to 1"),
        (_cand(advice__recommended_duration_seconds="21600"), "valid integer"),
        (_cand(advice__directive="WAIT"), "GO|DELAY|directive"),
        (_cand(advice={}), "directive"),
        (_cand(advice__replacement_departure_time=ts("09:00")), "Extra inputs"),
        (_cand(route_signature=["Z-D"]), "Extra inputs"),  # a route cannot be self-declared
        (_cand(trip__route_signature=["Z-D"]), "Extra inputs"),
        (_cand(recommendation_types=[]), "at least 1"),
    ],
)
def test_contradictory_go_advice_rejected(cand: Json, message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        build_case(base_case(candidates=[cand]))


def test_explicit_go_operations_equal_to_trip_are_valid_across_offsets() -> None:
    cand = candidate("P1", rec_dep="06:00", rec_dur=21600)
    cand["advice"]["recommended_departure_time"] = "2026-12-10T22:00:00Z"  # same instant
    build_case(base_case(candidates=[cand]))


def _unscheduled_with_trip() -> Json:
    d = delay("D1")
    d["trip"] = candidate("X")["trip"]
    return d


def _unscheduled_with_duration() -> Json:
    d = delay("D1")
    d["advice"]["recommended_duration_seconds"] = 3600
    return d


def _scheduled_without_trip() -> Json:
    d = delay("D1", replacement="09:00", ret="15:00")
    d["trip"] = None
    return d


def _scheduled_contradicting_trip() -> Json:
    d = delay("D1", replacement="09:00", ret="15:00")
    d["advice"]["replacement_departure_time"] = ts("10:00")
    return d


def _delay_with_go_field() -> Json:
    d = delay("D1")
    d["advice"]["recommended_departure_time"] = ts("09:00")
    return d


@pytest.mark.parametrize(
    ("factory", "message"),
    [
        (_unscheduled_with_trip, "must not authorize a trip"),
        (_unscheduled_with_duration, "must not recommend a duration"),
        (_scheduled_without_trip, "requires the replacement trip"),
        (_scheduled_contradicting_trip, "contradicts trip.departure"),
        (_delay_with_go_field, "Extra inputs"),
    ],
)
def test_contradictory_delay_advice_rejected(factory: Callable[[], Json], message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        build_case(base_case(candidates=[factory()]))


def test_valid_delay_forms() -> None:
    case = build_case(
        base_case(
            candidates=[
                delay("U", ["Delay"]),
                delay("S", ["Delay", "DepartureTime"], replacement="09:00", ret="15:00"),
            ]
        )
    )
    unscheduled, scheduled = case.candidate("U"), case.candidate("S")
    assert unscheduled.trip is None
    assert not unscheduled.authorizes_exposure
    assert unscheduled.advice_kind.value == "UNSCHEDULED_DELAY"
    assert scheduled.authorizes_exposure
    assert scheduled.advice_kind.value == "SCHEDULED_DELAY"


def test_candidate_route_signature_is_derived_from_segments() -> None:
    cand = candidate("P1", route=("Z-D", "Z-A"))
    segs = cand["trip"]["exposure_segments"]
    segs.reverse()  # input order must not matter; time order does
    trip = build_case(base_case(candidates=[cand])).candidate("P1").trip
    assert trip is not None
    assert trip.route_signature == ("Z-D", "Z-A")
    split = candidate("P2", route=("Z-D", "Z-D"))  # two consecutive segments in one area
    trip2 = build_case(base_case(candidates=[split])).candidate("P2").trip
    assert trip2 is not None
    assert trip2.route_signature == ("Z-D",)
