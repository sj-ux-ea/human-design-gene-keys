"""Geocentric tropical longitudes in degrees, calculated offline.

Astronomy Engine 2.1.19 (MIT) treats UTC as UT and estimates TT with its
default Delta T model. UTC days here contain 86400 seconds, without explicit
leap seconds. The Sun and planets include light time, and the planets use
aberration. The Moon uses the library's geocentric lunar theory. All three
use the true ecliptic and equinox of date. The nodes are the true nodes,
taken from the Moon's motion. Earth is the chart's anti-solar point.
"""

from datetime import datetime, timedelta, timezone
from math import atan2, degrees

import astronomy as astro


_FIRST_BIRTH = datetime(1900, 1, 1, tzinfo=timezone.utc)
_END = datetime(2101, 1, 1, tzinfo=timezone.utc)
_FIRST_POSITION = _FIRST_BIRTH - timedelta(days=94)
_PLANETS = (
    astro.Body.Mercury, astro.Body.Venus, astro.Body.Mars, astro.Body.Jupiter,
    astro.Body.Saturn, astro.Body.Uranus, astro.Body.Neptune, astro.Body.Pluto,
)


def _time(instant: datetime, earliest: datetime = _FIRST_POSITION) -> astro.Time:
    if not isinstance(instant, datetime) or instant.utcoffset() is None:
        raise ValueError("Expected a timezone-aware datetime.")
    if not earliest <= instant < _END:
        raise ValueError("Instant outside supported UTC range.")
    utc = instant.astimezone(timezone.utc)
    return astro.Time.Make(
        utc.year, utc.month, utc.day, utc.hour, utc.minute,
        utc.second + utc.microsecond / 1_000_000,
    )


def julian_date(instant: datetime) -> float:
    """Julian date on the UTC scale, including the pre-1900 design buffer."""
    return 2451545.0 + _time(instant).ut


def _true_node(time: astro.Time) -> float:
    """Ascending node of the Moon's actual orbit at this instant.

    The plane comes from the Moon's position and velocity, so it includes the
    short swings of up to about 1.7 degrees that a mean node leaves out.
    """
    moon = astro.RotateState(astro.Rotation_EQJ_ECT(time), astro.GeoMoonState(time))
    normal_x = moon.y * moon.vz - moon.z * moon.vy
    normal_y = moon.z * moon.vx - moon.x * moon.vz
    return degrees(atan2(normal_x, -normal_y)) % 360.0


def positions(instant: datetime) -> dict[str, float]:
    """Return longitudes in [0, 360) for births and earlier design instants."""
    time = _time(instant)
    sun = astro.SunPosition(time).elon
    node = _true_node(time)
    result = {
        "sun": sun,
        "earth": (sun + 180.0) % 360.0,
        "moon": astro.EclipticGeoMoon(time).lon,
        "north_node": node,
        "south_node": (node + 180.0) % 360.0,
    }
    for body in _PLANETS:
        vector = astro.GeoVector(body, time, aberration=True)
        result[body.name.lower()] = astro.Ecliptic(vector).elon
    return result


def design_time(birth: datetime) -> datetime:
    """Solve for an 88 degree solar arc before a 1900–2100 UTC birth.

    The Sun moves about 0.95–1.02 degrees/day. Search 94 to 84 days before
    birth for the unique crossing. The engine uses a circular longitude
    difference and a 0.01 s solver tolerance, independent of model accuracy.
    """
    time = _time(birth, _FIRST_BIRTH)
    target = (astro.SunPosition(time).elon - 88.0) % 360.0
    crossing = astro.SearchSunLongitude(target, time.AddDays(-94), 10)
    if crossing is None:
        raise RuntimeError("Could not bracket the 88 degree solar arc.")
    return crossing.Utc().replace(tzinfo=timezone.utc)
