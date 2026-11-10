import pytest
from django.db import IntegrityError
from django.utils import timezone

from django_flightplan.models import FlightPlan, FlightWaypoint


@pytest.mark.django_db
def test_waypoint_sequence_unique_per_flight():
    flight = FlightPlan.objects.create(
        flight_date="2026-11-15",
        aircraft_identification="DLH123",
        flight_rules="I",
        flight_type="S",
        aircraft_type="A320",
        wake_turbulence_category="M",
        departure_airport="EDDF",
        eobt=timezone.now(),
        cruising_speed="N0450",
        cruising_level="F350",
        route="EDDF DCT EDDH",
        destination_airport="EDDH",
        total_eet="0100",
    )
    FlightWaypoint.objects.create(
        flight_plan=flight,
        sequence=1,
        identifier="NAPSA",
    )
    waypoint = FlightWaypoint(
        flight_plan=flight,
        sequence=1,
        identifier="DUP",
    )
    with pytest.raises(IntegrityError):
        waypoint.save()
