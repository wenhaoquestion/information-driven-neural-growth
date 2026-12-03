"""Score the registered nested and control experiments with matched bank forecasts."""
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
import time

import numpy as np

from bank_growth import BankGrowth

HERE = Path(__file__).resolve().parent
APP = HERE.parents[2] / "continuation_20261120/application"
FIXED_DIR = HERE.parents[1] / "round_03/checks"
sys.path[:0] = [str(APP), str(APP / "shared_offset"), str(FIXED_DIR)]
from benchmark import OnlineLogistic
from branch import COARSE, COARSE_CHANGE, CalibratedGrowth, Leaf
from fixed_bank import FixedBank

WARM, SCORED = 288, 4096
SEEDS = range(84600, 84624)
CONDITIONS = ("nested", "one_step", "null")
ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local", "joint")


class JointCells:
    """One five-offset posterior per joint cell, allocated before the first label."""

    def __init__(self):
        self.weights = np.zeros((8, len(COARSE)))

    def forecast(self, base, bits):
        c, a, b = bits
        cell = 4 * c + 2 * a + b
        scores = self.weights[cell]
        w = np.exp(scores - scores.max())
        shifted = base * (1 + COARSE_CHANGE) / (1 + base * COARSE_CHANGE)
        return float(w @ shifted / w.sum()), cell

    def update(self, base, y, cell):
        self.weights[cell] += y * COARSE - np.log1p(base * COARSE_CHANGE)


def features(raw):
    c, x1, x2, x3, x4 = raw
    return (c, x1 ^ x2, x3 ^ x4), ((0,), (1, x1), (2, x2), (3, x3), (4, x4))


