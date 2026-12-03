"""Check the Beijing deployment with an offline sum over model trajectories.

From raw hours, rebuild the features, FTRL and likelihood-based split schedule.
For each cut leaf, integrate offsets and recursively integrate all admissible
post-deployment prunings. Only scalar path likelihoods enter the local total.
"""
from bisect import bisect_right
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
EVAL = ROUND / "evaluation"
sys.path.insert(0, str(ROUND.parent / "checks"))
from replay_traffic import likelihoods, OFFSETS, FINE, schedule, served_losses

DEPLOY = datetime(2010, 4, 1)
EDGES = (12.5, 25, 50, 75, 100, 150, 225)


def read_source(archive):
    readings = {}
    with ZipFile(archive) as data:
        csv_file, = (f for f in data.namelist() if f.lower().endswith(".csv"))
        with data.open(csv_file) as source, io.TextIOWrapper(source, encoding="utf-8-sig") as lines:
            for row in csv.DictReader(lines):
                stamp = datetime(*(int(row[k]) for k in ("year", "month", "day", "hour")))
                field = row["pm2.5"].strip()
                value = int(field) if field not in {"NA", ""} else None
                assert value is None or value >= 0
                readings.setdefault(stamp, value)
    return readings


def predictors(readings):
    stamps = sorted(t for t, value in readings.items() if value is not None)
    labels = np.array([int(readings[t] >= 100) for t in stamps])
    features, logits, previous = [], [], []
    ftrl = {}
    for t, label in zip(stamps, labels):
        lag = readings.get(t - timedelta(hours=1))
        previous.append(lag)
        bucket = len(EDGES) + 1 if lag is None else bisect_right(EDGES, lag)
        month, hour, day = t.month, t.hour, t.weekday()
        weekday = day < 5
        features.append(
            [hour >= edge for edge in range(1, 24)] + [month >= edge for edge in range(2, 13)]
            + [weekday, day == 5, day == 6]
            + [lag is not None and lag >= edge for edge in EDGES] + [lag is None]
        )
        ids = list(enumerate(((), hour, month, 0 if weekday else day-4, bucket,
                              (hour, weekday), (hour, bucket), (month, bucket))))
        logit = sum(ftrl.get(i, (0., 0., 0.))[2] for i in ids)
        logits.append(logit)
        gradient = 1. / (1. + math.exp(-logit)) - float(label)
        for i in ids:
            n, z, weight = ftrl.get(i, (0., 0., 0.))
            new_n = n + gradient**2
            z += gradient - (math.sqrt(new_n) - math.sqrt(n)) * weight / .2
            new_weight = -z / (1 + (1 + math.sqrt(new_n)) / .2)
            ftrl[i] = (new_n, z, new_weight)
    return stamps, labels, np.array(features), np.array(logits), previous


def combine(left, right):
    return float(math.log(2) - np.logaddexp(-left, -right))


def offset_loss(prior, increments):
    """Marginal negative log likelihood of the full sequence of increments."""
    return float(np.logaddexp.reduce(prior) - np.logaddexp.reduce(prior + increments.sum(axis=0)))


def reconstruct(coarse, bits, splits, cut):
    routes, gate_counts = {}, {}

    def visit(address, rows, inherited, at_cut_leaf=False):
        cut_index = rows.searchsorted(cut)
        split_row, feature = splits.get(address, (len(bits), None))
        before = rows[:rows.searchsorted(split_row, side="right")]
        after = rows[len(before):]
        # Whole cut-leaf trajectory under perfectly frozen routing.
        frozen = offset_loss(inherited + coarse[rows[:cut_index]].sum(axis=0), coarse[rows[cut_index:]])
        if feature is None:
            hard = local = frozen
        else:
            child_hard, child_local = 0., 0.
            for side in (0, 1):
                past = before[bits[before, feature] == side]
                future = after[bits[after, feature] == side]
                child = address + str(side)
                window_leaf = split_row < cut and splits.get(child, (len(bits), None))[0] >= cut
                hard_nats, local_nats = visit(child, future, coarse[past].sum(axis=0), window_leaf)
                child_hard += hard_nats
                child_local += local_nats
            hard, local = child_hard, child_local
            if split_row >= cut:
                early = offset_loss(inherited + coarse[before[:cut_index]].sum(axis=0),
                                    coarse[before[cut_index:]])
                retained = offset_loss(inherited + coarse[before].sum(axis=0), coarse[after])
                hard += early
                local = early + combine(retained, child_local)
                gate_counts[address] = len(after)
        if at_cut_leaf:
            routes[address] = dict(n=int(len(rows)-cut_index), hard=hard, local=local, frozen=frozen)
        return hard, local

    visit("", np.arange(len(bits)), np.zeros(len(OFFSETS)), splits.get("", (len(bits), None))[0] >= cut)
    return routes, gate_counts


