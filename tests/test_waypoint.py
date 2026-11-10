import pytest
from django.db import IntegrityError

from django_flightplan.models import FlightWaypoint
from django_flightplan.services import create_draft


@pytest.mark.django_db
def test_waypoint_sequence_unique_per_flight():
    flight = create_draft(flight_date="2026-11-15")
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
