"""Cross-check saved nine-row witnesses against lower bounds using subset DP."""
import json
from functools import lru_cache
from pathlib import Path

import mpmath as mp

from partition_study import source

HERE = Path(__file__).resolve().parent


def verify(record):
    t = record["t"]
    rows = source("separation", t*t, 1, t)
    full = (1 << len(rows)) - 1

    @lru_cache(None)
    def cell(mask):
        joint = [sum(row[label] for j,row in enumerate(rows) if mask & (1 << j))
                 for label in range(4)]
        mass = cost = mp.mpf(0)
        for x in joint:
            if x and mass:
                # Chain rule for splitting label x from previous labels.
                cost += x*mp.log1p(mass/x) + mass*mp.log1p(x/mass)
            mass += x
        return cost

    @lru_cache(None)
    def flat(mask, budget):
        if budget == 1:
            return cell(mask)
        if mask.bit_count() <= budget:
            return sum(cell(1 << j) for j in range(9) if mask & (1 << j))
        value = cell(mask)
        first = mask & -mask
        group = (mask - 1) & mask
        while group:
            if group & first:
                value = min(value, cell(group) + flat(mask ^ group, budget-1))
            group = (group-1) & mask
        return value

    opt = {k: flat(full,k) for k in range(2,9)}
    lower = {"free_chain":mp.mpf(1),"hold_chain":opt[5]/opt[7]}
    errors = {}
    for key, floor in lower.items():
        previous = None
        cost = mp.mpf(0)
        for k in range(2,9):
            stage = record[key][str(k)]["cells"]
            ids = [j for group in stage for j in group]
            assert sorted(ids) == list(range(1,10)) and len(stage) <= k
            assert all(group for group in stage)
            masks = [sum(1 << (j-1) for j in group) for group in stage]
            if previous:
                assert all(any(b & a == b for a in previous) for b in masks)
                if key == "hold_chain" and k in (6,7):
                    assert set(masks) == set(previous)
            cost = max(cost,sum(cell(b) for b in masks)/opt[k])
            previous = masks
        errors[key] = float(abs(cost/floor-1))
        # A feasible path attains the universal lower bound to this tolerance.
        assert errors[key] < 2e-8
    errors["max_flat_log_error"] = float(max(abs(mp.log(opt[k])-record["log_U_nats"][str(k)])
                                             for k in opt))
    assert errors["max_flat_log_error"] < 5e-9
    return {"t":t, **errors}


if __name__ == "__main__":
    mp.mp.dps = 90
    results = json.loads((HERE/"family_results.json").read_text())
    checks = [verify(r) for r in results]
    print(json.dumps(checks,indent=2))
