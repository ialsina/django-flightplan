from django.contrib import admin

from django_flightplan.models import FlightPlan, FlightWaypoint


class FlightWaypointInline(admin.TabularInline):
    model = FlightWaypoint
    extra = 0
    ordering = ("sequence",)


@admin.register(FlightPlan)
class FlightPlanAdmin(admin.ModelAdmin):
    inlines = [FlightWaypointInline]
    readonly_fields = (
        "id",
        "flight_plan_number",
        "created_at",
        "updated_at",
        "filed_at",
        "completed_at",
    )
    list_display = (
        "aircraft_identification",
        "departure_airport",
        "destination_airport",
        "flight_date",
        "status",
    )
    list_filter = ("status", "flight_rules", "flight_date")
    search_fields = (
        "flight_plan_number",
        "aircraft_identification",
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
                ),
            },
        ),
        (
            "ICAO Item 7 — Aircraft identification",
            {"fields": ("aircraft_identification",)},
        ),
        (
            "ICAO Item 8 — Flight rules and type",
            {"fields": ("flight_rules", "flight_type")},
        ),
        (
            "ICAO Item 9 — Number and type of aircraft",
            {
                "fields": (
                    "number_of_aircraft",
                    "aircraft_type",
                    "wake_turbulence_category",
                    "aircraft_category",
                    "aircraft_registration",
                    "manufacturer",
                    "aircraft_model",
                    "aircraft_serial_number",
                ),
            },
        ),
        (
            "ICAO Item 10 — Equipment",
            {"fields": ("equipment_com_nav", "equipment_sur")},
        ),
        (
            "ICAO Item 13 — Departure",
            {
                "fields": (
                    "departure_airport",
                    "departure_airport_name",
                    "departure_city",
                    "departure_country",
                    "departure_runway",
                    "departure_sid",
                    "eobt",
                    "actual_off_block_time",
                    "actual_takeoff_time",
                ),
            },
        ),
        (
            "ICAO Item 15 — Route",
            {
                "fields": (
                    "cruising_speed",
                    "cruising_level",
                    "route",
                    "departure_transition",
                    "destination_star",
                    "destination_transition",
                    "navigation_method",
                ),
            },
        ),
        (
            "ICAO Item 16 — Destination and alternates",
            {
                "fields": (
                    "destination_airport",
                    "destination_airport_name",
                    "destination_city",
                    "destination_country",
                    "destination_runway",
                    "destination_approach",
                    "total_eet",
                    "destination_alternate_1",
                    "destination_alternate_2",
                    "takeoff_alternate",
                ),
            },
        ),
        (
            "ICAO Item 18 — Other information",
            {
                "fields": (
                    "special_handling",
                    "pbn",
                    "navigation_information",
                    "communication_information",
                    "surveillance_information",
                    "date_of_flight",
                    "selcal",
                    "aircraft_address",
                    "operator_remarks",
                ),
            },
        ),
        (
            "ICAO Item 19 — Supplementary information",
            {
                "fields": (
                    "fuel_endurance",
                    "persons_on_board",
                    "pilot_in_command",
                    "emergency_radio",
                    "survival_equipment",
                    "life_jackets",
                    "dinghies",
                    "aircraft_colour_markings",
                    "emergency_contact",
                ),
            },
        ),
        (
            "Flight crew",
            {
                "fields": (
                    "first_officer",
                    "additional_crew",
                    "cabin_crew_count",
                    "crew_information",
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
            "Fuel planning",
            {
                "fields": (
                    "fuel_unit",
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
                ),
            },
        ),
        (
            "Weight and balance",
            {
                "fields": (
                    "weight_unit",
                    "operating_empty_weight",
                    "payload_weight",
                    "zero_fuel_weight",
                    "takeoff_weight",
                    "landing_weight",
                    "maximum_takeoff_weight",
                    "maximum_landing_weight",
                    "maximum_zero_fuel_weight",
                    "centre_of_gravity",
                    "passenger_count",
                    "cargo_weight",
                    "baggage_weight",
                ),
            },
        ),
        (
            "Performance",
            {
                "fields": (
                    "takeoff_runway",
                    "landing_runway",
                    "takeoff_temperature",
                    "pressure_altitude",
                    "qnh",
                    "v1",
                    "vr",
                    "v2",
                    "vref",
                    "vapp",
                    "takeoff_performance",
                    "landing_performance",
                ),
            },
        ),
        (
            "Weather, NOTAMs, ATC",
            {
                "fields": (
                    "weather_information",
                    "notam_information",
                    "weather_briefing_time",
                    "atc_clearance_reference",
                    "atc_clearance_status",
                    "squawk_code",
                    "ctot",
                    "flight_permits",
                    "regulatory_information",
                ),
            },
        ),
        (
            "Safety and monitoring",
            {
                "fields": (
                    "risk_assessment",
                    "mel_items",
                    "cdl_items",
                    "technical_status",
                    "actual_route",
                    "actual_fuel_consumption",
                    "diversion_airport",
                    "diversion_reason",
                    "flight_events",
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
                    "flight_documents",
                    "approvals",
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
