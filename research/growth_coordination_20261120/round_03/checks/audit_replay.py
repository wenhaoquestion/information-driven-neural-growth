"""Check the observation clock and conditional-risk intervals of the locked replay.

Reads the evaluation's local archive cache and outputs aggregate counts only.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo


DATA = Path(__file__).resolve().parents[1] / "evaluation/data"
LOCAL = ZoneInfo("America/New_York")
HOUR = timedelta(hours=1)


@lru_cache(maxsize=128)
def possible_hours(wall):
    candidates = {wall.replace(tzinfo=LOCAL, fold=i).astimezone(timezone.utc) for i in (0, 1)}
    return [u for u in candidates if u.astimezone(LOCAL).replace(tzinfo=None) == wall]


def visits(cache):
    archives = json.loads((DATA / "source_manifest.json").read_text())["archives"]
    all_starts, finished, uncertain = Counter(), Counter(), Counter()
    for month, archive in archives.items():
        if month < "201912":
            continue
        source_month = (int(month[:4]), int(month[4:]))
        path = cache / archive["name"]
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == archive["sha256"]
        with ZipFile(path) as source:
            for member in archive["csv_members"]:
                with source.open(member["name"]) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig") as f:
                    reader = csv.reader(f)
                    names = [col.lower().replace(" ", "") for col in next(reader)]
                    start, end = names.index("starttime"), names.index("stoptime")
                    for row in reader:
                        wall = datetime.fromisoformat(row[start]).replace(minute=0, second=0, microsecond=0)
                        if (wall.year, wall.month) != source_month:
                            # The source amendment verifies duplicate October starts in the September ZIP.
                            assert month == "202009" and wall.year == 2020 and wall.month == 10
                            continue
                        begins = possible_hours(wall)
                        if len(begins) != 1:
                            continue
                        hour = begins[0]
                        all_starts[hour] += 1
                        stop = datetime.fromisoformat(row[end])
                        floor = stop.replace(minute=0, second=0, microsecond=0)
                        choices = [u + (stop - floor) <= hour + HOUR for u in possible_hours(floor)]
                        if choices and all(choices):
                            finished[hour] += 1
                        elif not choices or any(choices):
                            uncertain[hour] += 1
    return all_starts, finished, uncertain


def completion_counts(cache):
    starts, finished, uncertain = visits(cache)
    totals = Counter()
    thresholds = (5, 10, 20, 30, 40, 60, 90)
    with gzip.open(DATA / "hourly_counts.csv.gz", "rt") as source:
        for row in csv.DictReader(source):
            stamp = datetime.fromisoformat(row["timestamp"])
            if stamp.year != 2020:
                continue
            u = stamp.astimezone(timezone.utc)
            count, closed = starts[u], finished[u]
            assert count == int(row["count"])
            if uncertain[u]:
                raise ValueError("Clock ambiguity changes the completion diagnostic")
            totals["eligible_hours"] += 1
            totals["published_starts"] += count
            totals["still_open_at_hour_end"] += count - closed
            totals["hours_with_open_trips"] += int(count != closed)
            totals["target_changes_using_completed_trips"] += int(closed < 40 <= count)
            if row["previous_count"]:
                prior = u - HOUR
                assert not uncertain[prior] and starts[prior] == int(row["previous_count"])
                totals["hours_with_lag"] += 1
                totals["lag_categories_changed_using_completed_trips"] += int(
                    any(finished[prior] < b <= starts[prior] for b in thresholds))
    return totals


def paired_interval(rows, comparator):
    observed, ranges, lower, upper = [], [], [], []
    for row in rows:
        epoch, ref = float(row["p_epoch_shared"]), float(row[f"p_{comparator}"])
        d0 = math.log1p(-ref) - math.log1p(-epoch)
        d1 = math.log(ref) - math.log(epoch)
        observed.append(d1 if int(row["target"]) else d0)
        ranges.append((d1 - d0)**2 / 4)
        lower.append(min(d0, d1))
        upper.append(max(d0, d1))
    d, v = math.fsum(observed), math.fsum(ranges)
    radius = math.sqrt(2 * (1 + v) * math.log(80 * math.sqrt(1 + v)))
    return {"paired_total_nats": d,
            "conditional_expected_total_interval": [max(d - radius, math.fsum(lower)),
                                                    min(d + radius, math.fsum(upper))]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/growth-jersey-city-2019-2020"))
    args = parser.parse_args()
    with gzip.open(DATA.parent / "predictions.csv.gz", "rt") as ledger:
        rows = list(csv.DictReader(ledger))
    assert len(rows) == 8782
    comparisons = ("lifetime_shared", "reset_once_shared", "frozen", "ftrl")
    print(json.dumps({"completion": completion_counts(args.cache),
                      "intervals": {k: paired_interval(rows, k) for k in comparisons}}, indent=2))
