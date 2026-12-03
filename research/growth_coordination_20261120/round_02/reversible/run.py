"""Score four prequential forecasts under the locked round-two protocol."""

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

HERE = Path(__file__).resolve().parent
FIRST_ROUND = HERE.parents[1] / "reversible"
sys.path.insert(0, str(FIRST_ROUND))
from reversible import CalibratedGrowth, ReversibleGrowth, SHARED_OFFSET, log_probability


ARMS = ("hard", "frozen", "local", "global")
CONDITIONS = ("mixed", "persistent", "transient")
SEEDS = range(64800, 64840)
WARM, SCORED, PULSE = 288, 4800, 1024
INTERVALS = {"all": SCORED, "first_1024": PULSE, "remaining_3776": SCORED - PULSE}
PAIRS = (("local", "global"), ("hard", "frozen"), ("local", "hard"), ("local", "frozen"),
         ("global", "hard"), ("global", "frozen"))
PLUS = 1 / (1 + math.exp(-1))


def child_weight(odds):
    small = math.exp(-abs(odds))
    return 1 / (1 + small) if odds >= 0 else small / (1 + small)


def mixture_loss(hard, frozen):
    return math.log(2.) - float(np.logaddexp(-hard, -frozen))


@lru_cache(maxsize=1)
def warm_state():
    tree = CalibratedGrowth(2)
    for k in range(WARM):
        a, b = k % 2, (k // 2) % 2
        y = a if k < 32 else (k // 4) % 2
        _, leaf_id = tree.forecast(.5, (a, b))
        tree.update(.5, (a, b), y, leaf_id)
    assert [(e["sample"], e["feature"], e["depth"]) for e in tree.events] == [(32, 0, 0)]
    assert tree.nodes[0] == (0, 1)
    return tree


def stream(seed, condition):
    generator = random.Random(seed)
    for s in range(1, SCORED + 1):
        a, b = generator.getrandbits(1), generator.getrandbits(1)
        u = generator.random()
        active = (s <= PULSE or condition == "persistent" or
                  (condition == "mixed" and a == seed % 2))
        prob = (PLUS if b else 1 - PLUS) if active else .5
        yield s, (a, b), int(u < prob)


def run_seed(seed, condition, return_traces=False):
    template = warm_state()
    hard = copy.deepcopy(template)
    frozen = copy.deepcopy(template)
    frozen.cap = len(template.events) + 1
    local = ReversibleGrowth.at_deployment(template)
    odds = 0.
    periods = {period: dict.fromkeys(ARMS, 0.) for period in INTERVALS}
    routes = {str(a): {"visits": 0, "loss": dict.fromkeys(ARMS, 0.)} for a in (0, 1)}
    events = [dict(template.events[0], node_id=0, address="", deployment_visit=None,
                   route_visits_since_deployment=None)]
    addresses = {0: "", 1: "0", 2: "1"}
    traces = {arm: [0.] for arm in ARMS} if return_traces else None
    identity_errors = {"local": 0., "global": 0.}
    cost = dict(n=SCORED, warm_width=frozen.cap, candidate_side_updates=0,
                local_gate_visits=0, visits_to_any_local_gate=0, evidence_reductions=0)

    for s, bits, y in stream(seed, condition):
        phase = "first_1024" if s <= PULSE else "remaining_3776"
        route = routes[str(bits[0])]
        route["visits"] += 1
        ph, hard_id = hard.forecast(.5, bits)
        pf, frozen_id = frozen.forecast(.5, bits)
        pl, visit = local.forecast(.5, bits)
        assert (visit.hard_probability, visit.leaf_id) == (ph, hard_id)
        assert pf == (visit.steps[0].parent_probability if visit.steps else ph)
        w = child_weight(odds)
        pg = w * ph + (1 - w) * pf
        realized = {arm: -log_probability(p, y) for arm, p in zip(ARMS, (ph, pf, pl, pg))}
        for arm, loss in realized.items():
            periods["all"][arm] += loss
            periods[phase][arm] += loss
            route["loss"][arm] += loss
            if return_traces:
                traces[arm].append(periods["all"][arm])
        odds += realized["frozen"] - realized["hard"]

        expected_global = mixture_loss(periods["all"]["hard"], periods["all"]["frozen"])
        expected_local = sum(mixture_loss(r["loss"]["hard"], r["loss"]["frozen"])
                             for r in routes.values())
        for arm, expected in (("local", expected_local), ("global", expected_global)):
            error = abs(periods["all"][arm] - expected)
            identity_errors[arm] = max(identity_errors[arm], error)

        cost["local_gate_visits"] += len(visit.steps)
        cost["visits_to_any_local_gate"] += int(bool(visit.steps))
        search_open = len(hard.events) + 1 < hard.cap
        old_leaf = hard.nodes[hard_id]
        hard.update(.5, bits, y, hard_id)
        frozen.update(.5, bits, y, frozen_id)
        local.update(.5, bits, y, visit)
        if search_open:
            cost["candidate_side_updates"] += hard.j
            cost["evidence_reductions"] += int((old_leaf.branch_counts.min(axis=1) >= 16).any())
        assert hard.events == local.hard.events
        if old_leaf is not hard.nodes[hard_id]:
            address = addresses[hard_id]
            feature, left = hard.nodes[hard_id]
            addresses[left], addresses[left + 1] = address + "0", address + "1"
            events.append(dict(hard.events[-1], node_id=hard_id, address=address, deployment_visit=s,
                               route_visits_since_deployment=route["visits"]))
            assert feature == 1 and len(address) == 1
        if s == PULSE:
            weight_at_pulse = {"global_hard": child_weight(odds), "local_hard_by_route": {
                str(a): local.gates[1+a].child_weight if 1+a in local.gates else None for a in (0, 1)}}

    assert max(identity_errors.values()) < 1e-8
    assert frozen.events == template.events
    for a, r in routes.items():
        delta = r["loss"]["hard"] - r["loss"]["frozen"]
        r.update(hard_minus_frozen_nats=delta, log_hard_over_frozen=-delta)
        gate = local.gates.get(1 + int(a))
        r.update(final_local_hard_weight=gate.child_weight if gate else None)
    post = events[len(template.events):]
    forked = {e["address"][0] for e in post}
    nested = sum(len(e["address"]) > 1 for e in post)
    cost.update(final_width=1 + len(hard.events), postcut_promotions=len(post),
                forked_deployment_leaves=len(forked))
    row = {
        "seed": seed, "persistent_route_in_mixed": seed % 2 if condition == "mixed" else None,
        "loss_sum": periods, "routes": routes, "events": events, "nested_postcut_promotions": nested,
        "max_prefix_identity_error_nats": identity_errors, "cost": cost, "weights_at_1024": weight_at_pulse,
        "final_global_hard_weight": child_weight(odds), "final_global_log_hard_over_frozen": odds,
    }
    return (row, traces) if return_traces else row


def estimate(xs):
    mean = statistics.mean(xs)
    radius = 1.96 * statistics.stdev(xs) / math.sqrt(len(xs))
    return {"mean": mean, "paired_normal_95": [mean - radius, mean + radius]}


def distribution(xs):
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "min": min(xs), "median": statistics.median(xs), "max": max(xs),
            "mean": statistics.mean(xs)}


def summarize(rows):
    outcomes = {}
    for name, n in INTERVALS.items():
        totals = [row["loss_sum"][name] for row in rows]
        outcome = {"n": n, "mean_total_nats": {k: statistics.mean(r[k] for r in totals) for k in ARMS}}
        outcome["mean_nats_per_visit"] = {k: v / n for k, v in outcome["mean_total_nats"].items()}
        pairs = {}
        for a, b in PAIRS:
            ds = [r[a] - r[b] for r in totals]
            pairs[f"{a}_minus_{b}"] = {
                "cumulative_nats": estimate(ds), "nats_per_visit": estimate([d / n for d in ds]),
                "wins_ties_losses": [sum(d < -1e-9 for d in ds), sum(abs(d) <= 1e-9 for d in ds),
                                     sum(d > 1e-9 for d in ds)]}
        outcome["paired"] = pairs
        outcomes[name] = outcome
    post = [e for r in rows for e in r["events"] if e["deployment_visit"] is not None]
    preferences = {"discordant": 0, "both_hard": 0, "both_frozen": 0, "any_tie": 0}
    for row in rows:
        a, b = [r["hard_minus_frozen_nats"] for r in row["routes"].values()]
        if abs(a) < 1e-9 or abs(b) < 1e-9:
            key = "any_tie"
        elif a * b < 0:
            key = "discordant"
        else:
            key = "both_hard" if a < 0 else "both_frozen"
        preferences[key] += 1
    return {
        "seeds": len(rows), "loss": outcomes, "deployment_route_preferences": preferences,
        "trials_by_number_of_forked_deployment_leaves": {
            str(k): sum(row["cost"]["forked_deployment_leaves"] == k for row in rows) for k in (0, 1, 2)},
        "nested_postcut_promotions": sum(r["nested_postcut_promotions"] for r in rows),
        "postcut_events": len(post), "opens_after_signal_boundary": sum(e["deployment_visit"] > PULSE for e in post),
        "detection_deployment_visits": distribution([e["deployment_visit"] for e in post]),
        "detection_route_visits": distribution([e["route_visits_since_deployment"] for e in post]),
        "max_prefix_identity_error_nats": {k: max(r["max_prefix_identity_error_nats"][k] for r in rows)
                                            for k in ("local", "global")},
        "cost_means": {k: statistics.mean(r["cost"][k] for r in rows) for k in rows[0]["cost"]},
    }


def main():
    files = (HERE / "PROTOCOL.md", Path(__file__), FIRST_ROUND / "reversible.py", SHARED_OFFSET / "branch.py")
    result = {"python": platform.python_version(), "numpy": np.__version__,
              "sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
              "seed_range_inclusive": [SEEDS[0], SEEDS[-1]], "warm": WARM, "scored": SCORED,
              "withdrawal_after": PULSE, "conditions": {}}
    for name in CONDITIONS:
        rows = [run_seed(seed, name) for seed in SEEDS]
        result["conditions"][name] = {"seeds": rows, "summary": summarize(rows)}
    grouped = [result["conditions"][name]["seeds"] for name in CONDITIONS]
    for rows in zip(*grouped, strict=True):
        assert all(r["loss_sum"]["first_1024"] == rows[0]["loss_sum"]["first_1024"] for r in rows)
        assert all(r["weights_at_1024"] == rows[0]["weights_at_1024"] for r in rows)
    (HERE / "results.json").write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    print(f"Scored {len(SEEDS)} paired seeds for each of {len(CONDITIONS)} conditions")


if __name__ == "__main__":
    main()
