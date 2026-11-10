from django.core.exceptions import ValidationError
from django.db import models


class FlightWeightBalance(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="weight_balance",
    )

    weight_unit = models.CharField(max_length=10, default="KG")

    operating_empty_weight = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    payload_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    zero_fuel_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    takeoff_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    landing_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    maximum_takeoff_weight = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    maximum_landing_weight = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    maximum_zero_fuel_weight = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    centre_of_gravity = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    passenger_count = models.PositiveSmallIntegerField(null=True, blank=True)
    cargo_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    baggage_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = "Flight weight and balance"
        verbose_name_plural = verbose_name

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        weight_fields = [
            "operating_empty_weight",
            "payload_weight",
            "zero_fuel_weight",
            "takeoff_weight",
            "landing_weight",
            "maximum_takeoff_weight",
            "maximum_landing_weight",
            "maximum_zero_fuel_weight",
            "cargo_weight",
            "baggage_weight",
        ]
        for field in weight_fields:
            value = getattr(self, field)
            if value is not None and value < 0:
                errors[field] = "Weight cannot be negative."
        if (
            self.takeoff_weight is not None
            and self.maximum_takeoff_weight is not None
            and self.takeoff_weight > self.maximum_takeoff_weight
        ):
            errors["takeoff_weight"] = "Take-off weight exceeds maximum take-off weight."
        if (
            self.landing_weight is not None
            and self.maximum_landing_weight is not None
            and self.landing_weight > self.maximum_landing_weight
        ):
            errors["landing_weight"] = "Landing weight exceeds maximum landing weight."
        if (
            self.zero_fuel_weight is not None
            and self.maximum_zero_fuel_weight is not None
            and self.zero_fuel_weight > self.maximum_zero_fuel_weight
        ):
            errors["zero_fuel_weight"] = "Zero fuel weight exceeds maximum zero fuel weight."
        if errors:
            raise ValidationError(errors)
