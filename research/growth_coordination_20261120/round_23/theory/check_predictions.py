"""Compare the sealed predictions with compact, already-issued Round 23 switch ledgers."""

import csv
import gzip
import hashlib
import json
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "prototype/results"
SEEDS = tuple(range(92200, 92224))
ORDERS = ("G_prefix", "U_prefix")
CONDITIONS = (("common_subgroup", 2), ("common_subgroup", 1), ("stationary", 2), ("persistent", 2))
TOL = 1e-8


def digest(path):
    with path.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def paired(x):
    center = mean(x)
    radius = 1.96 * stdev(x) / len(x) ** 0.5
    return dict(
        mean=center,
        lo=center - radius,
        hi=center + radius,
        positive=sum(v > TOL for v in x),
        tied=sum(abs(v) <= TOL for v in x),
        negative=sum(v < -TOL for v in x),
    )


def number(row, field):
    return float(row[field])


def change_counts():
    counts = defaultdict(list)
    with gzip.open(OUT / "controlled_switches.csv.gz", "rt", newline="") as inp:
        for r in csv.DictReader(inp):
            key = r["law"], int(r["delay"]), r["order"], int(r["seed"])
            assert int(r["switch_issue"]) == 24 + len(counts[key])
            changed = bool(int(r["changed"]))
            near = number(r, "first3_held_gain")
            late = number(r, "later_held_gain")
            total = number(r, "total_held_gain")
            assert abs(total - near - late) < TOL
            assert changed == (r["u_role"] == "T" and r["g_role"] in ("I", "P"))
            rev = (near > TOL and total < -TOL) or (near < -TOL and total > TOL)
            assert int(r["sign_reversed"]) == int(rev)
            if not changed:
                assert max(abs(near), abs(late), abs(total)) < TOL
            counts[key].append(
                (changed, r["g_role"], rev, total, bool(r["first_later_changed_search"]))
            )
    return counts


def summary(rows, switches, law, delay, order):
    group = [rows[law, delay, order, s] for s in SEEDS]
    entries = [t for s in SEEDS for t in switches[law, delay, order, s]]
    assert len(entries) == 24 * 192
    changed = [e for e in entries if e[0]]
    assert len(changed) == sum(int(r["changed_switches"]) for r in group)
    results = {}
    for metric in ("held", "expected"):
        vectors = {
            s: [number(r, s + "_" + metric + "_gain") for r in group]
            for s in ("first3", "later", "total")
        }
        gain = [number(r, "endpoint_" + metric + "_gain") for r in group]
        assert all(abs(a - b) < TOL for a, b in zip(gain, vectors["total"]))
        contrasts = [y - x for x, y in zip(vectors["first3"], vectors["later"])]
        assert all(
            abs(a - number(r, "later_minus_first3_" + metric + "_gain")) < TOL
            for a, r in zip(contrasts, group)
        )
        results[metric] = {k: paired(v) for k, v in vectors.items()} | {
            "later_minus_first3": paired(contrasts)
        }
    abs_sum = fsum(abs(e[3]) for e in changed)
    net = fsum(e[3] for e in changed)
    assert abs(net / 24 - results["held"]["total"]["mean"]) < TOL
    return results | dict(
        active=len(changed),
        opportunities=len(entries),
        to_parent=sum(e[1] == "P" for e in changed),
        to_incumbent=sum(e[1] == "I" for e in changed),
        zero_change_seeds=sum(int(r["changed_switches"]) == 0 for r in group),
        strict_reversals=sum(e[2] for e in changed),
        later_search_branches=sum(e[4] for e in changed),
        signed_total=net,
        absolute_row_sum=abs_sum,
        canceled_fraction=1 - abs(net) / abs_sum if abs_sum else None,
        near_three_seed_vector=[number(r, "first3_held_gain") for r in group],
        actual_visits=sum(int(r["actual_suffix_visits"]) for r in group),
        literal_visits=sum(int(r["literal_suffix_visits"]) for r in group),
    )


def main():
    lock = json.loads((HERE / "predictions_lock.json").read_bytes())
    assert digest(HERE / lock["file"]) == lock["sha256"]
    with (OUT / "controlled_seeds.csv").open(newline="") as inp:
        rows = {
            (r["law"], int(r["delay"]), r["order"], int(r["seed"])): r for r in csv.DictReader(inp)
        }
    assert len(rows) == len(CONDITIONS) * len(SEEDS) * len(ORDERS)
    switches = change_counts()
    summary_by = {}
    order_interaction = {}
    for law, d in CONDITIONS:
        groups = {}
        for o in ORDERS:
            groups[o] = summary(rows, switches, law, d, o)
        v = []
        for s in SEEDS:
            g, u = (rows[law, d, o, s] for o in ORDERS)
            diff = lambda name: number(g, name) - number(u, name)
            for m in ("held", "held_zero", "held_one", "expected", "expected_zero", "expected_one"):
                nd, ld = diff("first3_" + m + "_gain"), diff("later_" + m + "_gain")
                assert (
                    max(
                        abs(nd + ld),
                        abs(diff("endpoint_" + m + "_gain")),
                        abs(diff("later_minus_first3_" + m + "_gain") + 2 * nd),
                    )
                    < TOL
                )
            v.append(diff("first3_held_gain"))
        summary_by[f"{law}/{d}"] = groups
        order_interaction[f"{law}/{d}"] = paired(v)
    primary = summary_by["common_subgroup/2"]
    checks = {}
    for o in ORDERS:
        d = primary[o]
        checks[o] = dict(
            later_exceeds_near=d["held"]["later_minus_first3"]["mean"] > 0,
            fewer_than_five_percent=d["active"] < 0.05 * d["opportunities"],
            at_least_one_strict_reversal=d["strict_reversals"] > 0,
        )
    checks["near_differs_across_orders"] = abs(order_interaction["common_subgroup/2"]["mean"]) > TOL
    checks["prior_stationary_less_than_half_strictly_negative"] = (
        summary_by["stationary/2"]["G_prefix"]["held"]["total"]["negative"] < 12
    )
    print(
        json.dumps(
            dict(
                predictions_sha256=lock["sha256"],
                inputs_sha256={
                    n: digest(OUT / n)
                    for n in ("controlled_seeds.csv", "controlled_switches.csv.gz")
                },
                verdicts=checks,
                estimates=summary_by,
                near_G_minus_near_U=order_interaction,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
