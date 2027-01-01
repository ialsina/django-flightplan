import json
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from django_flightplan.services import create_draft


@pytest.mark.django_db
def test_revision_snapshot_with_user_and_decimals():
    user = get_user_model().objects.create_user("dispatcher")
    eobt = timezone.now()
    flight = create_draft(
        flight_date="2026-11-15",
        created_by=user,
        updated_by=user,
        actual_fuel_consumption=Decimal("4800.25"),
        departure_filing={"departure_airport": "EDDF", "eobt": eobt},
        fuel={"block_fuel": Decimal("5000.50")},
        crew_assignment={"additional_crew": ["J. Doe"]},
    )
    flight.version = 2
    flight.save()

    revision = flight.revisions.get()
    assert (revision.revision_number, revision.created_by) == (2, user)
    snapshot = revision.snapshot
    assert snapshot["version"] == 2
    assert snapshot["created_by"] == user.pk
    assert snapshot["actual_fuel_consumption"] == "4800.25"
    assert snapshot["departure_filing"]["eobt"] == eobt.isoformat()
    assert snapshot["fuel"]["block_fuel"] == "5000.50"
    assert snapshot["fuel"]["taxi_fuel"] is None
    assert snapshot["crew_assignment"]["additional_crew"] == ["J. Doe"]


@pytest.mark.django_db
def test_build_snapshot_is_plain_json():
    flight = create_draft(flight_date="2026-11-15", fuel={"block_fuel": Decimal("5000.50")})
    snapshot = flight.build_snapshot()
    assert json.loads(json.dumps(snapshot)) == snapshot


@pytest.mark.django_db
def test_no_revision_without_version_increase():
    flight = create_draft(flight_date="2026-11-15")
    flight.save()
    assert not flight.revisions.exists()
