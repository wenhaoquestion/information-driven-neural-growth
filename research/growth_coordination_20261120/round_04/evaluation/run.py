"""Compare matched bank-growth forecasts on the locked 2021–2022 continuation."""
import argparse
from collections import defaultdict
import copy
import csv
from datetime import datetime, timedelta, timezone
import fcntl
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
COORD = ROUND.parent
ROOT = COORD.parents[1]
APP = ROOT / "research/continuation_20261120/application"
sys.path[:0] = [str(ROUND/"prototype"), str(APP), str(APP/"shared_offset")]
from bank_growth import BankGrowth
from benchmark import LOCK, OnlineLogistic, location_tags
from branch import CalibratedGrowth
from features import FEATURE_NAMES, feature_bits
from fixed_bank import FixedBank
from score import ARMS, Scoreboard
import numpy as np

FIELDS = ("sample", "timestamp", "count", "previous_count", "target", "cut_leaf", "hard_leaf",
          "gate_path", "width_before", "width_after", *(f"p_{arm}" for arm in ARMS))
HOUR = timedelta(hours=1)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_inputs(counts):
    for filename in ("protocol_lock.json", "implementation_lock.json"):
        for name, expected in json.loads((HERE/filename).read_text())["sha256"].items():
            if digest(ROOT/name) != expected:
                raise ValueError(f"Registration mismatch: {name}")
    manifest = json.loads((HERE/"data/source_manifest.json").read_text())
    if counts.name == "hourly_counts.csv.gz":
        expected_hash = manifest["hourly_counts_sha256"]
    else:
        expected_hash = manifest["sensitivity_files"].get(counts.name)
    if digest(counts) != expected_hash:
        raise ValueError("Count series differs from source manifest")


class Timings:
    """Time only the specified model calls. Exclude scoring, I/O and feature creation."""
    def __init__(self):
        self.ns = defaultdict(int)

    def call(self, group, function, *args):
        start = time.perf_counter_ns()
        result = function(*args)
        self.ns[group] += time.perf_counter_ns()-start
        return result


def predicate(index):
    name = FEATURE_NAMES[index]
    if name.startswith("previous_hour_rentals>="):
        return f"previous_starts>={int(name.split('>=')[1])//5}"
    return "monday_to_friday" if name == "working_day" else name


def cut_paths(tree):
    paths = {}
    def walk(i, path):
        node = tree.nodes[i]
        if isinstance(node, tuple):
            index, left = node
            for side in (0, 1):
                walk(left+side, [*path, [predicate(index), bool(side)]])
        else:
            paths[str(i)] = path
    walk(0, [])
    return paths


