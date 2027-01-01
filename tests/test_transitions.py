import threading
import time
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.utils import timezone

from django_flightplan.models import FlightPlan
from django_flightplan.services import (
    ALLOWED_STATUS_TRANSITIONS,
    create_draft,
    transition_status,
)

Status = FlightPlan.Status


def complete_plan(**kwargs):
    """A draft with every item required for filing."""
    return create_draft(
        flight_date="2026-11-15",
        aircraft_identification_filing={"aircraft_identification": "DLH123"},
        rules_and_type_filing={"flight_rules": "I", "flight_type": "S"},
        aircraft_type_and_wake_filing={"aircraft_type": "A320", "wake_turbulence_category": "M"},
        radio_equipment_filing={"equipment_com_nav": "SDFGRY", "equipment_sur": "LB1"},
        departure_filing={"departure_airport": "EDDF", "eobt": timezone.now()},
        filed_route={"cruising_speed": "N0450", "cruising_level": "F350", "route": "DCT"},
        destination_filing={"destination_airport": "EDDH", "total_eet": "0100"},
        **kwargs,
    )


@pytest.mark.django_db
@pytest.mark.parametrize("current", Status)
def test_only_listed_transitions_are_allowed(current):
    flight = complete_plan()
    landed = timezone.now() + timedelta(hours=1)
    FlightPlan.objects.filter(pk=flight.pk).update(
        status=current, actual_landing_time=landed, actual_on_block_time=landed
    )
    for target in Status:
        flight = FlightPlan.objects.get(pk=flight.pk)
        with transaction.atomic():
            if target in ALLOWED_STATUS_TRANSITIONS[current]:
                transition_status(flight, target)
                assert FlightPlan.objects.get(pk=flight.pk).status == target
            else:
                with pytest.raises(ValidationError, match="Cannot transition"):
                    transition_status(flight, target)
                assert flight.status == current
            transaction.set_rollback(True)


@pytest.mark.django_db
def test_stale_instance_cannot_override_a_newer_status():
    flight = complete_plan()
    transition_status(flight, Status.READY)
    stale = FlightPlan.objects.get(pk=flight.pk)
    transition_status(flight, Status.CANCELLED)

    with pytest.raises(ValidationError, match="Cannot transition from CANCELLED to FILED"):
        transition_status(stale, Status.FILED)
    assert FlightPlan.objects.get(pk=flight.pk).status == Status.CANCELLED


@pytest.mark.django_db
def test_failed_transition_leaves_the_instance_unchanged():
    author, dispatcher = (get_user_model().objects.create_user(name) for name in "ab")
    flight = create_draft(flight_date="2026-11-15", updated_by=author)

    with pytest.raises(ValidationError):
        transition_status(flight, Status.READY, user=dispatcher)
    assert (flight.status, flight.updated_by) == (Status.DRAFT, author)

    flight.dispatch_remarks = "still a draft"
    flight.save()
    assert FlightPlan.objects.get(pk=flight.pk).status == Status.DRAFT


@pytest.mark.django_db
def test_failed_filing_clears_the_filing_time(monkeypatch):
    flight = complete_plan()
    transition_status(flight, Status.READY)
    monkeypatch.setattr(FlightPlan, "_save_children", lambda *args: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        transition_status(flight, Status.FILED)
    assert (flight.status, flight.filed_at) == (Status.READY, None)


@pytest.mark.django_db
def test_filing_records_time_and_user():
    user = get_user_model().objects.create_user("dispatcher")
    flight = complete_plan()
    transition_status(flight, Status.READY)
    transition_status(flight, Status.FILED, user=user)
    stored = FlightPlan.objects.get(pk=flight.pk)
    assert stored.filed_at is not None
    assert stored.updated_by == user


@pytest.mark.django_db(transaction=True)
@pytest.mark.skipif(
    not connection.features.has_select_for_update,
    reason="needs row locks",
)
def test_concurrent_transition_waits_for_the_lock():
    flight = complete_plan()
    transition_status(flight, Status.READY)
    outcome = []

    def file_plan():
        try:
            transition_status(FlightPlan.objects.get(pk=flight.pk), Status.FILED)
            outcome.append("filed")
        except ValidationError as exc:
            outcome.append(exc.messages[0])
        finally:
            connection.close()

    thread = threading.Thread(target=file_plan)
    with transaction.atomic():
        transition_status(flight, Status.CANCELLED)
        thread.start()
        time.sleep(1)  # let the thread read READY and block on the row
        assert outcome == []
    thread.join(timeout=10)

    assert outcome == ["Cannot transition from CANCELLED to FILED."]
    assert FlightPlan.objects.get(pk=flight.pk).status == Status.CANCELLED
