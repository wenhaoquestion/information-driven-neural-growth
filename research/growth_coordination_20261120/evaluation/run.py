"""Replay the locked I-94 protocol with the project's original learners."""
import argparse
import copy
import csv
from datetime import datetime, timedelta
import fcntl
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
APP = ROOT / "research/continuation_20261120/application"
sys.path[:0] = [str(APP), str(APP / "shared_offset")]
from benchmark import LOCK, OnlineLogistic, location_tags, logloss
from branch import CalibratedGrowth, Leaf
from features import FEATURE_NAMES, feature_bits
import numpy as np

CUT = datetime(2016, 1, 1)
HOUR = timedelta(hours=1)
ARCHIVE_HASH = "b99aeabcbd6cc86f642da3a79d90883425798f58abd3b3302da2fa19dda73768"
MEMBER = "Metro_Interstate_Traffic_Volume.csv.gz"
ARMS = ("ftrl", "growing", "frozen", "mixture")
FIELDS = ("sample", "timestamp", "traffic_volume", "target", "previous_hour_volume",
          "p_ftrl", "p_growing", "p_frozen", "p_mixture",
          "growing_leaves_before", "growing_leaves_after")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_inputs(archive):
    lock = json.loads((HERE / "protocol_lock.json").read_text())
    for path, expected in lock["sha256"].items():
        if sha256(ROOT / path) != expected:
            raise ValueError(f"Changed locked input: {path}")
    if sha256(archive) != ARCHIVE_HASH:
        raise ValueError(f"Archive SHA-256 mismatch, expected {ARCHIVE_HASH}")


def observations(archive):
    first = {}
    repeated = set()
    conflicts = set()
    raw_rows = 0
    with ZipFile(archive) as bundle, bundle.open(MEMBER) as member, \
         gzip.open(member, "rt", encoding="utf-8", newline="") as lines:
        for row in csv.DictReader(lines):
            stamp = datetime.fromisoformat(row["date_time"])
            volume = int(row["traffic_volume"])
            if volume < 0 or (stamp.minute, stamp.second, stamp.microsecond) != (0, 0, 0):
                raise ValueError(f"Invalid hourly observation at {stamp}")
            raw_rows += 1
            if stamp in first:
                repeated.add(stamp)
                if first[stamp] != volume:
                    conflicts.add(stamp)
            else:
                first[stamp] = volume
    quality = dict(raw_rows=raw_rows, retained_hours=len(first),
                   discarded_duplicate_rows=raw_rows-len(first),
                   timestamps_with_duplicates=len(repeated),
                   timestamps_with_conflicting_volumes=len(conflicts))
    return sorted(first.items()), quality


def predicate_name(j):
    name = FEATURE_NAMES[j]
    if name.startswith("previous_hour_rentals>="):
        limit = int(name.split(">=")[1]) * 20
        return f"previous_hour_vehicles>={limit}"
    return "monday_to_friday" if name == "working_day" else name


def buffers(tree):
    leaves = [node for node in tree.nodes if isinstance(node, Leaf)]
    return {
        "leaves": len(leaves),
        "allocated_candidate_slots": len(leaves) * tree.j,
        "served_weights_bytes": sum(leaf.weights.nbytes for leaf in leaves),
        "search_arrays_bytes": sum(leaf.searches.nbytes + leaf.branch_counts.nbytes
                                   + leaf.null_grid.nbytes for leaf in leaves),
        "tree_candidate_index_bytes": tree.arange.nbytes,
    }


class Losses:
    def __init__(self):
        self.positive = 0
        self.losses = {arm: [] for arm in ARMS}

    def add(self, losses, y):
        self.positive += y
        for arm in ARMS:
            self.losses[arm].append(losses[arm])

    def summary(self):
        delta = math.fsum(g-f for g, f in zip(self.losses["growing"], self.losses["frozen"]))
        return {"n": len(self.losses["growing"]), "positive": self.positive,
                "cumulative_log_loss": {arm: math.fsum(xs) for arm, xs in self.losses.items()},
                "paired_nats": delta}


def mixture_forecast(growing, frozen, log_odds):
    if growing == frozen:
        return frozen
    small = math.exp(-abs(log_odds))
    if log_odds >= 0:
        return (growing + small * frozen) / (1 + small)
    return (small * growing + frozen) / (1 + small)


