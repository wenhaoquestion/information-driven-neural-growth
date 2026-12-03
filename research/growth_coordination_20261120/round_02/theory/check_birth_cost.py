"""Replay two disjoint promotions and check their history-dependent loss gap.

Run with the project .venv Python. W counts balanced visits per deployment leaf.
Losses use natural logs; a negative local-minus-global gap favors local mixing.
"""

import copy
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reversible"))
from reversible import CalibratedGrowth, ReversibleGrowth, log_probability


def center_log_mass(weights):
    return float(weights[2] - np.logaddexp.reduce(weights))


def seed_tree():
    tree = CalibratedGrowth(2, cap=4)
    for i in range(32):
        site = i % 2
        bits = (site, 0)
        _, leaf = tree.forecast(0.5, bits)
        tree.update(0.5, bits, site, leaf)
    assert [(e["sample"], e["feature"]) for e in tree.events] == [(32, 0)]
    return tree


def run(warm):
    original = seed_tree()
    model = ReversibleGrowth.at_deployment(original)
    frozen = copy.deepcopy(original)
    frozen.cap = 2
    log_hf = [0., 0.]  # per-site cumulative log(hard likelihood / frozen likelihood)
    log_lf = 0.         # cumulative log(local likelihood / frozen likelihood)

    def observe(site, bit, y):
        nonlocal log_lf
        bits = (site, bit)
        local, visit = model.forecast(0.5, bits)
        parent, frozen_id = frozen.forecast(0.5, bits)
        f = log_probability(parent, y)
        log_hf[site] += log_probability(visit.hard_probability, y) - f
        log_lf += log_probability(local, y) - f
        model.update(0.5, bits, y, visit)
        frozen.update(0.5, bits, y, frozen_id)

    # Each site's four-visit cycle has one success and one failure per bit.
    for j in range(warm):
        for site in (0, 1):
            observe(site, j % 2, (j // 2) % 2)
    assert not model.gates and warm % 4 == 0

    # Both sites receive the same interaction until the production test opens.
    lag = 0
    while len(model.gates) < 2:
        for site in (0, 1):
            observe(site, lag % 2, lag % 2)
        lag += 1
        assert lag <= warm + 256
    events = model.hard.events[1:]
    assert set(model.gates) == {1, 2} and len(events) == 2
    assert all(e["feature"] == 1 and e["visits"] == warm + lag for e in events)
    assert log_hf == [0., 0.] and log_lf == 0.

    # With balanced future labels within each bit, only its zero-offset
    # likelihood survives relative to a fair coin. The ratio tends to r_bad.
    _, first = model.hard.nodes[1]
    child_log_mass = sum(center_log_mass(model.hard.nodes[first + b].weights)
                         for b in (0, 1))
    log_r_bad = child_log_mass - center_log_mass(model.gates[1].weights)
    minimum_cost = events[0]["threshold"] + 2 * math.log(5) + (warm + lag) / 2048
    assert -child_log_mass >= minimum_cost - 1e-8
    limit_gap = math.log(2) + log_r_bad - float(np.logaddexp(0, log_r_bad))

    # Site zero loses the interaction; site one keeps it. Use the same number
    # of suffix visits for every W and check the independent birth-state limit.
    suffix = 1024
    for j in range(suffix):
        bit = j % 2
        observe(0, bit, (j // 2) % 2)
        observe(1, bit, bit)
    global_over_frozen = float(np.logaddexp(0, sum(log_hf))) - math.log(2)
    gap = global_over_frozen - log_lf
    assert abs(log_hf[0] - log_r_bad) < 1e-8 and abs(gap - limit_gap) < 1e-8
    return warm, lag, suffix, -log_r_bad, gap, limit_gap


if __name__ == "__main__":
    print("W/site  trigger_lag/site  suffix/site  -log(r_bad)  local-global  predicted_limit")
    for warm in (256, 4096, 16384, 65536):
        w, lag, suffix, cost, gap, limit = run(warm)
        print(f"{w:6d}  {lag:16d}  {suffix:11d}  {cost:11.6f}  {gap:12.6f}  {limit:15.6f}")
