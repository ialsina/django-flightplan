import re
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from django_flightplan.conf import get_setting
from django_flightplan.validators import (
    aircraft_type_validator,
    callsign_validator,
    flight_level_validator,
    icao_airport_validator,
    icao_time_validator,
    speed_validator,
)


class FlightPlan(models.Model):
    # --------------------------------------------------------
    # IDENTIFICATION
    # --------------------------------------------------------

    class Status(models.TextChoices):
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

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    flight_plan_number = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
    )

    version = models.PositiveIntegerField(default=1)

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    flight_date = models.DateField(
        help_text="Date of flight operation.",
        db_index=True,
    )

    flight_number = models.CharField(
        max_length=20,
        blank=True,
    )

    operator = models.CharField(
        max_length=100,
        blank=True,
    )

    operator_icao_code = models.CharField(
        max_length=3,
        blank=True,
    )

    # --------------------------------------------------------
    # ICAO ITEM 7 - AIRCRAFT IDENTIFICATION
    # --------------------------------------------------------

    aircraft_identification = models.CharField(
        max_length=7,
        validators=[callsign_validator],
        help_text="ICAO Item 7. Aircraft identification/callsign.",
    )

    # --------------------------------------------------------
    # ICAO ITEM 8 - FLIGHT RULES AND TYPE
    # --------------------------------------------------------

    flight_rules = models.CharField(
        max_length=1,
        choices=FlightRules.choices,
    )

    flight_type = models.CharField(
        max_length=1,
        choices=FlightType.choices,
    )

    # --------------------------------------------------------
    # ICAO ITEM 9 - NUMBER AND TYPE OF AIRCRAFT
    # --------------------------------------------------------

    number_of_aircraft = models.PositiveSmallIntegerField(
        default=1,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(99),
        ],
    )

    aircraft_type = models.CharField(
        max_length=4,
        validators=[aircraft_type_validator],
        help_text="ICAO aircraft type designator.",
    )

    wake_turbulence_category = models.CharField(
        max_length=1,
        choices=WakeCategory.choices,
    )

    aircraft_category = models.CharField(
        max_length=15,
        choices=AircraftCategory.choices,
        default=AircraftCategory.FIXED_WING,
    )

    aircraft_registration = models.CharField(
        max_length=20,
        blank=True,
    )

    manufacturer = models.CharField(
        max_length=100,
        blank=True,
    )

    aircraft_model = models.CharField(
        max_length=100,
        blank=True,
    )

    aircraft_serial_number = models.CharField(
        max_length=50,
        blank=True,
    )

    # --------------------------------------------------------
    # ICAO ITEM 10 - EQUIPMENT
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # ICAO ITEM 13 - DEPARTURE
    # --------------------------------------------------------

    departure_airport = models.CharField(
        max_length=4,
        validators=[icao_airport_validator],
        help_text="Departure aerodrome ICAO code.",
    )

    departure_airport_name = models.CharField(
        max_length=150,
        blank=True,
    )

    departure_city = models.CharField(
        max_length=100,
        blank=True,
    )

    departure_country = models.CharField(
        max_length=100,
        blank=True,
    )

    departure_runway = models.CharField(
        max_length=10,
        blank=True,
    )

    departure_sid = models.CharField(
        max_length=50,
        blank=True,
    )

    eobt = models.DateTimeField(
        help_text="Estimated off-block time. Store as timezone-aware UTC.",
    )

    actual_off_block_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    actual_takeoff_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    # --------------------------------------------------------
    # ICAO ITEM 15 - ROUTE
    # --------------------------------------------------------

    cruising_speed = models.CharField(
        max_length=5,
        validators=[speed_validator],
        help_text="ICAO format: Nxxxx, Kxxxx or Mxxx.",
    )

    cruising_level = models.CharField(
        max_length=5,
        validators=[flight_level_validator],
        help_text="ICAO format: Fxxx, Axxx, Sxxxx, Mxxxx or VFR.",
    )

    route = models.TextField(
        help_text="ICAO route description.",
    )

    departure_transition = models.CharField(
        max_length=50,
        blank=True,
    )

    destination_star = models.CharField(
        max_length=50,
        blank=True,
    )

    destination_transition = models.CharField(
        max_length=50,
        blank=True,
    )

    navigation_method = models.CharField(
        max_length=100,
        blank=True,
    )

    # --------------------------------------------------------
    # ICAO ITEM 16 - DESTINATION AND ALTERNATES
    # --------------------------------------------------------

    destination_airport = models.CharField(
        max_length=4,
        validators=[icao_airport_validator],
    )

    destination_airport_name = models.CharField(
        max_length=150,
        blank=True,
    )

    destination_city = models.CharField(
        max_length=100,
        blank=True,
    )

    destination_country = models.CharField(
        max_length=100,
        blank=True,
    )

    destination_runway = models.CharField(
        max_length=10,
        blank=True,
    )

    destination_approach = models.CharField(
        max_length=50,
        blank=True,
    )

    total_eet = models.CharField(
        max_length=4,
        validators=[icao_time_validator],
        help_text="Total estimated elapsed time in HHMM format.",
    )

    destination_alternate_1 = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_airport_validator],
    )

    destination_alternate_2 = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_airport_validator],
    )

    takeoff_alternate = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_airport_validator],
    )

    # --------------------------------------------------------
    # ICAO ITEM 18 - OTHER INFORMATION
    # --------------------------------------------------------

    special_handling = models.CharField(
        max_length=100,
        blank=True,
    )

    pbn = models.CharField(
        max_length=100,
        blank=True,
    )

    navigation_information = models.TextField(
        blank=True,
    )

    communication_information = models.TextField(
        blank=True,
    )

    surveillance_information = models.TextField(
        blank=True,
    )

    date_of_flight = models.DateField(
        null=True,
        blank=True,
    )

    selcal = models.CharField(
        max_length=4,
        blank=True,
    )

    aircraft_address = models.CharField(
        max_length=6,
        blank=True,
        help_text="24-bit aircraft address in hexadecimal.",
    )

    operator_remarks = models.TextField(
        blank=True,
    )

    # --------------------------------------------------------
    # ICAO ITEM 19 - SUPPLEMENTARY INFORMATION
    # --------------------------------------------------------

    fuel_endurance = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_time_validator],
        help_text="Fuel endurance in HHMM format.",
    )

    persons_on_board = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    pilot_in_command = models.CharField(
        max_length=150,
        blank=True,
    )

    emergency_radio = models.JSONField(
        default=dict,
        blank=True,
    )

    survival_equipment = models.JSONField(
        default=dict,
        blank=True,
    )

    life_jackets = models.JSONField(
        default=dict,
        blank=True,
    )

    dinghies = models.JSONField(
        default=dict,
        blank=True,
    )

    aircraft_colour_markings = models.CharField(
        max_length=150,
        blank=True,
    )

    emergency_contact = models.CharField(
        max_length=150,
        blank=True,
    )

    # --------------------------------------------------------
    # FLIGHT CREW
    # --------------------------------------------------------

    first_officer = models.CharField(
        max_length=150,
        blank=True,
    )

    additional_crew = models.JSONField(
        default=list,
        blank=True,
    )

    cabin_crew_count = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    crew_information = models.JSONField(
        default=dict,
        blank=True,
    )

    # --------------------------------------------------------
    # FLIGHT TIMING
    # --------------------------------------------------------

    estimated_arrival_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    estimated_on_block_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    actual_landing_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    actual_on_block_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    planned_block_time_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    taxi_out_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    taxi_in_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    # --------------------------------------------------------
    # FUEL PLANNING
    # --------------------------------------------------------

    fuel_unit = models.CharField(
        max_length=10,
        default="KG",
    )

    taxi_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    trip_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    contingency_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    alternate_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    final_reserve_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    additional_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    extra_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    block_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    takeoff_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    planned_landing_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    actual_landing_fuel = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # --------------------------------------------------------
    # WEIGHT AND BALANCE
    # --------------------------------------------------------

    operating_empty_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    payload_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    zero_fuel_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    takeoff_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    landing_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    maximum_takeoff_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    maximum_landing_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    maximum_zero_fuel_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    centre_of_gravity = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        null=True,
        blank=True,
    )

    weight_unit = models.CharField(
        max_length=10,
        default="KG",
    )

    passenger_count = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    cargo_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    baggage_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # --------------------------------------------------------
    # PERFORMANCE
    # --------------------------------------------------------

    takeoff_runway = models.CharField(
        max_length=10,
        blank=True,
    )

    landing_runway = models.CharField(
        max_length=10,
        blank=True,
    )

    takeoff_temperature = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
    )

    pressure_altitude = models.IntegerField(
        null=True,
        blank=True,
    )

    qnh = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )

    v1 = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    vr = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    v2 = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    vref = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    vapp = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    takeoff_performance = models.JSONField(
        default=dict,
        blank=True,
    )

    landing_performance = models.JSONField(
        default=dict,
        blank=True,
    )

    # --------------------------------------------------------
    # WEATHER AND NOTAMS
    # --------------------------------------------------------

    weather_information = models.JSONField(
        default=dict,
        blank=True,
    )

    notam_information = models.JSONField(
        default=dict,
        blank=True,
    )

    weather_briefing_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    # --------------------------------------------------------
    # ATC AND REGULATORY INFORMATION
    # --------------------------------------------------------

    atc_clearance_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    atc_clearance_status = models.CharField(
        max_length=30,
        blank=True,
    )

    squawk_code = models.CharField(
        max_length=4,
        blank=True,
    )

    ctot = models.DateTimeField(
        null=True,
        blank=True,
    )

    flight_permits = models.JSONField(
        default=list,
        blank=True,
    )

    regulatory_information = models.JSONField(
        default=dict,
        blank=True,
    )

    # --------------------------------------------------------
    # SAFETY AND TECHNICAL INFORMATION
    # --------------------------------------------------------

    risk_assessment = models.JSONField(
        default=dict,
        blank=True,
    )

    mel_items = models.JSONField(
        default=list,
        blank=True,
    )

    cdl_items = models.JSONField(
        default=list,
        blank=True,
    )

    technical_status = models.JSONField(
        default=dict,
        blank=True,
    )

    # --------------------------------------------------------
    # FLIGHT MONITORING
    # --------------------------------------------------------

    actual_route = models.TextField(
        blank=True,
    )

    actual_fuel_consumption = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    diversion_airport = models.CharField(
        max_length=4,
        blank=True,
        validators=[icao_airport_validator],
    )

    diversion_reason = models.TextField(
        blank=True,
    )

    flight_events = models.JSONField(
        default=list,
        blank=True,
    )

    # --------------------------------------------------------
    # FLEXIBLE OPERATIONAL EXTENSIONS
    # --------------------------------------------------------

    route_information = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional route and navigation information.",
    )

    alternate_information = models.JSONField(
        default=list,
        blank=True,
    )

    navigation_information_extra = models.JSONField(
        default=dict,
        blank=True,
    )

    equipment_information = models.JSONField(
        default=dict,
        blank=True,
    )

    passenger_information = models.JSONField(
        default=dict,
        blank=True,
    )

    cargo_information = models.JSONField(
        default=dict,
        blank=True,
    )

    additional_information = models.JSONField(
        default=dict,
        blank=True,
    )

    # --------------------------------------------------------
    # DOCUMENTS AND APPROVALS
    # --------------------------------------------------------

    flight_documents = models.JSONField(
        default=list,
        blank=True,
    )

    approvals = models.JSONField(
        default=list,
        blank=True,
    )

    dispatch_remarks = models.TextField(
        blank=True,
    )

    post_flight_remarks = models.TextField(
        blank=True,
    )

    # --------------------------------------------------------
    # AUDIT INFORMATION
    # --------------------------------------------------------

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    filed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_flight_plans",
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_flight_plans",
    )

    # ========================================================
    # VALIDATION
    # ========================================================

    def clean(self):
        super().clean()

        errors = {}

        # ----------------------------------------------------
        # Required fields for filing and operational release
        # ----------------------------------------------------

        if self.status != self.Status.DRAFT:
            required_fields = [
                "flight_date",
                "aircraft_identification",
                "flight_rules",
                "flight_type",
                "aircraft_type",
                "wake_turbulence_category",
                "departure_airport",
                "eobt",
                "equipment_com_nav",
                "equipment_sur",
                "cruising_speed",
                "cruising_level",
                "route",
                "destination_airport",
                "total_eet",
            ]

            for field in required_fields:
                value = getattr(self, field, None)

                if value is None or value == "":
                    errors[field] = "This field is required before filing."

        # ----------------------------------------------------
        # Departure and destination must differ
        # ----------------------------------------------------

        if (
            self.departure_airport
            and self.destination_airport
            and self.departure_airport == self.destination_airport
        ):
            errors["destination_airport"] = "Departure and destination airports must be different."

        # ----------------------------------------------------
        # Flight timing validation
        # ----------------------------------------------------

        if self.eobt and self.eobt.tzinfo is None:
            errors["eobt"] = "EOBT must be timezone-aware."

        if self.estimated_arrival_time and self.eobt:
            if self.estimated_arrival_time <= self.eobt:
                errors["estimated_arrival_time"] = "Estimated arrival must be after EOBT."

        if self.actual_landing_time and self.actual_takeoff_time:
            if self.actual_landing_time <= self.actual_takeoff_time:
                errors["actual_landing_time"] = "Landing time must be after take-off time."

        if self.actual_on_block_time and self.actual_off_block_time:
            if self.actual_on_block_time <= self.actual_off_block_time:
                errors["actual_on_block_time"] = "On-block time must be after off-block time."

        # ----------------------------------------------------
        # ICAO aircraft address validation
        # ----------------------------------------------------

        if self.aircraft_address:
            if not re.fullmatch(r"[0-9A-Fa-f]{6}", self.aircraft_address):
                errors["aircraft_address"] = (
                    "Aircraft address must contain six hexadecimal characters."
                )

        # ----------------------------------------------------
        # SELCAL validation
        # ----------------------------------------------------

        if self.selcal:
            if not re.fullmatch(r"[A-HJ-NP-Z]{4}", self.selcal):
                errors["selcal"] = "Invalid SELCAL code format."

        # ----------------------------------------------------
        # Transponder validation
        # ----------------------------------------------------

        if self.squawk_code:
            if not re.fullmatch(r"[0-7]{4}", self.squawk_code):
                errors["squawk_code"] = "Squawk code must contain four octal digits."

        # ----------------------------------------------------
        # Fuel validation
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # Weight validation
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # Take-off speed validation
        # ----------------------------------------------------

        if self.v1 and self.vr and self.v2:
            if not (self.v1 <= self.vr <= self.v2):
                errors["v1"] = "Take-off speeds must satisfy V1 <= VR <= V2."

        # ----------------------------------------------------
        # Passenger validation
        # ----------------------------------------------------

        if self.persons_on_board is not None and self.persons_on_board < 1:
            errors["persons_on_board"] = "Persons on board must be at least one."

        if (
            self.passenger_count is not None
            and self.persons_on_board is not None
            and self.passenger_count > self.persons_on_board
        ):
            errors["passenger_count"] = "Passenger count cannot exceed persons on board."

        # ----------------------------------------------------
        # Status-specific validation
        # ----------------------------------------------------

        if self.status == self.Status.COMPLETED:
            if not self.actual_landing_time:
                errors["actual_landing_time"] = (
                    "Actual landing time is required to complete the flight."
                )

            if not self.actual_on_block_time:
                errors["actual_on_block_time"] = (
                    "Actual on-block time is required to complete the flight."
                )

        if errors:
            raise ValidationError(errors)

    # ========================================================
    # SAVE
    # ========================================================

    def save(self, *args, **kwargs):
        if not self.pk and not self.id:
            self.id = uuid.uuid4()

        if not self.flight_plan_number:
            prefix = get_setting("FLIGHTPLAN_NUMBER_PREFIX")
            self.flight_plan_number = f"{prefix}-{timezone.now():%Y%m%d}-{str(self.id)[:8].upper()}"

        if get_setting("FLIGHTPLAN_VALIDATE_ON_SAVE"):
            self.full_clean()

        if self.status == self.Status.FILED and not self.filed_at:
            self.filed_at = timezone.now()

        if self.status == self.Status.COMPLETED and not self.completed_at:
            self.completed_at = timezone.now()

        super().save(*args, **kwargs)

    # ========================================================
    # STRING REPRESENTATION
    # ========================================================

    def __str__(self):
        return (
            f"{self.aircraft_identification}: "
            f"{self.departure_airport} → {self.destination_airport} "
            f"({self.flight_date})"
        )

    # ========================================================
    # META
    # ========================================================

    class Meta:
        verbose_name = "Flight Plan"
        verbose_name_plural = "Flight Plans"

        ordering = [
            "-flight_date",
            "-eobt",
        ]

        indexes = [
            models.Index(
                fields=["flight_date", "status"],
                name="fp_date_status_idx",
            ),
            models.Index(
                fields=["departure_airport", "destination_airport"],
                name="fp_route_idx",
            ),
            models.Index(
                fields=["aircraft_identification"],
                name="fp_callsign_idx",
            ),
        ]
