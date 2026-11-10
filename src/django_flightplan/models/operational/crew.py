from django.db import models


class FlightCrewAssignment(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="crew_assignment",
    )

    pilot_in_command = models.CharField(max_length=150, blank=True)
    first_officer = models.CharField(max_length=150, blank=True)
    additional_crew = models.JSONField(default=list, blank=True)
    cabin_crew_count = models.PositiveSmallIntegerField(null=True, blank=True)
    crew_information = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight crew assignment"
        verbose_name_plural = "Flight crew assignments"

    def __str__(self) -> str:
        return f"Crew for {self.flight_plan_id}"
