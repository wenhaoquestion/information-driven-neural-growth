"""Features available before an hour starts, shared by training and deployment."""
from bisect import bisect_right
from datetime import datetime

LAG_THRESHOLDS = (25, 50, 100, 150, 200, 300, 450)
FEATURE_NAMES = tuple([f"hour>={h}" for h in range(1,24)]
                      + [f"month>={m}" for m in range(2,13)]
                      + ["working_day","saturday","sunday"]
                      + [f"previous_hour_rentals>={v}" for v in LAG_THRESHOLDS]
                      + ["previous_hour_missing"])


def lag_bucket(previous_count):
    if previous_count is None:
        return len(LAG_THRESHOLDS) + 1
    if previous_count < 0:
        raise ValueError("Previous-hour rentals must be nonnegative.")
    return bisect_right(LAG_THRESHOLDS, previous_count)


def feature_bits(timestamp: datetime, workingday: bool, previous_count: int | None) -> tuple[int, ...]:
    if previous_count is not None and previous_count < 0:
        raise ValueError("Previous-hour rentals must be nonnegative.")
    weekday = timestamp.weekday()
    return tuple(map(int, [timestamp.hour >= h for h in range(1,24)]
                     + [timestamp.month >= m for m in range(2,13)]
                     + [bool(workingday), weekday == 5, weekday == 6]
                     + [previous_count is not None and previous_count >= v for v in LAG_THRESHOLDS]
                     + [previous_count is None]))
