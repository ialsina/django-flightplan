from __future__ import annotations

from django import forms
from django.apps import apps
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.utils.text import capfirst

from django_flightplan.models import FlightPlan
from django_flightplan.models.registry import RELATED_TO_MODEL, child_field_for_error


def _error_label(key: str) -> str:
    """Name the section and field that a FlightPlan validation error refers to."""
    child = child_field_for_error(key)
    if child is None:
        return capfirst(FlightPlan._meta.get_field(key).verbose_name)
    related_name, attr = child
    model = apps.get_model(RELATED_TO_MODEL[related_name])
    return f"{capfirst(model._meta.verbose_name)}, {model._meta.get_field(attr).verbose_name}"


class FlightPlanForm(forms.ModelForm):
    """Base form for FlightPlan.

    FlightPlan.clean() also validates related models and reports errors under names
    that are not fields of the form, which a plain ModelForm answers with ValueError.
    This form shows them as general errors instead.
    """

    # Set by FlightPlanAdmin, which validates the plan once its inlines are bound.
    defer_related_validation = False

    class Meta:
        model = FlightPlan
        fields = "__all__"

    def _post_clean(self) -> None:
        self.instance._skip_related_validation = self.defer_related_validation
        try:
            super()._post_clean()
        finally:
            self.instance._skip_related_validation = False

    def add_error(self, field, error) -> None:
        if field is not None or not hasattr(error, "error_dict"):
            super().add_error(field, error)
            return
        for key, messages in error.error_dict.items():
            if key == NON_FIELD_ERRORS:
                super().add_error(None, messages)
            elif key in self.fields:
                super().add_error(key, messages)
            else:
                label = _error_label(key)
                text = [f"{label}: {msg}" for msg in ValidationError(messages).messages]
                super().add_error(None, text)
