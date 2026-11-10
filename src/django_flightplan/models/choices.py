from django.db import models


class FlightPlanStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    READY = "READY", "Ready for Filing"
    FILED = "FILED", "Filed"
    ACCEPTED = "ACCEPTED", "Accepted"
    ACTIVE = "ACTIVE", "Active"
    COMPLETED = "COMPLETED", "Completed"
    CANCELLED = "CANCELLED", "Cancelled"
    REJECTED = "REJECTED", "Rejected"


class FlightRules(models.TextChoices):
    IFR = "I", "IFR"
    VFR = "V", "VFR"
    YFR = "Y", "IFR followed by VFR"
    ZFR = "Z", "VFR followed by IFR"


class FlightType(models.TextChoices):
    SCHEDULED = "S", "Scheduled Air Service"
    NON_SCHEDULED = "N", "Non-scheduled Air Transport"
    GENERAL_AVIATION = "G", "General Aviation"
    MILITARY = "M", "Military"
    OTHER = "X", "Other"


class WakeCategory(models.TextChoices):
    LIGHT = "L", "Light"
    MEDIUM = "M", "Medium"
    HEAVY = "H", "Heavy"
    SUPER = "J", "Super"


class AircraftCategory(models.TextChoices):
    FIXED_WING = "FIXED_WING", "Fixed Wing"
    HELICOPTER = "HELICOPTER", "Helicopter"
    OTHER = "OTHER", "Other"
