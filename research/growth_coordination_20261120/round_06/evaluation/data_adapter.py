"""Causal feature/label streams for retrospective replay on the audited sources.

iter_stream(name) yields all warm-up and deployment observations in order.
Construct forecasts from bits and tags before using y or the current value.
"""
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from typing import NamedTuple
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
APP = COORD.parent / "continuation_20261120/application"
sys.dont_write_bytecode = True
sys.path.insert(0, str(APP))
from benchmark import OnlineLogistic, location_tags
from features import feature_bits

HOUR = timedelta(hours=1)
PRIMARY_STREAMS = ("i94", "beijing", "jc")


class Source(NamedTuple):
    path: Path
    sha256: str
    cut: datetime
    threshold: int
    lag_multiplier: int
    lag_divisor: int
    value_column: str
    lag_column: str


SOURCES = {
    "i94": Source(COORD / "evaluation/data/metro.zip",
                  "b99aeabcbd6cc86f642da3a79d90883425798f58abd3b3302da2fa19dda73768",
                  datetime(2016, 1, 1), 4000, 1, 20, "traffic_volume", "previous_hour_volume"),
    "beijing": Source(COORD / "round_02/evaluation/data/beijing.zip",
                      "40cdd29c24918e855133dce280ff59779bb0b5852898e05bafcf422a4cc0a175",
                      datetime(2010, 4, 1), 100, 2, 1, "pm25", "previous_pm25"),
    "jc": Source(COORD / "round_04/evaluation/data/hourly_counts.csv.gz",
                 "7b81340b8b169360d742cf4eab533069784ad61c93cd8ba2a5bc6425e36d9f21",
                 datetime.fromisoformat("2021-01-01T00:00:00-05:00"), 40, 5, 1, "count", "previous_count"),
}


class Observation(NamedTuple):
    timestamp: datetime
    value: int
    previous: int | None
    bits: tuple[int, ...]
    tags: tuple[tuple[int, ...], ...]
    y: int
    deployed: bool


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def i94_values(path):
    # The traffic archive has several weather annotations for the same hour.
    # Match round one's first occurrence and sort by published local timestamp.
    first = {}
    with ZipFile(path) as z, z.open("Metro_Interstate_Traffic_Volume.csv.gz") as member, \
         gzip.open(member, "rt", encoding="utf-8", newline="") as data:
        for row in csv.DictReader(data):
            stamp = datetime.fromisoformat(row["date_time"])
            first.setdefault(stamp, int(row["traffic_volume"]))
    yield from sorted(first.items())


def beijing_values(path):
    # An absent concentration removes the label and breaks the one-hour lag.
    first = {}
    with ZipFile(path) as z, z.open("PRSA_data_2010.1.1-2014.12.31.csv") as member, \
         io.TextIOWrapper(member, encoding="utf-8", newline="") as data:
        for row in csv.DictReader(data):
            stamp = datetime(*(int(row[k]) for k in ("year", "month", "day", "hour")))
            raw = row["pm2.5"].strip()
            value = None if raw in ("", "NA") else int(Decimal(raw))
            first.setdefault(stamp, value)
    yield from ((t, n) for t, n in sorted(first.items()) if n is not None)


def jc_values(path):
    # Preserve each explicit UTC offset. Across DST, arithmetic on these
    # fixed-offset datetimes measures elapsed physical hours.
    with gzip.open(path, "rt", encoding="utf-8", newline="") as data:
        for row in csv.DictReader(data):
            yield datetime.fromisoformat(row["timestamp"]), int(row["count"])


def iter_stream(name):
    source = SOURCES[name]
    if digest(source.path) != source.sha256:
        raise ValueError(f"Previously audited {name} source has changed")
    reader = {"i94": i94_values, "beijing": beijing_values}.get(name, jc_values)
    last_time = last_value = None
    for time, value in reader(source.path):
        if last_time is not None and time <= last_time:
            raise ValueError(f"Unordered {name} stream")
        previous = last_value if last_time is not None and time - last_time == HOUR else None
        scaled = None if previous is None else previous * source.lag_multiplier // source.lag_divisor
        weekday = time.weekday() < 5
        yield Observation(time, value, previous, feature_bits(time, weekday, scaled),
                          location_tags(time, weekday, scaled), int(value >= source.threshold), time >= source.cut)
        last_time, last_value = time, value


def validate(name):
    """Compare all deployment observations and online FTRL forecasts to the original ledger."""
    source = SOURCES[name]
    study = source.path.parent.parent
    results = json.loads((study / "results.json").read_text())
    counts = {k: dict(n=0, positive=0, missing_lag=0) for k in ("warmup", "evaluation")}
    ftrl, max_error = OnlineLogistic(), 0.
    ledger_path = study / "predictions.csv.gz"
    with gzip.open(ledger_path, "rt", encoding="utf-8", newline="") as file:
        ledger = csv.DictReader(file)
        for sample, row in enumerate(iter_stream(name), 1):
            p = ftrl.forecast(row.tags)
            part = counts["evaluation" if row.deployed else "warmup"]
            part["n"] += 1
            part["positive"] += row.y
            part["missing_lag"] += int(row.previous is None)
            if row.deployed:
                stored = next(ledger)
                lag = stored[source.lag_column]
                if (row.timestamp.isoformat() != stored["timestamp"] or sample != int(stored["sample"])
                    or row.value != int(stored[source.value_column]) or row.y != int(stored["target"])
                    or row.previous != (int(lag) if lag else None)):
                    raise ValueError(f"{name}: row {sample} differs from original ledger")
                max_error = max(max_error, abs(p - float(stored["p_ftrl"])))
            ftrl.update(row.tags, p, row.y)
        if next(ledger, None) is not None or max_error > 1e-14:
            raise ValueError(f"{name}: ledger coverage or FTRL mismatch")
    for phase, stats in counts.items():
        if any(results[phase][k] != v for k, v in stats.items()):
            raise ValueError(f"{name}: {phase} counts differ from earlier results")
    return {**counts, "input_sha256": source.sha256, "deployment_cut": source.cut.isoformat(),
            "threshold": source.threshold, "lag_multiplier": source.lag_multiplier, "lag_divisor": source.lag_divisor,
            "ledger_sha256": digest(ledger_path), "maximum_ftrl_probability_error": max_error}


if __name__ == "__main__":
    validations = {name: validate(name) for name in SOURCES}
    receipt = {"adapter_sha256": digest(Path(__file__)), "streams": validations}
    print(json.dumps(receipt, indent=2))
