import uuid

from django.conf import settings
from django.db import models


class FlightPlanRevision(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    flight_plan = models.ForeignKey(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="revisions",
    )
    revision_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="flight_plan_revisions",
    )
    snapshot = models.JSONField(default=dict)

    class Meta:
        verbose_name = "Flight plan revision"
        verbose_name_plural = "Flight plan revisions"
        ordering = ["-revision_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["flight_plan", "revision_number"],
                name="fp_revision_number_uniq",
            ),
        ]
