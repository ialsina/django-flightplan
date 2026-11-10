"""Deprecated flat-field accessors on FlightPlan."""

from __future__ import annotations

import warnings
from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import models

from django_flightplan.models.registry import DEPRECATED_FLAT_FIELDS, RELATED_TO_MODEL


def _get_related_child(instance: object, related_name: str) -> Any | None:
    try:
        return getattr(instance, related_name)
    except ObjectDoesNotExist:
        return None


def _ensure_child(instance: object, related_name: str, model: type) -> Any:
    child = _get_related_child(instance, related_name)
    if child is not None:
        return child
    child = model(flight_plan=instance)
    setattr(instance, related_name, child)
    return child


def attach_deprecated_properties(flight_plan_cls: type) -> None:
    from django.apps import apps

    for flat_name, (related_name, attr_name) in DEPRECATED_FLAT_FIELDS.items():
        model_label = RELATED_TO_MODEL[related_name]

        def _make_property(
            name: str,
            rel: str,
            attr: str,
            label: str,
        ) -> property:
            def getter(self: object) -> Any:
                warnings.warn(
                    f"FlightPlan.{name} is deprecated; use flight_plan.{rel}.{attr} instead.",
                    DeprecationWarning,
                    stacklevel=2,
                )
                model = apps.get_model(label)
                child = _get_related_child(self, rel)
                if child is None:
                    field = model._meta.get_field(attr)
                    if field.default is not models.NOT_PROVIDED:
                        return field.default
                    if field.null:
                        return None
                    if getattr(field, "blank", False):
                        return ""
                    return None
                return getattr(child, attr)

            def setter(self: object, value: Any) -> None:
                warnings.warn(
                    f"FlightPlan.{name} is deprecated; use flight_plan.{rel}.{attr} instead.",
                    DeprecationWarning,
                    stacklevel=2,
                )
                model = apps.get_model(label)
                child = _ensure_child(self, rel, model)
                setattr(child, attr, value)

            return property(getter, setter)

        setattr(
            flight_plan_cls,
            flat_name,
            _make_property(flat_name, related_name, attr_name, model_label),
        )
