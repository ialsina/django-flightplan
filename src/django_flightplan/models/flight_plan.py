from __future__ import annotations

import uuid
import warnings

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db import models, router, transaction
from django.utils import timezone

from django_flightplan.conf import get_setting
from django_flightplan.models.choices import FlightPlanStatus
from django_flightplan.models.deprecated import attach_deprecated_properties
from django_flightplan.models.registry import DEPRECATED_FLAT_FIELDS, get_one_to_one_model_classes


class FlightPlan(models.Model):
    # --------------------------------------------------------
    # IDENTIFICATION
    # --------------------------------------------------------

    Status = FlightPlanStatus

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

    departure_airport = models.CharField(
        max_length=4,
        blank=True,
        default="",
        db_index=True,
        help_text="Denormalized from departure filing for listings.",
    )

    destination_airport = models.CharField(
        max_length=4,
        blank=True,
        default="",
        db_index=True,
        help_text="Denormalized from destination filing for listings.",
    )

    # --------------------------------------------------------
    # FLIGHT TIMING (operational envelope)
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
    # MONITORING AND SAFETY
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

    actual_route = models.TextField(
        blank=True,
    )

    actual_fuel_consumption = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    diversion_reason = models.TextField(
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
    # CHILD ACCESS HELPERS
    # ========================================================

    def _get_child(self, related_name: str):
        try:
            return getattr(self, related_name)
        except ObjectDoesNotExist:
            return None

    def _get_or_build_child(self, model_class: type[models.Model], related_name: str):
        child = self._get_child(related_name)
        if child is not None:
            return child
        return model_class(flight_plan=self)

    def ensure_child_models(self, using: str | None = None) -> None:
        if not self.pk:
            return
        using = using or router.db_for_write(type(self), instance=self)
        for model_class in get_one_to_one_model_classes():
            related_name = model_class._meta.get_field("flight_plan").remote_field.related_name
            child = self._get_child(related_name)
            if child is None:
                model_class.objects.using(using).get_or_create(flight_plan=self)

    def sync_denormalized_airports(self) -> None:
        departure = self._get_child("departure_filing")
        destination = self._get_child("destination_filing")
        if departure is not None:
            self.departure_airport = departure.departure_airport or ""
        if destination is not None:
            self.destination_airport = destination.destination_airport or ""

    def build_snapshot(self) -> dict:
        """Serialize plan state for revision storage, using only plain JSON types."""
        data: dict = {}
        for field in self._meta.concrete_fields:
            if field.name in {"id"}:
                continue
            data[field.name] = _snapshot_value(self, field)
        for model_class in get_one_to_one_model_classes():
            related_name = model_class._meta.get_field("flight_plan").remote_field.related_name
            child = self._get_child(related_name)
            if child is None:
                continue
            child_data = {}
            for field in model_class._meta.concrete_fields:
                if field.name == "flight_plan":
                    continue
                child_data[field.name] = _snapshot_value(child, field)
            data[related_name] = child_data
        return data

    # ========================================================
    # ALTERNATE DEPRECATED ACCESSORS
    # ========================================================

    _ALTERNATE_ROLE_MAP = {
        "destination_alternate_1": "DESTINATION_1",
        "destination_alternate_2": "DESTINATION_2",
        "takeoff_alternate": "TAKEOFF",
        "diversion_airport": "DIVERSION",
    }

    def _alternate_icao(self, role: str) -> str:
        warnings.warn(
            "Flat alternate fields on FlightPlan are deprecated; use flight_plan.alternates.",
            DeprecationWarning,
            stacklevel=3,
        )
        alt = self.alternates.filter(role=role).first()
        return alt.icao_code if alt else ""

    def _set_alternate_icao(self, role: str, value: str) -> None:
        from django_flightplan.models.operational.children import FlightAlternate

        warnings.warn(
            "Flat alternate fields on FlightPlan are deprecated; use flight_plan.alternates.",
            DeprecationWarning,
            stacklevel=3,
        )
        if not value:
            self.alternates.filter(role=role).delete()
            return
        FlightAlternate.objects.update_or_create(
            flight_plan=self,
            role=role,
            defaults={"icao_code": value},
        )

    @property
    def destination_alternate_1(self) -> str:
        return self._alternate_icao("DESTINATION_1")

    @destination_alternate_1.setter
    def destination_alternate_1(self, value: str) -> None:
        self._set_alternate_icao("DESTINATION_1", value)

    @property
    def destination_alternate_2(self) -> str:
        return self._alternate_icao("DESTINATION_2")

    @destination_alternate_2.setter
    def destination_alternate_2(self, value: str) -> None:
        self._set_alternate_icao("DESTINATION_2", value)

    @property
    def takeoff_alternate(self) -> str:
        return self._alternate_icao("TAKEOFF")

    @takeoff_alternate.setter
    def takeoff_alternate(self, value: str) -> None:
        self._set_alternate_icao("TAKEOFF", value)

    @property
    def diversion_airport(self) -> str:
        return self._alternate_icao("DIVERSION")

    @diversion_airport.setter
    def diversion_airport(self, value: str) -> None:
        self._set_alternate_icao("DIVERSION", value)

    # ========================================================
    # VALIDATION
    # ========================================================

    # Lets a form postpone clean() until the related models are validated too.
    _skip_related_validation = False

    def clean(self) -> None:
        super().clean()
        if self._skip_related_validation:
            return

        errors: dict[str, list[ValidationError] | str] = {}

        departure = self._get_or_build_child(
            _model("FlightDepartureFiling"),
            "departure_filing",
        )
        self._get_or_build_child(
            _model("FlightDestinationFiling"),
            "destination_filing",
        )

        if self.status != self.Status.DRAFT:
            for model_class in get_one_to_one_model_classes():
                related_name = model_class._meta.get_field("flight_plan").remote_field.related_name
                child = self._get_or_build_child(model_class, related_name)
                filing_fields = ()
                if hasattr(model_class, "filing_field_names"):
                    filing_fields = model_class.filing_field_names()
                for field_name in filing_fields:
                    value = getattr(child, field_name, None)
                    if value is None or value == "":
                        flat_key = _flat_key_for(related_name, field_name)
                        errors[flat_key or f"{related_name}__{field_name}"] = (
                            "This field is required before filing."
                        )

        eobt = getattr(departure, "eobt", None)
        if self.estimated_arrival_time and eobt:
            if self.estimated_arrival_time <= eobt:
                errors["estimated_arrival_time"] = "Estimated arrival must be after EOBT."

        takeoff = getattr(departure, "actual_takeoff_time", None)
        if self.actual_landing_time and takeoff:
            if self.actual_landing_time <= takeoff:
                errors["actual_landing_time"] = "Landing time must be after take-off time."

        if self.actual_on_block_time and getattr(departure, "actual_off_block_time", None):
            if self.actual_on_block_time <= departure.actual_off_block_time:
                errors["actual_on_block_time"] = "On-block time must be after off-block time."

        supp = self._get_or_build_child(
            _model("FlightSupplementaryInformation"),
            "supplementary_information_filing",
        )
        wb = self._get_or_build_child(_model("FlightWeightBalance"), "weight_balance")
        if (
            wb.passenger_count is not None
            and supp.persons_on_board is not None
            and wb.passenger_count > supp.persons_on_board
        ):
            errors["passenger_count"] = "Passenger count cannot exceed persons on board."

        if self.status == self.Status.COMPLETED:
            if not self.actual_landing_time:
                errors["actual_landing_time"] = (
                    "Actual landing time is required to complete the flight."
                )
            if not self.actual_on_block_time:
                errors["actual_on_block_time"] = (
                    "Actual on-block time is required to complete the flight."
                )

        child_exclude = ["flight_plan"] if self._state.adding else []
        for model_class in get_one_to_one_model_classes():
            related_name = model_class._meta.get_field("flight_plan").remote_field.related_name
            child = self._get_child(related_name)
            if child is None:
                continue
            try:
                child.full_clean(exclude=child_exclude)
            except ValidationError as exc:
                for key, msgs in exc.error_dict.items():
                    flat_key = _flat_key_for(related_name, key)
                    errors[flat_key or f"{related_name}__{key}"] = msgs

        if errors:
            raise ValidationError(errors)

    # ========================================================
    # SAVE
    # ========================================================

    _version_before_save: int | None = None

    def save(self, *args, **kwargs):
        """Save the plan, its one-to-one children, and any revision in one transaction."""
        # Django < 6.0 also accepts save(force_insert, force_update, using, update_fields).
        using = kwargs.get("using") or (args[2] if len(args) > 2 else None)
        using = using or router.db_for_write(type(self), instance=self)
        with transaction.atomic(using=using):
            self._save_with_children(using, *args, **kwargs)

    def _save_with_children(self, db: str, /, *args, **kwargs) -> None:
        if not self.pk and not self.id:
            self.id = uuid.uuid4()

        self._version_before_save = (
            type(self)
            .objects.using(db)
            .filter(pk=self.pk)
            .values_list("version", flat=True)
            .first()
            if self.pk
            else None
        )

        if not self.flight_plan_number:
            prefix = get_setting("FLIGHTPLAN_NUMBER_PREFIX")
            self.flight_plan_number = f"{prefix}-{timezone.now():%Y%m%d}-{str(self.id)[:8].upper()}"

        if get_setting("FLIGHTPLAN_VALIDATE_ON_SAVE"):
            self.full_clean()

        self.sync_denormalized_airports()

        if self.status == self.Status.FILED and not self.filed_at:
            self.filed_at = timezone.now()

        if self.status == self.Status.COMPLETED and not self.completed_at:
            self.completed_at = timezone.now()

        super().save(*args, **kwargs)

        self._save_children(db)
        if get_setting("FLIGHTPLAN_AUTO_CREATE_CHILDREN"):
            self.ensure_child_models(db)

        if get_setting("FLIGHTPLAN_RECORD_REVISIONS") and self._version_before_save is not None:
            if self.version > self._version_before_save:
                from django_flightplan.models.operational.revision import FlightPlanRevision

                FlightPlanRevision.objects.using(db).create(
                    flight_plan=self,
                    revision_number=self.version,
                    created_by=self.updated_by,
                    snapshot=self.build_snapshot(),
                )

    def _save_children(self, using: str) -> None:
        if not self.pk:
            return
        for model_class in get_one_to_one_model_classes():
            related_name = model_class._meta.get_field("flight_plan").remote_field.related_name
            child = self._get_child(related_name)
            if child is None:
                continue
            if child.flight_plan_id != self.pk:
                child.flight_plan = self
            child.save(using=using)

    # ========================================================
    # STRING REPRESENTATION
    # ========================================================

    def __str__(self):
        dep = self.departure_airport or "????"
        dest = self.destination_airport or "????"
        callsign = ""
        ident = self._get_child("aircraft_identification_filing")
        if ident is not None:
            callsign = ident.aircraft_identification or "????"
        return f"{callsign}: {dep} → {dest} ({self.flight_date})"

    class Meta:
        verbose_name = "Flight Plan"
        verbose_name_plural = "Flight Plans"

        ordering = [
            "-flight_date",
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
        ]


def _snapshot_value(instance: models.Model, field: models.Field):
    """Return a field value as a plain JSON type; foreign keys become the related pk."""
    value = field.value_from_object(instance)
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if value is None or isinstance(value, bool | int | float | str | list | dict):
        return value
    return str(value)  # Decimal, UUID


def _model(name: str) -> type[models.Model]:
    from django.apps import apps

    return apps.get_model("flightplan", name)


def _flat_key_for(related_name: str, field_name: str) -> str | None:
    for flat, (rel, attr) in DEPRECATED_FLAT_FIELDS.items():
        if rel == related_name and attr == field_name:
            return flat
    return None


attach_deprecated_properties(FlightPlan)
