"""A plan, its children, and its revision are written together or not at all."""

import pytest

from django_flightplan.models import (
    FlightAlternate,
    FlightDepartureFiling,
    FlightFuel,
    FlightPlan,
    FlightPlanRevision,
)
from django_flightplan.services import create_draft

# transaction=True: without it the test's own transaction would hide a partial commit.
pytestmark = pytest.mark.django_db(transaction=True, databases=["default", "other"])


def fail(*args, **kwargs):
    raise RuntimeError("write failed")


def test_failed_child_save_rolls_back_the_plan(monkeypatch):
    flight = create_draft(flight_date="2026-11-15", departure_filing={"departure_airport": "EDDF"})
    monkeypatch.setattr(FlightDepartureFiling, "save", fail)
    flight.departure_filing.departure_airport = "LEBL"
    with pytest.raises(RuntimeError):
        flight.save()

    stored = FlightPlan.objects.get(pk=flight.pk)
    assert stored.departure_airport == "EDDF"
    assert stored.departure_filing.departure_airport == "EDDF"


def test_failed_revision_rolls_back_the_version(monkeypatch):
    flight = create_draft(flight_date="2026-11-15")
    monkeypatch.setattr(FlightPlanRevision, "save", fail)
    flight.version = 2
    with pytest.raises(RuntimeError):
        flight.save()

    assert FlightPlan.objects.get(pk=flight.pk).version == 1


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_failed_alternate_rolls_back_create_draft(monkeypatch):
    monkeypatch.setattr(FlightAlternate, "save", fail)
    with pytest.raises(RuntimeError):
        create_draft(flight_date="2026-11-15", takeoff_alternate="EDDK")

    assert not FlightPlan.objects.exists()


def test_save_using_writes_everything_to_that_database():
    flight = FlightPlan(flight_date="2026-11-15")
    flight.save(using="other")
    flight.version = 2
    flight.save(using="other")

    assert FlightFuel.objects.using("other").filter(flight_plan=flight).exists()
    assert FlightPlanRevision.objects.using("other").filter(flight_plan=flight).exists()
    for model in (FlightPlan, FlightFuel, FlightPlanRevision):
        assert not model.objects.using("default").exists()
