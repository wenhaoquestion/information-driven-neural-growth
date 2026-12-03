"""Decompose the primary comparison from a chronological forecast ledger."""
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mixture_loss(a, b):
    return min(a, b) + math.log(2) - math.log1p(math.exp(-abs(a - b)))


def probability(a, b, loss_a, loss_b):
    # Posterior probability of expert A from an equal prior.
    if loss_a <= loss_b:
        weight_b = math.exp(loss_a - loss_b)
        return (a + weight_b * b) / (1 + weight_b)
    weight_a = math.exp(loss_b - loss_a)
    return (weight_a * a + b) / (1 + weight_a)


def loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def decompose(rows):
    total = dict.fromkeys(("hard", "frozen", "global", "local", "per_route", "shared_prior"), 0.)
    routes = defaultdict(lambda: [0., 0.])
    n = 0
    for y, route, hard, frozen, local, global_p in rows:
        cost = routes[route]
        separate = probability(hard, frozen, *cost)
        shared = probability(local, global_p, total["local"], total["global"])
        assert abs(global_p - probability(hard, frozen, total["hard"], total["frozen"])) < 1e-9
        for key, p in zip(total, (hard, frozen, global_p, local, separate, shared)):
            total[key] += loss(p, y)
        cost[0] += loss(hard, y)
        cost[1] += loss(frozen, y)
        n += 1
    assert n > 0
    for key, check in (("per_route", sum(mixture_loss(*v) for v in routes.values())),
                       ("shared_prior", mixture_loss(total["local"], total["global"]))):
        assert abs(total[key] - check) < 1e-7, (key, check)
    return dict(n=n, cumulative_nats=total, per_route_minus_global=total["per_route"]-total["global"],
                local_minus_per_route=total["local"]-total["per_route"],
                local_minus_global=total["local"]-total["global"],
                route_hard_minus_frozen={k:v[0]-v[1] for k,v in routes.items()})


def read_ledger(path):
    with gzip.open(path, "rt") as handle:
        for row in csv.DictReader(handle):
            yield (int(row["target"]), row["cut_leaf"], float(row["p_hard"]), float(row["p_frozen"]),
                   float(row["p_local"]), float(row["p_global"]))


if __name__ == "__main__":
    result = decompose(read_ledger(HERE.parent / "evaluation/predictions.csv.gz"))
    print(json.dumps(result, indent=2))
