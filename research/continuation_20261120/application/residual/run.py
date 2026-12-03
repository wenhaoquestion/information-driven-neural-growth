"""Run the predefined causal residual-growth study on the primary benchmark's archive."""
import csv
import fcntl
import hashlib
import io
import json
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from benchmark import ARCHIVE, EXPECTED_HASH, HOUR, LOCK, OnlineLogistic, location_tags, logloss
from checkpoint import save_state
from features import FEATURE_NAMES, feature_bits
from residual_tree import OFFSETS, ResidualTree, log_ratios, mixture_forecast
import numpy as np

ARMS = ("ftrl", "residual_tree", "global_offset")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(groups, key, forecasts, y):
    group = groups.setdefault(key, {"n": 0, "positive": 0,
                                    "totals": {arm: [0.0, 0.0, 0] for arm in ARMS}})
    group["n"] += 1
    group["positive"] += y
    for name, p in zip(ARMS, forecasts):
        totals = group["totals"][name]
        totals[0] += logloss(p, y)
        totals[1] += (p-y)**2
        totals[2] += int((p >= .5) == bool(y))


def summarize(groups):
    out = {}
    for key, stats in groups.items():
        n = stats["n"]
        arms = {arm: {"log_loss": vals[0]/n, "brier": vals[1]/n, "accuracy": vals[2]/n}
                for arm, vals in stats["totals"].items()}
        out[key] = {"n": n, "positive": stats["positive"], "arms": arms}
        out[key]["excess_nats_vs_ftrl"] = {
            arm: stats["totals"][arm][0] - stats["totals"]["ftrl"][0] for arm in ARMS[1:]}
    return out


def run():
    if checksum(ARCHIVE) != EXPECTED_HASH:
        raise ValueError("Unexpected bike archive")
    ftrl = OnlineLogistic()
    tree = ResidualTree(len(FEATURE_NAMES))
    global_weights = np.zeros(len(OFFSETS))
    groups, year_ends = {}, {}
    last_stamp, last_count = None, None
    least, greatest = 1.0, 0.0
    with ZipFile(ARCHIVE) as archive, archive.open("hour.csv") as raw, \
         io.TextIOWrapper(raw, encoding="utf-8", newline="") as source, \
         (HERE/"hourly.csv").open("w", newline="") as sink:
        writer = csv.writer(sink)
        writer.writerow(("timestamp", "target", "leaves_before", "leaves_after", *ARMS))
        for row in csv.DictReader(source):
            now = datetime.fromisoformat(row["dteday"]) + timedelta(hours=int(row["hr"]))
            if now.year not in (2011, 2012) or (last_stamp and now <= last_stamp):
                raise ValueError("Unexpected year or timestamp order")
            if last_stamp and last_stamp.year == 2011 and now.year == 2012:
                save_state(HERE/"state_2011.json", tree, ftrl, global_weights, last_stamp, last_count)
            lag = last_count if last_stamp and now - last_stamp == HOUR else None
            working = bool(int(row["workingday"]))
            tags = location_tags(now, working, lag)
            bits = feature_bits(now, working, lag)
            base = ftrl.forecast(tags)
            visit = tree.forecast(base, bits)
            forecasts = (base, visit.prediction, mixture_forecast(base, global_weights))
            width = tree.leaves
            least = min(least, *forecasts)
            greatest = max(greatest, *forecasts)
            # This row's count is first used after all three forecasts are fixed.
            count = int(row["cnt"])
            y = int(count >= 200)
            if now.year == 2012:
                score(groups, "2012", forecasts, y)
                score(groups, now.strftime("%Y-%m"), forecasts, y)
            ftrl.update(tags, base, y)
            global_weights += log_ratios(base, y)
            tree.update(visit, y)
            if tree.leaves != width:
                event = tree.events[-1]
                event.update(date=now.isoformat(), name=FEATURE_NAMES[event["feature"]])
            if now.year == 2012:
                writer.writerow((now.isoformat(), y, width, tree.leaves, *forecasts))
            year_ends[str(now.year)] = {
                "timestamp": now.isoformat(), "n_cumulative": tree.seen, "leaf_count": tree.leaves,
                "candidate_sides_updated_cumulative": tree.side_updates,
                "deployed_edges_updated_cumulative": tree.edge_updates,
                "ftrl_tag_updates_cumulative": ftrl.work,
            }
            last_stamp, last_count = now, count
    save_state(HERE/"state_2012.json", tree, ftrl, global_weights, last_stamp, last_count)
    return {"source_sha256": EXPECTED_HASH, "year_end_snapshots": year_ends,
            "scored_groups": summarize(groups), "promotions": tree.events,
            "observed_range_all_forecasts": [least, greatest]}


def check_primary():
    observations = 0
    largest_difference = 0.0
    with (HERE/"hourly.csv").open() as ours, (HERE.parent/"hourly_predictions.csv").open() as primary:
        for a, b in zip(csv.DictReader(ours), csv.DictReader(primary), strict=True):
            assert a["timestamp"] == b["timestamp"] and a["target"] == b["target"]
            largest_difference = max(largest_difference, abs(float(a["ftrl"]) - float(b["logistic"])))
            observations += 1
    assert largest_difference <= 1e-14 and observations == 8734
    return {"aligned_2012_timestamps_and_labels": observations,
            "maximum_absolute_ftrl_forecast_difference": largest_difference}


def main():
    lock = LOCK if LOCK.exists() else Path(tempfile.gettempdir())/"growing-bike-benchmark.lock"
    with lock.open("rb" if LOCK.exists() else "a+b") as token:
        fcntl.flock(token, fcntl.LOCK_EX)
        start = time.perf_counter()
        outcome = run()
        elapsed = time.perf_counter() - start
    outcome["primary_replay"] = check_primary()
    rss_divisor = 1024**2 if sys.platform == "darwin" else 1024
    outcome["receipt"] = {
        "chronological_run_seconds": elapsed,
        "process_peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / rss_divisor,
        "python": sys.version.split()[0], "numpy": np.__version__,
        "sha256": {p.name: checksum(p) for p in (HERE/"DESIGN.md", HERE/"residual_tree.py",
                     HERE/"run.py", HERE/"checkpoint.py", HERE.parent/"features.py",
                     HERE.parent/"benchmark.py", HERE/"hourly.csv", HERE/"state_2011.json",
                     HERE/"state_2012.json")}}
    (HERE/"metrics.json").write_text(json.dumps(outcome, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"events": len(outcome["promotions"]), "2012": outcome["scored_groups"]["2012"],
                      "runtime": elapsed}))


if __name__ == "__main__":
    main()
