"""Independent likelihood and chronology audit of the five locked deployment arms."""
import csv
from collections import defaultdict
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

import numpy as np


HERE = Path(__file__).resolve().parent
COORDINATION = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(COORDINATION / "checks"))
from replay_traffic import FINE, OFFSETS, likelihoods, schedule, served_losses


def loss_path(increments, initial):
    log_masses = np.vstack((initial, initial + np.cumsum(increments, axis=0)))
    return -np.diff(np.logaddexp.reduce(log_masses, axis=1))


def equal_mix_losses(left_loss, right_loss):
    """First difference of the equal-prior joint log likelihood at every prefix."""
    if np.array_equal(left_loss, right_loss):
        return left_loss.copy()
    joined = np.logaddexp(-np.cumsum(left_loss), -np.cumsum(right_loss)) - math.log(2)
    return -np.diff(joined, prepend=0.0)


def local_gate_losses(bits, coarse, promotions, deploy):
    """Build the recursive mixture prefix by prefix on each post-split sequence."""
    gate_details = {}

    def visit(address, rows, prior):
        stop, feature = promotions.get(address, (len(bits), None))
        before = rows[rows <= stop]
        observed_losses = loss_path(coarse[before], prior)
        if feature is None:
            return observed_losses
        after = rows[rows > stop]
        active_child_loss = np.empty(len(after))
        for side in range(2):
            historical = before[bits[before, feature] == side]
            inherited = coarse[historical].sum(axis=0)
            mask = bits[after, feature] == side
            active_child_loss[mask] = visit(address + str(side), after[mask], inherited)
        if stop < deploy:
            return np.r_[observed_losses, active_child_loss]
        retained = prior + coarse[before].sum(axis=0)
        parent_loss = loss_path(coarse[after], retained)
        mixture_loss = equal_mix_losses(parent_loss, active_child_loss)
        gate_details[address] = dict(rows=after, born=stop, parent_loss=parent_loss,
                                     child_loss=active_child_loss, mixture_loss=mixture_loss)
        return np.r_[observed_losses, mixture_loss]

    n = len(coarse)
    return visit("", np.arange(n), np.zeros(len(OFFSETS))), gate_details


def ftrl_and_inputs(stamps, concentrations):
    """Build one online base path and the 45 tested bits in raw pollutant units."""
    edges = (25, 50, 100, 150, 200, 300, 450)
    learned = {}
    logits, bits, labels, lags = [], [], [], []
    for stamp in stamps:
        lag = concentrations.get(stamp - timedelta(hours=1))
        lags.append(lag)
        thresholds = [lag is not None and 2 * lag >= edge for edge in edges]
        h, m, d = stamp.hour, stamp.month, stamp.weekday()
        weekday = d < 5
        bucket = 8 if lag is None else sum(thresholds)
        bits.append([h >= j for j in range(1, 24)] + [m >= j for j in range(2, 13)]
                    + [weekday, d == 5, d == 6] + thresholds + [lag is None])
        daytype = 0 if weekday else d - 4
        keys = list(enumerate([(), (h,), (m,), (daytype,), (bucket,), (h, weekday),
                               (h, bucket), (m, bucket)]))
        logit = sum(learned.get(key, (0., 0., 0.))[2] for key in keys)
        logits.append(logit)
        y = int(concentrations[stamp] >= 100)
        labels.append(y)
        gradient = 1 / (1 + math.exp(-logit)) - y
        for key in keys:
            n, z, weight = learned.get(key, (0., 0., 0.))
            updated = n + gradient**2
            z += gradient - (math.sqrt(updated) - math.sqrt(n)) * weight / .2
            learned[key] = (updated, z, -z / (1 + (1 + math.sqrt(updated)) / .2))
    return np.asarray(logits), np.asarray(bits), np.asarray(labels), lags