@lru_cache(maxsize=1)
def warm_state():
    ftrl = OnlineLogistic()
    tree = CalibratedGrowth(3)
    joint = JointCells()
    for k in range(WARM):
        raw = tuple((k // (2 ** i)) % 2 for i in range(5))
        bits, tags = features(raw)
        c, a, b = bits
        y = c if k < 32 else (k // 32) % 2 ^ c ^ a ^ b
        q = ftrl.forecast(tags)
        _, leaf = tree.forecast(q, bits)
        _, cell = joint.forecast(q, bits)
        tree.update(q, bits, y, leaf)
        joint.update(q, y, cell)
        ftrl.update(tags, q, y)
    assert [(e["sample"], e["feature"], e["depth"]) for e in tree.events] == [(32, 0, 0)]
    assert tree.nodes[0] == (0, 1)
    return ftrl, tree, joint


def stream(seed):
    rng = random.Random(seed)
    for _ in range(SCORED):
        yield tuple(rng.getrandbits(1) for _ in range(5)), rng.random()


def success_probability(q, bits, condition):
    _, a, b = bits
    if condition == "nested":
        g = 2 * (a + b - 1)
    elif condition == "one_step":
        g = 2 * a - 1
    elif condition == "null":
        return q
    else:
        raise ValueError(f"unknown condition {condition}")
    odds_shift = math.exp(g)
    return q * odds_shift / (1 - q + q * odds_shift)


def log_loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def blend_loss(parent, child):
    return math.log(2) - float(np.logaddexp(-parent, -child))


def bank_bytes(bank):
    return sum(v.nbytes for v in (bank.incumbent, bank.sides, bank.log_odds))


def run_seed(seed, condition, return_traces=False):
    warm_ftrl, warm_tree, warm_joint = warm_state()
    ftrl, frozen, joint = copy.deepcopy((warm_ftrl, warm_tree, warm_joint))
    frozen.cap = len(frozen.events) + 1
    fixed = FixedBank(warm_tree)
    model = BankGrowth(warm_tree)
    loss = dict.fromkeys(ARMS, 0.)
    routes = {str(i): {"loss": dict.fromkeys(ARMS, 0.), "visits": 0} for i in (1, 2)}
    events = [dict(warm_tree.events[0], node_id=0, address="", deployment_visit=None,
                   deployment_leaf=None, route_visit=None)]
    addresses = {0: "", 1: "0", 2: "1"}
    gates = {}
    errors = dict(global_joint=0., local_gate_joint=0., deployed_route_joint=0.,
                  one_promotion_local_global_probability=0.)
    traces = {arm: [0.] for arm in ARMS} if return_traces else None
    gate_visits = affected_visits = reductions = candidate_updates = 0
    width_sum = 0
    last_route_mix = 0.
    for s, (raw, u) in enumerate(stream(seed), 1):
        bits, tags = features(raw)
        q = ftrl.forecast(tags)
        pf, frozen_id = frozen.forecast(q, bits)
        p_fixed, fixed_ticket = fixed.forecast(q, bits)
        p_joint, cell = joint.forecast(q, bits)
        pl, visit = model.forecast(q, bits)
        assert p_fixed == visit.fixed_probability
        assert visit.deployment_leaf == frozen_id == fixed_ticket[0] == 1 + bits[0]
        assert len(visit.bank_ids) == 1 + len(visit.steps)
        if not model.gate_odds:
            assert p_fixed == pl == visit.hard_probability == visit.global_probability
        if len(model.gate_odds) <= 1:
            err = abs(pl - visit.global_probability)
            errors["one_promotion_local_global_probability"] = max(
                errors["one_promotion_local_global_probability"], err)
        y = int(u < success_probability(q, bits, condition))
        predictions = (q, pf, p_fixed, visit.hard_probability, visit.global_probability, pl, p_joint)
        route = routes[str(visit.deployment_leaf)]
        route["visits"] += 1
        for arm, p in zip(ARMS, predictions):
            v = log_loss(p, y)
            loss[arm] += v
            route["loss"][arm] += v
            if return_traces:
                traces[arm].append(loss[arm])
        joint_global = blend_loss(loss["fixed"], loss["hard"])
        errors["global_joint"] = max(errors["global_joint"], abs(joint_global - loss["global"]))
        served = pl
        for step in visit.steps:
            lv = gates.setdefault(step.node_id, [0., 0., 0.])
            for i, p in enumerate((served, step.parent_probability, step.child_probability)):
                lv[i] += log_loss(p, y)
            errors["local_gate_joint"] = max(errors["local_gate_joint"], abs(lv[0] - blend_loss(*lv[1:])))
            served = step.child_probability
        last_route_mix = sum(blend_loss(v["loss"]["fixed"], v["loss"]["hard"]) for v in routes.values())
        if all(len(e["address"]) <= 1 for e in events):
            errors["deployed_route_joint"] = max(errors["deployed_route_joint"], abs(last_route_mix - loss["local"]))
        gate_visits += len(visit.steps)
        affected_visits += int(bool(visit.steps))
        tree = model.tree
        old_leaf = tree.nodes[visit.leaf_id]
        width = len(tree.events) + 1
        width_sum += width
        model.update(q, bits, y, visit)
        fixed.update(q, y, fixed_ticket)
        frozen.update(q, bits, y, frozen_id)
        joint.update(q, y, cell)
        ftrl.update(tags, q, y)
        if width < tree.cap:
            candidate_updates += tree.j
            reductions += int((old_leaf.branch_counts.min(axis=1) >= 16).any())
        if tree.nodes[visit.leaf_id] is not old_leaf:
            addr = addresses[visit.leaf_id]
            feature, left = tree.nodes[visit.leaf_id]
            addresses[left], addresses[left + 1] = addr + "0", addr + "1"
            event = tree.events[-1]
            assert feature == event["feature"] and event["node_id"] == visit.leaf_id
            events.append(dict(event, address=addr, deployment_visit=s, deployment_leaf=visit.deployment_leaf,
                               route_visit=route["visits"]))
    assert max(errors.values()) < 1e-8
    assert candidate_updates == model.candidate_side_updates
    for rid, route in routes.items():
        rl = route["loss"]
        route["hard_minus_fixed_nats"] = rl["hard"] - rl["fixed"]
        route["routewise_hard_fixed_nats"] = blend_loss(rl["fixed"], rl["hard"])
        first = next((e for e in events if e["deployment_leaf"] == int(rid)), None)
        route["first_opening_at_deployment_visit"] = first["deployment_visit"] if first else None
    attr = {"routewise_hard_fixed_nats": last_route_mix,
            "routewise_minus_global_nats": last_route_mix - loss["global"],
            "local_minus_routewise_nats": loss["local"] - last_route_mix,
            "local_minus_global_nats": loss["local"] - loss["global"]}
    post = events[1:]
    promoted_deployment_leaves = {e["deployment_leaf"] for e in post}
    nested = sum(len(e["address"]) >= 2 for e in post)
    assert len(post) == len(promoted_deployment_leaves) + nested
    leaves = [node for node in model.tree.nodes if isinstance(node, Leaf)]
    leaf_bytes = sum(a.nbytes for leaf in leaves
                     for a in (leaf.weights, leaf.searches, leaf.branch_counts, leaf.null_grid))
    prediction_bytes = sum(bank_bytes(bank) for bank in model.banks.values())
    bank_size = bank_bytes(next(iter(model.banks.values())))
    jf = model.tree.j
    cost = {
        "scored": SCORED, "feature_count": jf, "candidate_side_updates": candidate_updates,
        "eligible_evidence_reductions": reductions, "resets": 0, "warm_width": 2,
        "final_width": len(leaves), "mean_pre_forecast_width": width_sum / SCORED,
        "postcut_promotions": len(post), "distinct_deployment_leaves_promoted": len(promoted_deployment_leaves),
        "nested_postcut_promotions": nested, "postcut_retained_banks": len(model.gate_odds),
        "final_bank_count": len(model.banks), "local_gate_visits": gate_visits,
        "affected_visits": affected_visits, "local_bank_visits": SCORED + gate_visits,
        "global_shared_bank_visits": SCORED + affected_visits, "hard_bank_visits": SCORED,
        "fixed_bank_visits": SCORED, "local_bank_component_visits": (jf + 1) * (SCORED + gate_visits),
        "local_bank_selected_side_visits": jf * (SCORED + gate_visits),
        "hard_proposal_calibration_updates": SCORED, "hard_proposal_bank_bytes": leaf_bytes + model.tree.arange.nbytes,
        "proposal_search_arrays_bytes": sum(leaf.searches.nbytes + leaf.branch_counts.nbytes + leaf.null_grid.nbytes for leaf in leaves),
        "per_bank_numeric_bytes": bank_size, "prediction_banks_numeric_bytes": prediction_bytes,
        "local_gate_odds_numeric_bytes": 8 * len(model.gate_odds), "global_gate_odds_numeric_bytes": 8,
        "fixed_bank_numeric_bytes": int(fixed.numeric_bytes), "hard_active_bank_numeric_bytes": bank_size * len(leaves),
        "global_shared_bank_numeric_bytes": bank_size * (len(leaves) + len(promoted_deployment_leaves)),
        "joint_cells_numeric_bytes": joint.weights.nbytes, "joint_cell_visits": SCORED,
        "ftrl_coordinate_updates": ftrl.work - warm_ftrl.work, "ftrl_final_coordinates": len(ftrl.state),
    }
    row = dict(seed=seed, condition=condition, loss=loss, events=events, routes=routes,
               attribution=attr, cost=cost, max_prefix_errors=errors)
    return (row, traces) if return_traces else row


def summary_estimate(xs):
    mu = statistics.mean(xs)
    radius = 1.96 * statistics.stdev(xs) / math.sqrt(len(xs))
    return {"mean": mu, "paired_95_normal": [mu - radius, mu + radius],
            "wins_ties_losses": [sum(x < -1e-8 for x in xs), sum(abs(x) <= 1e-8 for x in xs),
                                 sum(x > 1e-8 for x in xs)]}


def summarize(rows):
    totals = {arm: statistics.mean(row["loss"][arm] for row in rows) for arm in ARMS}
    pairs = (("local", a) for a in ARMS if a != "local")
    paired = {f"{a}_minus_{b}": summary_estimate([r["loss"][a] - r["loss"][b] for r in rows])
              for a, b in pairs}
    for a in ("hard", "global", "joint"):
        paired[f"{a}_minus_fixed"] = summary_estimate([r["loss"][a] - r["loss"]["fixed"] for r in rows])
    return {"seeds": len(rows), "mean_cumulative_nats": totals,
            "mean_nats_per_visit": {k: v / SCORED for k, v in totals.items()},
            "paired_cumulative_nats": paired,
            "attribution_means": {k: statistics.mean(r["attribution"][k] for r in rows)
                                  for k in rows[0]["attribution"]},
            "cost_means": {k: statistics.mean(r["cost"][k] for r in rows) for k in rows[0]["cost"]},
            "n_with_fully_refined_eight_cells": sum(r["cost"]["final_width"] == 8 for r in rows),
            "n_without_postcut_promotion": sum(not r["events"][1:] for r in rows),
            "n_with_nested_postcut_promotion": sum(r["cost"]["nested_postcut_promotions"] > 0 for r in rows),
            "max_prefix_errors": {k: max(r["max_prefix_errors"][k] for r in rows)
                                  for k in rows[0]["max_prefix_errors"]}}


def main():
    sources = (HERE / "PROTOCOL.md", Path(__file__), HERE / "bank_growth.py", FIXED_DIR / "fixed_bank.py",
               APP / "benchmark.py", APP / "shared_offset/branch.py")
    result = {"python": platform.python_version(), "numpy": np.__version__, "seed_range": [SEEDS[0], SEEDS[-1]],
              "warm": WARM, "scored": SCORED, "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                                         for p in sources}, "conditions": {}}
    for condition in CONDITIONS:
        start = time.perf_counter()
        rows = [run_seed(seed, condition) for seed in SEEDS]
        result["conditions"][condition] = {"seeds": rows, "summary": summarize(rows)}
        print(f"Scored {len(rows)} {condition} streams in {time.perf_counter()-start:.2f} seconds", flush=True)
    (HERE / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
