"""Reproduce the paired synthetic study in PROTOCOL.md."""

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import statistics

import numpy as np

from reversible import CalibratedGrowth, ReversibleGrowth, SHARED_OFFSET, log_probability
from branch import Leaf


HERE = Path(__file__).resolve().parent
WARM, SCORED, PULSE = 256, 2400, 512
SEEDS = range(53200, 53240)
CONDITIONS = ("lasting", "transient", "control")
ARMS = ("hard", "frozen", "reversible")
PAIRS = (("hard", "frozen"), ("reversible", "hard"), ("reversible", "frozen"))
PERIODS = ("all", "first_512", "remaining_1888")
PLUS = 1 / (1 + math.exp(-1))


def stream(seed, condition):
    rng = random.Random(seed)
    for t in range(1, WARM + SCORED + 1):
        bit = rng.getrandbits(1)
        u = rng.random()
        active = t > WARM and (condition == "lasting" or
                               (condition == "transient" and t <= WARM + PULSE))
        truth = (PLUS if bit else 1 - PLUS) if active else .5
        yield (bit,), int(u < truth)


def leaf_array_bytes(tree):
    return sum(array.nbytes for node in tree.nodes if isinstance(node, Leaf)
               for array in (node.weights, node.searches, node.branch_counts, node.null_grid))


def run_seed(seed, condition):
    hard = CalibratedGrowth(1)
    soft = ReversibleGrowth(1)
    totals = {period: dict.fromkeys(ARMS, 0.) for period in PERIODS}
    candidate_updates = dict.fromkeys(ARMS, 0)
    leaf_visits = dict.fromkeys(ARMS, 0)
    width_sum = dict.fromkeys(ARMS, 0)
    checkpoints = {}
    parent_loss = mix_error = 0.
    return_delay = None

    for t, (bits, y) in enumerate(stream(seed, condition), 1):
        s = t - WARM
        if s == 1:
            frozen = copy.deepcopy(hard)
            warm_width = len(hard.events) + 1
            frozen.cap = warm_width
            odds = soft.gates[0].log_child_odds if soft.gates else 0.
            log_parent_prior = -np.logaddexp(0., odds)
            log_child_prior = -np.logaddexp(0., -odds)
        p_hard, leaf_id = hard.forecast(.5, bits)
        p_soft, visit = soft.forecast(.5, bits)
        assert p_hard == visit.hard_probability and leaf_id == visit.leaf_id
        if s > 0:
            p_frozen, fixed_id = frozen.forecast(.5, bits)
            p_parent = visit.steps[0].parent_probability if visit.steps else p_hard
            if warm_width == 1:
                assert p_frozen == p_parent
            else:
                assert p_frozen == p_hard  # single bit cannot split twice
            period = "first_512" if s <= PULSE else "remaining_1888"
            for arm, prob, tree in zip(ARMS, (p_hard, p_frozen, p_soft), (hard, frozen, soft.hard)):
                loss = -log_probability(prob, y)
                totals["all"][arm] += loss
                totals[period][arm] += loss
                width = 1 + len(tree.events)
                width_sum[arm] += width  # width actually used by the forecast
                candidate_updates[arm] += tree.j if width < tree.cap else 0
                leaf_visits[arm] += 1 + (len(visit.steps) if arm == "reversible" else 0)
            parent_loss -= log_probability(p_parent, y)
            expected = -np.logaddexp(log_parent_prior - parent_loss,
                                     log_child_prior - totals["all"]["hard"])
            mix_error = max(mix_error, abs(totals["all"]["reversible"] - expected))
            frozen.update(.5, bits, y, fixed_id)
        hard.update(.5, bits, y, leaf_id)
        soft.update(.5, bits, y, visit)
        assert soft.hard.events == hard.events
        if s in (PULSE, 1024, SCORED):
            checkpoints[str(s)] = soft.gates[0].child_weight if soft.gates else None
        if s > PULSE and checkpoints["512"] is not None and checkpoints["512"] > .5:
            if return_delay is None and soft.gates[0].log_child_odds <= 0.:
                return_delay = s - PULSE

    assert mix_error < 1e-8 and len(hard.events) <= 1
    assert len(frozen.events) + 1 == warm_width
    trees = dict(zip(ARMS, (hard, frozen, soft.hard)))
    events = [e["sample"] for e in hard.events]
    eligible = checkpoints["512"] is not None and checkpoints["512"] > .5
    extra = sum(g.weights.nbytes + 8 for g in soft.gates.values())
    return {
        "seed": seed, "loss_sum": totals, "hard_split_samples": events,
        "warm_width": warm_width, "width_end": {k: 1 + len(tree.events) for k, tree in trees.items()},
        "mean_served_width": {k: v / SCORED for k, v in width_sum.items()},
        "child_weight_after_update": checkpoints,
        "eligible_for_return_at_512": eligible, "first_return_delay": return_delay,
        "scored_candidate_side_updates": candidate_updates,
        "scored_calibration_expert_visits": leaf_visits,
        "final_leaf_array_bytes": {k: leaf_array_bytes(tree) for k, tree in trees.items()},
        "extra_gate_numeric_bytes": extra, "max_prefix_identity_error_nats": float(mix_error),
        "mixture_minus_best_live_component_nats": totals["all"]["reversible"]
                                                - min(totals["all"]["hard"], parent_loss),
    }


