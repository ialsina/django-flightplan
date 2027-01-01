from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.formsets import all_valid
from django.forms.models import BaseInlineFormSet

from django_flightplan.forms import FlightPlanForm
from django_flightplan.models import (
    FlightAircraftIdentification,
    FlightAircraftTypeAndWake,
    FlightATC,
    FlightCrewAssignment,
    FlightDepartureFiling,
    FlightDestinationFiling,
    FlightFiledRoute,
    FlightFuel,
    FlightOtherInformation,
    FlightPerformance,
    FlightPlan,
    FlightRadioEquipment,
    FlightRulesAndType,
    FlightSupplementaryInformation,
    FlightWaypoint,
    FlightWeightBalance,
)
from django_flightplan.models.operational.children import (
    FlightAlternate,
    FlightApproval,
    FlightDocument,
    FlightEvent,
    FlightPermit,
)
from django_flightplan.models.operational.notam import FlightNOTAM
from django_flightplan.models.operational.weather import FlightWeather
from django_flightplan.models.registry import child_field_for_error


class FlightWaypointInline(admin.TabularInline):
    model = FlightWaypoint
    extra = 0
    ordering = ("sequence",)


class FlightAlternateInline(admin.TabularInline):
    model = FlightAlternate
    extra = 0


class FlightEventInline(admin.TabularInline):
    model = FlightEvent
    extra = 0


class FlightPermitInline(admin.TabularInline):
    model = FlightPermit
    extra = 0


class FlightDocumentInline(admin.TabularInline):
    model = FlightDocument
    extra = 0


class FlightApprovalInline(admin.TabularInline):
    model = FlightApproval
    extra = 0


class PlanInlineFormSet(BaseInlineFormSet):
    """Formset that FlightPlanAdmin can mark invalid because of the plan as a whole."""

    plan_is_invalid = False

    def is_valid(self) -> bool:
        return super().is_valid() and not self.plan_is_invalid


class OneToOneInline(admin.StackedInline):
    formset = PlanInlineFormSet
    can_delete = False
    extra = 0
    max_num = 1
    min_num = 0


class FlightAircraftIdentificationInline(OneToOneInline):
    model = FlightAircraftIdentification
    verbose_name = "ICAO Item 7 — Aircraft identification"


class FlightRulesAndTypeInline(OneToOneInline):
    model = FlightRulesAndType
    verbose_name = "ICAO Item 8 — Flight rules and type"


class FlightAircraftTypeAndWakeInline(OneToOneInline):
    model = FlightAircraftTypeAndWake
    verbose_name = "ICAO Item 9 — Aircraft type and wake"


class FlightRadioEquipmentInline(OneToOneInline):
    model = FlightRadioEquipment
    verbose_name = "ICAO Item 10 — Equipment"


class FlightDepartureFilingInline(OneToOneInline):
    model = FlightDepartureFiling
    verbose_name = "ICAO Item 13 — Departure"


class FlightFiledRouteInline(OneToOneInline):
    model = FlightFiledRoute
    verbose_name = "ICAO Item 15 — Route"


class FlightDestinationFilingInline(OneToOneInline):
    model = FlightDestinationFiling
    verbose_name = "ICAO Item 16 — Destination"


class FlightOtherInformationInline(OneToOneInline):
    model = FlightOtherInformation
    verbose_name = "ICAO Item 18 — Other information"


class FlightSupplementaryInformationInline(OneToOneInline):
    model = FlightSupplementaryInformation
    verbose_name = "ICAO Item 19 — Supplementary information"


class FlightCrewAssignmentInline(OneToOneInline):
    model = FlightCrewAssignment


class FlightFuelInline(OneToOneInline):
    model = FlightFuel


class FlightWeightBalanceInline(OneToOneInline):
    model = FlightWeightBalance


class FlightPerformanceInline(OneToOneInline):
    model = FlightPerformance


class FlightWeatherInline(OneToOneInline):
    model = FlightWeather


class FlightNOTAMInline(OneToOneInline):
    model = FlightNOTAM


class FlightATCInline(OneToOneInline):
    model = FlightATC


