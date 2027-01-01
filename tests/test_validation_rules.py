"""Limits and cross-field rules, checked through FlightPlan.save() as an application would."""

from datetime import datetime, timedelta, timezone

import pytest
from django.core.exceptions import ValidationError

from django_flightplan.models import FlightAlternate, FlightPlan, FlightWaypoint
from django_flightplan.services import create_draft, validate_flight_plan

pytestmark = pytest.mark.django_db

EOBT = datetime(2026, 11, 15, 10, 0, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)


def draft(**kwargs):
    return create_draft(flight_date="2026-11-15", **kwargs)


@pytest.mark.parametrize(
    ("related", "values", "error_key"),
    [
        ("fuel", {"trip_fuel": -1}, "trip_fuel"),
        ("fuel", {"block_fuel": 100, "takeoff_fuel": 101}, "block_fuel"),
        ("weight_balance", {"cargo_weight": -1}, "cargo_weight"),
        ("weight_balance", {"takeoff_weight": 2, "maximum_takeoff_weight": 1}, "takeoff_weight"),
        ("weight_balance", {"landing_weight": 2, "maximum_landing_weight": 1}, "landing_weight"),
        (
            "weight_balance",
            {"zero_fuel_weight": 2, "maximum_zero_fuel_weight": 1},
            "zero_fuel_weight",
        ),
        ("performance", {"v1": 140, "vr": 135, "v2": 150}, "v1"),
        ("performance", {"v1": 130, "vr": 155, "v2": 150}, "v1"),
        ("atc", {"squawk_code": "7800"}, "squawk_code"),
        ("aircraft_identification_filing", {"aircraft_identification": "DLH-1"}, None),
        ("aircraft_type_and_wake_filing", {"number_of_aircraft": 0}, "number_of_aircraft"),
        ("departure_filing", {"departure_airport": "eddf"}, "departure_filing__departure_airport"),
        ("filed_route", {"cruising_speed": "450"}, "cruising_speed"),
        ("filed_route", {"cruising_level": "350"}, "cruising_level"),
        ("destination_filing", {"total_eet": "0160"}, "total_eet"),
        ("other_information_filing", {"aircraft_address": "3C65GZ"}, "aircraft_address"),
        ("other_information_filing", {"selcal": "ABCI"}, "selcal"),
        ("supplementary_information_filing", {"persons_on_board": 0}, "persons_on_board"),
    ],
)
def test_invalid_values_are_rejected(related, values, error_key):
    with pytest.raises(ValidationError) as exc:
        draft(**{related: values})
    assert set(exc.value.error_dict) == {error_key or next(iter(values))}
    assert not FlightPlan.objects.exists()


@pytest.mark.parametrize(
    ("related", "values"),
    [
        ("fuel", {"trip_fuel": 0}),
        ("fuel", {"block_fuel": 100, "takeoff_fuel": 100}),
        ("weight_balance", {"takeoff_weight": 1, "maximum_takeoff_weight": 1}),
        ("performance", {"v1": 140, "vr": 140, "v2": 140}),
        ("atc", {"squawk_code": "7777"}),
        ("filed_route", {"cruising_speed": "M082", "cruising_level": "S1130"}),
        ("filed_route", {"cruising_speed": "K0830", "cruising_level": "VFR"}),
        ("destination_filing", {"total_eet": "2359"}),
        ("supplementary_information_filing", {"persons_on_board": 1}),
    ],
)
def test_boundary_values_are_accepted(related, values):
    stored = getattr(FlightPlan.objects.get(pk=draft(**{related: values}).pk), related)
    assert {name: getattr(stored, name) for name in values} == values


def test_passengers_cannot_exceed_persons_on_board():
    people = {"supplementary_information_filing": {"persons_on_board": 100}}
    draft(**people, weight_balance={"passenger_count": 100})
    with pytest.raises(ValidationError) as exc:
        draft(**people, weight_balance={"passenger_count": 101})
    assert set(exc.value.error_dict) == {"passenger_count"}


@pytest.mark.parametrize(
    ("departure_field", "plan_field"),
    [
        ("eobt", "estimated_arrival_time"),
        ("actual_takeoff_time", "actual_landing_time"),
        ("actual_off_block_time", "actual_on_block_time"),
    ],
)
def test_arrival_times_must_follow_departure_times(departure_field, plan_field):
    departure = {departure_field: EOBT}
    draft(departure_filing=departure, **{plan_field: EOBT + HOUR})
    with pytest.raises(ValidationError) as exc:
        draft(departure_filing=departure, **{plan_field: EOBT})
    assert set(exc.value.error_dict) == {plan_field}


