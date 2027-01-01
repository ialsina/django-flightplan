import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.forms import modelform_factory
from django.urls import reverse

from django_flightplan.forms import FlightPlanForm
from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft

pytestmark = pytest.mark.django_db

ADD_URL = "/admin/flightplan/flightplan/add/"
REQUIRED_ITEMS = {
    "aircraft_identification_filing": {"aircraft_identification": "DLH123"},
    "rules_and_type_filing": {"flight_rules": "I", "flight_type": "S"},
    "aircraft_type_and_wake_filing": {
        "number_of_aircraft": "1",
        "aircraft_type": "A320",
        "wake_turbulence_category": "M",
        "aircraft_category": "FIXED_WING",
    },
    "radio_equipment_filing": {"equipment_com_nav": "SDFGRY", "equipment_sur": "LB1"},
    "departure_filing": {
        "departure_airport": "EDDF",
        "eobt_0": "2026-11-15",
        "eobt_1": "10:00:00",
    },
    "filed_route": {"cruising_speed": "N0450", "cruising_level": "F350", "route": "DCT"},
    "destination_filing": {"destination_airport": "EDDH", "total_eet": "0100"},
}


def change_url(flight):
    return reverse("admin:flightplan_flightplan_change", args=[flight.pk])


def form_data(response):
    """The data a browser would submit for the rendered page."""
    formsets = [inline.formset for inline in response.context["inline_admin_formsets"]]
    forms = [response.context["adminform"].form]
    for formset in formsets:
        forms += [formset.management_form, *formset.forms]
    data = {}
    for form in forms:
        for bound in form:
            value = bound.value()
            if hasattr(bound.field, "fields"):  # split date and time
                parts = bound.field.widget.decompress(value)
                data |= {f"{bound.html_name}_{i}": part or "" for i, part in enumerate(parts)}
            else:
                data[bound.html_name] = "" if value is None else value
    return data


def fill(data, items):
    for prefix, values in items.items():
        data[f"{prefix}-TOTAL_FORMS"] = 1
        data |= {f"{prefix}-0-{name}": value for name, value in values.items()}
    return data


def inline_errors(response, prefix):
    for inline in response.context["inline_admin_formsets"]:
        if inline.formset.prefix == prefix:
            return inline.formset.errors
    raise AssertionError(f"no inline {prefix}")


def test_incomplete_plan_shows_errors_next_to_the_missing_fields(admin_client):
    flight = create_draft(flight_date="2026-11-15")
    data = form_data(admin_client.get(change_url(flight))) | {"status": "READY"}
    response = admin_client.post(change_url(flight), data)

    assert response.status_code == 200
    required = ["This field is required before filing."]
    assert inline_errors(response, "aircraft_identification_filing") == [
        {"aircraft_identification": required}
    ]
    assert inline_errors(response, "departure_filing") == [
        {"departure_airport": required, "eobt": required}
    ]
    assert FlightPlan.objects.get(pk=flight.pk).status == "DRAFT"


def test_items_and_status_can_be_submitted_together(admin_client):
    flight = create_draft(flight_date="2026-11-15")
    data = fill(form_data(admin_client.get(change_url(flight))), REQUIRED_ITEMS)
    response = admin_client.post(change_url(flight), data | {"status": "READY"})

    assert response.status_code == 302
    flight = FlightPlan.objects.get(pk=flight.pk)
    assert (flight.status, flight.departure_airport) == ("READY", "EDDF")
    assert flight.filed_route.cruising_level == "F350"


def test_removing_a_required_item_from_a_ready_plan_is_refused(admin_client):
    flight = create_draft(flight_date="2026-11-15")
    data = fill(form_data(admin_client.get(change_url(flight))), REQUIRED_ITEMS)
    admin_client.post(change_url(flight), data | {"status": "READY"})

    data = form_data(admin_client.get(change_url(flight))) | {"filed_route-0-route": ""}
    response = admin_client.post(change_url(flight), data)
    assert response.status_code == 200
    assert "route" in inline_errors(response, "filed_route")[0]
    assert FlightPlan.objects.get(pk=flight.pk).filed_route.route == "DCT"


def test_plan_field_is_checked_against_submitted_inline(admin_client):
    flight = create_draft(flight_date="2026-11-15")
    data = fill(form_data(admin_client.get(change_url(flight))), REQUIRED_ITEMS)
    data |= {"estimated_arrival_time_0": "2026-11-15", "estimated_arrival_time_1": "09:00:00"}
    response = admin_client.post(change_url(flight), data)

    assert response.status_code == 200
    errors = response.context["adminform"].form.errors
    assert errors == {"estimated_arrival_time": ["Estimated arrival must be after EOBT."]}


def test_add_page_accepts_icao_items(admin_client):
    data = fill(form_data(admin_client.get(ADD_URL)), REQUIRED_ITEMS)
    response = admin_client.post(ADD_URL, data | {"flight_date": "2026-11-15", "status": "READY"})

    assert response.status_code == 302
    flight = FlightPlan.objects.get()
    assert (flight.status, flight.departure_airport) == ("READY", "EDDF")
    assert flight.destination_filing.total_eet == "0100"
    assert flight.fuel.pk


def test_add_page_reports_items_that_were_not_added(admin_client):
    data = form_data(admin_client.get(ADD_URL)) | {"flight_date": "2026-11-15", "status": "READY"}
    response = admin_client.post(ADD_URL, data)

    assert response.status_code == 200
    assert (
        "ICAO Item 15 — Route, route: This field is required before filing."
        in response.context["adminform"].form.non_field_errors()
    )
    assert not FlightPlan.objects.exists()


@pytest.mark.parametrize("child_access", ["none", "view"])
def test_user_who_cannot_edit_inlines_gets_general_errors(client, child_access):
    user = get_user_model().objects.create_user("clerk", is_staff=True)
    permissions = Permission.objects.filter(content_type__app_label="flightplan")
    user.user_permissions.add(permissions.get(codename="change_flightplan"))
    if child_access == "view":
        user.user_permissions.add(*permissions.filter(codename__startswith="view_"))
    client.force_login(user)
    flight = create_draft(flight_date="2026-11-15")
    data = form_data(client.get(change_url(flight))) | {"status": "READY"}
    response = client.post(change_url(flight), data)

    assert response.status_code == 200
    errors = response.context["adminform"].form.non_field_errors()
    assert any("Route, route: This field is required" in error for error in errors)
    assert FlightPlan.objects.get(pk=flight.pk).status == "DRAFT"


def test_version_can_be_raised(admin_client, admin_user):
    flight = create_draft(flight_date="2026-11-15", created_by=admin_user, fuel={"trip_fuel": 100})
    data = form_data(admin_client.get(change_url(flight))) | {"version": 2}
    assert admin_client.post(change_url(flight), data).status_code == 302
    assert flight.revisions.get().revision_number == 2


def test_form_outside_the_admin_reports_related_errors():
    flight = create_draft(flight_date="2026-11-15")
    form_class = modelform_factory(FlightPlan, form=FlightPlanForm, fields=["status"])
    form = form_class({"status": "READY"}, instance=flight)

    assert not form.is_valid()
    assert (
        "ICAO Item 7 — Aircraft identification, aircraft identification: "
        "This field is required before filing." in form.non_field_errors()
    )
