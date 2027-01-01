# Data migration from monolithic FlightPlan columns to related models

from types import SimpleNamespace

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import migrations, models
from django.utils import timezone

UNMIGRATED_KEY = "unmigrated_legacy_data"


def _as_list(value):
    """Legacy list columns were free-form JSON, so tolerate a bare value."""
    if not value:
        return []
    return value if isinstance(value, list) else [value]


def _text(item, key, max_length, default=""):
    """Return item[key] if it fits the new column; the full item is kept in metadata."""
    value = item.get(key)
    if value is None or value == "":
        return default
    value = str(value)
    return value if len(value) <= max_length else default


def _datetime(value):
    """Parse a legacy JSON timestamp, or return None if it is missing or invalid."""
    if not isinstance(value, str):
        return None
    try:
        parsed = models.DateTimeField().to_python(value)
    except ValidationError:
        return None
    if parsed is not None and settings.USE_TZ and timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_default_timezone())
    return parsed


def forwards(apps, schema_editor):
    db = schema_editor.connection.alias
    FlightPlan = apps.get_model("flightplan", "FlightPlan")
    FlightAircraftIdentification = apps.get_model(
        "flightplan", "FlightAircraftIdentification"
    )
    FlightRulesAndType = apps.get_model("flightplan", "FlightRulesAndType")
    FlightAircraftTypeAndWake = apps.get_model("flightplan", "FlightAircraftTypeAndWake")
    FlightRadioEquipment = apps.get_model("flightplan", "FlightRadioEquipment")
    FlightDepartureFiling = apps.get_model("flightplan", "FlightDepartureFiling")
    FlightFiledRoute = apps.get_model("flightplan", "FlightFiledRoute")
    FlightDestinationFiling = apps.get_model("flightplan", "FlightDestinationFiling")
    FlightOtherInformation = apps.get_model("flightplan", "FlightOtherInformation")
    FlightSupplementaryInformation = apps.get_model(
        "flightplan", "FlightSupplementaryInformation"
    )
    FlightCrewAssignment = apps.get_model("flightplan", "FlightCrewAssignment")
    FlightFuel = apps.get_model("flightplan", "FlightFuel")
    FlightWeightBalance = apps.get_model("flightplan", "FlightWeightBalance")
    FlightPerformance = apps.get_model("flightplan", "FlightPerformance")
    FlightWeather = apps.get_model("flightplan", "FlightWeather")
    FlightNOTAM = apps.get_model("flightplan", "FlightNOTAM")
    FlightATC = apps.get_model("flightplan", "FlightATC")
    FlightAlternate = apps.get_model("flightplan", "FlightAlternate")
    FlightPermit = apps.get_model("flightplan", "FlightPermit")
    FlightDocument = apps.get_model("flightplan", "FlightDocument")
    FlightApproval = apps.get_model("flightplan", "FlightApproval")
    FlightEvent = apps.get_model("flightplan", "FlightEvent")

    alternate_map = (
        ("destination_alternate_1", "DESTINATION_1"),
        ("destination_alternate_2", "DESTINATION_2"),
        ("takeoff_alternate", "TAKEOFF"),
        ("diversion_airport", "DIVERSION"),
    )

    # Read plain values, not model instances: in this state the reverse relation
    # FlightApproval.flight_plan (related_name="approvals") shadows the legacy
    # FlightPlan.approvals column, so instantiating a FlightPlan raises TypeError.
    for row in FlightPlan.objects.using(db).values().iterator():
        fp = SimpleNamespace(pk=row["id"], **row)
        unmigrated = {}
        dep_icao = getattr(fp, "departure_airport", "") or ""
        dest_icao = getattr(fp, "destination_airport", "") or ""

        FlightAircraftIdentification.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={"aircraft_identification": getattr(fp, "aircraft_identification", "") or ""},
        )
        FlightRulesAndType.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "flight_rules": getattr(fp, "flight_rules", "") or "",
                "flight_type": getattr(fp, "flight_type", "") or "",
            },
        )
        FlightAircraftTypeAndWake.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "number_of_aircraft": getattr(fp, "number_of_aircraft", 1) or 1,
                "aircraft_type": getattr(fp, "aircraft_type", "") or "",
                "wake_turbulence_category": getattr(fp, "wake_turbulence_category", "") or "",
                "aircraft_category": getattr(fp, "aircraft_category", "FIXED_WING") or "FIXED_WING",
                "aircraft_registration": getattr(fp, "aircraft_registration", "") or "",
                "manufacturer": getattr(fp, "manufacturer", "") or "",
                "aircraft_model": getattr(fp, "aircraft_model", "") or "",
                "aircraft_serial_number": getattr(fp, "aircraft_serial_number", "") or "",
            },
        )
        FlightRadioEquipment.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "equipment_com_nav": getattr(fp, "equipment_com_nav", "") or "",
                "equipment_sur": getattr(fp, "equipment_sur", "") or "",
            },
        )
        FlightDepartureFiling.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "departure_airport": dep_icao,
                "departure_airport_name": getattr(fp, "departure_airport_name", "") or "",
                "departure_city": getattr(fp, "departure_city", "") or "",
                "departure_country": getattr(fp, "departure_country", "") or "",
                "departure_runway": getattr(fp, "departure_runway", "") or "",
                "departure_sid": getattr(fp, "departure_sid", "") or "",
                "eobt": getattr(fp, "eobt", None),
                "actual_off_block_time": getattr(fp, "actual_off_block_time", None),
                "actual_takeoff_time": getattr(fp, "actual_takeoff_time", None),
            },
        )
        FlightFiledRoute.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "cruising_speed": getattr(fp, "cruising_speed", "") or "",
                "cruising_level": getattr(fp, "cruising_level", "") or "",
                "route": getattr(fp, "route", "") or "",
                "departure_transition": getattr(fp, "departure_transition", "") or "",
                "destination_star": getattr(fp, "destination_star", "") or "",
                "destination_transition": getattr(fp, "destination_transition", "") or "",
                "navigation_method": getattr(fp, "navigation_method", "") or "",
            },
        )
        FlightDestinationFiling.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "destination_airport": dest_icao,
                "destination_airport_name": getattr(fp, "destination_airport_name", "") or "",
                "destination_city": getattr(fp, "destination_city", "") or "",
                "destination_country": getattr(fp, "destination_country", "") or "",
                "destination_runway": getattr(fp, "destination_runway", "") or "",
                "destination_approach": getattr(fp, "destination_approach", "") or "",
                "total_eet": getattr(fp, "total_eet", "") or "",
            },
        )
        FlightOtherInformation.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "special_handling": getattr(fp, "special_handling", "") or "",
                "pbn": getattr(fp, "pbn", "") or "",
                "navigation_information": getattr(fp, "navigation_information", "") or "",
                "communication_information": getattr(fp, "communication_information", "") or "",
                "surveillance_information": getattr(fp, "surveillance_information", "") or "",
                "date_of_flight": getattr(fp, "date_of_flight", None),
                "selcal": getattr(fp, "selcal", "") or "",
                "aircraft_address": getattr(fp, "aircraft_address", "") or "",
                "operator_remarks": getattr(fp, "operator_remarks", "") or "",
            },
        )
        FlightSupplementaryInformation.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "fuel_endurance": getattr(fp, "fuel_endurance", "") or "",
                "persons_on_board": getattr(fp, "persons_on_board", None),
                "emergency_radio": getattr(fp, "emergency_radio", {}) or {},
                "survival_equipment": getattr(fp, "survival_equipment", {}) or {},
                "life_jackets": getattr(fp, "life_jackets", {}) or {},
                "dinghies": getattr(fp, "dinghies", {}) or {},
                "aircraft_colour_markings": getattr(fp, "aircraft_colour_markings", "") or "",
                "emergency_contact": getattr(fp, "emergency_contact", "") or "",
            },
        )
        FlightCrewAssignment.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "pilot_in_command": getattr(fp, "pilot_in_command", "") or "",
                "first_officer": getattr(fp, "first_officer", "") or "",
                "additional_crew": getattr(fp, "additional_crew", []) or [],
                "cabin_crew_count": getattr(fp, "cabin_crew_count", None),
                "crew_information": getattr(fp, "crew_information", {}) or {},
            },
        )
        FlightFuel.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "fuel_unit": getattr(fp, "fuel_unit", "KG") or "KG",
                "taxi_fuel": getattr(fp, "taxi_fuel", None),
                "trip_fuel": getattr(fp, "trip_fuel", None),
                "contingency_fuel": getattr(fp, "contingency_fuel", None),
                "alternate_fuel": getattr(fp, "alternate_fuel", None),
                "final_reserve_fuel": getattr(fp, "final_reserve_fuel", None),
                "additional_fuel": getattr(fp, "additional_fuel", None),
                "extra_fuel": getattr(fp, "extra_fuel", None),
                "block_fuel": getattr(fp, "block_fuel", None),
                "takeoff_fuel": getattr(fp, "takeoff_fuel", None),
                "planned_landing_fuel": getattr(fp, "planned_landing_fuel", None),
                "actual_landing_fuel": getattr(fp, "actual_landing_fuel", None),
            },
        )
        FlightWeightBalance.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "weight_unit": getattr(fp, "weight_unit", "KG") or "KG",
                "operating_empty_weight": getattr(fp, "operating_empty_weight", None),
                "payload_weight": getattr(fp, "payload_weight", None),
                "zero_fuel_weight": getattr(fp, "zero_fuel_weight", None),
                "takeoff_weight": getattr(fp, "takeoff_weight", None),
                "landing_weight": getattr(fp, "landing_weight", None),
                "maximum_takeoff_weight": getattr(fp, "maximum_takeoff_weight", None),
                "maximum_landing_weight": getattr(fp, "maximum_landing_weight", None),
                "maximum_zero_fuel_weight": getattr(fp, "maximum_zero_fuel_weight", None),
                "centre_of_gravity": getattr(fp, "centre_of_gravity", None),
                "passenger_count": getattr(fp, "passenger_count", None),
                "cargo_weight": getattr(fp, "cargo_weight", None),
                "baggage_weight": getattr(fp, "baggage_weight", None),
            },
        )
        FlightPerformance.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "takeoff_runway": getattr(fp, "takeoff_runway", "") or "",
                "landing_runway": getattr(fp, "landing_runway", "") or "",
                "takeoff_temperature": getattr(fp, "takeoff_temperature", None),
                "pressure_altitude": getattr(fp, "pressure_altitude", None),
                "qnh": getattr(fp, "qnh", None),
                "v1": getattr(fp, "v1", None),
                "vr": getattr(fp, "vr", None),
                "v2": getattr(fp, "v2", None),
                "vref": getattr(fp, "vref", None),
                "vapp": getattr(fp, "vapp", None),
                "takeoff_performance": getattr(fp, "takeoff_performance", {}) or {},
                "landing_performance": getattr(fp, "landing_performance", {}) or {},
            },
        )
        FlightWeather.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "weather_information": getattr(fp, "weather_information", {}) or {},
                "weather_briefing_time": getattr(fp, "weather_briefing_time", None),
            },
        )
        FlightNOTAM.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={"notam_information": getattr(fp, "notam_information", {}) or {}},
        )
        FlightATC.objects.using(db).update_or_create(
            flight_plan_id=fp.pk,
            defaults={
                "atc_clearance_reference": getattr(fp, "atc_clearance_reference", "") or "",
                "atc_clearance_status": getattr(fp, "atc_clearance_status", "") or "",
                "squawk_code": getattr(fp, "squawk_code", "") or "",
                "ctot": getattr(fp, "ctot", None),
                "regulatory_information": getattr(fp, "regulatory_information", {}) or {},
            },
        )

        for attr, role in alternate_map:
            code = getattr(fp, attr, "") or ""
            if code:
                FlightAlternate.objects.using(db).update_or_create(
                    flight_plan_id=fp.pk,
                    role=role,
                    defaults={"icao_code": code},
                )

        for item in _as_list(fp.flight_permits):
            if not isinstance(item, dict):
                unmigrated.setdefault("flight_permits", []).append(item)
                continue
            FlightPermit.objects.using(db).create(
                flight_plan_id=fp.pk,
                country=_text(item, "country", 3),
                permit_type=_text(item, "permit_type", 50),
                reference=_text(item, "reference", 100),
                metadata=item,
            )

        for item in _as_list(fp.flight_documents):
            if not isinstance(item, dict):
                unmigrated.setdefault("flight_documents", []).append(item)
                continue
            FlightDocument.objects.using(db).create(
                flight_plan_id=fp.pk,
                document_type=_text(item, "document_type", 50),
                title=_text(item, "title", 200),
                url=_text(item, "url", 200),
                metadata=item,
            )

        for item in _as_list(fp.approvals):
            if not isinstance(item, dict):
                unmigrated.setdefault("approvals", []).append(item)
                continue
            FlightApproval.objects.using(db).create(
                flight_plan_id=fp.pk,
                approval_type=_text(item, "approval_type", 50),
                status=_text(item, "status", 30),
                approved_by=_text(item, "approved_by", 150),
                approved_at=_datetime(item.get("approved_at")),
                metadata=item,
            )

        for item in _as_list(fp.flight_events):
            occurred_at = _datetime(item.get("occurred_at")) if isinstance(item, dict) else None
            if occurred_at is None:  # required column, and a date must not be invented
                unmigrated.setdefault("flight_events", []).append(item)
                continue
            FlightEvent.objects.using(db).create(
                flight_plan_id=fp.pk,
                occurred_at=occurred_at,
                event_type=_text(item, "event_type", 50, default="UNKNOWN"),
                payload=item,
            )

        if unmigrated:
            # 0004 drops the source columns, so keep what has no place in the new models.
            info = fp.additional_information or {}
            if not isinstance(info, dict):
                info = {"previous_value": info}
            FlightPlan.objects.using(db).filter(pk=fp.pk).update(
                additional_information={**info, UNMIGRATED_KEY: unmigrated}
            )


def backwards(apps, schema_editor):
    """Nothing to undo: forwards() only copies, and the legacy columns still exist here."""


class Migration(migrations.Migration):
    dependencies = [
        ("flightplan", "0002_split_models"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
