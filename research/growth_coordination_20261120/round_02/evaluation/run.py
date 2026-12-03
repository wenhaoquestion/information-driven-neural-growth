"""Replay the prospectively specified Beijing deployment and retain every scored forecast."""
import argparse
import copy
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import fcntl
import gzip
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
ROOT = COORD.parents[1]
APP = ROOT / "research/continuation_20261120/application"
sys.path[:0] = [str(APP), str(APP / "shared_offset"), str(COORD / "reversible"), str(ROOT)]
from benchmark import LOCK, OnlineLogistic, location_tags, logloss
from branch import CalibratedGrowth
from features import FEATURE_NAMES, feature_bits
from reversible import ReversibleGrowth
from diagnostics import ARMS, Diagnostics
from research.growth_coordination_20261120.evaluation.run import mixture_forecast, sha256
import numpy as np

ARCHIVE_SHA256 = "40cdd29c24918e855133dce280ff59779bb0b5852898e05bafcf422a4cc0a175"
MEMBER = "PRSA_data_2010.1.1-2014.12.31.csv"
START, CUT, END = datetime(2010, 1, 1), datetime(2010, 4, 1), datetime(2015, 1, 1)
HOUR = timedelta(hours=1)
FIELDS = ("sample","timestamp","pm25","target","previous_pm25","cut_leaf","hard_leaf",
          "gate_path","p_ftrl","p_frozen","p_hard","p_global","p_local","leaves_before","leaves_after")


def check_inputs(archive):
    for name, expected in json.loads((HERE / "protocol_lock.json").read_text())["sha256"].items():
        if sha256(ROOT / name) != expected:
            raise ValueError(f"Locked input changed: {name}")
    if sha256(archive) != ARCHIVE_SHA256:
        raise ValueError(f"Expected UCI archive SHA-256 {ARCHIVE_SHA256}")


def read_observations(archive):
    first, repeated, conflicts = {}, set(), set()
    raw_rows = 0
    with ZipFile(archive) as bundle, bundle.open(MEMBER) as file, \
         io.TextIOWrapper(file, encoding="utf-8", newline="") as lines:
        for row in csv.DictReader(lines):
            stamp = datetime(*(int(row[key]) for key in ("year", "month", "day", "hour")))
            if not START <= stamp < END:
                raise ValueError(f"Unexpected timestamp {stamp}")
            raw_rows += 1
            field = row["pm2.5"].strip()
            value = None
            if field not in ("", "NA"):
                number = Decimal(field)
                if not number.is_finite() or number < 0 or number != number.to_integral_value():
                    raise ValueError(f"Invalid concentration {field} at {stamp}")
                value = int(number)
            if stamp in first:
                repeated.add(stamp)
                if first[stamp] != value:
                    conflicts.add(stamp)
            else:
                first[stamp] = value
    quality = {"raw_rows": raw_rows, "distinct_timestamps": len(first),
               "duplicate_rows": raw_rows-len(first), "repeated_timestamps": len(repeated),
               "conflicting_timestamps": len(conflicts)}
    for phase, lo, hi in (("warmup", START, CUT), ("evaluation", CUT, END)):
        values = [value for stamp, value in first.items() if lo <= stamp < hi]
        expected = (hi-lo) // HOUR
        quality[phase] = {"calendar_hours": expected, "absent_timestamps": expected-len(values),
                          "missing_readings": values.count(None), "zero_readings": values.count(0)}
    return sorted((t, v) for t, v in first.items() if v is not None), quality


def predicate(j):
    raw = FEATURE_NAMES[j]
    if raw.startswith("previous_hour_rentals>="):
        return f"previous_pm25>={int(raw.split('>=')[1])/2:g}"
    return "monday_to_friday" if raw == "working_day" else raw


def cut_routes(tree):
    paths = {}
    def descend(node_id, prefix):
        node = tree.nodes[node_id]
        if isinstance(node, tuple):
            feature, left = node
            for side in (0, 1):
                descend(left+side, [*prefix, [predicate(feature), bool(side)]])
        else:
            paths[node_id] = prefix
    descend(0, [])
    return paths


class Scores:
    def __init__(self):
        self.by_arm = {arm: [] for arm in ARMS}
        self.positive = 0

    def add(self, losses, y):
        self.positive += y
        for arm in ARMS:
            self.by_arm[arm].append(losses[arm])

    def summary(self):
        delta = math.fsum(a-b for a,b in zip(self.by_arm["local"], self.by_arm["global"]))
        return {"n": len(self.by_arm["local"]), "positive": self.positive,
                "cumulative_log_loss": {arm: math.fsum(xs) for arm, xs in self.by_arm.items()},
                "local_minus_global_nats": delta}


