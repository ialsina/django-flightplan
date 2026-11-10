from django.core.validators import RegexValidator

icao_airport_validator = RegexValidator(
    regex=r"^[A-Z0-9]{4}$",
    message="Enter a valid four-character ICAO location indicator.",
)

callsign_validator = RegexValidator(
    regex=r"^[A-Z0-9]{2,7}$",
    message="Aircraft identification must contain 2-7 alphanumeric characters.",
)

aircraft_type_validator = RegexValidator(
    regex=r"^[A-Z0-9]{2,4}$",
    message="Enter a valid ICAO aircraft type designator.",
)

icao_time_validator = RegexValidator(
    regex=r"^([01]\d|2[0-3])[0-5]\d$",
    message="Enter time in HHMM format (UTC).",
)

speed_validator = RegexValidator(
    regex=r"^(N\d{4}|K\d{4}|M\d{3})$",
    message="Use ICAO speed format: Nxxxx, Kxxxx or Mxxx.",
)

flight_level_validator = RegexValidator(
    regex=r"^(F\d{3}|A\d{3}|S\d{4}|M\d{4}|VFR)$",
    message="Use ICAO level format: Fxxx, Axxx, Sxxxx, Mxxxx or VFR.",
)
