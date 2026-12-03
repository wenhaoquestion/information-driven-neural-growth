"""Lead reconstruction of both registered hit contrasts from original joint forecasts."""
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean, stdev

import numpy as np

HERE = Path(__file__).resolve().parent
PROTOTYPE = HERE.parent / "prototype" / "results"
EVALUATION = HERE.parent / "evaluation"
STATE = ("00", "10", "01", "11")


def tie_order(keys):
    rank = sorted(range(len(keys)), key=keys.__getitem__)
    assert len(set(keys)) == len(keys)
    return np.array(rank)


def choose(probabilities, order, k):
    # Start in the registered tie order. Interleave both directions in the global
    # ranking, taking the first appearance of each hour until the budget is used.
    scores = probabilities.reshape(-1)[order]
    ranked = order[np.argsort(-scores, kind="stable")]
    picked = {}
    for slot in ranked.tolist():
        h, direction = divmod(slot, 2)
        if h not in picked:
            picked[h] = direction
            if len(picked) == k:
                break
    assert len(picked) == k
    return picked


def public():
    results = defaultdict(lambda: defaultdict(int))
    reported = json.loads((EVALUATION / "results.json").read_bytes())["clocks"]
    with gzip.open(EVALUATION / "panels.csv.gz", "rt") as stream:
        key = lambda r: (r["clock"], r["phase"], r["month"])
        for (clock, phase, _), group in groupby(csv.DictReader(stream), key):
            if phase != "scored":
                continue
            rows = list(group)
            order = tie_order([hashlib.sha256(f"BGT-R15-allocation-v1|{r['timestamp']}|{side}".encode()).digest()
                               for r in rows for side in ("north", "south")])
            plans = {}
            for a in ("grow", "root"):
                prob = np.asarray([[float(r[f"p_{a}_10"]), float(r[f"p_{a}_01"])] for r in rows])
                plans[a] = choose(prob, order, len(rows) // 10)
            counts = results[clock]
            counts["budget"] += len(plans["grow"])
            for i, r in enumerate(rows):
                bits = r["y_north"], r["y_south"]
                feasible = [s for s in STATE if all(not o or s[j] == o for j, o in enumerate(bits))]
                def payoff(plan, state):
                    return int(i in plan and state == ("10", "01")[plan[i]])
                delta = [payoff(plans["grow"], s) - payoff(plans["root"], s) for s in feasible]
                for arm, plan in plans.items():
                    if all(bits):
                        counts[arm + "_complete_hits"] += payoff(plan, feasible[0])
                counts["lower"] += min(delta)
                counts["upper"] += max(delta)
                counts["ambiguous_difference_hours"] += min(delta) != max(delta)
            counts["months"] += 1
    for clock, v in results.items():
        ref = reported[clock]["all"]["comparisons"]["grow_minus_root"]["schedules"]["exclusive"]
        assert (v["lower"], v["upper"]) == (ref["lower"], ref["upper"])
        assert v["grow_complete_hits"] - v["root_complete_hits"] == ref["observed_complete_hit_difference"]
        assert v["months"] == 36
    return results


def controlled():
    orders = [tie_order([hashlib.sha256(f"R19-synthetic|{block}|{h}|{side}".encode()).digest()
                         for h in range(64) for side in ("N", "S")]) for block in range(24, 216)]
    per_seed = defaultdict(list)
    with np.load(PROTOTYPE / "hetero.npz") as archive:
        for seed in range(91900, 91924):
            prob = archive[f"seed_{seed}_probabilities"]
            labels = archive[f"seed_{seed}_labels"][24:]
            for axis, delay in enumerate((2, 1)):
                hits = {}
                for arm, index in (("grow", 5), ("root", 6), ("bank", 9)):
                    score = 0
                    for t, order in enumerate(orders):
                        plan = choose(prob[axis, index, t + 24, :, 1:3], order, 6)
                        score += sum(int(labels[t, h, d] == 1 and labels[t, h, 1-d] == 0)
                                     for h, d in plan.items())
                    hits[arm] = score
                per_seed[str(delay)].append(dict(seed=seed, **hits))
    with (PROTOTYPE / "seed_decisions.csv").open() as f:
        published = {(r["delay"], int(r["seed"]), r["policy"]): int(r["hits"])
                     for r in csv.DictReader(f) if r["law"] == "hetero" and r["schedule"] == "exclusive"
                     and r["window"] == "full"}
    out = {}
    for delay, rows in per_seed.items():
        for r in rows:
            for arm, name in (("grow", "conditional"), ("root", "root"), ("bank", "bank")):
                assert r[arm] == published[delay, r["seed"], name]
        gains = [r["grow"] - r["root"] for r in rows]
        half = 1.96 * stdev(gains) / len(rows)**.5
        out[delay] = dict(seeds=rows, mean_gain=mean(gains), wins=sum(g > 0 for g in gains),
                          interval=[mean(gains)-half, mean(gains)+half],
                          mean_grow_minus_bank=mean(r["grow"] - r["bank"] for r in rows))
    return out


if __name__ == "__main__":
    report = dict(public=public(), controlled=controlled())
    for name, path in (("public", EVALUATION / "panels.csv.gz"), ("controlled", PROTOTYPE / "hetero.npz")):
        with path.open("rb") as stream:
            report[name + "_sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
    (HERE / "primary_issues.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["public"]), {c: v["mean_gain"] for c, v in report["controlled"].items()})
