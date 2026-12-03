"""Reconstruct registered exclusive-hit schedules and their feasible gains without fitting."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import importlib.util
from itertools import groupby
import json
from pathlib import Path
from statistics import mean, stdev

import numpy as np

from audit_frontier_fixture import optimal_width, units


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
CONTROL = HERE.parent / "prototype" / "results"
spec = importlib.util.spec_from_file_location("previous_primary", HERE.parents[1] / "round_19/checks/primary_issues.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def public():
    with gzip.open(EVAL / "source/assessment.csv.gz", "rt") as f:
        labels = {r["timestamp"]: tuple(int(r[k]) if r[k] else -1 for k in ("north", "south"))
                  for r in csv.DictReader(f) if r["timestamp"][:4] == "2026"}
    assert len(labels) == 5831
    results = defaultdict(Counter)
    with gzip.open(EVAL / "panels.csv.gz", "rt") as f:
        scored = (r for r in csv.DictReader(f) if r["phase"] == "scored")
        monthly = groupby(scored, lambda r: (r["scenario"], r["clock"], r["month"]))
        for (scenario, clock, _month), group in monthly:
            rows = list(group)
            order = previous.tie_order([hashlib.sha256(f"BGT-R15-allocation-v1|{r['timestamp']}|{s}".encode()).digest()
                                        for r in rows for s in ("north", "south")])
            plans = {}
            for arm in ("obs", "complete", "bank_obs", "bank_complete"):
                q = np.asarray([[float(r[f"p_{arm}_10"]), float(r[f"p_{arm}_01"])] for r in rows])
                plans[arm] = previous.choose(q, order, len(rows) // 10)
            for ref in ("complete", "bank_obs", "bank_complete"):
                out = results[scenario, clock, ref]
                out["shifts"] += len(plans[ref])
                for i, row in enumerate(rows):
                    bits = labels[row["timestamp"]]
                    first, second = (plan.get(i, -1) for plan in (plans["obs"], plans[ref]))
                    payoffs = []
                    for n, s in ((0, 0), (1, 0), (0, 1), (1, 1)):
                        if bits[0] not in (-1, n) or bits[1] not in (-1, s):
                            continue
                        hit = {0: n * (1-s), 1: s * (1-n), -1: 0}
                        payoffs.append(hit[first] - hit[second])
                    a, c = units(first, second, bits)
                    assert max(payoffs)-min(payoffs) == a+c
                    out["lower"] += min(payoffs)
                    out["upper"] += max(payoffs)
                    out["one_reading_units"] += a
                    out["two_reading_hours"] += c
                    out["different_action_hours"] += int(first != second)
    report = json.loads((EVAL / "results.json").read_bytes())
    comparisons = {}
    for (scenario, clock, ref), v in results.items():
        official = report["scenarios"][scenario]["clocks"][clock]["all"]["comparisons"]["obs_minus_"+ref]
        sched = official["schedules"]["exclusive"]
        assert (v["lower"], v["upper"]) == (sched["lower"], sched["upper"])
        a, c = v["one_reading_units"], v["two_reading_hours"]
        comparisons["/".join((scenario, clock, ref))] = dict(v, exact_identification_cost=a+2*c,
            worst_case_width_by_budget={str(k): optimal_width(a,c,k) for k in (0,1,2,5,10,25,50,100)})
    return comparisons


def controlled():
    orders = [previous.tie_order([hashlib.sha256(f"R19-synthetic|{t}|{h}|{d}".encode()).digest()
                                  for h in range(64) for d in ("N", "S")]) for t in range(24,216)]
    raw = defaultdict(list)
    with np.load(CONTROL / "hetero_random.npz") as archive:
        for seed in range(92000,92024):
            probabilities = archive[f"seed_{seed}_probabilities"]
            observations = archive[f"seed_{seed}_labels"][24:]
            truth = archive[f"seed_{seed}_true_probabilities"][24:]
            for axis, delay in enumerate((2,1)):
                row = {"seed": seed}
                for arm, index in (("obs",6), ("complete",3), ("bank_obs",10), ("bank_complete",9)):
                    hits = 0
                    expected = 0.
                    for t, order in enumerate(orders):
                        plan = previous.choose(probabilities[axis,index,t+24,:,1:3], order, 6)
                        for h, d in plan.items():
                            hits += int(observations[t,h,d] == 1 and observations[t,h,1-d] == 0)
                            expected += truth[t,h,1+d]
                    row[arm] = {"hits": hits, "expected": expected}
                raw[str(delay)].append(row)
    with (CONTROL / "seed_decisions.csv").open() as stream:
        official = {(r["delay"], int(r["seed"]), r["policy"]): r for r in csv.DictReader(stream)
                    if (r["law"], r["scenario"], r["window"], r["schedule"]) ==
                       ("hetero", "random", "full", "exclusive")}
    results = {}
    for delay, rows in raw.items():
        pairs = {}
        for r in rows:
            for arm, native in (("obs", "oo"), ("complete", "cc"), ("bank_obs", "bank_oo"), ("bank_complete", "bank_cc")):
                expected = official[delay, r["seed"], native]
                assert r[arm]["hits"] == int(expected["hits"])
                assert abs(r[arm]["expected"] - float(expected["expected_hits"])) < 1e-8
        for arm in ("complete", "bank_obs", "bank_complete"):
            delta = [r["obs"]["hits"]-r[arm]["hits"] for r in rows]
            gain = mean(delta)
            half = 1.96 * stdev(delta) / len(delta)**.5
            pairs[arm] = dict(mean_gain=gain, interval=[gain-half,gain+half], wins=sum(n>0 for n in delta),
                              ties=delta.count(0), expected_gain=mean(r["obs"]["expected"]-r[arm]["expected"] for r in rows))
        results[delay] = dict(comparisons=pairs, seeds=rows)
    return results


if __name__ == "__main__":
    result = dict(public=public(), controlled=controlled(),
                  inputs={p.name:sha(p) for p in (EVAL/"panels.csv.gz",EVAL/"source/assessment.csv.gz",CONTROL/"hetero_random.npz")})
    (HERE/"primary_issues.json").write_text(json.dumps(result, indent=2)+"\n")
    print(result["public"]["masked/delayed/complete"], result["controlled"]["2"]["comparisons"])
