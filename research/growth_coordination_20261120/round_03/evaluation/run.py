"""Score the locked full-year Jersey City forecast comparison."""
import argparse
import copy
import csv
from datetime import datetime, timedelta, timezone
import fcntl
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
APP = ROOT/"research/continuation_20261120/application"
sys.path[:0] = [str(ROUND/"prototype"), str(ROUND/"checks"), str(APP), str(APP/"shared_offset")]
from benchmark import LOCK, OnlineLogistic, location_tags, logloss
from branch import CalibratedGrowth
from epoch import make_policy
from features import FEATURE_NAMES, feature_bits
from fixed_bank import FixedBank
from score import ARMS, MODES, Scoreboard
import numpy as np

EO107 = datetime.fromisoformat("2020-03-21T21:00:00-04:00")
HOUR = timedelta(hours=1)
FIELDS = ("sample", "timestamp", "count", "previous_count", "target", "cut_leaf",
          *(f"p_{arm}" for arm in ARMS), "p_fixed_bank",
          *(f"{mode}_{key}" for mode in MODES for key in
            ("leaf","gate_path","width_before","width_after")))


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def validate_inputs():
    for lock_name in ("protocol_lock.json", "detector_lock.json", "source_amendment_lock.json"):
        locked = json.loads((HERE/lock_name).read_text())
        for name, expected in locked["sha256"].items():
            path = ROOT/name
            if path in (ROUND/"BRIEF.md", ROUND/"prototype/API.md"):
                path = HERE/"registration"/path.relative_to(ROUND)
            if digest(path) != expected:
                raise ValueError(f"Locked input changed: {name}")
    manifest = json.loads((HERE/"data/source_manifest.json").read_text())
    if digest(HERE/"data/hourly_counts.csv.gz") != manifest["hourly_counts_sha256"]:
        raise ValueError("Derived count stream does not match source manifest")
    return manifest


def predicate(j):
    name = FEATURE_NAMES[j]
    if name.startswith("previous_hour_rentals>="):
        return f"previous_starts>={int(name.split('>=')[1])//5}"
    return "monday_to_friday" if name == "working_day" else name


def cut_paths(tree):
    leaves = {}
    def walk(i, route):
        node = tree.nodes[i]
        if isinstance(node, tuple):
            j, left = node
            for side in (0,1):
                walk(left+side, [*route, [predicate(j), bool(side)]])
        else:
            leaves[str(i)] = route
    walk(0, [])
    return leaves


def accounting():
    return dict(n=0, positive=0, zero=0, missing_lag=0, first=None, last=None)


def observe_coverage(state, stamp, count, lag, y):
    state["n"] += 1
    state["positive"] += y
    state["zero"] += int(count == 0)
    state["missing_lag"] += int(lag is None)
    state["first"] = state["first"] or stamp
    state["last"] = stamp


