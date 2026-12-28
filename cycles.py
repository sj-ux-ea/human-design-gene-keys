"""Offline transits and first cycle crossings. Chiron has no model here."""

from datetime import datetime, timedelta, timezone

import astronomy as astro

from activations import activation
from solar_system import _END, _FIRST_BIRTH, _time, positions


def transit(instant: datetime) -> dict:
    """Map a single sky to gate and line for each body."""
    _time(instant, _FIRST_BIRTH)
    return {body: activation(angle) for body, angle in positions(instant).items()}


# Conservative age windows around one tropical year, one Saturn orbit and
# half a Uranus orbit. Exclude early re-crossings near the natal position.
_YEAR = 365.2422
_EVENTS = {
    "solar_return": ("sun", 0, 360, 370, 1),
    "saturn_return": ("saturn", 0, 26 * _YEAR, 33 * _YEAR, 14),
    "uranus_opposition": ("uranus", 180, 35 * _YEAR, 50 * _YEAR, 14),
}
_TOLERANCE = timedelta(milliseconds=10)


def _peak(error, left, right):
    """Resolve a local maximum between samples around a retrograde station."""
    while right - left > _TOLERANCE:
        third = (right - left) / 3
        if error(left + third) < error(right - third):
            left += third
        else:
            right -= third
    return left + (right - left) / 2


def return_time(birth: datetime, event: str) -> datetime:
    """First direct crossing in UTC, ignoring later retrograde repeats.

    Supported events are solar_return, saturn_return and uranus_opposition.
    Near a stationary point, small model errors can change the crossing count.
    The numerical tolerance does not describe ephemeris accuracy.
    """
    _time(birth, _FIRST_BIRTH)
    if not isinstance(event, str) or event not in _EVENTS:
        raise ValueError("Unsupported cycle event.")
    body, arc, start, stop, step = _EVENTS[event]
    birth = birth.astimezone(timezone.utc)
    target = positions(birth)[body] + arc

    def error(instant):
        time = _time(instant)
        if body == "sun":
            angle = astro.SunPosition(time).elon
        else:
            planet = astro.Body.Saturn if body == "saturn" else astro.Body.Uranus
            angle = astro.Ecliptic(astro.GeoVector(planet, time, aberration=True)).elon
        return (angle - target + 180) % 360 - 180

    left = birth + timedelta(days=start)
    end = min(birth + timedelta(days=stop), _END - timedelta(microseconds=1))
    if left >= end:
        raise ValueError("Cycle falls outside supported UTC range.")
    previous = None
    low = error(left)
    while left < end:
        right = min(left + timedelta(days=step), end)
        high = error(right)
        # A short excursion above the target can fall between samples.
        # Refine each sampled peak and the final interval at the UTC limit.
        if high < 0 and low > -3 and previous is not None and (
            previous[1] <= low >= high or right == end
        ):
            peak = _peak(error, previous[0], right)
            if error(peak) >= 0:
                left, right = previous[0], peak
                break
        if low <= 0 <= high:
            break
        previous = left, low
        left, low = right, high
    else:
        raise ValueError("No crossing found within the supported UTC range.")

    while right - left > _TOLERANCE:
        mid = left + (right - left) / 2
        if error(mid) < 0:
            left = mid
        else:
            right = mid
    return left + (right - left) / 2