def replay(records, writer):
    base = OnlineLogistic()
    hard = CalibratedGrowth(len(FEATURE_NAMES), cap=32, alpha=.05)
    local = frozen = diagnostics = None
    last_stamp = last_pm25 = None
    log_hard_odds = 0.
    monthly = {}
    scores = Scores()
    events = []
    coverage = {phase: dict(n=0, positive=0, first=None, last=None, missing_lag=0)
                for phase in ("warmup","evaluation")}
    for sample, (stamp, concentration) in enumerate(records, 1):
        deployed = stamp >= CUT
        phase = "evaluation" if deployed else "warmup"
        if deployed and local is None:
            if not coverage["warmup"]["n"]:
                raise ValueError("Empty warm-up")
            frozen = copy.deepcopy(hard)
            frozen.cap = len(frozen.events)+1
            local = ReversibleGrowth.at_deployment(hard)
            hard = local.hard
            paths = cut_routes(frozen)
            diagnostics = Diagnostics(frozen)
        lag = last_pm25 if last_stamp is not None and stamp-last_stamp == HOUR else None
        model_lag = None if lag is None else 2*lag
        weekday = stamp.weekday() < 5
        bits = feature_bits(stamp, weekday, model_lag)
        tags = location_tags(stamp, weekday, model_lag)
        q = base.forecast(tags)
        width = len(hard.events)+1
        cut_leaf = None
        if deployed:
            pl, visit = local.forecast(q, bits)
            hard_leaf = visit.leaf_id
            ph = visit.hard_probability
            pf, cut_leaf = frozen.forecast(q, bits)
            pg = mixture_forecast(ph, pf, log_hard_odds)
            probabilities = {"ftrl": q, "frozen": pf, "hard": ph, "local": pl, "global": pg}
        else:
            _, hard_leaf = hard.forecast(q, bits)
        y = int(concentration >= 100)
        stamp_text = stamp.isoformat()
        part = coverage[phase]
        part["n"] += 1
        part["positive"] += y
        part["first"] = part["first"] or stamp_text
        part["last"] = stamp_text
        part["missing_lag"] += int(lag is None)
        if deployed:
            losses = {arm: logloss(p, y) for arm, p in probabilities.items()}
            scores.add(losses, y)
            month = stamp_text[:7]
            if month not in monthly:
                monthly[month] = Scores()
            monthly[month].add(losses, y)
            diagnostics.observe(cut_leaf, visit, probabilities, losses, width, hard.cap, y, local)
            log_hard_odds += losses["frozen"]-losses["hard"]
            local.update(q, bits, y, visit)
            frozen.update(q, bits, y, cut_leaf)
        else:
            hard.update(q, bits, y, hard_leaf)
        base.update(tags, q, y)
        after = len(hard.events)+1
        if after != width:
            split = hard.events[-1]
            event = {**split, "node": hard_leaf, "cut_leaf": cut_leaf, "timestamp": stamp_text,
                     "predicate": predicate(split["feature"]), "phase": phase}
            events.append(event)
            if deployed:
                diagnostics.promote(event)
        if deployed:
            gate_path = ",".join(str(step.node_id) for step in visit.steps)
            writer.writerow((sample, stamp_text, concentration, y, lag, cut_leaf, hard_leaf,
                             gate_path, q, pf, ph, pg, pl, width, after))
        last_stamp, last_pm25 = stamp, concentration

    if local is None:
        raise ValueError("Empty deployment")
    detail = diagnostics.finish(local, frozen)
    for leaf in detail["by_cut_leaf"]:
        leaf["route_at_deployment"] = paths[leaf["cut_leaf"]]
    gates = detail["gates"]
    cuts_with_gates = {gate["cut_leaf"] for gate in gates}
    nested = sum(gate["parent_gate_node"] is not None for gate in gates)
    assert len(gates) == len(cuts_with_gates)+nested
    summary = scores.summary()
    n = summary["n"]
    detail["cost"].update(ftrl_final_active_coordinates=len(base.state),
                          ftrl_deployment_coordinate_updates=8*n)
    totals = summary["cumulative_log_loss"]
    delta = summary["local_minus_global_nats"]
    return {
        **coverage, **detail, "events": events,
        "topology": {"post_deployment_promotions": len(gates),
                     "distinct_promoted_cut_leaves": len(cuts_with_gates), "nested_promotions": nested},
        "leaves": {"at_deployment": frozen.cap, "frozen_final": len(frozen.events)+1,
                   "hard_final": len(hard.events)+1},
        "cumulative_log_loss": totals, "mean_log_loss": {k:v/n for k,v in totals.items()},
        "primary": {"cumulative_nats": delta, "mean_nats": delta/n},
        "global_final_log_hard_odds": log_hard_odds,
        "monthly": {k: v.summary() for k,v in monthly.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE/"data/beijing.zip")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    check_inputs(args.archive)
    records, quality = read_observations(args.archive)
    args.out.mkdir(parents=True, exist_ok=True)
    ledger = args.out / "predictions.csv.gz"
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with ledger.open("wb") as file, gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0) as gz, \
             io.TextIOWrapper(gz, encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            result = replay(records, writer)
    result.update(data_quality=quality, archive_sha256=ARCHIVE_SHA256, predictions_sha256=sha256(ledger),
                  run_sha256=sha256(Path(__file__)), diagnostics_sha256=sha256(HERE/"diagnostics.py"),
                  protocol_sha256=sha256(HERE/"PROTOCOL.md"),
                  environment={"python": sys.version.split()[0], "numpy": np.__version__})
    (args.out/"results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ("primary", "topology", "leaves", "cumulative_log_loss")}, indent=2))


if __name__ == "__main__":
    main()
