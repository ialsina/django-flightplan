# django-icao-flightplan

Reusable Django application for storing and validating ICAO flight plans, including operational extensions (fuel, weight and balance, crew, monitoring) and structured route waypoints.

## Installation

```bash
pip install django-icao-flightplan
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
python manage.py migrate django_flightplan
```

## Custom user models

`created_by` and `updated_by` use `settings.AUTH_USER_MODEL`. No change is required when using Django’s default user model.

## Quick start

```python
from django.utils import timezone

from django_flightplan.models import FlightPlan
from django_flightplan.services import create_draft, transition_status

flight = create_draft(
    flight_date="2026-11-15",
    aircraft_identification="DLH123",
    flight_rules="I",
    flight_type="S",
    aircraft_type="A320",
    wake_turbulence_category="M",
    departure_airport="EDDF",
    eobt=timezone.now(),
    cruising_speed="N0450",
    cruising_level="F350",
    route="EDDF DCT NAPSA UL603 ...",
    destination_airport="EDDH",
    total_eet="0100",
)

flight.equipment_com_nav = "SDFGRY"
flight.equipment_sur = "LB1"
flight.save()

transition_status(flight, FlightPlan.Status.READY)
```

Draft plans skip filing-required fields in `clean()`. Non-draft statuses enforce ICAO filing requirements.

## Validation

By default, `FlightPlan.save()` calls `full_clean()` when `FLIGHTPLAN_VALIDATE_ON_SAVE` is `True` (the default).

`QuerySet.update()`, `bulk_create()`, and raw SQL bypass model validation. Use `django_flightplan.services.validate_flight_plan()` and `transition_status()` for controlled status changes in application code.

## Optional settings

| Setting | Default | Description |
|---------|---------|-------------|
| `FLIGHTPLAN_VALIDATE_ON_SAVE` | `True` | Run `full_clean()` on every `FlightPlan.save()`. |
| `FLIGHTPLAN_NUMBER_PREFIX` | `"FP"` | Prefix for auto-generated `flight_plan_number` values. |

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

Run hooks on all files (optional):

```bash
pre-commit run --all-files
```

## Roadmap

- ICAO ATS FPL message parse/generate
- Optional Django REST framework integration
- Further normalization of operational JSON fields where reporting needs justify it
