import pytest
from django.utils import timezone

from django_flightplan.services import create_draft


@pytest.mark.django_db
def test_deprecated_flat_property_emits_warning():
    flight = create_draft(
        flight_date="2026-11-15",
        aircraft_identification_filing={"aircraft_identification": "DLH123"},
        departure_filing={
            "departure_airport": "EDDF",
            "eobt": timezone.now(),
        },
    )
    with pytest.warns(DeprecationWarning, match="aircraft_identification"):
        assert flight.aircraft_identification == "DLH123"
