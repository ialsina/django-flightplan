"""Registry of one-to-one child models and deprecated flat field mappings."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.db import models

# (related_name on FlightPlan, model label for app registry)
ONE_TO_ONE_RELATED_NAMES: tuple[str, ...] = (
    "aircraft_identification_filing",
    "rules_and_type_filing",
    "aircraft_type_and_wake_filing",
    "radio_equipment_filing",
    "departure_filing",
    "filed_route",
    "destination_filing",
    "other_information_filing",
    "supplementary_information_filing",
    "crew_assignment",
    "fuel",
    "weight_balance",
    "performance",
    "weather",
    "notam",
    "atc",
)

# flat_field_name -> (related_name, attribute on child model)
DEPRECATED_FLAT_FIELDS: dict[str, tuple[str, str]] = {
    # Item 7
    "aircraft_identification": ("aircraft_identification_filing", "aircraft_identification"),
    # Item 8
    "flight_rules": ("rules_and_type_filing", "flight_rules"),
    "flight_type": ("rules_and_type_filing", "flight_type"),
    # Item 9
    "number_of_aircraft": ("aircraft_type_and_wake_filing", "number_of_aircraft"),
    "aircraft_type": ("aircraft_type_and_wake_filing", "aircraft_type"),
    "wake_turbulence_category": ("aircraft_type_and_wake_filing", "wake_turbulence_category"),
    "aircraft_category": ("aircraft_type_and_wake_filing", "aircraft_category"),
    "aircraft_registration": ("aircraft_type_and_wake_filing", "aircraft_registration"),
    "manufacturer": ("aircraft_type_and_wake_filing", "manufacturer"),
    "aircraft_model": ("aircraft_type_and_wake_filing", "aircraft_model"),
    "aircraft_serial_number": ("aircraft_type_and_wake_filing", "aircraft_serial_number"),
    # Item 10
    "equipment_com_nav": ("radio_equipment_filing", "equipment_com_nav"),
    "equipment_sur": ("radio_equipment_filing", "equipment_sur"),
    # Item 13
    "departure_airport_name": ("departure_filing", "departure_airport_name"),
    "departure_city": ("departure_filing", "departure_city"),
    "departure_country": ("departure_filing", "departure_country"),
    "departure_runway": ("departure_filing", "departure_runway"),
    "departure_sid": ("departure_filing", "departure_sid"),
    "eobt": ("departure_filing", "eobt"),
    "actual_off_block_time": ("departure_filing", "actual_off_block_time"),
    "actual_takeoff_time": ("departure_filing", "actual_takeoff_time"),
    # Item 15
    "cruising_speed": ("filed_route", "cruising_speed"),
    "cruising_level": ("filed_route", "cruising_level"),
    "route": ("filed_route", "route"),
    "departure_transition": ("filed_route", "departure_transition"),
    "destination_star": ("filed_route", "destination_star"),
    "destination_transition": ("filed_route", "destination_transition"),
    "navigation_method": ("filed_route", "navigation_method"),
    # Item 16
    "destination_airport_name": ("destination_filing", "destination_airport_name"),
    "destination_city": ("destination_filing", "destination_city"),
    "destination_country": ("destination_filing", "destination_country"),
    "destination_runway": ("destination_filing", "destination_runway"),
    "destination_approach": ("destination_filing", "destination_approach"),
    "total_eet": ("destination_filing", "total_eet"),
    # Item 18
    "special_handling": ("other_information_filing", "special_handling"),
    "pbn": ("other_information_filing", "pbn"),
    "navigation_information": ("other_information_filing", "navigation_information"),
    "communication_information": ("other_information_filing", "communication_information"),
    "surveillance_information": ("other_information_filing", "surveillance_information"),
    "date_of_flight": ("other_information_filing", "date_of_flight"),
    "selcal": ("other_information_filing", "selcal"),
    "aircraft_address": ("other_information_filing", "aircraft_address"),
    "operator_remarks": ("other_information_filing", "operator_remarks"),
    # Item 19
    "fuel_endurance": ("supplementary_information_filing", "fuel_endurance"),
    "persons_on_board": ("supplementary_information_filing", "persons_on_board"),
    "emergency_radio": ("supplementary_information_filing", "emergency_radio"),
    "survival_equipment": ("supplementary_information_filing", "survival_equipment"),
    "life_jackets": ("supplementary_information_filing", "life_jackets"),
    "dinghies": ("supplementary_information_filing", "dinghies"),
    "aircraft_colour_markings": ("supplementary_information_filing", "aircraft_colour_markings"),
    "emergency_contact": ("supplementary_information_filing", "emergency_contact"),
    # Crew
    "pilot_in_command": ("crew_assignment", "pilot_in_command"),
    "first_officer": ("crew_assignment", "first_officer"),
    "additional_crew": ("crew_assignment", "additional_crew"),
    "cabin_crew_count": ("crew_assignment", "cabin_crew_count"),
    "crew_information": ("crew_assignment", "crew_information"),
    # Fuel
    "fuel_unit": ("fuel", "fuel_unit"),
    "taxi_fuel": ("fuel", "taxi_fuel"),
    "trip_fuel": ("fuel", "trip_fuel"),
    "contingency_fuel": ("fuel", "contingency_fuel"),
    "alternate_fuel": ("fuel", "alternate_fuel"),
    "final_reserve_fuel": ("fuel", "final_reserve_fuel"),
    "additional_fuel": ("fuel", "additional_fuel"),
    "extra_fuel": ("fuel", "extra_fuel"),
    "block_fuel": ("fuel", "block_fuel"),
    "takeoff_fuel": ("fuel", "takeoff_fuel"),
    "planned_landing_fuel": ("fuel", "planned_landing_fuel"),
    "actual_landing_fuel": ("fuel", "actual_landing_fuel"),
    # Weight
    "weight_unit": ("weight_balance", "weight_unit"),
    "operating_empty_weight": ("weight_balance", "operating_empty_weight"),
    "payload_weight": ("weight_balance", "payload_weight"),
    "zero_fuel_weight": ("weight_balance", "zero_fuel_weight"),
    "takeoff_weight": ("weight_balance", "takeoff_weight"),
    "landing_weight": ("weight_balance", "landing_weight"),
    "maximum_takeoff_weight": ("weight_balance", "maximum_takeoff_weight"),
    "maximum_landing_weight": ("weight_balance", "maximum_landing_weight"),
    "maximum_zero_fuel_weight": ("weight_balance", "maximum_zero_fuel_weight"),
    "centre_of_gravity": ("weight_balance", "centre_of_gravity"),
    "passenger_count": ("weight_balance", "passenger_count"),
    "cargo_weight": ("weight_balance", "cargo_weight"),
    "baggage_weight": ("weight_balance", "baggage_weight"),
    # Performance
    "takeoff_runway": ("performance", "takeoff_runway"),
    "landing_runway": ("performance", "landing_runway"),
    "takeoff_temperature": ("performance", "takeoff_temperature"),
    "pressure_altitude": ("performance", "pressure_altitude"),
    "qnh": ("performance", "qnh"),
    "v1": ("performance", "v1"),
    "vr": ("performance", "vr"),
    "v2": ("performance", "v2"),
    "vref": ("performance", "vref"),
    "vapp": ("performance", "vapp"),
    "takeoff_performance": ("performance", "takeoff_performance"),
    "landing_performance": ("performance", "landing_performance"),
    # Weather / NOTAM / ATC
    "weather_information": ("weather", "weather_information"),
    "weather_briefing_time": ("weather", "weather_briefing_time"),
    "notam_information": ("notam", "notam_information"),
    "atc_clearance_reference": ("atc", "atc_clearance_reference"),
    "atc_clearance_status": ("atc", "atc_clearance_status"),
    "squawk_code": ("atc", "squawk_code"),
    "ctot": ("atc", "ctot"),
    "regulatory_information": ("atc", "regulatory_information"),
}


# Includes denormalized airport codes (not exposed as deprecated FlightPlan properties).
FLAT_KWARGS_TO_CHILD: dict[str, tuple[str, str]] = {
    **DEPRECATED_FLAT_FIELDS,
    "departure_airport": ("departure_filing", "departure_airport"),
    "destination_airport": ("destination_filing", "destination_airport"),
}

RELATED_TO_MODEL: dict[str, str] = {
    "aircraft_identification_filing": "flightplan.FlightAircraftIdentification",
    "rules_and_type_filing": "flightplan.FlightRulesAndType",
    "aircraft_type_and_wake_filing": "flightplan.FlightAircraftTypeAndWake",
    "radio_equipment_filing": "flightplan.FlightRadioEquipment",
    "departure_filing": "flightplan.FlightDepartureFiling",
    "filed_route": "flightplan.FlightFiledRoute",
    "destination_filing": "flightplan.FlightDestinationFiling",
    "other_information_filing": "flightplan.FlightOtherInformation",
    "supplementary_information_filing": "flightplan.FlightSupplementaryInformation",
    "crew_assignment": "flightplan.FlightCrewAssignment",
    "fuel": "flightplan.FlightFuel",
    "weight_balance": "flightplan.FlightWeightBalance",
    "performance": "flightplan.FlightPerformance",
    "weather": "flightplan.FlightWeather",
    "notam": "flightplan.FlightNOTAM",
    "atc": "flightplan.FlightATC",
}


def child_field_for_error(key: str) -> tuple[str, str] | None:
    """Map an error key raised by FlightPlan.clean() to (related_name, field)."""
    if key in FLAT_KWARGS_TO_CHILD:
        return FLAT_KWARGS_TO_CHILD[key]
    related_name, separator, attr = key.partition("__")
    return (related_name, attr) if separator and related_name in RELATED_TO_MODEL else None


def get_one_to_one_model_classes() -> list[type[models.Model]]:
    from django.apps import apps

    labels = [
        "flightplan.FlightAircraftIdentification",
        "flightplan.FlightRulesAndType",
        "flightplan.FlightAircraftTypeAndWake",
        "flightplan.FlightRadioEquipment",
        "flightplan.FlightDepartureFiling",
        "flightplan.FlightFiledRoute",
        "flightplan.FlightDestinationFiling",
        "flightplan.FlightOtherInformation",
        "flightplan.FlightSupplementaryInformation",
        "flightplan.FlightCrewAssignment",
        "flightplan.FlightFuel",
        "flightplan.FlightWeightBalance",
        "flightplan.FlightPerformance",
        "flightplan.FlightWeather",
        "flightplan.FlightNOTAM",
        "flightplan.FlightATC",
    ]
    return [apps.get_model(label) for label in labels]