def interval(values):
    mean = statistics.mean(values)
    half = 1.96 * statistics.stdev(values) / math.sqrt(len(values))
    return {"mean": mean, "normal_95_interval": [mean - half, mean + half]}


def distribution(values):
    if not values:
        return {"n": 0}
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "min": min(values), "max": max(values)}


def summarize(rows):
    losses = {}
    for period, n in zip(PERIODS, (SCORED, PULSE, SCORED - PULSE)):
        per_arm = {k: statistics.mean(r["loss_sum"][period][k] / n for r in rows) for k in ARMS}
        contrasts = {}
        for a, b in PAIRS:
            paired = [r["loss_sum"][period][a] - r["loss_sum"][period][b] for r in rows]
            contrasts[f"{a}_minus_{b}"] = {
                "nats_per_visit": interval([x / n for x in paired]), "cumulative_nats": interval(paired)}
        losses[period] = {"visits": n, "mean_log_loss": per_arm, "paired_differences": contrasts}
    delays = [t - WARM for r in rows for t in r["hard_split_samples"] if t > WARM]
    recovery = [r["first_return_delay"] for r in rows if r["first_return_delay"] is not None]
    eligible = sum(r["eligible_for_return_at_512"] for r in rows)
    checkpoints = {}
    for t in ("512", "1024", "2400"):
        weights = [r["child_weight_after_update"][t] for r in rows]
        checkpoints[t] = distribution([w for w in weights if w is not None])
    costs = {k: {arm: statistics.mean(r[k][arm] for r in rows) for arm in ARMS}
             for k in ("mean_served_width", "width_end", "scored_candidate_side_updates",
                       "scored_calibration_expert_visits", "final_leaf_array_bytes")}
    costs["mean_extra_gate_numeric_bytes"] = statistics.mean(r["extra_gate_numeric_bytes"] for r in rows)
    return {
        "seeds": len(rows), "loss": losses,
        "warm_promotions": sum(r["warm_width"] - 1 for r in rows),
        "postwarm_delay": distribution(delays), "postwarm_promotions_after_512": sum(d > PULSE for d in delays),
        "child_weight": checkpoints, "parent_return_after_512": {
            "eligible": eligible, "censored": eligible - len(recovery), "observed_delay": distribution(recovery)},
        "cost_means": costs, "max_prefix_identity_error_nats": max(r["max_prefix_identity_error_nats"] for r in rows),
        "mixture_minus_best_live_component_nats": distribution(
            [r["mixture_minus_best_live_component_nats"] for r in rows]),
    }


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    report = {
        "python": platform.python_version(), "numpy": np.__version__,
        "sha256": {p.name: sha256(p) for p in (HERE / "PROTOCOL.md", Path(__file__),
                                               HERE / "reversible.py", SHARED_OFFSET / "branch.py")},
        "seeds_inclusive": [SEEDS[0], SEEDS[-1]], "warm": WARM, "scored": SCORED,
        "pulse": PULSE, "conditions": {},
    }
    for condition in CONDITIONS:
        rows = [run_seed(seed, condition) for seed in SEEDS]
        report["conditions"][condition] = {"summary": summarize(rows), "seeds": rows}
    lasting = report["conditions"]["lasting"]["seeds"]
    transient = report["conditions"]["transient"]["seeds"]
    for a, b in zip(lasting, transient):
        assert a["loss_sum"]["first_512"] == b["loss_sum"]["first_512"]
        assert a["child_weight_after_update"]["512"] == b["child_weight_after_update"]["512"]
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"{len(SEEDS)} matched seeds × {len(CONDITIONS)} conditions written to {args.out}")


if __name__ == "__main__":
    main()