def check_ledger(stamps, labels, previous, cut, rows, routes, totals, promotions):
    expected = json.loads((EVAL / "results.json").read_text())
    assert [(p["row"], p["time"], p["feature"]) for p in promotions] == [
        (e["sample"], e["timestamp"], e["feature"]) for e in expected["events"]
    ]
    sums = {address: dict.fromkeys(totals, 0.) for address in routes}
    by_route = {}
    with gzip.open(EVAL / "predictions.csv.gz", "rt") as file:
        ledger = csv.DictReader(file)
        for i, address in enumerate(rows, cut):
            row = next(ledger)
            assert int(row["sample"]) == 1 + i
            assert datetime.fromisoformat(row["timestamp"]) == stamps[i]
            assert int(row["target"]) == labels[i]
            assert (int(row["previous_pm25"]) if row["previous_pm25"] else None) == previous[i]
            node = int(row["cut_leaf"])
            assert by_route.setdefault(address, node) == node
            for arm in totals:
                prob = float(row["p_" + arm])
                sums[address][arm] -= math.log(prob) if labels[i] else math.log1p(-prob)
        assert next(ledger, None) is None
    assert len(set(by_route.values())) == len(routes)
    largest = max(abs(sums[a][k] - routes[a][k]) for a in sums for k in totals)
    reported = max(abs(totals[k] - expected["cumulative_log_loss"][k]) for k in totals)
    assert largest < 1e-7 and reported < 1e-7
    return dict(cut_node_ids=by_route, max_route_loss_error=largest, max_total_loss_error=reported)


def main():
    archive = EVAL / "data/beijing.zip"
    source = read_source(archive)
    stamps, labels, bits, logits, previous = predictors(source)
    cut = next(i for i, stamp in enumerate(stamps) if stamp >= DEPLOY)
    coarse = likelihoods(logits, labels, OFFSETS)
    splits = schedule(bits, coarse, likelihoods(logits, labels, FINE))
    routes, gates = reconstruct(coarse, bits, splits, cut)
    totals = {arm: math.fsum(row[arm] for row in routes.values()) for arm in ("hard", "local", "frozen")}
    totals["global"] = combine(totals["hard"], totals["frozen"])
    totals["ftrl"] = -float(coarse[cut:, 2].sum())
    # The global predictor's realized loss on each route depends on visit order.
    hard = served_losses(bits, coarse, splits, len(bits))[cut:]
    frozen = served_losses(bits, coarse, splits, cut)[cut:]
    joint = np.logaddexp(-np.cumsum(hard), -np.cumsum(frozen)) - math.log(2)
    global_losses = -np.diff(joint, prepend=0.0)
    row_addresses = []
    for i in range(cut, len(bits)):
        address = ""
        while address not in routes:
            _, j = splits[address]
            address += str(int(bits[i, j]))
        row_addresses.append(address)
    addresses = np.array(row_addresses)
    for address, route in routes.items():
        mask = addresses == address
        assert mask.sum() == route["n"]
        route["global"] = float(global_losses[mask].sum())
        route["ftrl"] = float(-coarse[cut:, 2][mask].sum())
        route["local_minus_global"] = route["local"] - route["global"]
    delta = totals["local"] - totals["global"]
    assert abs(delta - sum(row["local_minus_global"] for row in routes.values())) < 1e-7
    flat = sum(combine(row["hard"], row["frozen"]) for row in routes.values())
    result = dict(warmup=cut, scored=len(labels)-cut,
                  archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                  missing_labels_in_source=sum(v is None for v in source.values()),
                  missing_lag_at_scored_hour=sum(v is None for v in previous[cut:]),
                  total_nats=totals, local_minus_global=delta,
                  local_minus_flat=totals["local"]-flat, flat_minus_global=flat-totals["global"],
                  cut_leaves=routes, post_cut_gate_visits=gates,
                  promotions=[dict(row=i+1, time=stamps[i].isoformat(), feature=j, address=a)
                              for a,(i,j) in sorted(splits.items(), key=lambda item:item[1])])
    result["ledger_check"] = check_ledger(stamps, labels, previous, cut, row_addresses,
                                          routes, totals, result["promotions"])
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