def replay(reader, writer):
    warm = CalibratedGrowth(len(FEATURE_NAMES), cap=32, alpha=.05)
    base = OnlineLogistic()
    models = frozen = book = fixed_bank = None
    bank_losses = []
    last_instant = last_count = None
    warm_events = []
    coverage = {phase: accounting() for phase in ("warmup", "evaluation")}
    for sample, row in enumerate(reader, 1):
        stamp_text = row["timestamp"]
        stamp = datetime.fromisoformat(stamp_text)
        if stamp.utcoffset() is None or stamp.year not in (2019, 2020):
            raise ValueError(f"Unexpected timestamp: {stamp_text}")
        instant = stamp.astimezone(timezone.utc)
        if last_instant is not None and instant <= last_instant:
            raise ValueError("Non-increasing physical time")
        lag = last_count if last_instant is not None and instant-last_instant == HOUR else None
        if lag != (int(row["previous_count"]) if row["previous_count"] else None):
            raise ValueError(f"Lag does not match prior available physical hour: {stamp_text}")
        deployed = stamp.year == 2020
        if deployed and models is None:
            frozen = copy.deepcopy(warm)
            frozen.cap = len(warm.events)+1
            models = {mode: make_policy(warm, mode) for mode in MODES}
            book = Scoreboard(warm)
            fixed_bank = FixedBank(warm)
            routes = cut_paths(warm)
        weekday = stamp.weekday() < 5
        scaled = None if lag is None else lag*5
        bits = feature_bits(stamp, weekday, scaled)
        tags = location_tags(stamp, weekday, scaled)
        q = base.forecast(tags)
        if deployed:
            pf, cut_leaf = frozen.forecast(q, bits)
            bank_p, bank_ticket = fixed_bank.forecast(q, bits)
            assert bank_ticket[0] == cut_leaf
            forecasts = {}
            for mode, model in models.items():
                p, visit = model.forecast(q, bits)
                forecasts[mode] = (p, visit, len(model.local.hard.events)+1)
        else:
            _, warm_leaf = warm.forecast(q, bits)
            width = len(warm.events)+1
        # No forecast uses the target hour's trip count.
        count = int(row["count"])
        if count < 0:
            raise ValueError("Invalid hourly count")
        y = int(count >= 40)
        phase = "evaluation" if deployed else "warmup"
        observe_coverage(coverage[phase], stamp_text, count, lag, y)
        if deployed:
            period = "before_order" if stamp < EO107 else "from_order"
            probs = book.observe(stamp_text, y, q, pf, forecasts, cut_leaf=cut_leaf, period=period)
            record = dict(sample=sample, timestamp=stamp_text, count=count, previous_count=lag,
                          target=y, cut_leaf=cut_leaf)
            record.update({f"p_{arm}": probs[arm] for arm in ARMS})
            record["p_fixed_bank"] = bank_p
            bank_losses.append(logloss(bank_p, y))
            fixed_bank.update(q, y, bank_ticket)
            for mode, model in models.items():
                _, visit, before = forecasts[mode]
                model.update(q, bits, y, visit)
                events = model.local.hard.events
                after = len(events)+1
                if after != before:
                    event = events[-1]
                    book.promotion(mode, {**event, "timestamp": stamp_text,
                                          "predicate": predicate(event["feature"])})
                record[f"{mode}_leaf"] = visit.route.leaf_id
                record[f"{mode}_gate_path"] = ",".join(str(s.node_id) for s in visit.route.steps)
                record[f"{mode}_width_before"] = before
                record[f"{mode}_width_after"] = after
            frozen.update(q, bits, y, cut_leaf)
            writer.writerow(record)
        else:
            warm.update(q, bits, y, warm_leaf)
            if len(warm.events)+1 != width:
                event = warm.events[-1]
                warm_events.append({**event, "node_id": warm_leaf, "timestamp": stamp_text,
                                    "predicate": predicate(event["feature"])})
        base.update(tags, q, y)
        last_instant, last_count = instant, count
    if coverage["warmup"]["n"] != 8758 or coverage["evaluation"]["n"] != 8782:
        raise ValueError(f"Expected complete eligible hourly coverage, got {coverage}")
    results = book.finish(models, frozen)
    bank_nats = math.fsum(bank_losses)
    results["secondary_fixed_bank"] = {
        "registered_in": "round_03/BRIEF.md", "n": len(bank_losses),
        "cumulative_nats": bank_nats, "mean_nats": bank_nats/len(bank_losses),
        "frozen_minus_bank_nats": results["overall"]["cumulative_log_loss"]["frozen"]-bank_nats,
        "ftrl_minus_bank_nats": results["overall"]["cumulative_log_loss"]["ftrl"]-bank_nats,
        "epoch_shared_minus_bank_nats": results["overall"]["cumulative_log_loss"]["epoch_shared"]-bank_nats,
        "leaves": len(fixed_bank.banks), "candidate_side_updates": warm.j*len(bank_losses),
        "component_forecasts": (1+warm.j)*len(bank_losses),
        "per_leaf_arrays_bytes_total": fixed_bank.numeric_bytes,
        "shared_feature_index_and_offsets_bytes": fixed_bank.features.nbytes+fixed_bank.offsets.nbytes,
    }
    results.update(**coverage, warm_splits=warm_events, warm_leaf_routes=routes,
                   ftrl={"active_coordinates_final": len(base.state),
                         "deployment_coordinate_updates": 8*coverage["evaluation"]["n"]})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    manifest = validate_inputs()
    args.out.mkdir(parents=True, exist_ok=True)
    ledger = args.out/"predictions.csv.gz"
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with gzip.open(HERE/"data/hourly_counts.csv.gz", "rt", encoding="utf-8", newline="") as data, \
             ledger.open("wb") as target, gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as gz, \
             io.TextIOWrapper(gz, encoding="utf-8", newline="") as lines:
            writer = csv.DictWriter(lines, fieldnames=FIELDS)
            writer.writeheader()
            result = replay(csv.DictReader(data), writer)
    result.update(protocol_sha256=digest(HERE/"PROTOCOL.md"),
                  source_manifest_sha256=digest(HERE/"data/source_manifest.json"),
                  hourly_counts_sha256=manifest["hourly_counts_sha256"], predictions_sha256=digest(ledger),
                  code_sha256={p.name: digest(p) for p in
                               (HERE/"run.py", HERE/"score.py", HERE/"source.py",
                                ROUND/"prototype/epoch.py", ROUND/"checks/fixed_bank.py")},
                  environment={"python": sys.version.split()[0], "numpy": np.__version__})
    (args.out/"results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"primary": result["primary"], "totals": result["overall"]["cumulative_log_loss"]},
                     indent=2))


if __name__ == "__main__":
    main()
