"""Offline birth and design snapshots. The caller supplies the historical time zone."""

from datetime import datetime
from importlib.metadata import version
from math import isfinite

import tzdata

from birth_time import resolve_birth
from solar_system import design_time, julian_date, positions


def _snapshot(instant: datetime) -> dict:
    return {
        "utc": instant.isoformat(),
        "jd_utc": julian_date(instant),
        "longitude_deg": positions(instant),
    }


def calculate_birth_sky(
    local: datetime,
    zone: str,
    *,
    fold: int | None = None,
    birthplace: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> dict:
    """Return JSON-ready geocentric snapshots without retaining place identifiers.

    Coordinates are optional context. They cannot override an explicit IANA zone.
    The supported birth range is defined by the resolved UTC year.
    """
    if birthplace is not None and (not isinstance(birthplace, str) or not birthplace.strip()):
        raise ValueError("Supply a nonempty birthplace or omit it.")
    if (latitude is None) != (longitude is None):
        raise ValueError("Supply latitude and longitude together.")
    for value, limit in ((latitude, 90), (longitude, 180)):
        if value is not None and not (
            type(value) in (int, float) and -limit <= value <= limit and isfinite(value)
        ):
            raise ValueError("Invalid geographic coordinates.")

    birth = resolve_birth(local, zone, fold=fold)
    if not 1900 <= birth.year <= 2100:
        raise ValueError("Supported UTC birth years are 1900 through 2100.")
    warnings = []
    if birth.year < 1970:
        warnings.append("Verify pre-1970 local clock rules against historical records.")
    if birth.year > 2025:
        warnings.append("Future time-zone rules can change after the database release.")
    return {
        "personality": _snapshot(birth),
        "design": _snapshot(design_time(birth)),
        "metadata": {
            "calculation_version": "1.0",
            "astronomy_engine": version("astronomy-engine"),
            "iana_version": tzdata.IANA_VERSION,
            "time_zone": zone,
            "frame": "geocentric tropical ecliptic of date",
            "nodes": "mean",
            "earth": "opposite Sun",
            "solar_arc_deg": 88,
            "warnings": warnings,
        },
    }
