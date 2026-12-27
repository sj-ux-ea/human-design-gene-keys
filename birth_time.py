"""Resolve local clock readings with the project's pinned IANA tzdata."""

from datetime import datetime, timezone
from functools import lru_cache
from importlib.resources import files
from zoneinfo import ZoneInfo


# Only exact keys published in the package may reach the filesystem.
_ZONES = frozenset(files("tzdata").joinpath("zones").read_text("utf-8").splitlines())


@lru_cache(maxsize=128)
def _load_zone(key: str) -> ZoneInfo:
    resource = files("tzdata.zoneinfo").joinpath(*key.split("/"))
    with resource.open("rb") as stream:
        return ZoneInfo.from_file(stream, key=key)


def resolve_birth(local: datetime, zone: str, *, fold: int | None = None) -> datetime:
    """Return UTC. For repeated times pass fold=0 (first) or fold=1 (second).

    The keyword is the sole disambiguator, even if local.fold is set.
    """
    if not isinstance(local, datetime) or local.tzinfo is not None:
        raise ValueError("Provide a naive local datetime.")
    if type(zone) is not str or zone not in _ZONES:
        raise ValueError("Provide a valid IANA time zone identifier.")
    if fold is not None and (type(fold) is not int or fold not in (0, 1)):
        raise ValueError("fold must be 0 or 1 when supplied.")

    tz = _load_zone(zone)
    candidates = {}
    # ZoneInfo permits imaginary local times. Only round trips through UTC
    # establish which readings occurred, including non-hour clock changes.
    for occurrence in (0, 1):
        try:
            utc = local.replace(tzinfo=tz, fold=occurrence).astimezone(timezone.utc)
            back = utc.astimezone(tz)
        except OverflowError:
            raise ValueError("Time conversion exceeds the supported datetime range.") from None
        if back.replace(tzinfo=None) == local and back.fold == occurrence:
            candidates[occurrence] = utc

    if not candidates:
        raise ValueError("This local time does not exist in the selected zone.")
    if len(candidates) == 2 and fold is None:
        raise ValueError("Ambiguous local time. Specify fold=0 or fold=1.")
    if fold == 1 and 1 not in candidates:
        raise ValueError("fold=1 requires a repeated local time.")
    return candidates[fold if fold is not None else 0]
