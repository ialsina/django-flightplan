import uuid

from django.core.exceptions import ValidationError
from django.db import models


class FlightWaypoint(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="waypoints",
    )
    sequence = models.PositiveIntegerField()
    identifier = models.CharField(max_length=20)
    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
    )
    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
    )
    planned_altitude = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Flight waypoint"
        verbose_name_plural = "Flight waypoints"
        ordering = ["sequence"]
        constraints = [
            models.UniqueConstraint(
                fields=["flight_plan", "sequence"],
                name="fp_waypoint_sequence_uniq",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.sequence is not None and self.sequence < 1:
            errors["sequence"] = "Sequence must be at least 1."

        if self.latitude is not None:
            if self.latitude < -90 or self.latitude > 90:
                errors["latitude"] = "Latitude must be between -90 and 90."

        if self.longitude is not None:
            if self.longitude < -180 or self.longitude > 180:
                errors["longitude"] = "Longitude must be between -180 and 180."

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.flight_plan_id}: {self.sequence} {self.identifier}"
