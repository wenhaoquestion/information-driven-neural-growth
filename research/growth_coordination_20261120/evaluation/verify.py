"""Verify the transfer against a second replay of the archived traffic stream."""
import csv
from collections import defaultdict
import fcntl
import gzip
import hashlib
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
import sys
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
APP = HERE.parents[1] / "continuation_20261120" / "application"
sys.dont_write_bytecode = True
sys.path.insert(0, str(APP))
sys.path.insert(0, str(APP / "shared_offset"))
from benchmark import LOCK, OnlineLogistic
from branch import CalibratedGrowth


def check_close(actual, expected, tolerance=1e-10):
    if not math.isclose(actual, expected, abs_tol=tolerance, rel_tol=0):
        raise AssertionError(f"{actual} differs from {expected} by more than {tolerance}")


class FixedRouting:
    """Keep a warm tree's predicates and compute its posterior predictions directly."""

    def __init__(self, warm_tree):
        self.splits = {}
        self.weights = {}
        for i, node in enumerate(warm_tree.nodes):
            if isinstance(node, tuple):
                self.splits[i] = node
            else:
                self.weights[i] = list(node.weights)

    def forecast(self, p, bits):
        i = 0
        while i in self.splits:
            feature, left = self.splits[i]
            i = left + int(bits[feature])
        weights = self.weights[i]
        top = max(weights)
        mass = [math.exp(w - top) for w in weights]
        shifted = [p / (p + (1 - p) * math.exp(-k)) for k in (-2, -1, 0, 1, 2)]
        prediction = math.fsum(w * q for w, q in zip(mass, shifted)) / math.fsum(mass)
        return prediction, i, shifted

    def update(self, i, shifted, y):
        # Full Bernoulli likelihood differs from the implementation's update only
        # by a common factor. Center the log weights to remove that factor.
        weights = self.weights[i]
        updated = [w + (math.log(q) if y else math.log1p(-q)) for w, q in zip(weights, shifted)]
        peak = max(updated)
        self.weights[i] = [w - peak for w in updated]


def archive_observations(path):
    member_name = "Metro_Interstate_Traffic_Volume.csv.gz"
    with ZipFile(path) as archive, archive.open(member_name) as member:
        with gzip.open(member, "rt", encoding="utf-8", newline="") as data:
            rows = csv.DictReader(data)
            records = defaultdict(list)
            for row in rows:
                timestamp = datetime.fromisoformat(row["date_time"])
                records[timestamp].append(int(row["traffic_volume"]))
    observed = {t: volumes[0] for t, volumes in records.items()}
    quality = {"raw_rows": sum(map(len, records.values())), "retained_hours": len(records),
               "discarded_duplicate_rows": sum(len(v) - 1 for v in records.values()),
               "timestamps_with_duplicates": sum(len(v) > 1 for v in records.values()),
               "timestamps_with_conflicting_volumes": sum(len(set(v)) > 1 for v in records.values())}
    return observed, quality


def bernoulli_loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


THRESHOLDS = (500, 1000, 2000, 3000, 4000, 6000, 9000)
DEPLOY = datetime(2016, 1, 1)
ARMS = ("ftrl", "growing", "frozen", "mixture")
PREDICATES = (*[f"hour>={h}" for h in range(1, 24)], *[f"month>={m}" for m in range(2, 13)],
              "monday_to_friday", "saturday", "sunday", *[f"previous_hour_vehicles>={t}" for t in THRESHOLDS],
              "previous_hour_missing")


def design(stamp, lag):
    """Construct the prediction-time inputs directly in vehicle units."""
    h, m, day = stamp.hour, stamp.month, stamp.weekday()
    weekday = day < 5
    meets = tuple(lag is not None and lag >= count for count in THRESHOLDS)
    bucket = 8 if lag is None else sum(meets)
    daytype = 0 if weekday else day - 4
    tags = ((0,), (1, h), (2, m), (3, daytype), (4, bucket),
            (5, h, int(weekday)), (6, h, bucket), (7, m, bucket))
    bits = (*[h >= j for j in range(1, 24)], *[m >= j for j in range(2, 13)],
            weekday, day == 5, day == 6, *meets, lag is None)
    return tags, bits


