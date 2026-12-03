"""Count first-order logit directions at a singleton birth on known route grids."""

import argparse
import itertools
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
sys.path.insert(0, str(COORD / "round_08/evaluation"))
from rank_verification import grid_by_leaf

AXES = ((0, 23), (23, 34), (34, 37), (37, 45))
PRIME = 1009


def add_columns(basis, columns):
    """A nonzero minor modulo a prime certifies the same rank lower bound over R."""
    out = dict(basis)
    for column in columns:
        c = column % PRIME
        for pivot in sorted(out):
            c = (c - c[pivot] * out[pivot]) % PRIME
        indices = np.flatnonzero(c)
        if len(indices):
            pivot = int(indices[0])
            out[pivot] = c * pow(int(c[pivot]), -1, PRIME) % PRIME
    return out


def derivatives(axis_values):
    """Logit derivatives in a basis of mixed contrasts against the first axis level."""
    sizes = list(map(len, axis_values))
    active = [i for i, n in enumerate(sizes) if n]
    blocks = list(itertools.combinations(active, 2))
    for a in active:
        for e in np.eye(sizes[a], dtype=np.int64):
            parts = []
            for b, c in blocks:
                if a == b:
                    block = np.outer(e, axis_values[c])
                elif a == c:
                    block = np.outer(axis_values[b], e)
                else:
                    block = np.zeros((sizes[b], sizes[c]), dtype=np.int64)
                parts.append(block.ravel())
            yield np.concatenate(parts) if parts else np.zeros(0, dtype=np.int64)


def route_rank(grid, pairs):
    levels = [np.unique(grid[:, lo:hi], axis=0) for lo, hi in AXES]
    sizes = [len(v)-1 for v in levels]
    active = sum(d > 0 for d in sizes)
    f = [np.arange(1, d+1, dtype=np.int64) for d in sizes]
    incumbent = add_columns({}, derivatives(f))
    expected_old = sum(sizes) - int(active == 2) if active >= 2 else 0
    assert len(incumbent) == expected_old
    anchors = sorted({j for p in pairs for j in p})
    counts = []
    for j in anchors:
        a = next(i for i, (lo, hi) in enumerate(AXES) if lo <= j < hi)
        idx = j - AXES[a][0]
        g = [np.zeros_like(x) for x in f]
        g[a] = levels[a][1:, idx] - levels[a][0, idx]
        assert np.any(g[a])
        proportional = np.array_equal(g[a] * f[a][0], f[a] * g[a][0])
        star = sum(sizes)-sizes[a]
        overlap = 1
        if active == 2 and proportional:
            overlap = star
        elif active == 3 and proportional:
            overlap = 2
        increment = star-overlap
        checked_star = len(add_columns({}, derivatives(g)))
        checked_extra = len(add_columns(incumbent, derivatives(g)))-len(incumbent)
        assert (star, increment) == (checked_star, checked_extra)
        counts.append(dict(anchor=j, axis=a, residual_star=star, incumbent_overlap=overlap,
                           additional_directions=increment))
    return dict(levels=[d+1 for d in sizes], main_rank=1+sum(sizes), factor_tangent=len(incumbent),
                anchors=counts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("round", type=int, choices=(10, 11))
    nround = parser.parse_args().round
    src = COORD / f"round_{nround:02d}/evaluation/results.json"
    d = json.loads(src.read_bytes())
    router = {int(r): s for r, s in d["shared_work"]["router_splits"].items()}
    grids = grid_by_leaf(router)
    rows = {r: route_rank(grid, d["allowed_pairs"][str(r)]) for r, grid in sorted(grids.items())}
    all_values = [a["additional_directions"] for row in rows.values() for a in row["anchors"]]
    result = dict(input_round=nround, total_grid_rows=sum(map(len, grids.values())),
                  eligible_anchor_routes=len(all_values), min_increment=min(all_values),
                  max_increment=max(all_values), no_increment=all_values.count(0), routes=rows)
    assert result["total_grid_rows"] == 7776
    path = HERE / f"tangent_round{nround}.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(nround, len(rows), len(all_values), min(all_values), max(all_values), all_values.count(0))


if __name__ == "__main__":
    main()
