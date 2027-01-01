from __future__ import annotations

import warnings

from django.core.exceptions import ValidationError
from django.db import router, transaction

from django_flightplan.models import FlightPlan
from django_flightplan.models.operational.children import FlightAlternate
from django_flightplan.models.registry import FLAT_KWARGS_TO_CHILD, RELATED_TO_MODEL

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

NESTED_CHILD_KEYS = {
    "aircraft_identification_filing",
    "rules_and_type_filing",
    "aircraft_type_and_wake_filing",
    "radio_equipment_filing",
    "departure_filing",
    "filed_route",
    "destination_filing",
    "other_information_filing",
    "supplementary_information_filing",
    "crew_assignment",
    "fuel",
    "weight_balance",
    "performance",
    "weather",
    "notam",
    "atc",
}

_ALTERNATE_KWARGS = {
    "destination_alternate_1": FlightAlternate.Role.DESTINATION_1,
    "destination_alternate_2": FlightAlternate.Role.DESTINATION_2,
    "takeoff_alternate": FlightAlternate.Role.TAKEOFF,
    "diversion_airport": FlightAlternate.Role.DIVERSION,
}

_FLAT_WARNED = False


def validate_flight_plan(flight_plan: FlightPlan) -> None:
    flight_plan.full_clean()


def _distribute_flat_kwargs(flight_plan: FlightPlan, flat_kwargs: dict) -> None:
    from django.apps import apps

    for key, value in flat_kwargs.items():
        if key in FLAT_KWARGS_TO_CHILD:
            related_name, attr = FLAT_KWARGS_TO_CHILD[key]
            model = apps.get_model(RELATED_TO_MODEL[related_name])
            child = flight_plan._get_child(related_name)
            if child is None:
                child = model(flight_plan=flight_plan)
                setattr(flight_plan, related_name, child)
            setattr(child, attr, value)


def create_draft(**kwargs) -> FlightPlan:
    global _FLAT_WARNED

    kwargs.setdefault("status", FlightPlan.Status.DRAFT)

    nested = {k: kwargs.pop(k) for k in list(kwargs) if k in NESTED_CHILD_KEYS}
    flat_moved = {k: kwargs.pop(k) for k in list(kwargs) if k in FLAT_KWARGS_TO_CHILD}
    alternates = {k: kwargs.pop(k) for k in list(kwargs) if k in _ALTERNATE_KWARGS}

    if (flat_moved or alternates) and not _FLAT_WARNED:
        warnings.warn(
            "Passing flat ICAO/operational kwargs to create_draft() is deprecated; "
            "use nested child dicts instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        _FLAT_WARNED = True

    from django.apps import apps

    flight_plan = FlightPlan(**kwargs)

    if flat_moved:
        _distribute_flat_kwargs(flight_plan, flat_moved)

    for related_name, data in nested.items():
        if not isinstance(data, dict):
            raise ValidationError({related_name: "Expected a dict of field values."})
        model = apps.get_model(RELATED_TO_MODEL[related_name])
        child = model(flight_plan=flight_plan, **data)
        setattr(flight_plan, related_name, child)

    with transaction.atomic(using=router.db_for_write(FlightPlan)):
        flight_plan.save()

        if alternates:
            for key, value in alternates.items():
                if not value:
                    continue
                FlightAlternate.objects.update_or_create(
                    flight_plan=flight_plan,
                    role=_ALTERNATE_KWARGS[key],
                    defaults={"icao_code": value},
                )
            flight_plan.save()

    return flight_plan


def transition_status(
    flight_plan: FlightPlan,
    new_status: str,
    *,
    user=None,
) -> FlightPlan:
    """Move a plan to new_status, or raise ValidationError and leave it unchanged.

    The transition is checked against the stored status with the row locked, so an
    outdated instance cannot override a change made elsewhere. Permissions are not
    checked: callers decide who may do this.
    """
    using = router.db_for_write(FlightPlan, instance=flight_plan)
    restore = {name: getattr(flight_plan, name) for name in ("status", "filed_at", "completed_at")}
    if user is not None:
        restore["updated_by"] = flight_plan.updated_by

    try:
        with transaction.atomic(using=using):
            stored = FlightPlan.objects.using(using).select_for_update().filter(pk=flight_plan.pk)
            current = stored.values_list("status", flat=True).first() or flight_plan.status
            if new_status not in ALLOWED_STATUS_TRANSITIONS.get(current, set()):
                raise ValidationError(f"Cannot transition from {current} to {new_status}.")

            flight_plan.status = new_status
            if user is not None:
                flight_plan.updated_by = user
            flight_plan.save(using=using)
    except Exception:
        for name, value in restore.items():
            setattr(flight_plan, name, value)
        raise
    return flight_plan