def read_source(archive):
    with ZipFile(archive) as data:
        members = [name for name in data.namelist() if name.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError(f"Expected a single CSV, found {members}")
        with data.open(members[0]) as member, io.TextIOWrapper(member, encoding="utf-8-sig") as lines:
            groups = defaultdict(list)
            for row in csv.DictReader(lines):
                stamp = datetime(*(int(row[field]) for field in ("year", "month", "day", "hour")))
                value = row["pm2.5"].strip()
                reading = None if value in ("", "NA") else int(value)
                if reading is not None and reading < 0:
                    raise ValueError(f"Negative concentration at {stamp}")
                groups[stamp].append(reading)
    return {stamp: values[0] for stamp, values in groups.items()}, groups


def independent_loss_paths(stamps, observations, cut):
    logits, bits, labels, lags = ftrl_and_inputs(stamps, observations)
    coarse = likelihoods(logits, labels, OFFSETS)
    fine = likelihoods(logits, labels, FINE)
    promotions = schedule(bits, coarse, fine)
    hard = served_losses(bits, coarse, promotions, len(labels))[cut:]
    fixed = served_losses(bits, coarse, promotions, cut)[cut:]
    local, details = local_gate_losses(bits, coarse, promotions, cut)
    paths = {"ftrl": -coarse[cut:, 2], "hard": hard, "frozen": fixed,
             "global": equal_mix_losses(hard, fixed), "local": local[cut:]}
    return labels, lags, bits, coarse, fine, promotions, details, paths


def tree_addresses(promotions):
    node_ids = {"": 0}
    for address, _ in sorted(promotions.items(), key=lambda item: item[1][0]):
        assert address in node_ids
        node_ids[address + "0"] = len(node_ids)
        node_ids[address + "1"] = len(node_ids)
    return node_ids


def tree_path(bits, promotions, i):
    address = ""
    path = []
    while address in promotions and promotions[address][0] < i:
        path.append(address)
        _, feature = promotions[address]
        address += str(int(bits[feature]))
    return address, path


def verify_files(results):
    expected = json.loads((HERE / "protocol_lock.json").read_text())["sha256"]
    root = COORDINATION.parents[1]
    for name, digest in expected.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
    names = {"archive": "data/beijing.zip", "run": "run.py", "diagnostics": "diagnostics.py", "protocol": "PROTOCOL.md",
             "predictions": "predictions.csv.gz"}
    for key, name in names.items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == results[key + "_sha256"], name


def close(actual, expected, atol=1e-7):
    if not math.isclose(actual, expected, abs_tol=atol, rel_tol=0):
        raise AssertionError(f"Difference at {actual} vs expected {expected}, tolerance {atol}")


def verify_ledger(ledger, stamps, values, cut, labels, lags, bits, events, paths):
    ids = tree_addresses(events)
    warm = {addr: pair for addr, pair in events.items() if pair[0] < cut}
    post = sorted(idx for idx, _ in events.values() if idx >= cut)
    event_rows = {i for i, _ in events.values()}
    errors = dict.fromkeys(paths, 0.)
    cut_leaves = []
    for i in range(cut, len(stamps)):
        row = next(ledger)
        stamp = stamps[i]
        assert int(row["sample"]) == i + 1 and datetime.fromisoformat(row["timestamp"]) == stamp
        assert int(row["pm25"]) == values[stamp] and int(row["target"]) == labels[i]
        assert (int(row["previous_pm25"]) if row["previous_pm25"] else None) == lags[i]
        deployed_leaf, _ = tree_path(bits[i], warm, i)
        hard_leaf, hard_path = tree_path(bits[i], events, i)
        cut_leaves.append(ids[deployed_leaf])
        assert int(row["cut_leaf"]) == ids[deployed_leaf] and int(row["hard_leaf"]) == ids[hard_leaf]
        gates = [str(ids[a]) for a in hard_path if a not in warm]
        assert row["gate_path"] == ",".join(gates)
        width = 1 + len(warm) + sum(j < i for j in post)
        assert int(row["leaves_before"]) == width and int(row["leaves_after"]) == width + (i in event_rows)
        for arm, losses in paths.items():
            loss = losses[i - cut]
            p = math.exp(-loss) if labels[i] else -math.expm1(-loss)
            errors[arm] = max(errors[arm], abs(float(row["p_" + arm]) - p))
        if not post or i <= post[0]:
            assert float(row["p_hard"]) == float(row["p_frozen"])
        if len(post) < 2 or i <= post[1]:
            close(float(row["p_global"]), float(row["p_local"]), 1e-10)
    assert next(ledger, None) is None
    for error in errors.values():
        close(error, 0., 1e-9)
    return np.array(cut_leaves), errors


def verify_aggregates(results, stamps, cut, labels, lags, paths, cut_leaves):
    n = len(labels) - cut
    months = np.array([date.strftime("%Y-%m") for date in stamps[cut:]])
    assert set(months) == results["monthly"].keys()
    for label, section in (("warmup", slice(0, cut)), ("evaluation", slice(cut, None))):
        part = results[label]
        times = stamps[section]
        assert part["n"] == len(times) and part["positive"] == sum(labels[section])
        assert datetime.fromisoformat(part["first"]) == times[0] and datetime.fromisoformat(part["last"]) == times[-1]
        assert part["missing_lag"] == sum(value is None for value in lags[section])
    for arm, losses in paths.items():
        cumulative = math.fsum(losses)
        close(cumulative, results["cumulative_log_loss"][arm])
        close(cumulative / n, results["mean_log_loss"][arm])
    contrasts = paths["local"] - paths["global"]
    signed = math.fsum(contrasts)
    close(signed, results["primary"]["cumulative_nats"])
    close(signed/n, results["primary"]["mean_nats"])
    for month, reported in results["monthly"].items():
        mask = (months == month)
        assert int(mask.sum()) == reported["n"]
        assert int(labels[cut:][mask].sum()) == reported["positive"]
        for arm, losses in paths.items():
            close(math.fsum(losses[mask]), reported["cumulative_log_loss"][arm])
        close(math.fsum(contrasts[mask]), reported["local_minus_global_nats"])
    cut_rows = {int(row["cut_leaf"]): row for row in results["by_cut_leaf"]}
    assert set(cut_leaves) <= set(cut_rows)
    for leaf, reported in cut_rows.items():
        mask = (cut_leaves == leaf)
        assert int(mask.sum()) == reported["n"]
        for arm, losses in paths.items():
            close(math.fsum(losses[mask]), reported["cumulative_log_loss"][arm])
    return signed


def verify_coverage(groups, reported):
    raw_count = sum(len(r) for r in groups.values())
    computed = dict(raw_rows=raw_count, distinct_timestamps=len(groups), duplicate_rows=raw_count-len(groups),
                    repeated_timestamps=sum(len(v) > 1 for v in groups.values()),
                    conflicting_timestamps=sum(len(set(v)) > 1 for v in groups.values()))
    start, deploy, end = datetime(2010, 1, 1), datetime(2010, 4, 1), datetime(2015, 1, 1)
    for phase, lo, hi in (("warmup", start, deploy), ("evaluation", deploy, end)):
        hours = (hi-lo) // timedelta(hours=1)
        segment = [groups.get(lo + timedelta(hours=i)) for i in range(hours)]
        computed[phase] = {"calendar_hours": hours, "absent_timestamps": segment.count(None),
                           "missing_readings": sum(v is not None and v[0] is None for v in segment),
                           "zero_readings": sum(v is not None and v[0] == 0 for v in segment)}
    assert computed == reported


def verify_promotions(results, stamps, cut, bits, coarse, fine, promotions, details):
    ids = tree_addresses(promotions)
    warm = {a: e for a, e in promotions.items() if e[0] < cut}
    names = [f"hour>={h}" for h in range(1, 24)] + [f"month>={m}" for m in range(2, 13)]
    names += ["monday_to_friday", "saturday", "sunday"]
    names += [f"previous_pm25>={t}" for t in (12.5, 25, 50, 75, 100, 150, 225)] + ["previous_hour_missing"]
    ordered = sorted(promotions, key=lambda a: promotions[a][0])
    recorded = results["events"]
    assert len(recorded) == len(ordered)
    active_rows = defaultdict(list)
    for i in range(len(bits)):
        leaf, _ = tree_path(bits[i], promotions, i)
        active_rows[leaf].append(i)
    for event, address in zip(recorded, ordered):
        i, feature = promotions[address]
        assert event["sample"] == i+1 and event["feature"] == feature and event["node"] == ids[address]
        assert event["predicate"] == names[feature]
        assert event["depth"] == len(address) and event["timestamp"] == stamps[i].isoformat()
        assert event["phase"] == ("warmup" if i < cut else "evaluation")
        rows = np.array(active_rows[address])
        assert rows[-1] == i and event["visits"] == len(rows)
        score = -fine[rows].sum(axis=0).max() - len(rows) / 2048.
        for side in (0, 1):
            subset = rows[bits[rows, feature] == side]
            assert len(subset) >= 16
            score += np.logaddexp.reduce(coarse[subset].sum(axis=0)) - math.log(5)
        d = len(address)
        threshold = math.log(45 * (2**d) * (d+1) * (d+2) / .05)
        close(score, event["log_evidence"])
        close(threshold, event["threshold"], 1e-12)
        assert score >= threshold
    assert len(warm)+1 == results["leaves"]["at_deployment"] == results["leaves"]["frozen_final"]
    assert len(promotions)+1 == results["leaves"]["hard_final"] <= 32
    gates = {g["node"]: g for g in results["gates"]}
    assert set(gates) == {ids[a] for a in details}
    warm_ids = tree_addresses(warm)
    cut_ids = {node for address, node in warm_ids.items() if address not in warm}
    assert cut_ids == {group["cut_leaf"] for group in results["by_cut_leaf"]}
    post_roots = sum(ids[a] in cut_ids for a in details)
    assert results["topology"] == {"post_deployment_promotions": len(details), "distinct_promoted_cut_leaves": post_roots,
                                  "nested_promotions": len(details) - post_roots}
    depth_counts = np.zeros(len(stamps)-cut, dtype=int)
    for address, state in details.items():
        p = gates[ids[address]]
        i = state["born"]
        cut_leaf, _ = tree_path(bits[i], warm, i)
        assert ids[cut_leaf] == p["cut_leaf"]
        ancestor_gates = [a for a in details if len(a) < len(address) and address.startswith(a)]
        parent = ids[max(ancestor_gates, key=len)] if ancestor_gates else None
        assert parent == p["parent_gate_node"]
        assert len(state["rows"]) == p["subsequent_visits"]
        depth_counts[state["rows"] - cut] += 1
        parent_loss = math.fsum(state["parent_loss"])
        child_loss = math.fsum(state["child_loss"])
        close(parent_loss, p["parent_nats"])
        close(child_loss, p["child_subtree_nats"])
        close(math.fsum(state["mixture_loss"]), p["mixture_nats"])
        close(child_loss - parent_loss, p["child_minus_parent_nats"])
        odds = parent_loss - child_loss
        close(odds, p["final_log_child_odds"])
        close(math.exp(-np.logaddexp(0, -odds)), p["final_child_weight"], 1e-9)
    cost = results["cost"]
    assert int(depth_counts.max()) == cost["maximum_gates_on_one_path"]
    assert int(np.count_nonzero(depth_counts)) == cost["rows_with_any_gate"]
    assert int(depth_counts.sum()) == cost["standalone_arms"]["local"]["retained_parent_forecasts_and_updates"]
    assert len(details)*48 == cost["retained_gate_numeric_bytes"]
    for key, leaves in (("cut_tree", len(warm)+1), ("final_frozen_tree", len(warm)+1), ("final_hard_tree", len(promotions)+1)):
        calibration = leaves*5*8
        search = leaves*((45*2*5 + 33)*8 + 45*2*np.dtype(int).itemsize)
        index = 45*np.dtype(int).itemsize
        assert cost[key] == dict(leaves=leaves, served_weights_bytes=calibration, allocated_search_arrays_bytes=search,
                                 candidate_index_bytes=index, total_bytes=calibration+search+index)
    before = np.ones(len(stamps)-cut, dtype=int)*(1+len(warm))
    for state in details.values():
        before[state["born"]+1-cut:] += 1
    close(float(before.mean()), cost["mean_growing_leaves_before_forecast"])
    assert before.max() == cost["peak_growing_leaves_before_forecast"]
    searches = 45 * np.count_nonzero(before < 32)
    for arm in ("hard", "local", "global", "ftrl", "frozen"):
        assert cost["standalone_arms"][arm]["candidate_side_updates"] == (0 if arm in ("ftrl", "frozen") else searches)


def main():
    results = json.loads((HERE / "results.json").read_text())
    verify_files(results)
    observations, groups = read_source(HERE / "data/beijing.zip")
    verify_coverage(groups, results["data_quality"])
    stamps = sorted(stamp for stamp in observations if observations[stamp] is not None)
    cut = next(i for i, stamp in enumerate(stamps) if stamp >= datetime(2010, 4, 1))
    lock = COORDINATION.parent / "pivot_20261024" / "TRAINING.lock"
    with lock.open("rb") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        labels, lags, bits, coarse, fine, events, details, paths = independent_loss_paths(stamps, observations, cut)
    with gzip.open(HERE / "predictions.csv.gz", "rt", newline="") as ledger:
        cut_leaves, errors = verify_ledger(csv.DictReader(ledger), stamps, observations, cut, labels, lags,
                                           bits, events, paths)
    signed = verify_aggregates(results, stamps, cut, labels, lags, paths, cut_leaves)
    verify_promotions(results, stamps, cut, bits, coarse, fine, events, details)
    print(json.dumps({"verified": True, "scored_hours": len(stamps)-cut, "split_events": len(events),
                      "post_deployment_gates": len(details), "local_minus_global_nats": signed,
                      "max_probability_error": errors}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
