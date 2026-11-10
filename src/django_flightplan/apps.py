from django.apps import AppConfig


class FlightPlanConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "django_flightplan"
    verbose_name = "ICAO Flight Plans"
