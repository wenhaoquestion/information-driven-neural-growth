"""Score the locked late-shift experiment, including every deployment label."""

import copy
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import statistics
import sys

import numpy as np

from epoch import MODES, make_policy
from branch import CalibratedGrowth, Leaf

HERE = Path(__file__).resolve().parent
APP = HERE.parents[2] / "continuation_20261120/application"
sys.path.insert(0, str(APP))
from benchmark import OnlineLogistic

WARMS = (256, 2048)
SEEDS = range(73200, 73224)
CONDITIONS = ("sustained", "transient", "null")
SCORED, ONSET, PULSE_END = 3072, 902, 1285
WINDOWS = {"all": SCORED, "pre": ONSET - 1, "pulse": PULSE_END - ONSET + 1, "tail": SCORED - PULSE_END}
ARMS = ("ftrl", "frozen") + tuple(f"{m}_{kind}" for m in MODES for kind in ("hard", "shared"))
PATHS = ARMS + tuple(f"{m}_local" for m in MODES)
GAIN = (math.exp(-1), math.exp(1))


def tags(x, z):
    return ((0,), (1, x), (2, z))


@lru_cache(maxsize=len(WARMS))
def warm_state(warm):
    ftrl = OnlineLogistic()
    tree = CalibratedGrowth(1, cap=32, alpha=.05)
    for k in range(warm):
        x, z, y = k % 2, (k // 2) % 2, (k // 4) % 2
        t, bits = tags(x, z), (x ^ z,)
        q = ftrl.forecast(t)
        _, leaf = tree.forecast(q, bits)
        tree.update(q, bits, y, leaf)
        ftrl.update(t, q, y)
    assert not tree.events and tree.nodes[0].visits == warm
    return ftrl, tree


def loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def numeric_state(policy):
    tree = policy.local.hard
    leaves = [node for node in tree.nodes if isinstance(node, Leaf)]
    array_bytes = sum(v.nbytes for leaf in leaves for v in vars(leaf).values() if isinstance(v, np.ndarray))
    gate_bytes = sum(g.weights.nbytes + 8 for g in policy.local.gates.values())
    return {
        "leaves_search_banks": len(leaves), "leaf_array_bytes": array_bytes,
        "tree_array_bytes": array_bytes + tree.arange.nbytes,
        "retained_gates": len(policy.local.gates), "retained_parent_and_odds_bytes": gate_bytes,
        "policy_odds_payload_bytes": 16,
        "shared_prior_numeric_bytes_excluding_counters": array_bytes + tree.arange.nbytes + gate_bytes + 16,
        "epoch_index_entries": len(tree.epoch_index),
    }


def run_seed(warm, seed, condition, return_traces=False):
    warm_ftrl, warm_tree = warm_state(warm)
    ftrl = copy.deepcopy(warm_ftrl)
    frozen = copy.deepcopy(warm_tree)
    frozen.cap = 1 + len(frozen.events)
    policies = {m: make_policy(warm_tree, m) for m in MODES}
    rng = random.Random(seed)
    totals = {window: dict.fromkeys(PATHS, 0.) for window in WINDOWS}
    traces = {arm: [0.] for arm in PATHS} if return_traces else None
    gated_visits = dict.fromkeys(MODES, 0)
    identity_error = dict.fromkeys(MODES, 0.)
    for s in range(1, SCORED + 1):
        x, z = rng.getrandbits(1), rng.getrandbits(1)
        u = rng.random()
        bit = x ^ z
        bits, t = (bit,), tags(x, z)
        q = ftrl.forecast(t)
        pf, frozen_id = frozen.forecast(q, bits)
        probabilities = {"ftrl": q, "frozen": pf}
        visits = {}
        for m, policy in policies.items():
            shared, visit = policy.forecast(q, bits)
            assert visit.frozen_probability == pf
            probabilities.update({f"{m}_hard": visit.hard_probability, f"{m}_shared": shared,
                                  f"{m}_local": visit.local_probability})
            visits[m] = visit
            gated_visits[m] += len(visit.route.steps)
        active = s >= ONSET and (condition == "sustained" or (condition == "transient" and s <= PULSE_END))
        p = q * GAIN[bit] / ((1 - q) + q * GAIN[bit]) if active else q
        y = int(u < p)
        window = "pre" if s < ONSET else "pulse" if s <= PULSE_END else "tail"
        full = totals["all"]
        for arm, prob in probabilities.items():
            v = loss(prob, y)
            full[arm] += v
            totals[window][arm] += v
            if return_traces:
                traces[arm].append(full[arm])
        for m, policy in policies.items():
            lf, lh, ll = full["frozen"], full[f"{m}_hard"], full[f"{m}_local"]
            global_loss = math.log(2.) - np.logaddexp(-lf, -lh)
            expected = math.log(2.) - np.logaddexp(-global_loss, -ll)
            identity_error[m] = max(identity_error[m], abs(float(expected) - full[f"{m}_shared"]))
            policy.update(q, bits, y, visits[m])
        frozen.update(q, bits, y, frozen_id)
        ftrl.update(t, q, y)
    assert max(identity_error.values()) < 1e-8
    modes = {}
    for m, policy in policies.items():
        tree = policy.local.hard
        events = []
        for event in tree.events[len(warm_tree.events):]:
            s = event["sample"] - warm
            delay = s - ONSET + 1 if condition != "null" and s >= ONSET else None
            events.append(dict(event, deployment_visit=s, delay_or_none=delay))
        assert len(events) <= 1
        first = events[0]["deployment_visit"] if events else None
        if first is None:
            timing = "no_opening"
        elif condition == "null":
            timing = "null_opening"
        elif first < ONSET:
            timing = "pre_onset"
        elif first <= PULSE_END:
            timing = "pulse_window"
        else:
            timing = "tail_window"
        modes[m] = {
            "events": events, "first_opening": first, "timing": timing,
            "candidate_side_updates": tree.candidate_side_updates,
            "cut_resets": tree.cut_resets, "epoch_resets": tree.epoch_resets,
            "shared_calibrator_visit_pairs": SCORED + gated_visits[m],
            "hard_calibrator_visit_pairs": SCORED, "local_gate_and_policy_mixture_visits": gated_visits[m],
            "max_prefix_identity_error": identity_error[m], "state": numeric_state(policy),
        }
    row = {"warm": warm, "seed": seed, "condition": condition, "warm_width": 1 + len(warm_tree.events),
           "loss": totals, "modes": modes, "ftrl_coordinate_updates": ftrl.work - warm_ftrl.work,
           "ftrl_final_coordinates": len(ftrl.state)}
    return (row, traces) if return_traces else row


def estimate(values):
    mu = statistics.mean(values)
    radius = 1.96 * statistics.stdev(values) / math.sqrt(len(values))
    return {"mean": mu, "paired_95_normal": [mu - radius, mu + radius],
            "wins_ties_losses": [sum(v < -1e-8 for v in values), sum(abs(v) <= 1e-8 for v in values),
                                 sum(v > 1e-8 for v in values)]}


def delays_stats(values):
    if not values:
        return {"n": 0}
    return {"n": len(values), "min": min(values), "median": statistics.median(values), "max": max(values)}


def summarize(rows, condition):
    paired = (("epoch_shared", "lifetime_shared"), ("epoch_shared", "reset_once_shared"),
              ("epoch_shared", "frozen"), ("epoch_shared", "ftrl"), ("epoch_hard", "lifetime_hard"),
              ("epoch_hard", "reset_once_hard"), ("reset_once_shared", "lifetime_shared"))
    outcomes = {}
    for window, n in WINDOWS.items():
        totals = [r["loss"][window] for r in rows]
        outcomes[window] = {
            "visit_count": n,
            "mean_cumulative_nats": {a: statistics.mean(v[a] for v in totals) for a in PATHS},
            "paired_cumulative_nats": {
                f"{a}_minus_{b}": estimate([v[a] - v[b] for v in totals]) for a, b in paired},
        }
    modes = {}
    for m in MODES:
        stats = [x["modes"][m] for x in rows]
        events = [e for r in stats for e in r["events"]]
        delays = [e["delay_or_none"] for e in events if e["delay_or_none"] is not None]
        timing = {k: sum(r["timing"] == k for r in stats) for k in
                  ("pre_onset", "pulse_window", "tail_window", "null_opening", "no_opening")}
        modes[m] = {
            "timing_counts": timing,
            "pre_boundary_openings_including_null": sum(e["deployment_visit"] < ONSET for e in events),
            "delays_to_first_open_after_onset": delays_stats(delays),
            "miss_by_pulse_end_excluding_preempted": None if condition == "null" else
                len(rows) - timing["pre_onset"] - timing["pulse_window"],
            "miss_by_horizon_excluding_preempted": None if condition == "null" else timing["no_opening"],
            "mean_costs": {k: statistics.mean(v[k] for v in stats) for k in
                           ("candidate_side_updates", "cut_resets", "epoch_resets", "shared_calibrator_visit_pairs",
                            "hard_calibrator_visit_pairs", "local_gate_and_policy_mixture_visits")},
            "mean_final_state": {k: statistics.mean(v["state"][k] for v in stats) for k in stats[0]["state"]},
            "max_shared_prior_prefix_error_nats": max(x["max_prefix_identity_error"] for x in stats),
        }
    return {"n_seeds": len(rows), "outcomes": outcomes, "detectors": modes}


def main():
    files = (HERE / "PROTOCOL.md", HERE / "study.py", HERE / "epoch.py", APP / "benchmark.py",
             APP / "shared_offset/branch.py", HERE.parents[1] / "reversible/reversible.py",
             HERE.parents[1] / "round_02/checks/shared_prior.py")
    result = {"python": platform.python_version(), "numpy": np.__version__, "seed_range": [SEEDS[0], SEEDS[-1]],
              "scored": SCORED, "onset": ONSET, "pulse_end_inclusive": PULSE_END, "reported_arms": ARMS,
              "auxiliary_arms": [f"{m}_local" for m in MODES],
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, "warm_ages": {}}
    for warm in WARMS:
        sections = {}
        for condition in CONDITIONS:
            rows = [run_seed(warm, seed, condition) for seed in SEEDS]
            sections[condition] = {"summary": summarize(rows, condition), "seeds": rows}
            print(f"Completed {len(rows)} paired seeds at W={warm}, {condition}", flush=True)
        for a, b, null in zip(*(sections[c]["seeds"] for c in CONDITIONS), strict=True):
            assert a["loss"]["pre"] == b["loss"]["pre"] == null["loss"]["pre"]
            assert a["loss"]["pulse"] == b["loss"]["pulse"]
        result["warm_ages"][str(warm)] = {"conditions": sections}
    (HERE / "results.json").write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
