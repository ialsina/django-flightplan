from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from django_flightplan.models.choices import AircraftCategory, FlightRules, FlightType, WakeCategory
from django_flightplan.validators import (
    aircraft_type_validator,
    callsign_validator,
    flight_level_validator,
    icao_airport_validator,
    icao_time_validator,
    speed_validator,
)

from .base import IcaoItemModel


class FlightAircraftIdentification(IcaoItemModel):
    icao_item_number = 7
    icao_item_title = "Aircraft identification"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="aircraft_identification_filing",
    )

    aircraft_identification = models.CharField(
        max_length=7,
        blank=True,
        default="",
        validators=[callsign_validator],
        help_text="ICAO Item 7. Aircraft identification/callsign.",
    )

    class Meta:
        verbose_name = "ICAO Item 7 — Aircraft identification"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("aircraft_identification",)


class FlightRulesAndType(IcaoItemModel):
    icao_item_number = 8
    icao_item_title = "Flight rules and type"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="rules_and_type_filing",
    )

    flight_rules = models.CharField(
        max_length=1,
        blank=True,
        default="",
        choices=FlightRules.choices,
    )

    flight_type = models.CharField(
        max_length=1,
        blank=True,
        default="",
        choices=FlightType.choices,
    )

    class Meta:
        verbose_name = "ICAO Item 8 — Flight rules and type"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("flight_rules", "flight_type")


class FlightAircraftTypeAndWake(IcaoItemModel):
    icao_item_number = 9
    icao_item_title = "Number and type of aircraft"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="aircraft_type_and_wake_filing",
    )

    number_of_aircraft = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(99)],
    )

    aircraft_type = models.CharField(
        max_length=4,
        blank=True,
        default="",
        validators=[aircraft_type_validator],
        help_text="ICAO aircraft type designator.",
    )

    wake_turbulence_category = models.CharField(
        max_length=1,
        blank=True,
        default="",
        choices=WakeCategory.choices,
    )

    aircraft_category = models.CharField(
        max_length=15,
        choices=AircraftCategory.choices,
        default=AircraftCategory.FIXED_WING,
    )

    aircraft_registration = models.CharField(max_length=20, blank=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    aircraft_model = models.CharField(max_length=100, blank=True)
    aircraft_serial_number = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name = "ICAO Item 9 — Number and type of aircraft"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("aircraft_type", "wake_turbulence_category")


class FlightRadioEquipment(IcaoItemModel):
    icao_item_number = 10
    icao_item_title = "Equipment"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="radio_equipment_filing",
    )

    equipment_com_nav = models.CharField(
        max_length=100,
        blank=True,
        help_text="ICAO Item 10a: COM/NAV/approach equipment.",
    )

    equipment_sur = models.CharField(
        max_length=100,
        blank=True,
        help_text="ICAO Item 10b: Surveillance equipment.",
    )

    class Meta:
        verbose_name = "ICAO Item 10 — Equipment"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("equipment_com_nav", "equipment_sur")


class FlightDepartureFiling(IcaoItemModel):
    icao_item_number = 13
    icao_item_title = "Departure"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="departure_filing",
    )

    departure_airport = models.CharField(
        max_length=4,
        blank=True,
        default="",
        validators=[icao_airport_validator],
        help_text="Departure aerodrome ICAO code.",
    )

    departure_airport_name = models.CharField(max_length=150, blank=True)
    departure_city = models.CharField(max_length=100, blank=True)
    departure_country = models.CharField(max_length=100, blank=True)
    departure_runway = models.CharField(max_length=10, blank=True)
    departure_sid = models.CharField(max_length=50, blank=True)

    eobt = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Estimated off-block time. Store as timezone-aware UTC.",
    )

    actual_off_block_time = models.DateTimeField(null=True, blank=True)
    actual_takeoff_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "ICAO Item 13 — Departure"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("departure_airport", "eobt")

    def clean_icao_item(self) -> None:
        errors: dict[str, str] = {}
        if self.eobt and self.eobt.tzinfo is None:
            errors["eobt"] = "EOBT must be timezone-aware."
        if errors:
            raise ValidationError(errors)


