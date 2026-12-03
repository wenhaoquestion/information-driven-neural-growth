"""Eligible Jersey City archive hours in America/New_York, omitting DST gaps and folds."""

from calendar import monthrange
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


NEW_YORK = ZoneInfo("America/New_York")
HOUR = timedelta(hours=1)


def _unique_local(wall):
    """A ZoneInfo gap or fold has different UTC offsets for its two fold values."""
    local = wall.replace(tzinfo=NEW_YORK, fold=0)
    if local.utcoffset() != local.replace(fold=1).utcoffset():
        return None
    return local


def eligible_hours(year, month):
    """Return all uniquely represented wall-hour labels in the requested month."""
    first = datetime(year, month, 1)
    hours = []
    for i in range(24 * monthrange(year, month)[1]):
        local = _unique_local(first + i * HOUR)
        if local is not None:
            hours.append(local)
    return tuple(hours)


def normalize_hour(timestamp):
    """Accept UTC instants or correctly offset local labels, returning a unique NY hour."""
    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp)
    if not isinstance(timestamp, datetime):
        raise TypeError("timestamp must be an aware datetime or an offset-bearing ISO string")
    offset = timestamp.utcoffset()
    if offset is None:
        raise ValueError("timestamp must carry a UTC offset")
    # Nonzero offsets are assertions about the New York wall label. Converting
    # an imaginary 02:00-05:00 as an instant would silently shift it to 03:00.
    local = timestamp.astimezone(NEW_YORK) if offset == timedelta(0) else timestamp
    if local.minute or local.second or local.microsecond:
        raise ValueError("timestamp must identify a whole New York hour")
    unique = _unique_local(local.replace(tzinfo=None))
    if unique is None or local.utcoffset() != unique.utcoffset():
        raise ValueError("timestamp must identify a unique New York hour with its correct UTC offset")
    return unique


def next_eligible(stamp):
    """Return the next retained hourly label, skipping omitted DST labels."""
    wall = normalize_hour(stamp).replace(tzinfo=None)
    while True:
        wall += HOUR
        local = _unique_local(wall)
        if local is not None:
            return local
