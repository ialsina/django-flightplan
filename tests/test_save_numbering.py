import pytest

from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft


@pytest.mark.django_db
def test_flight_plan_number_generated_on_save():
    flight = FlightPlan(flight_date="2026-11-15")
    assert not flight.flight_plan_number
    flight.save()
    assert flight.flight_plan_number.startswith("FP-")
    assert flight.flight_plan_number


@pytest.mark.django_db
def test_flight_plan_numbers_unique():
    first = create_draft(flight_date="2026-11-15")
    second = create_draft(flight_date="2026-11-15")
    second.aircraft_identification_filing.aircraft_identification = "DLH124"
    second.save()
    assert first.flight_plan_number != second.flight_plan_number