def replay(reader, writer, times):
    base = OnlineLogistic()
    warm = CalibratedGrowth(len(FEATURE_NAMES), cap=32, alpha=.05)
    frozen = fixed = model = scores = None
    previous_utc = previous_count = None
    coverage = {phase: dict(n=0, positive=0, zero=0, missing_lag=0, first=None, last=None)
                for phase in ("warmup","evaluation")}
    warm_events = []
    for sample, row in enumerate(reader, 1):
        stamp_text = row["timestamp"]
        stamp = datetime.fromisoformat(stamp_text)
        if stamp.utcoffset() is None or not 2019 <= stamp.year <= 2022:
            raise ValueError(f"Unexpected timestamp: {stamp_text}")
        utc = stamp.astimezone(timezone.utc)
        if previous_utc is not None and utc <= previous_utc:
            raise ValueError("Timestamps must increase in physical time")
        lag = previous_count if previous_utc is not None and utc-previous_utc == HOUR else None
        if lag != (int(row["previous_count"]) if row["previous_count"] else None):
            raise ValueError(f"Wrong lag at {stamp_text}")
        deployed = stamp.year >= 2021
        if deployed and model is None:
            frozen = copy.deepcopy(warm)
            frozen.cap = len(warm.events)+1
            fixed = FixedBank(warm)
            model = BankGrowth(warm)
            scores = Scoreboard(warm)
            routes = cut_paths(warm)
        scaled = None if lag is None else lag*5
        weekday = stamp.weekday() < 5
        bits = feature_bits(stamp, weekday, scaled)
        tags = location_tags(stamp, weekday, scaled)
        if deployed:
            q = times.call("ftrl", base.forecast, tags)
            pf, leaf = times.call("frozen_single", frozen.forecast, q, bits)
            pb, ticket = times.call("matched_fixed", fixed.forecast, q, bits)
            pl, visit = times.call("growing_bank_with_guards", model.forecast, q, bits)
            before = len(model.tree.events)+1
            assert ticket[0] == leaf and pl == visit.local_probability
        else:
            q = base.forecast(tags)
            _, warm_leaf = warm.forecast(q, bits)
            before = len(warm.events)+1
        # Current-hour count is revealed only after all current forecasts are fixed.
        count = int(row["count"])
        if count < 0:
            raise ValueError("Negative trip count")
        y = int(count >= 40)
        stat = coverage["evaluation" if deployed else "warmup"]
        stat["n"] += 1
        stat["positive"] += y
        stat["zero"] += int(count == 0)
        stat["missing_lag"] += int(lag is None)
        stat["first"] = stat["first"] or stamp_text
        stat["last"] = stamp_text
        if deployed:
            phase = "before_expansion" if stamp_text[:10] < "2021-05-12" else "from_expansion"
            probs = scores.observe(stamp_text, y, q, pf, pb, leaf, visit, period=phase)
            times.call("growing_bank_with_guards", model.update, q, bits, y, visit)
            times.call("matched_fixed", fixed.update, q, y, ticket)
            times.call("frozen_single", frozen.update, q, bits, y, leaf)
            times.call("ftrl", base.update, tags, q, y)
            after = len(model.tree.events)+1
            if after != before:
                event = model.tree.events[-1]
                scores.promotion({**event, "predicate": predicate(event["feature"])})
            record = dict(sample=sample, timestamp=stamp_text, count=count, previous_count=lag, target=y,
                          cut_leaf=leaf, hard_leaf=visit.leaf_id, width_before=before, width_after=after,
                          gate_path=",".join(str(step.node_id) for step in visit.steps))
            record.update({f"p_{arm}": p for arm,p in probs.items()})
            writer.writerow(record)
        else:
            warm.update(q, bits, y, warm_leaf)
            if len(warm.events)+1 != before:
                event = warm.events[-1]
                warm_events.append({**event, "timestamp": stamp_text, "node_id": warm_leaf,
                                    "predicate": predicate(event["feature"])})
            base.update(tags, q, y)
        previous_count, previous_utc = count, utc
    if coverage["warmup"]["n"] != 17540 or coverage["evaluation"]["n"] != 17516:
        raise ValueError(f"Unexpected coverage: {coverage}")
    result = scores.finish(model)
    result.update(**coverage, warm_splits=warm_events, warm_leaf_routes=routes,
                  ftrl={"final_active_coordinates": len(base.state),
                        "deployment_coordinate_updates": 8*coverage["evaluation"]["n"]})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--counts", type=Path, default=HERE/"data/hourly_counts.csv.gz")
    args = parser.parse_args()
    check_inputs(args.counts)
    args.out.mkdir(parents=True, exist_ok=True)
    ledger = args.out/"predictions.csv.gz"
    times = Timings()
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        start = time.perf_counter()
        with gzip.open(args.counts, "rt", encoding="utf-8", newline="") as data, \
             ledger.open("wb") as file, gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0) as gz, \
             io.TextIOWrapper(gz, encoding="utf-8", newline="") as lines:
            writer = csv.DictWriter(lines, fieldnames=FIELDS)
            writer.writeheader()
            result = replay(csv.DictReader(data), writer, times)
        elapsed = time.perf_counter()-start
    n = result["evaluation"]["n"]
    timing = {"eligible_forecasts": n, "paired_replay_elapsed_seconds": elapsed,
              "deployment_model_call_seconds": {k:v/1e9 for k,v in times.ns.items()},
              "deployment_us_per_forecast_and_update": {k:v/(1000*n) for k,v in times.ns.items()},
              "scope": "Model call timings count forecast plus update, exclude common feature work, scoring, "
                       "I/O and cloning. The growing implementation computes all three bank policies together. "
                       "Whole replay includes warm-up, accounting and compressed ledger I/O, excluding lock wait."}
    result.update(source_manifest_sha256=digest(HERE/"data/source_manifest.json"),
                  hourly_counts_sha256=digest(args.counts), predictions_sha256=digest(ledger),
                  protocol_sha256=digest(HERE/"PROTOCOL.md"),
                  code_sha256={p.name: digest(p) for p in (HERE/"run.py", HERE/"score.py", HERE/"source.py",
                                                           ROUND/"prototype/bank_growth.py")},
                  environment={"python": sys.version.split()[0], "numpy": np.__version__})
    for filename, doc in (("results.json", result), ("timing.json", timing)):
        (args.out/filename).write_text(json.dumps(doc, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"primary": result["primary"], "totals": result["overall"]["cumulative_log_loss"]},
                     indent=2))


if __name__ == "__main__":
    main()
