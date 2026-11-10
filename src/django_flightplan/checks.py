from django.core.checks import Warning, register


@register()
def flightplan_settings_check(app_configs, **kwargs):
    errors = []
    from django.conf import settings

    if not hasattr(settings, "AUTH_USER_MODEL"):
        errors.append(
            Warning(
                "AUTH_USER_MODEL is not configured.",
                id="django_flightplan.W001",
            )
        )
    return errors
