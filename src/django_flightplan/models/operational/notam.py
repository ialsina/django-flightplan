from django.db import models


class FlightNOTAM(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="notam",
    )

    notam_information = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight NOTAM"
        verbose_name_plural = "Flight NOTAMs"
