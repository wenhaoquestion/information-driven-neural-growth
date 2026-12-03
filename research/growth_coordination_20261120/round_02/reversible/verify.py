"""Audit promotion times and every cumulative loss prefix by batch likelihoods.

The reference starts from the recorded stream specification. It discovers
eligible crossings on each leaf's future visit subsequence and resolves the
global leaf cap chronologically. It scores offset posteriors by differencing
joint log marginals, and gates by composing the two joints at their birth.
"""

import hashlib
import heapq
import json
import math
from pathlib import Path
import random

import numpy as np


HERE = Path(__file__).resolve().parent
LOG2 = math.log(2)
COARSE = np.arange(-2., 3.)
FINE = np.linspace(-2., 2., 33)
WARM, SCORED, PULSE = 288, 4800, 1024
SEEDS = range(64800, 64840)
CONDITIONS = ("mixed", "persistent", "transient")


def stream(seed, condition):
    bits = np.empty((WARM + SCORED, 2), dtype=int)
    outcomes = np.empty(WARM + SCORED, dtype=int)
    for k in range(WARM):
        a, b = k % 2, (k // 2) % 2
        bits[k] = a, b
        outcomes[k] = a if k < 32 else (k // 4) % 2
    generator = random.Random(seed)
    p_high = 1 / (1 + math.exp(-1))
    for i in range(SCORED):
        a, b = generator.getrandbits(1), generator.getrandbits(1)
        u = generator.random()
        bits[WARM + i] = a, b
        active = i < PULSE or condition == "persistent" or (condition == "mixed" and a == seed % 2)
        truth = (p_high if b else 1 - p_high) if active else .5
        outcomes[WARM + i] = u < truth
    return bits, outcomes


def cumulative(values):
    return np.r_[0., np.cumsum(values)]


def log_joint(trials, ones, grid):
    """Offset log likelihoods from integer counts, with incoming base 0.5."""
    return ones[:, None] * grid - trials[:, None] * np.logaddexp(0., grid)


def marginal(trials, ones):
    return np.logaddexp.reduce(log_joint(trials, ones, COARSE), axis=1) - math.log(len(COARSE))


def first_split(rows, depth, bits, y, alpha):
    if len(rows) < 32:
        return None
    ages = np.arange(1, len(rows) + 1)
    threshold = math.log(bits.shape[1] / alpha) + depth * LOG2 + math.log((depth + 1) * (depth + 2))
    ones = np.cumsum(y[rows])
    null = log_joint(ages, ones, FINE).max(axis=1) + ages / 2048.
    best = None
    for j, side in enumerate(bits[rows].T):
        right = np.cumsum(side)
        eligible = np.minimum(right, ages - right) >= 16
        if not np.any(eligible):
            continue
        right_ones = np.cumsum(y[rows] * side)
        joint = marginal(right, right_ones) + marginal(ages - right, ones - right_ones)
        evidence = joint - null
        hits = np.flatnonzero(eligible & (evidence >= threshold))
        if hits.size:
            i = int(hits[0])
            candidate = (int(rows[i]), -float(evidence[i]), j, i + 1)
            if best is None or candidate < best:
                best = candidate
    return best


def split_history(bits, y, *, cap, alpha):
    groups = {"": np.arange(len(bits))}
    history = {}
    schedule = []

    def search(address):
        event = first_split(groups[address], len(address), bits, y, alpha)
        if event is not None:
            heapq.heappush(schedule, (*event, address))

    if cap > 1:
        search("")
    while schedule and len(history) < cap - 1:
        stop, neg_evidence, j, visits, address = heapq.heappop(schedule)
        history[address] = dict(index=stop, feature=j, visits=visits, evidence=-neg_evidence)
        if len(history) < cap - 1:
            later = groups[address][groups[address] > stop]
            for side in (0, 1):
                child = address + str(side)
                groups[child] = later[bits[later, j] == side]
                search(child)
    return history


def reference_losses(bits, y, history, warm):
    """Predictive log marginals for any nesting of pre/post-cut promotions."""
    gates = {}

    def score(address, rows, birth_n, birth_ones):
        n_visits = np.arange(len(rows) + 1) + birth_n
        ones = np.r_[0, np.cumsum(y[rows])] + birth_ones
        parent = np.diff(marginal(n_visits, ones))
        event = history.get(address)
        if event is None:
            return parent, parent, parent
        stop, j = event["index"], event["feature"]
        n = np.searchsorted(rows, stop, side="right")
        before, after = rows[:n], rows[n:]
        hard, fixed, local = [parent.copy() for _ in range(3)]
        for side in (0, 1):
            # The child inherits its shadow from the current leaf's fresh
            # search rows through the split, independent of that leaf's prior.
            shadow = before[bits[before, j] == side]
            descendants = np.flatnonzero(bits[after, j] == side) + n
            child = score(address + str(side), rows[descendants], len(shadow), y[shadow].sum())
            hard[descendants], local[descendants] = child[0], child[2]
            if stop < warm:
                fixed[descendants] = child[1]
        if stop >= warm:
            parent_joint = cumulative(parent[n:])
            branch_joint = cumulative(local[n:])
            served_joint = np.logaddexp(parent_joint, branch_joint) - LOG2
            local[n:] = np.diff(served_joint)
            gates[address] = {"visits": len(after), "log_child_odds": float(branch_joint[-1] - parent_joint[-1])}
        return hard, fixed, local

    totals = score("", np.arange(len(bits)), 0, 0)
    hard, frozen, local = [-cumulative(values[warm:]) for values in totals]
    global_mix = LOG2 - np.logaddexp(-hard, -frozen)
    return {"hard": hard, "frozen": frozen, "local": local, "global": global_mix}, gates


def close(actual, expected, label, tolerance=1e-7):
    difference = np.abs(np.asarray(actual) - np.asarray(expected))
    error = float(np.max(difference))
    if not error <= tolerance:
        raise AssertionError(f"{label}: maximum error {error:g} exceeds {tolerance:g}")
    return error


def expected_events(history):
    ids = {"": 0}
    events = []
    for k, (address, entry) in enumerate(history.items()):
        d = len(address)
        events.append({
            "address": address, "node_id": ids[address], "depth": d, "feature": entry["feature"],
            "visits": entry["visits"], "sample": entry["index"] + 1, "log_evidence": entry["evidence"],
            "threshold": math.log(2 / .05) + d * LOG2 + math.log((d + 1) * (d + 2)),
        })
        ids[address + "0"], ids[address + "1"] = 2 * k + 1, 2 * k + 2
    return events


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_seed(seed, condition, recorded, served):
    bits, y = stream(seed, condition)
    history = split_history(bits, y, cap=32, alpha=.05)
    path, gates = reference_losses(bits, y, history, WARM)
    errors = {"split_scores": 0.}
    for actual, expected in zip(recorded["events"], expected_events(history), strict=True):
        for field in ("address", "node_id", "depth", "sample", "feature", "visits"):
            assert actual[field] == expected[field], (seed, condition, field, actual, expected)
        for field in ("threshold", "log_evidence"):
            err = close(actual[field], expected[field], field)
            errors["split_scores"] = max(errors["split_scores"], err)
    for arm, values in path.items():
        assert len(served[arm]) == SCORED + 1
        errors[arm + "_loss"] = close(served[arm], values, f"{seed} {condition} {arm}")
        for key, a, b in (("all", 0, SCORED), ("first_1024", 0, PULSE),
                          ("remaining_3776", PULSE, SCORED)):
            err = close(recorded["loss_sum"][key][arm], values[b] - values[a], "recorded period")
            errors["recorded_period"] = max(errors.get("recorded_period", 0.), err)
    # Given the locked two-bit design, the warm root routes on A and any
    # later gate lives in exactly one deployment leaf. This makes a second,
    # algebraically distinct check available from just the two hard/frozen
    # loss differences on A=0 and A=1. Unpromoted leaves contribute 0.
    assert [(addr, ev["index"], ev["feature"]) for addr, ev in history.items()
            if ev["index"] < WARM] == [("", 31, 0)]
    assert all(k in ("0", "1") and history[k]["feature"] == 1 for k in gates)
    new_splits = [ev for ev in history.values() if ev["index"] >= WARM]
    assert len(new_splits) == recorded["cost"]["postcut_promotions"] == len(gates)
    gate_visits = sum(state["visits"] for state in gates.values())
    assert gate_visits == recorded["cost"]["local_gate_visits"] == recorded["cost"]["visits_to_any_local_gate"]
    assert recorded["cost"]["candidate_side_updates"] == SCORED * bits.shape[1]
    incremental = np.diff(path["hard"] - path["frozen"])
    local_form = path["frozen"].copy()
    route_error = 0.
    for side in (0, 1):
        delta = cumulative(incremental * (bits[WARM:, 0] == side))
        local_form += LOG2 - np.logaddexp(0., -delta)
        route_error = max(route_error, close(recorded["routes"][str(side)]["hard_minus_frozen_nats"],
                                             delta[-1], "conditional hard minus frozen"))
    errors["route_delta"] = route_error
    errors["separate_local_joints"] = close(local_form, path["local"], "product of local joints")
    return errors, len(gates), float(path["local"][-1] - path["global"][-1])


def main():
    # Import the runner only to obtain its actual forecasts and event log.
    # The reference generator, split search and loss calculation above have
    # no dependency on the runner, original tree, or gate implementation.
    from run import run_seed

    result_path = HERE / "results.json"
    reported = json.loads(result_path.read_text())
    maxima, per_condition = {}, {}
    for condition in CONDITIONS:
        deltas, promotions = [], []
        records = reported["conditions"][condition]["seeds"]
        for seed, row in zip(SEEDS, records, strict=True):
            assert row["seed"] == seed
            replayed, traces = run_seed(seed, condition, return_traces=True)
            assert row["events"] == replayed["events"]
            errors, count, delta = audit_seed(seed, condition, row, traces)
            for test, error in errors.items():
                maxima[test] = max(maxima.get(test, 0.), error)
            deltas.append(delta)
            promotions.append(count)
        mean = float(np.mean(deltas))
        radius = 1.96 * np.std(deltas, ddof=1) / math.sqrt(len(deltas))
        contrast = reported["conditions"][condition]["summary"]["loss"]["all"]["paired"]["local_minus_global"]
        claimed = contrast["cumulative_nats"]
        err = close([claimed["mean"], *claimed["paired_normal_95"]], [mean, mean - radius, mean + radius],
                    "primary cumulative contrast")
        maxima["primary_contrast"] = max(maxima.get("primary_contrast", 0.), err)
        per_condition[condition] = {
            "seeds": len(deltas), "total_postcut_promotions": sum(promotions),
            "local_minus_global_mean_cumulative_nats": mean,
            "paired_95_normal": [mean - radius, mean + radius],
            "local_wins_ties_losses": [
                sum(d < -1e-9 for d in deltas), sum(abs(d) <= 1e-9 for d in deltas),
                sum(d > 1e-9 for d in deltas)],
        }
    receipt = {
        "status": "PASS", "seeds_inclusive": [SEEDS[0], SEEDS[-1]],
        "matched_streams": len(SEEDS) * len(CONDITIONS),
        "postcut_prefixes_per_arm_including_empty": (SCORED + 1) * len(SEEDS) * len(CONDITIONS),
        "method": "Independent integer count likelihoods for every candidate prefix and leaf posterior. "
                  "Batch recursive gate joints and product of two deployment-route mixtures. "
                  "Compare all four arms with actual per-visit cumulative loss. "
                  "Verify addresses, IDs, features, row numbers, visits, thresholds and scores.",
        "largest_absolute_discrepancies": maxima, "conditions": per_condition,
        "sha256": {f: fingerprint(HERE / f) for f in ("PROTOCOL.md", "run.py", "results.json", "verify.py")},
    }
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    print(f"{receipt['matched_streams']} streams passed, maximum discrepancy {max(maxima.values()):.3g}")


if __name__ == "__main__":
    main()
