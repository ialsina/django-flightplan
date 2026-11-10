from django.db import models


class FlightWeather(models.Model):
    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="weather",
    )

    weather_information = models.JSONField(default=dict, blank=True)
    weather_briefing_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Flight weather"
        verbose_name_plural = verbose_name
