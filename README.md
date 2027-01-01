# django-flightplan

Reusable Django application for storing and validating ICAO flight plans. ICAO filing items live on dedicated `IcaoItemModel` subclasses; operational data uses related one-to-one and child models (fuel, crew, alternates, revisions, and more).

## Installation

The package is not on PyPI yet. Install it from Git:

```bash
pip install "git+https://github.com/ialsina/django-flightplan.git"
```

Or from a checkout:

```bash
pip install -e ".[dev]"
```

Add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "django_flightplan.apps.FlightPlanConfig",
]
```

Run migrations:

```bash
python manage.py migrate flightplan
```

Upgrading from the monolithic `FlightPlan` table: apply `0002`–`0004` in order. `0003_migrate_data` copies legacy columns into related models before `0004` drops them. Back up the database first: once flight plans exist, `0004` cannot be reversed.

Legacy JSON items that do not fit the new models are kept rather than dropped:

- Values that are too long or not a valid date are left blank on the new row; the original item is in its `metadata`.
- Items that cannot become a row (events without a valid `occurred_at`, entries that are not objects) are stored in the plan's `additional_information["unmigrated_legacy_data"]`.

## Architecture

`FlightPlan` holds workflow identity (status, dates, audit) and denormalized `departure_airport` / `destination_airport` for fast admin lists. ICAO Doc 4444 items are modelled explicitly:

| Model | ICAO item |
|-------|-----------|
| `FlightAircraftIdentification` | 7 |
| `FlightRulesAndType` | 8 |
| `FlightAircraftTypeAndWake` | 9 |
| `FlightRadioEquipment` | 10 |
| `FlightDepartureFiling` | 13 |
| `FlightFiledRoute` | 15 |
| `FlightDestinationFiling` | 16 |
| `FlightOtherInformation` | 18 |
| `FlightSupplementaryInformation` | 19 |

Operational models include `FlightCrewAssignment`, `FlightFuel`, `FlightWeightBalance`, `FlightPerformance`, `FlightWeather`, `FlightNOTAM`, `FlightATC`, plus child rows: `FlightAlternate`, `FlightWaypoint`, `FlightPermit`, `FlightDocument`, `FlightApproval`, `FlightEvent`, and `FlightPlanRevision`.

## Quick start (canonical API)

```python
from django.utils import timezone

from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft, transition_status

flight = create_draft(
    flight_date="2026-11-15",
    departure_filing={
        "departure_airport": "EDDF",
        "eobt": timezone.now(),
    },
    filed_route={
        "cruising_speed": "N0450",
        "cruising_level": "F350",
        "route": "EDDF DCT NAPSA UL603 ...",
    },
    destination_filing={
        "destination_airport": "EDDH",
        "total_eet": "0100",
    },
    aircraft_identification_filing={"aircraft_identification": "DLH123"},
    rules_and_type_filing={"flight_rules": "I", "flight_type": "S"},
    aircraft_type_and_wake_filing={
        "aircraft_type": "A320",
        "wake_turbulence_category": "M",
    },
)

flight.radio_equipment_filing.equipment_com_nav = "SDFGRY"
flight.radio_equipment_filing.equipment_sur = "LB1"
flight.save()

transition_status(flight, FlightPlan.Status.READY)
```

### Deprecated flat access

Flat field names on `FlightPlan` (for example `flight.aircraft_identification`) still work temporarily and emit `DeprecationWarning`. New code should use related models (for example `flight.aircraft_identification_filing.aircraft_identification`). `create_draft()` still accepts flat kwargs with a deprecation warning for compatibility.

## Validation

By default, `FlightPlan.save()` calls `full_clean()` when `FLIGHTPLAN_VALIDATE_ON_SAVE` is `True` (the default). Child models run their own `clean()` methods; the parent aggregates errors using flat field names where deprecated accessors exist.

`QuerySet.update()`, `bulk_create()`, and raw SQL bypass model validation. Use `django_flightplan.services.validate_flight_plan()` and `transition_status()` for controlled status changes in application code.

`FlightPlan.clean()` also reports errors about related models. If you build your own form for `FlightPlan`, extend `django_flightplan.forms.FlightPlanForm` so that those errors are displayed; a plain `ModelForm` raises `ValueError` for them.

## Optional settings

| Setting | Default | Description |
|---------|---------|-------------|
| `FLIGHTPLAN_VALIDATE_ON_SAVE` | `True` | Run `full_clean()` on every `FlightPlan.save()`. |
| `FLIGHTPLAN_NUMBER_PREFIX` | `"FP"` | Prefix for auto-generated `flight_plan_number` values. |
| `FLIGHTPLAN_AUTO_CREATE_CHILDREN` | `True` | Create missing one-to-one child rows after save. |
| `FLIGHTPLAN_RECORD_REVISIONS` | `True` | Store a `FlightPlanRevision` snapshot when `version` increases. |

## Custom user models

`created_by` and `updated_by` use `settings.AUTH_USER_MODEL`. No change is required when using Django’s default user model.

## Example project

A minimal demo project lives under `src/example_project/`:

```bash
python src/example_project/manage.py migrate
python src/example_project/manage.py createsuperuser
python src/example_project/manage.py runserver
```

## Development

```bash
pip install -e ".[dev]"
pre-commit install
pytest
```

Tests use SQLite. To run them on PostgreSQL, as CI also does, install `psycopg[binary]` and set `TEST_POSTGRES_HOST` (see `tests/settings.py` for the other variables).

Run hooks on all files (optional):

```bash
pre-commit run --all-files
```

## Roadmap

- ICAO ATS FPL message parse/generate
- Optional Django REST framework integration
- Further normalization of operational JSON fields where reporting needs justify it

## License

MIT. See [LICENSE.txt](LICENSE.txt).