def replay(records, writer):
    base = OnlineLogistic()
    growing = CalibratedGrowth(len(FEATURE_NAMES), cap=32, alpha=.05)
    frozen = None
    last_stamp = last_volume = None
    events = []
    whole = Losses()
    months = {}
    coverage = {phase: dict(n=0, positive=0, first=None, last=None, missing_lag=0)
                for phase in ("warmup", "evaluation")}
    state_at_cut = {}
    candidate_updates = {"growing": 0, "frozen": 0}
    leaf_hours = 0
    changed_predictions = 0
    first_different = None
    mixture_log_odds = 0.
    for sample, (stamp, volume) in enumerate(records, 1):
        deployed = stamp >= CUT
        phase = "evaluation" if deployed else "warmup"
        width = 1 + len(growing.events)
        if deployed and frozen is None:
            if not coverage["warmup"]["n"]:
                raise ValueError("Empty warm-up")
            frozen = copy.deepcopy(growing)
            frozen.cap = width
            state_at_cut = buffers(frozen)
        previous = last_volume if last_stamp is not None and stamp-last_stamp == HOUR else None
        scaled_lag = None if previous is None else previous // 20
        weekday = stamp.weekday() < 5
        bits = feature_bits(stamp, weekday, scaled_lag)
        tags = location_tags(stamp, weekday, scaled_lag)
        q = base.forecast(tags)
        pg, leaf_g = growing.forecast(q, bits)
        if deployed:
            pf, leaf_f = frozen.forecast(q, bits)
            if width == frozen.cap and pg != pf:
                raise AssertionError("Forecasts differ before the first deployment split")
            pm = mixture_forecast(pg, pf, mixture_log_odds)
        y = int(volume >= 4000)
        stamp_text = stamp.isoformat()
        part = coverage[phase]
        part["n"] += 1
        part["positive"] += y
        part["first"] = part["first"] or stamp_text
        part["last"] = stamp_text
        part["missing_lag"] += int(previous is None)
        if deployed:
            realized = {arm: logloss(p, y) for arm, p in zip(ARMS, (q, pg, pf, pm))}
            whole.add(realized, y)
            month = stamp.strftime("%Y-%m")
            if month not in months:
                months[month] = Losses()
            months[month].add(realized, y)
            mixture_log_odds += realized["frozen"] - realized["growing"]
            if pg != pf:
                changed_predictions += 1
                first_different = first_different or stamp_text
            leaf_hours += width
            candidate_updates["growing"] += growing.j * int(width < growing.cap)
            candidate_updates["frozen"] += frozen.j * int(len(frozen.events)+1 < frozen.cap)
            frozen.update(q, bits, y, leaf_f)
        growing.update(q, bits, y, leaf_g)
        base.update(tags, q, y)
        if len(growing.events)+1 != width:
            event = growing.events[-1]
            events.append({**event, "timestamp": stamp_text, "phase": phase,
                           "predicate": predicate_name(event["feature"])})
        if deployed:
            writer.writerow((sample, stamp_text, volume, y, previous, q, pg, pf, pm,
                             width, len(growing.events)+1))
        last_stamp, last_volume = stamp, volume

    if frozen is None or len(frozen.events)+1 != frozen.cap or frozen.seen != growing.seen:
        raise AssertionError("Invalid deployment fork or updates")
    summary = whole.summary()
    n = summary["n"]
    totals = summary["cumulative_log_loss"]
    mixture_exact = math.log(2) - float(np.logaddexp(-totals["growing"], -totals["frozen"]))
    if abs(totals["mixture"] - mixture_exact) > 1e-8:
        raise AssertionError("Sequential mixture disagrees with joint likelihood")
    return {
        **coverage, "cumulative_log_loss": totals, "mean_log_loss": {k: v/n for k,v in totals.items()},
        "primary": {"cumulative_nats": summary["paired_nats"], "mean_nats": summary["paired_nats"]/n},
        "monthly": {k: v.summary() for k, v in months.items()},
        "leaves": {"at_deployment": frozen.cap, "growing_final": len(growing.events)+1,
                   "frozen_final": len(frozen.events)+1},
        "events": events, "different_forecasts": changed_predictions, "first_different": first_different,
        "cost": {"candidates_per_leaf": growing.j,
                 "paired_arms_share_one_ftrl": True, "ftrl_final_active_coordinates": len(base.state),
                 "ftrl_coordinate_updates_during_deployment": 8*n,
                 "deployment_candidate_side_updates": candidate_updates,
                 "mean_growing_leaves_at_forecast": leaf_hours/n,
                 "at_deployment_per_tree": state_at_cut, "growing_final": buffers(growing),
                 "frozen_final": buffers(frozen)},
        "mixture_excess_over_better_arm_nats": totals["mixture"]-min(totals["growing"], totals["frozen"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE / "data/metro.zip")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    check_inputs(args.archive)
    records, quality = observations(args.archive)
    args.out.mkdir(parents=True, exist_ok=True)
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with (args.out / "predictions.csv.gz").open("wb") as target, \
             gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as compressed, \
             io.TextIOWrapper(compressed, encoding="utf-8", newline="") as lines:
            writer = csv.writer(lines)
            writer.writerow(FIELDS)
            result = replay(records, writer)
    result.update(archive_sha256=ARCHIVE_HASH, data_quality=quality,
                  protocol_sha256=sha256(HERE / "PROTOCOL.md"), run_sha256=sha256(Path(__file__)),
                  predictions_sha256=sha256(args.out / "predictions.csv.gz"),
                  environment={"python": sys.version.split()[0], "numpy": np.__version__})
    (args.out / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({k: result[k] for k in ("primary", "leaves", "evaluation")}, indent=2))


if __name__ == "__main__":
    main()
