"""Offline IANA time-zone lookup for Morinus's separate standard offset and DST fields."""
import functools
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import atlas


class TimezoneLookupError(ValueError):
    pass


class AmbiguousTimeError(TimezoneLookupError):
    """The local time occurs twice, when the clocks go back. summer and
    standard are the two results resolve_timezone could have returned."""

    def __init__(self, message, summer, standard):
        TimezoneLookupError.__init__(self, message)
        self.summer = summer
        self.standard = standard


@functools.lru_cache(maxsize=1)
def _finder(cls):
    return cls(in_memory=True)	# loads the zone borders: once is enough


def zone_name(latitude, longitude):
    """IANA zone at the coordinates: from the zone borders of timezonefinder,
    or without it, from the nearest place in the offline atlas."""
    try:
        from timezonefinder import TimezoneFinder
    except ImportError:
        name = atlas.zone_at(latitude, longitude)
        if name is None:
            raise TimezoneLookupError(
                "No place in the atlas near these coordinates. Install "
                "timezonefinder (pip install -r requirements.txt) to look up any place."
            )
        return name
    try:
        name = _finder(TimezoneFinder).timezone_at(lat=latitude, lng=longitude)
    except (ValueError, TypeError) as exc:
        raise TimezoneLookupError("Invalid latitude/longitude.") from exc
    if not name:
        raise TimezoneLookupError("No IANA time zone for these coordinates.")
    return name


def needs_confirmation(result, year):
    """Is the zone found doubtful, so that the user should be asked? Not for
    ordinary dates: only before 1970, where the IANA rules are incomplete for
    many places, and at sea, where the zone is a guess."""
    return year < 1970 or result[0].startswith("Etc/")


def resolve_timezone(year, month, day, hour, minute, second, latitude, longitude):
    """Return (zone_name, standard_utc_minutes, dst, warning).

    Morinus subtracts a separate one-hour DST flag, so do NOT enter the
    full summer UTC offset in its GMT fields. DST that is not one hour is
    folded into the standard offset with the flag off.
    """
    name = zone_name(latitude, longitude)
    try:
        zone = ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise TimezoneLookupError(
            "IANA time-zone data unavailable. Install tzdata."
        ) from exc
    try:
        naive = datetime(year, month, day, hour, minute, second)
    except ValueError as exc:
        raise TimezoneLookupError(str(exc)) from exc
    candidates = []
    for fold in (0, 1):
        local = naive.replace(tzinfo=zone, fold=fold)
        offset, dst = local.utcoffset(), local.dst()
        if offset is None or dst is None:
            raise TimezoneLookupError("Unable to calculate the historical offset.")
        # Round-trip through UTC to detect nonexistent spring-forward times.
        roundtrip = local.astimezone(timezone.utc).astimezone(zone)
        if roundtrip.replace(tzinfo=None) == naive:
            candidates.append((offset, dst))
    if not candidates:
        raise TimezoneLookupError(
            "This local time did not exist during a daylight-saving change."
        )
    if len(set(candidates)) > 1:
        message = ("This local time occurs twice during a clock change. "
                   "Enter the correct GMT offset and DST setting manually.")
        results = [_result(name, year, offset, dst) for offset, dst in candidates]
        summer = [r for r in results if r[2]]
        standard = [r for r in results if not r[2]]
        if len(summer) == 1 and len(standard) == 1:
            raise AmbiguousTimeError(message, summer[0], standard[0])
        raise TimezoneLookupError(message)
    return _result(name, year, *candidates[0])


def _result(name, year, offset, dst):
    """resolve_timezone's result for an offset and its daylight saving part."""
    notes = []
    if dst not in (timedelta(0), timedelta(hours=1)):
        # Morinus's DST checkbox is always one hour; enter the whole offset
        # (Irish winter time, which IANA counts as negative DST, ends up here).
        dst = timedelta(0)
        notes.append("Daylight saving here is not one hour; the total "
                     "offset is entered with DST unchecked.")
    standard = offset - dst
    seconds = standard.total_seconds()
    if seconds % 60:
        raise TimezoneLookupError(
            "Historical offset contains seconds; Morinus accepts only minutes. "
            "Enter a researched approximation manually."
        )
    minutes = int(seconds // 60)
    if abs(minutes) > 12 * 60:
        raise TimezoneLookupError(
            "UTC offset exceeds Morinus's 12-hour field limit; enter it manually."
        )
    if name.startswith("Etc/"):
        notes.append("No country time zone here (at sea); nautical time assumed.")
    if year < 1970:
        notes.append("Historical time-zone rules before 1970 may be incomplete. "
                     "Confirm against a historical atlas.")
    return name, minutes, dst != timedelta(0), " ".join(notes)
