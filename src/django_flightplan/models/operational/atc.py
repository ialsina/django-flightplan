import re

from django.core.exceptions import ValidationError
from django.db import models


class FlightATC(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="atc",
    )

    atc_clearance_reference = models.CharField(max_length=100, blank=True)
    atc_clearance_status = models.CharField(max_length=30, blank=True)
    squawk_code = models.CharField(max_length=4, blank=True)
    ctot = models.DateTimeField(null=True, blank=True)
    regulatory_information = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight ATC"
        verbose_name_plural = verbose_name

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        if self.squawk_code:
            if not re.fullmatch(r"[0-7]{4}", self.squawk_code):
                errors["squawk_code"] = "Squawk code must contain four octal digits."
        if errors:
            raise ValidationError(errors)
