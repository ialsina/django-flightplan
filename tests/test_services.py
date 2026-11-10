import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft, transition_status


@pytest.mark.django_db
def test_create_draft_defaults_status():
    flight = create_draft(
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
    assert flight.status == FlightPlan.Status.DRAFT


@pytest.mark.django_db
def test_transition_status_draft_to_ready():
    flight = create_draft(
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
    flight.equipment_com_nav = "SDFGRY"
    flight.equipment_sur = "LB1"
    flight.save()
    transition_status(flight, FlightPlan.Status.READY)
    flight.refresh_from_db()
    assert flight.status == FlightPlan.Status.READY


@pytest.mark.django_db
def test_invalid_transition_raises():
    flight = create_draft(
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
    with pytest.raises(ValidationError):
        transition_status(flight, FlightPlan.Status.FILED)
