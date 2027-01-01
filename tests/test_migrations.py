"""Upgrade from the monolithic FlightPlan table (0001) to the split models (0004)."""

import datetime

import pytest
from django.db import connections
from django.db.migrations.exceptions import IrreversibleError
from django.db.migrations.executor import MigrationExecutor

INITIAL = "0001_initial"
SPLIT = "0004_remove_flightplan_columns"
EOBT = datetime.datetime(2026, 11, 15, 10, 0, tzinfo=datetime.timezone.utc)

pytestmark = pytest.mark.django_db(transaction=True, databases=["default", "other"])


def migrate(alias, name):
    executor = MigrationExecutor(connections[alias])
    executor.migrate([("flightplan", name)])
    return MigrationExecutor(connections[alias]).loader.project_state([("flightplan", name)]).apps


@pytest.fixture
def alias(request):
    """Database alias rolled back to 0001, restored to the latest schema afterwards.

    Each use replays some 80 column removals and takes several seconds, so only one
    test also runs on the second database, via indirect parametrization.
    """
    alias = getattr(request, "param", "default")
    migrate(alias, INITIAL)
    yield alias
    executor = MigrationExecutor(connections[alias])
    executor.migrate(executor.loader.graph.leaf_nodes("flightplan"))


def upgrade(alias, **fields):
    """Create one legacy row, run the upgrade, and return (apps, plan)."""
    legacy_apps = (
        MigrationExecutor(connections[alias]).loader.project_state([("flightplan", INITIAL)]).apps
    )
    values = {
        "flight_plan_number": "FP-1",
        "flight_date": datetime.date(2026, 11, 15),
        "aircraft_identification": "DLH123",
        "flight_rules": "I",
        "flight_type": "S",
        "aircraft_type": "A320",
        "wake_turbulence_category": "M",
        "departure_airport": "EDDF",
        "eobt": EOBT,
        "cruising_speed": "N0450",
        "cruising_level": "F350",
        "route": "DCT",
        "destination_airport": "EDDH",
        "total_eet": "0100",
        **fields,
    }
    legacy_apps.get_model("flightplan", "FlightPlan").objects.using(alias).create(**values)
    apps = migrate(alias, SPLIT)
    return apps, apps.get_model("flightplan", "FlightPlan").objects.using(alias).get()


def rows(apps, alias, model):
    return apps.get_model("flightplan", model).objects.using(alias)


@pytest.mark.parametrize("alias", ["default", "other"], indirect=True)
def test_scalar_columns_are_copied(alias):
    apps, plan = upgrade(alias, block_fuel="5000.50", takeoff_alternate="EDDK")

    assert (plan.departure_airport, plan.destination_airport) == ("EDDF", "EDDH")
    assert plan.additional_information == {}
    ident = rows(apps, alias, "FlightAircraftIdentification").get()
    assert ident.flight_plan_id == plan.pk
    assert ident.aircraft_identification == "DLH123"
    departure = rows(apps, alias, "FlightDepartureFiling").get()
    assert (departure.departure_airport, departure.eobt) == ("EDDF", EOBT)
    assert str(rows(apps, alias, "FlightFuel").get().block_fuel) == "5000.50"
    alternate = rows(apps, alias, "FlightAlternate").get()
    assert (alternate.role, alternate.icao_code) == ("TAKEOFF", "EDDK")


def test_json_lists_become_rows(alias):
    apps, plan = upgrade(
        alias,
        approvals=[{"approval_type": "OPS", "approved_at": "2026-11-14T08:00:00Z"}],
        flight_permits=[{"country": "DE", "permit_type": "OVF"}],
        flight_documents=[{"title": "OFP", "url": "https://example.com/ofp.pdf"}],
        flight_events=[{"event_type": "PUSHBACK", "occurred_at": "2026-11-15T10:00:00Z"}],
    )

    approval = rows(apps, alias, "FlightApproval").get()
    assert approval.approval_type == "OPS"
    assert approval.approved_at == datetime.datetime(2026, 11, 14, 8, tzinfo=datetime.timezone.utc)
    assert rows(apps, alias, "FlightPermit").get().country == "DE"
    assert rows(apps, alias, "FlightDocument").get().title == "OFP"
    event = rows(apps, alias, "FlightEvent").get()
    assert (event.event_type, event.occurred_at) == ("PUSHBACK", EOBT)
    assert plan.additional_information == {}


def test_values_that_do_not_fit_are_blank_but_kept_in_metadata(alias):
    permit = {"country": "Germany", "permit_type": "OVF"}
    approval = {"approval_type": "OPS", "approved_at": "last Tuesday"}
    apps, _ = upgrade(alias, flight_permits=[permit], approvals=[approval])

    migrated = rows(apps, alias, "FlightPermit").get()
    assert (migrated.country, migrated.permit_type, migrated.metadata) == ("", "OVF", permit)
    migrated = rows(apps, alias, "FlightApproval").get()
    assert (migrated.approved_at, migrated.metadata) == (None, approval)


def test_unmappable_items_are_preserved_on_the_plan(alias):
    apps, plan = upgrade(
        alias,
        flight_documents=["https://example.com/ofp.pdf"],
        flight_events=[{"event_type": "NOTE"}, {"event_type": "X", "occurred_at": "soon"}],
        approvals="signed by J. Doe",
        additional_information={"existing": 1},
    )

    assert not rows(apps, alias, "FlightDocument").exists()
    assert not rows(apps, alias, "FlightEvent").exists()
    assert plan.additional_information == {
        "existing": 1,
        "unmigrated_legacy_data": {
            "flight_documents": ["https://example.com/ofp.pdf"],
            "flight_events": [{"event_type": "NOTE"}, {"event_type": "X", "occurred_at": "soon"}],
            "approvals": ["signed by J. Doe"],
        },
    }


def test_reversing_with_data_is_refused(alias):
    upgrade(alias)
    with pytest.raises(IrreversibleError, match="flight plans exist"):
        migrate(alias, INITIAL)
