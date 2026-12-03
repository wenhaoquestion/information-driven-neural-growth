"""Chronological fixed-calendar controls with and without a two-year half-life."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
sys.path.insert(0, str(EVAL))
from source.issue_grid import reconstruct

DECAY = 2 ** (-1 / 24)
POLICIES = ("lifetime", "discounted", "matched_shrinkage")
SEAL = "3b6a9f09d8df23dc4025298feb449990199168e2fd095373ef95ab466dd980fc"


def sufficient_statistics(rows):
    counts = np.zeros((108, 72, 2), dtype=int)
    for stamp, _, label in rows:
        if label is not None:
            block = (stamp.year - 2017) * 12 + stamp.month - 1
            cell = 3 * stamp.hour + max(0, stamp.weekday() - 4)
            counts[block, cell] += (1, label)
    return counts


def seasonal(pool, season):
    n, s = pool.T
    v, u = season.T
    return (u + 32 * (s + .5) / (n + 1)) / (v + 32)


def match(counts, discounted):
    n, s = counts.T
    weight = discounted[:, 0]
    rate = np.divide(s, n, out=np.zeros_like(weight), where=n > 0)
    return np.column_stack((weight, weight * rate))


def assess(counts, p):
    n, s = counts.T
    loss = -float(np.dot(s, np.log(p)) + np.dot(n - s, np.log1p(-p)))
    actions = {}
    for threshold in (.2, .5, .8):
        alert = p >= threshold
        fp, fn = int((n - s)[alert].sum()), int(s[~alert].sum())
        actions[str(threshold)] = dict(false_alarms=fp, misses=fn)
    return dict(loss=loss, actions=actions)


def replay(counts, delay):
    lifetime = np.zeros((13, 72, 2), dtype=np.int64)
    weighted = np.zeros_like(lifetime, dtype=float)
    results, issued = [], {}
    worst_direct = 0.
    for block in range(len(counts)):
        due = block - delay
        if due >= 0:
            weighted *= DECAY
            for table in (lifetime, weighted):
                table[due % 12] += counts[due]
                table[12] += counts[due]
        if block < 96:
            continue
        m = block % 12
        p = seasonal(lifetime[12], lifetime[m])
        q = seasonal(weighted[12], weighted[m])
        matched = seasonal(match(lifetime[12], weighted[12]), match(lifetime[m], weighted[m]))
        # Independent closed-form reconstruction indexed by observation month.
        ages = np.arange(due, -1, -1)
        tables = counts[:due+1] * np.exp2(-ages[:, None, None]/24)
        direct = seasonal(tables.sum(axis=0), tables[m::12].sum(axis=0))
        worst_direct = max(worst_direct, float(np.max(np.abs(direct - q))))
        assert np.allclose(direct, q, rtol=0, atol=2e-14)
        issued[block] = p
        results.append({name: assess(counts[block], prob)
                        for name, prob in zip(POLICIES, (p, q, matched), strict=True)})
    totals = {}
    for name in POLICIES:
        totals[name] = dict(loss=math.fsum(row[name]["loss"] for row in results), actions={})
        for threshold in (".2", ".5", ".8"):
            key = str(float(threshold))
            totals[name]["actions"][key] = {kind: sum(row[name]["actions"][key][kind] for row in results)
                                            for kind in ("false_alarms", "misses")}
    diffs = [row["discounted"]["loss"] - row["lifetime"]["loss"] for row in results]
    costs = dict(numeric_count_bytes=weighted.nbytes, monthly_decay_multiplications=weighted.size,
                 warm_releases_before_first_scored_issue=97-delay,
                 total_releases_used_by_last_issue=108-delay,
                 scored_issues=12, scored_cell_probabilities_per_policy=12*72)
    return dict(totals=totals, months=results, discounted_minus_lifetime_by_month=diffs,
                direct_max_probability_error=worst_direct,costs=costs), issued


def official(results, issued):
    receipts = sorted(EVAL.rglob("execution_receipt.json"))
    if not receipts:
        return None
    if len(receipts) != 1:
        raise ValueError("expected one registered Seattle run")
    receipt = json.loads(receipts[0].read_text())
    panel = receipts[0].parent / "panels.csv.gz"
    with panel.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == receipt["sha256"][panel.name]
    losses = {"delayed": {}, "prompt": {}}
    discrepancies = []
    with gzip.open(panel, "rt") as stream:
        for row in csv.DictReader(stream):
            if row["phase"] != "scored":
                continue
            clock, block, cell = row["clock"], int(row["block"]), int(row["cell"])
            discrepancies.append(abs(float(row["p_base"]) - issued[clock][block][cell]))
            if row["y"] == "":
                continue
            for name, value in row.items():
                if name.startswith("p_"):
                    p = float(value)
                    loss = -math.log(p) if row["y"] == "1" else -math.log1p(-p)
                    losses[clock].setdefault(name[2:], []).append(loss)
    assert max(discrepancies) < 1e-14
    arms = {clock: {a: math.fsum(v) for a,v in values.items()} for clock,values in losses.items()}
    for clock, values in arms.items():
        assert abs(values["base"] - results[clock]["totals"]["lifetime"]["loss"]) < 1e-8
    return dict(panel_sha256=receipt["sha256"][panel.name], max_base_error=max(discrepancies),
                official_served_losses=arms)


def main():
    assert hashlib.sha256((HERE/"recency_protocol.md").read_bytes()).hexdigest() == SEAL
    rows, coverage = reconstruct()
    counts = sufficient_statistics(rows)
    results, issued = {}, {}
    start = perf_counter()
    for clock, delay in (("delayed", 2), ("prompt", 1)):
        results[clock], issued[clock] = replay(counts, delay)
    elapsed = perf_counter() - start
    check = official(results, issued)
    result = dict(protocol_sha256=SEAL, sample_sha256=coverage["sample_sha256"],
                  exposure=coverage["phases"]["deployment"], clocks=results, official=check)
    (HERE/"recency.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Joint in-memory replay and direct verification (seconds)", round(elapsed, 4))
    for clock, values in results.items():
        print(clock, {k: round(v["loss"], 6) for k,v in values["totals"].items()})


if __name__ == "__main__":
    main()