def active_plan():
    flight = draft(
        aircraft_identification_filing={"aircraft_identification": "DLH123"},
        rules_and_type_filing={"flight_rules": "I", "flight_type": "S"},
        aircraft_type_and_wake_filing={"aircraft_type": "A320", "wake_turbulence_category": "M"},
        radio_equipment_filing={"equipment_com_nav": "SDFGRY", "equipment_sur": "LB1"},
        departure_filing={"departure_airport": "EDDF", "eobt": EOBT},
        filed_route={"cruising_speed": "N0450", "cruising_level": "F350", "route": "DCT"},
        destination_filing={"destination_airport": "EDDH", "total_eet": "0100"},
    )
    flight.status = FlightPlan.Status.ACTIVE
    flight.save()
    return flight


def test_completion_requires_landing_and_on_block_times():
    flight = active_plan()
    flight.status = FlightPlan.Status.COMPLETED
    with pytest.raises(ValidationError) as exc:
        flight.save()
    assert set(exc.value.error_dict) == {"actual_landing_time", "actual_on_block_time"}

    flight.actual_landing_time = flight.actual_on_block_time = EOBT + HOUR
    flight.save()
    assert FlightPlan.objects.get(pk=flight.pk).completed_at is not None


def test_required_items_are_listed_when_leaving_draft():
    flight = draft()
    flight.status = FlightPlan.Status.READY
    with pytest.raises(ValidationError) as exc:
        validate_flight_plan(flight)
    assert set(exc.value.error_dict) == {
        "aircraft_identification",
        "flight_rules",
        "flight_type",
        "aircraft_type",
        "wake_turbulence_category",
        "equipment_com_nav",
        "equipment_sur",
        "departure_filing__departure_airport",
        "eobt",
        "cruising_speed",
        "cruising_level",
        "route",
        "destination_filing__destination_airport",
        "total_eet",
    }


@pytest.mark.parametrize(
    ("values", "valid"),
    [
        ({"sequence": 1, "latitude": 90, "longitude": -180}, True),
        ({"sequence": 0}, False),
        ({"latitude": -91}, False),
        ({"longitude": 181}, False),
    ],
)
def test_waypoint_limits(values, valid):
    waypoint = FlightWaypoint(
        flight_plan=draft(), **{"sequence": 1, "identifier": "NAPSA", **values}
    )
    if valid:
        waypoint.full_clean()
        return
    with pytest.raises(ValidationError) as exc:
        waypoint.full_clean()
    assert set(exc.value.error_dict) == set(values)


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_alternates_through_create_draft_and_flat_accessors():
    flight = draft(destination_alternate_1="EDDK", takeoff_alternate="EDDL", diversion_airport="")
    Role = FlightAlternate.Role
    assert dict(flight.alternates.values_list("role", "icao_code")) == {
        Role.DESTINATION_1: "EDDK",
        Role.TAKEOFF: "EDDL",
    }
    assert (flight.destination_alternate_1, flight.destination_alternate_2) == ("EDDK", "")

    flight.destination_alternate_1 = "EDDM"
    flight.destination_alternate_2 = "EDDN"
    flight.takeoff_alternate = ""
    assert dict(flight.alternates.values_list("role", "icao_code")) == {
        Role.DESTINATION_1: "EDDM",
        Role.DESTINATION_2: "EDDN",
    }


def test_only_one_alternate_per_role():
    flight = draft()
    flight.alternates.create(role="TAKEOFF", icao_code="EDDK")
    with pytest.raises(ValidationError):
        FlightAlternate(flight_plan=flight, role="TAKEOFF", icao_code="EDDL").full_clean()


def test_create_draft_rejects_items_that_are_not_dicts():
    with pytest.raises(ValidationError, match="Expected a dict"):
        draft(fuel=5000)


def test_settings_switch_off_validation_children_and_revisions(settings):
    settings.FLIGHTPLAN_VALIDATE_ON_SAVE = False
    settings.FLIGHTPLAN_AUTO_CREATE_CHILDREN = False
    settings.FLIGHTPLAN_RECORD_REVISIONS = False
    settings.FLIGHTPLAN_NUMBER_PREFIX = "OPS"
    flight = draft(filed_route={"cruising_level": "350"})
    flight.version = 2
    flight.save()

    stored = FlightPlan.objects.get(pk=flight.pk)
    assert stored.flight_plan_number.startswith("OPS-")
    assert stored.filed_route.cruising_level == "350"
    assert not hasattr(stored, "fuel")
    assert not stored.revisions.exists()
