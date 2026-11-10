from django.core.exceptions import ValidationError
from django.db import models


class FlightPerformance(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="performance",
    )

    takeoff_runway = models.CharField(max_length=10, blank=True)
    landing_runway = models.CharField(max_length=10, blank=True)
    takeoff_temperature = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pressure_altitude = models.IntegerField(null=True, blank=True)
    qnh = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    v1 = models.PositiveSmallIntegerField(null=True, blank=True)
    vr = models.PositiveSmallIntegerField(null=True, blank=True)
    v2 = models.PositiveSmallIntegerField(null=True, blank=True)
    vref = models.PositiveSmallIntegerField(null=True, blank=True)
    vapp = models.PositiveSmallIntegerField(null=True, blank=True)
    takeoff_performance = models.JSONField(default=dict, blank=True)
    landing_performance = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Flight performance"
        verbose_name_plural = verbose_name

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        if self.v1 and self.vr and self.v2:
            if not (self.v1 <= self.vr <= self.v2):
                errors["v1"] = "Take-off speeds must satisfy V1 <= VR <= V2."
        if errors:
            raise ValidationError(errors)
