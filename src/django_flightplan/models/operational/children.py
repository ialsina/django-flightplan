import uuid

from django.db import models

from django_flightplan.validators import icao_airport_validator


class FlightAlternate(models.Model):
    class Role(models.TextChoices):
        DESTINATION_1 = "DESTINATION_1", "Destination alternate 1"
        DESTINATION_2 = "DESTINATION_2", "Destination alternate 2"
        TAKEOFF = "TAKEOFF", "Take-off alternate"
        DIVERSION = "DIVERSION", "Diversion airport"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="alternates",
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    icao_code = models.CharField(max_length=4, validators=[icao_airport_validator])
    notes = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight alternate"
        verbose_name_plural = "Flight alternates"
        constraints = [
            models.UniqueConstraint(
                fields=["flight_plan", "role"],
                name="fp_alternate_role_uniq",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.flight_plan_id} {self.role}: {self.icao_code}"


class FlightPermit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="permits",
    )
    country = models.CharField(max_length=3, blank=True)
    permit_type = models.CharField(max_length=50, blank=True)
    reference = models.CharField(max_length=100, blank=True)
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight permit"
        verbose_name_plural = "Flight permits"


class FlightDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="documents",
    )
    document_type = models.CharField(max_length=50, blank=True)
    title = models.CharField(max_length=200, blank=True)
    url = models.URLField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight document"
        verbose_name_plural = "Flight documents"


class FlightApproval(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="approvals",
    )
    approval_type = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=30, blank=True)
    approved_by = models.CharField(max_length=150, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight approval"
        verbose_name_plural = "Flight approvals"


class FlightEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="events",
    )
    occurred_at = models.DateTimeField()
    event_type = models.CharField(max_length=50)
    payload = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight event"
        verbose_name_plural = "Flight events"
        ordering = ["occurred_at"]
