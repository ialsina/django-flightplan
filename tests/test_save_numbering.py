import pytest
from django.utils import timezone

from django_flightplan.models import FlightPlan


@pytest.mark.django_db
def test_flight_plan_number_generated_on_save():
    flight = FlightPlan(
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
    assert not flight.flight_plan_number
    flight.save()
    assert flight.flight_plan_number.startswith("FP-")
    assert flight.flight_plan_number


@pytest.mark.django_db
def test_flight_plan_numbers_unique():
    kwargs = {
        "flight_date": "2026-11-15",
        "aircraft_identification": "DLH123",
        "flight_rules": "I",
        "flight_type": "S",
        "aircraft_type": "A320",
        "wake_turbulence_category": "M",
        "departure_airport": "EDDF",
        "eobt": timezone.now(),
        "cruising_speed": "N0450",
        "cruising_level": "F350",
        "route": "EDDF DCT EDDH",
        "destination_airport": "EDDH",
        "total_eet": "0100",
    }
    first = FlightPlan(**kwargs)
    first.save()
    second = FlightPlan(**kwargs)
    second.aircraft_identification = "DLH124"
    second.save()
    assert first.flight_plan_number != second.flight_plan_number
