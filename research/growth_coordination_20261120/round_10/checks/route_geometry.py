"""Rank eligible population interactions on the pinned Seattle route grids."""

import hashlib
import itertools
import json
from pathlib import Path
from statistics import fmean, median
import sys

import numpy as np

from projection import fixture

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
sys.path.insert(0, str(COORD / "round_08/evaluation"))
from rank_verification import grid_by_leaf

SOURCE = COORD / "round_09/evaluation/new_source/results.json"
AXES = ((0, 23), (23, 34), (34, 37), (37, 45))


def route_cases(route, grid, pairs):
    n, width = grid.shape
    signs, _ = fixture(j=width, seed=910271 + route)
    cov = np.zeros((width, width), dtype=np.int64)
    sizes = np.zeros(width, dtype=np.int64)
    sums = np.zeros(width, dtype=np.int64)
    for lo, hi in AXES:
        levels = np.unique(grid[:, lo:hi], axis=0)
        m = len(levels)
        totals = levels.sum(axis=0)
        cov[lo:hi, lo:hi] = m * (levels.T @ levels) - np.outer(totals, totals)
        sizes[lo:hi] = m
        sums[lo:hi] = totals
    assert n == np.prod([sizes[lo] for lo, hi in AXES])
    eligible = [(i, j) for (lo, hi), (lo2, hi2) in itertools.combinations(AXES, 2)
                for i in range(lo, hi) for j in range(lo2, hi2) if cov[i, i] and cov[j, j]]
    assert sorted(eligible) == pairs
    left, right = zip(*pairs)
    records = []
    for idx, (i, j) in enumerate(pairs):
        mixed = np.outer(cov[i], cov[j])
        moments = mixed + mixed.T
        if idx in {0, len(pairs) // 2, len(pairs) - 1}:
            weight = (sizes[i] * grid[:, i] - sums[i]) * (sizes[j] * grid[:, j] - sums[j])
            direct = grid.T @ (weight[:, None] * grid)
            assert np.array_equal(direct * sizes[i] * sizes[j], n * moments)
        h = moments @ signs
        decoded = h @ signs.T
        scores = {"exact": moments[left, right], "sketch": (decoded + decoded.T)[left, right]}
        record = {"route": route, "target": [i, j]}
        for name, values in scores.items():
            magnitude = np.abs(values)
            leaders = np.flatnonzero(magnitude == magnitude.max())
            chosen = int(leaders[0])
            k, l = pairs[chosen]
            # For matching unordered axes, n_axis factors cancel in correlation.
            # For different axes at least one centered factor has expectation zero.
            numerator = int(moments[k, l]) ** 2
            denominator = int(cov[i, i] * cov[j, j]) * int(cov[k, k] * cov[l, l])
            assert 0 <= numerator <= denominator
            record[name] = dict(choice=[k, l], tied=len(leaders), target_among_ties=bool(idx in leaders),
                                same_pair=chosen == idx, proportional=numerator == denominator,
                                zero_signal=numerator == 0, retained_fraction=numerator / denominator)
        records.append(record)
    return records


def summarize(rows):
    out = {"cases": len(rows)}
    for policy in ("exact", "sketch"):
        values = [r[policy] for r in rows]
        fractions = [v["retained_fraction"] for v in values]
        out[policy] = {k: sum(v[k] for v in values)
                       for k in ("target_among_ties", "same_pair", "proportional", "zero_signal")}
        out[policy].update(ties=sum(v["tied"] > 1 for v in values),
                           mean_fraction=fmean(fractions), median_fraction=median(fractions))
    return out


def main():
    src = SOURCE.read_bytes()
    seattle = json.loads(src)["streams"]["seattle"]
    forks = {int(r): v for r, v in seattle["shared_work"]["router_splits"].items()}
    grids = grid_by_leaf(forks)
    rows = []
    by_route = {}
    for route, grid in sorted(grids.items()):
        subset = route_cases(route, grid, list(map(tuple, seattle["allowed_pairs"][str(route)])))
        by_route[route] = summarize(subset)
        rows.extend(subset)
    result = dict(source_sha256=hashlib.sha256(src).hexdigest(), pooled=summarize(rows),
                  routes=by_route, cases=rows)
    HERE.joinpath("route_geometry.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps(result["pooled"], indent=2))
    print("Example:", next((r for r in rows if r["exact"]["same_pair"] and r["sketch"]["zero_signal"]), None))
    print("Per route:", [(r, x["cases"], x["exact"]["proportional"], x["sketch"]["proportional"],
                           x["sketch"]["zero_signal"]) for r, x in by_route.items()])


if __name__ == "__main__":
    main()
