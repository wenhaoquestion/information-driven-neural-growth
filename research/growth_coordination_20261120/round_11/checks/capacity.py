"""Bound the oracle loss improvement from a second factor under the registered laws."""
import itertools
import json
import math
from pathlib import Path
from statistics import fmean


def probability(x):
    return 1 / (1 + math.exp(-x))


def kl(a, b):
    return a * math.log(a / b) + (1 - a) * math.log((1 - a) / (1 - b))


def bounds(secondary):
    primary = 1.2
    smallest_witness = primary * secondary / (primary + secondary)
    cross_edges = list(itertools.product((0, 1), (2, 3)))
    directions = [(0, 1, -1), (2, 3, 1)] + [(i, j, s) for (i, j) in cross_edges for s in (-1, 1)]
    values = []
    for base, anchor in itertools.product((-0.4, 0.4), (-0.65, 0.65)):
        h = base + anchor
        inputs = list(itertools.product((-1, 1), repeat=4))
        warm = [probability(h + primary * z[0] * z[1]) for z in inputs]
        truth = [probability(h + primary * z[0] * z[1] - secondary * z[2] * z[3]) for z in inputs]
        max_tilt = min(min(q, 1-q) for q in truth)
        best = (0.0, 0.0)
        for k in range(1, 256):
            tilt = max_tilt * k / 256
            cost = max(fmean(kl(q + tilt*s*z[i]*z[j], q) for z, q in zip(inputs, truth))
                       for i, j, s in directions)
            best = max(best, (tilt * smallest_witness - cost, tilt))
        values.append(dict(base=base, anchor=anchor, lower=best[0], tilt=best[1],
                           upper=fmean(kl(q, w) for q, w in zip(truth, warm))))
    lower, upper = (fmean(v[k] for v in values) for k in ("lower", "upper"))
    assert 0 < lower <= upper
    return dict(strata=values, per_visit=[lower, upper], shifted_horizon=[10240*lower, 10240*upper])


if __name__ == "__main__":
    result = {k: bounds(b) for k, b in (("strong_disjoint", 1.2), ("weak_disjoint", 0.6))}
    result["rank_one_representable"] = ["linear change", "sign reversal", "stationary"]
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    for k in ("strong_disjoint", "weak_disjoint"):
        print(k, result[k]["per_visit"], result[k]["shifted_horizon"])