@admin.register(FlightPlan)
class FlightPlanAdmin(admin.ModelAdmin):
    form = FlightPlanForm
    inlines = [
        FlightAircraftIdentificationInline,
        FlightRulesAndTypeInline,
        FlightAircraftTypeAndWakeInline,
        FlightRadioEquipmentInline,
        FlightDepartureFilingInline,
        FlightFiledRouteInline,
        FlightDestinationFilingInline,
        FlightOtherInformationInline,
        FlightSupplementaryInformationInline,
        FlightCrewAssignmentInline,
        FlightFuelInline,
        FlightWeightBalanceInline,
        FlightPerformanceInline,
        FlightWeatherInline,
        FlightNOTAMInline,
        FlightATCInline,
        FlightWaypointInline,
        FlightAlternateInline,
        FlightEventInline,
        FlightPermitInline,
        FlightDocumentInline,
        FlightApprovalInline,
    ]
    readonly_fields = (
        "id",
        "flight_plan_number",
        "departure_airport",
        "destination_airport",
        "created_at",
        "updated_at",
        "filed_at",
        "completed_at",
    )
    list_display = (
        "flight_plan_number",
        "departure_airport",
        "destination_airport",
        "flight_date",
        "status",
    )
    list_filter = ("status", "flight_date")
    search_fields = (
        "flight_plan_number",
        "departure_airport",
        "destination_airport",
    )
    fieldsets = (
        (
            "Identification",
            {
                "fields": (
                    "id",
                    "flight_plan_number",
                    "version",
                    "status",
                    "flight_date",
                    "flight_number",
                    "operator",
                    "operator_icao_code",
                    "departure_airport",
                    "destination_airport",
                ),
            },
        ),
        (
            "Flight timing",
            {
                "fields": (
                    "estimated_arrival_time",
                    "estimated_on_block_time",
                    "actual_landing_time",
                    "actual_on_block_time",
                    "planned_block_time_minutes",
                    "taxi_out_minutes",
                    "taxi_in_minutes",
                ),
            },
        ),
        (
            "Monitoring and safety",
            {
                "fields": (
                    "risk_assessment",
                    "mel_items",
                    "cdl_items",
                    "technical_status",
                    "actual_route",
                    "actual_fuel_consumption",
                    "diversion_reason",
                ),
            },
        ),
        (
            "Extensions",
            {
                "fields": (
                    "route_information",
                    "alternate_information",
                    "navigation_information_extra",
                    "equipment_information",
                    "passenger_information",
                    "cargo_information",
                    "additional_information",
                    "dispatch_remarks",
                    "post_flight_remarks",
                ),
            },
        ),
        (
            "Audit",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                    "filed_at",
                    "completed_at",
                    "created_by",
                    "updated_by",
                ),
            },
        ),
    )

    # The plan's rules span its inlines, but Django validates the main form without
    # them. So the form skips those rules, and save_form(), which runs once the form is
    # valid and the inlines are bound, applies them to the plan as submitted.

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change=change, **kwargs)
        inlines = self.get_inline_instances(request, obj)
        form.defer_related_validation = any(isinstance(i, OneToOneInline) for i in inlines)
        return form

    def _create_formsets(self, request, obj, change):
        formsets, inlines = super()._create_formsets(request, obj, change)
        if request.method == "POST":
            obj._admin_formsets = formsets
            # Errors attached to an inline that is shown read-only would not be visible.
            obj._admin_editable_formsets = {
                formset.fk.remote_field.related_name: formset
                for formset, inline in zip(formsets, inlines, strict=True)
                if isinstance(inline, OneToOneInline)
                and (inline.has_change_permission(request, obj) or not formset.initial_forms)
            }
        return formsets, inlines

    def save_form(self, request, form, change):
        plan = super().save_form(request, form, change)
        # all_valid() also attaches the submitted objects to the plan.
        if form.defer_related_validation and all_valid(plan._admin_formsets):
            try:
                plan.clean()
            except ValidationError as exc:
                self._add_plan_errors(plan, form, exc.error_dict)
        return plan

    def _add_plan_errors(self, plan, form, errors) -> None:
        for key, messages in errors.items():
            related_name, attr = child_field_for_error(key) or (None, None)
            formset = plan._admin_editable_formsets.get(related_name)
            if formset is not None and formset.forms and attr in formset.forms[0].fields:
                formset.forms[0].add_error(attr, messages)
            else:
                form.add_error(None, ValidationError({key: messages}))
        # Django has already accepted the main form, so only a formset can stop the save.
        for formset in plan._admin_formsets:
            if isinstance(formset, PlanInlineFormSet):
                formset.plan_is_invalid = True
