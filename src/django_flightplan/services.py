from django.core.exceptions import ValidationError

from django_flightplan.models import FlightPlan

ALLOWED_STATUS_TRANSITIONS = {
    FlightPlan.Status.DRAFT: {
        FlightPlan.Status.READY,
        FlightPlan.Status.CANCELLED,
    },
    FlightPlan.Status.READY: {
        FlightPlan.Status.DRAFT,
        FlightPlan.Status.FILED,
        FlightPlan.Status.CANCELLED,
        FlightPlan.Status.REJECTED,
    },
    FlightPlan.Status.FILED: {
        FlightPlan.Status.ACCEPTED,
        FlightPlan.Status.REJECTED,
        FlightPlan.Status.CANCELLED,
    },
    FlightPlan.Status.ACCEPTED: {
        FlightPlan.Status.ACTIVE,
        FlightPlan.Status.CANCELLED,
    },
    FlightPlan.Status.ACTIVE: {
        FlightPlan.Status.COMPLETED,
        FlightPlan.Status.CANCELLED,
    },
    FlightPlan.Status.COMPLETED: set(),
    FlightPlan.Status.CANCELLED: set(),
    FlightPlan.Status.REJECTED: {
        FlightPlan.Status.DRAFT,
        FlightPlan.Status.READY,
    },
}


def validate_flight_plan(flight_plan: FlightPlan) -> None:
    flight_plan.full_clean()


def create_draft(**kwargs) -> FlightPlan:
    kwargs.setdefault("status", FlightPlan.Status.DRAFT)
    flight_plan = FlightPlan(**kwargs)
    flight_plan.save()
    return flight_plan


def transition_status(
    flight_plan: FlightPlan,
    new_status: str,
    *,
    user=None,
) -> FlightPlan:
    current = flight_plan.status
    allowed = ALLOWED_STATUS_TRANSITIONS.get(current, set())
    if new_status not in allowed:
        raise ValidationError(f"Cannot transition from {current} to {new_status}.")

    flight_plan.status = new_status
    if user is not None:
        flight_plan.updated_by = user
    flight_plan.save()
    return flight_plan
