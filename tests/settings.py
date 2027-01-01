"""Test settings: the example project plus a second database for multi-database tests.

SQLite by default. Set TEST_POSTGRES_HOST to run on PostgreSQL instead.
"""

import os

from example_project.settings import *  # noqa: F403

if os.environ.get("TEST_POSTGRES_HOST"):
    _server = {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ["TEST_POSTGRES_HOST"],
        "PORT": os.environ.get("TEST_POSTGRES_PORT", "5432"),
        "USER": os.environ.get("TEST_POSTGRES_USER", "postgres"),
        "PASSWORD": os.environ.get("TEST_POSTGRES_PASSWORD", "postgres"),
    }
    DATABASES = {
        "default": {**_server, "NAME": "flightplan"},
        "other": {**_server, "NAME": "flightplan_other"},
    }
else:
    DATABASES = {
        "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"},
        "other": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"},
    }