class FlightFiledRoute(IcaoItemModel):
    icao_item_number = 15
    icao_item_title = "Route"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="filed_route",
    )

    cruising_speed = models.CharField(
        max_length=5,
        blank=True,
        default="",
        validators=[speed_validator],
        help_text="ICAO format: Nxxxx, Kxxxx or Mxxx.",
    )

    cruising_level = models.CharField(
        max_length=5,
        blank=True,
        default="",
        validators=[flight_level_validator],
        help_text="ICAO format: Fxxx, Axxx, Sxxxx, Mxxxx or VFR.",
    )

    route = models.TextField(
        blank=True,
        default="",
        help_text="ICAO route description.",
    )

    departure_transition = models.CharField(max_length=50, blank=True)
    destination_star = models.CharField(max_length=50, blank=True)
    destination_transition = models.CharField(max_length=50, blank=True)
    navigation_method = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "ICAO Item 15 — Route"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("cruising_speed", "cruising_level", "route")


class FlightDestinationFiling(IcaoItemModel):
    icao_item_number = 16
    icao_item_title = "Destination"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="destination_filing",
    )

    destination_airport = models.CharField(
        max_length=4,
        blank=True,
        default="",
        validators=[icao_airport_validator],
    )

    destination_airport_name = models.CharField(max_length=150, blank=True)
    destination_city = models.CharField(max_length=100, blank=True)
    destination_country = models.CharField(max_length=100, blank=True)
    destination_runway = models.CharField(max_length=10, blank=True)
    destination_approach = models.CharField(max_length=50, blank=True)

    total_eet = models.CharField(
        max_length=4,
        blank=True,
        default="",
        validators=[icao_time_validator],
        help_text="Total estimated elapsed time in HHMM format.",
    )

    class Meta:
        verbose_name = "ICAO Item 16 — Destination"
        verbose_name_plural = verbose_name

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        return ("destination_airport", "total_eet")


class FlightOtherInformation(IcaoItemModel):
    icao_item_number = 18
    icao_item_title = "Other information"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="other_information_filing",
    )

    special_handling = models.CharField(max_length=100, blank=True)
    pbn = models.CharField(max_length=100, blank=True)
    navigation_information = models.TextField(blank=True)
    communication_information = models.TextField(blank=True)
    surveillance_information = models.TextField(blank=True)
    date_of_flight = models.DateField(null=True, blank=True)
    selcal = models.CharField(max_length=4, blank=True)
    aircraft_address = models.CharField(
        max_length=6,
        blank=True,
        help_text="24-bit aircraft address in hexadecimal.",
    )
    operator_remarks = models.TextField(blank=True)

    class Meta:
        verbose_name = "ICAO Item 18 — Other information"
        verbose_name_plural = verbose_name

    def clean_icao_item(self) -> None:
        errors: dict[str, str] = {}
        if self.aircraft_address:
            if not re.fullmatch(r"[0-9A-Fa-f]{6}", self.aircraft_address):
                errors["aircraft_address"] = (
                    "Aircraft address must contain six hexadecimal characters."
                )
        if self.selcal:
            if not re.fullmatch(r"[A-HJ-NP-Z]{4}", self.selcal):
                errors["selcal"] = "Invalid SELCAL code format."
        if errors:
            raise ValidationError(errors)


class FlightSupplementaryInformation(IcaoItemModel):
    icao_item_number = 19
    icao_item_title = "Supplementary information"

    flight_plan = models.OneToOneField(
        "FlightPlan",
        on_delete=models.CASCADE,
        related_name="supplementary_information_filing",
    )

    fuel_endurance = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_time_validator],
        help_text="Fuel endurance in HHMM format.",
    )

    persons_on_board = models.PositiveSmallIntegerField(null=True, blank=True)
    emergency_radio = models.JSONField(default=dict, blank=True)
    survival_equipment = models.JSONField(default=dict, blank=True)
    life_jackets = models.JSONField(default=dict, blank=True)
    dinghies = models.JSONField(default=dict, blank=True)
    aircraft_colour_markings = models.CharField(max_length=150, blank=True)
    emergency_contact = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "ICAO Item 19 — Supplementary information"
        verbose_name_plural = verbose_name

    def clean_icao_item(self) -> None:
        errors: dict[str, str] = {}
        if self.persons_on_board is not None and self.persons_on_board < 1:
            errors["persons_on_board"] = "Persons on board must be at least one."
        if errors:
            raise ValidationError(errors)
