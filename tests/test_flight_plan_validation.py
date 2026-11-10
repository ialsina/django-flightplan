import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft


@pytest.fixture
def draft_kwargs():
    return {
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


@pytest.mark.django_db
def test_draft_allows_missing_filing_fields(draft_kwargs):
    create_draft(**draft_kwargs)


@pytest.mark.django_db
def test_ready_requires_equipment(draft_kwargs):
    flight = create_draft(**draft_kwargs)
    flight.status = FlightPlan.Status.READY
    with pytest.raises(ValidationError) as exc:
        flight.save()
    assert "equipment_com_nav" in exc.value.error_dict


@pytest.mark.django_db
def test_departure_destination_must_differ(draft_kwargs):
    flight = create_draft(**draft_kwargs)
    flight.destination_filing.destination_airport = "EDDF"
    with pytest.raises(ValidationError) as exc:
        flight.save()
    assert "destination_airport" in exc.value.error_dict


@pytest.mark.django_db
def test_eobt_must_be_timezone_aware(draft_kwargs):
    flight = create_draft(**draft_kwargs)
    flight.departure_filing.eobt = timezone.datetime(2026, 11, 15, 12, 0)
    with pytest.raises(ValidationError) as exc:
        flight.save()
    assert "eobt" in exc.value.error_dict