def check_hashes(results):
    lock = json.loads((HERE / "protocol_lock.json").read_text())
    for name, expected in lock["sha256"].items():
        data = (HERE.parents[2] / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected, name
    files = {"archive": "data/metro.zip", "run": "run.py", "protocol": "PROTOCOL.md",
             "predictions": "predictions.csv.gz"}
    for key, name in files.items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == results[key + "_sha256"], name


def replay(results, ledger):
    archive = HERE / "data" / "metro.zip"
    raw, quality = archive_observations(archive)
    assert quality == results["data_quality"]
    base = OnlineLogistic()
    tree = CalibratedGrowth(45, cap=32, alpha=0.05)
    frozen = None
    warm_width = None
    log_odds = 0.0
    periods = {"warmup": [], "evaluation": []}
    all_losses = []
    monthly = defaultdict(list)
    event_cursor = 0
    divergent_predictions = []
    for sample, timestamp in enumerate(sorted(raw), 1):
        volume = raw[timestamp]
        lag = raw.get(timestamp - timedelta(hours=1))
        tags, bits = design(timestamp, lag)
        p = base.forecast(tags)
        growing, node = tree.forecast(p, bits)
        width = len(tree.events) + 1
        scored = timestamp >= DEPLOY
        phase = "evaluation" if scored else "warmup"
        if scored:
            if frozen is None:
                frozen = FixedRouting(tree)
                warm_width = width
            fixed, fixed_node, shifted = frozen.forecast(p, bits)
            # Before the first deployment promotion the two routings coincide.
            if warm_width == width:
                check_close(growing, fixed)
            small = math.exp(-abs(log_odds))
            mix = ((growing + small * fixed) if log_odds >= 0 else (small * growing + fixed)) / (1 + small)
        y = int(volume >= 4000)
        periods[phase].append((timestamp, y, lag is None))
        if scored:
            row = next(ledger)
            assert int(row["sample"]) == sample and datetime.fromisoformat(row["timestamp"]) == timestamp
            assert int(row["traffic_volume"]) == volume and int(row["target"]) == y
            recorded_lag = int(row["previous_hour_volume"]) if row["previous_hour_volume"] else None
            assert recorded_lag == lag
            assert int(row["growing_leaves_before"]) == width
            for arm, prediction in zip(ARMS, (p, growing, fixed, mix)):
                check_close(float(row["p_" + arm]), prediction)
            if row["p_growing"] != row["p_frozen"]:
                divergent_predictions.append(timestamp.isoformat())
            losses = {arm: bernoulli_loss(float(row["p_" + arm]), y) for arm in ARMS}
            all_losses.append(losses)
            monthly[timestamp.strftime("%Y-%m")].append((losses, y))
            log_odds += bernoulli_loss(fixed, y) - bernoulli_loss(growing, y)
            frozen.update(fixed_node, shifted, y)
        base.update(tags, p, y)
        tree.update(p, bits, y, node)
        if len(tree.events) > event_cursor:
            promoted = tree.events[-1]
            recorded = results["events"][event_cursor]
            for field in ("sample", "feature", "depth", "visits"):
                assert promoted[field] == recorded[field], (sample, field)
            for field in ("log_evidence", "threshold"):
                check_close(promoted[field], recorded[field])
            assert datetime.fromisoformat(recorded["timestamp"]) == timestamp
            assert recorded["phase"] == phase
            assert recorded["predicate"] == PREDICATES[promoted["feature"]]
            event_cursor += 1
        if scored:
            assert int(row["growing_leaves_after"]) == len(tree.events) + 1
    assert next(ledger, None) is None
    assert event_cursor == len(results["events"])
    assert len(divergent_predictions) == results["different_forecasts"]
    assert next(iter(divergent_predictions), None) == results["first_different"]
    assert len(frozen.weights) == warm_width == results["leaves"]["at_deployment"]
    assert len(frozen.weights) == results["leaves"]["frozen_final"]
    assert len(tree.events) + 1 == results["leaves"]["growing_final"] <= 32
    for phase, observations in periods.items():
        part = results[phase]
        assert len(observations) == part["n"]
        assert sum(y for _, y, _ in observations) == part["positive"]
        assert sum(missing for _, _, missing in observations) == part["missing_lag"]
        assert observations[0][0] == datetime.fromisoformat(part["first"])
        assert observations[-1][0] == datetime.fromisoformat(part["last"])

    n = len(all_losses)
    total = {arm: math.fsum(loss[arm] for loss in all_losses) for arm in ARMS}
    for arm in ARMS:
        check_close(total[arm], results["cumulative_log_loss"][arm], 1e-7)
        check_close(total[arm] / n, results["mean_log_loss"][arm])
    primary = math.fsum(loss["growing"] - loss["frozen"] for loss in all_losses)
    check_close(primary, results["primary"]["cumulative_nats"], 1e-8)
    check_close(primary / n, results["primary"]["mean_nats"])
    assert monthly.keys() == results["monthly"].keys()
    for month, rows in monthly.items():
        reported = results["monthly"][month]
        assert len(rows) == reported["n"] and sum(y for _, y in rows) == reported["positive"]
        for arm in ARMS:
            month_loss = math.fsum(loss[arm] for loss, _ in rows)
            check_close(month_loss, reported["cumulative_log_loss"][arm], 1e-8)
        difference = math.fsum(loss["growing"] - loss["frozen"] for loss, _ in rows)
        check_close(difference, reported["paired_nats"], 1e-8)
    best = min(total["growing"], total["frozen"])
    exact = best + math.log(2) - math.log1p(math.exp(-abs(primary)))
    check_close(total["mixture"], exact, 1e-7)
    check_close(total["mixture"] - best, results["mixture_excess_over_better_arm_nats"], 1e-8)
    return {"verified": True, "scored_rows_replayed": n, "split_events_replayed": event_cursor,
            "months_verified": len(monthly), "growing_minus_frozen_nats": primary}


def main():
    results = json.loads((HERE / "results.json").read_text())
    check_hashes(results)
    with LOCK.open("rb") as lock, gzip.open(HERE / "predictions.csv.gz", "rt", newline="") as ledger:
        fcntl.flock(lock, fcntl.LOCK_EX)
        print(json.dumps(replay(results, csv.DictReader(ledger)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
