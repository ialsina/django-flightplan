from django.core.exceptions import ValidationError
from django.db import models


class FlightFuel(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="fuel",
    )

    fuel_unit = models.CharField(max_length=10, default="KG")

    taxi_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    trip_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    contingency_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    alternate_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    final_reserve_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    additional_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    extra_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    block_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    takeoff_fuel = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    planned_landing_fuel = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    actual_landing_fuel = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    class Meta:
        verbose_name = "Flight fuel"
        verbose_name_plural = "Flight fuel plans"

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        fuel_fields = [
            "taxi_fuel",
            "trip_fuel",
            "contingency_fuel",
            "alternate_fuel",
            "final_reserve_fuel",
            "additional_fuel",
            "extra_fuel",
            "block_fuel",
            "takeoff_fuel",
            "planned_landing_fuel",
            "actual_landing_fuel",
        ]
        for field in fuel_fields:
            value = getattr(self, field)
            if value is not None and value < 0:
                errors[field] = "Fuel quantity cannot be negative."
        if (
            self.block_fuel is not None
            and self.takeoff_fuel is not None
            and self.block_fuel < self.takeoff_fuel
        ):
            errors["block_fuel"] = "Block fuel cannot be less than take-off fuel."
        if errors:
            raise ValidationError(errors)
