from django.contrib import admin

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


class OneToOneInline(admin.StackedInline):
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
