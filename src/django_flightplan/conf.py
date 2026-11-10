from django.conf import settings

DEFAULTS = {
    "FLIGHTPLAN_VALIDATE_ON_SAVE": True,
    "FLIGHTPLAN_NUMBER_PREFIX": "FP",
    "FLIGHTPLAN_AUTO_CREATE_CHILDREN": True,
    "FLIGHTPLAN_RECORD_REVISIONS": True,
}


def get_setting(name: str):
    return getattr(settings, name, DEFAULTS[name])
