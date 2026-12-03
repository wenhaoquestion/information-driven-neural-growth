"""Every one-edit neighbor and the exact two-path mixture on the controlled cube."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"round_13/theory"))
import check_capacity as cube


U = cube.ENTRIES.index((cube.U, 1.))
V = cube.ENTRIES.index((cube.V, -1.))
PHASES = {"U": ("keep", (U,)), "U+V": ("add", (U, V)), "V": ("replace", (V,))}
ALL = np.arange(len(cube.ENTRIES))
EDGES = cube.EDGE
VALID = cube.ALLOWED
OFFSETS = cube.COEF
TOL = 1e-12


def canonical(i, j):
    return tuple(sorted(k for k in (i, j) if k))


def tiers(target):
    """Smaller tier is better, independently of the retained term's magnitude."""
    out = np.where(np.abs(OFFSETS) == .5, 3, 4)
    out[0] = 2
    for e in target:
        same = EDGES == EDGES[e]
        aligned = np.sign(OFFSETS) == np.sign(OFFSETS[e])
        full = np.abs(OFFSETS) == 1.
        out[same & aligned & full] = 0
        out[same & aligned & ~full] = 1
        out[same & ~aligned & ~full] = 5
        out[same & ~aligned & full] = 6
    return out


def audit_graph(grid, target):
    tier = tiers(target)
    winner_by_retained = []
    counts = np.zeros(3, dtype=int)  # strictly worse, tied, strictly better
    degree = Counter()
    min_gap = np.inf
    for r in ALL:
        ids = ALL[VALID[r]]
        raw = grid[r, ids]
        # A four-block population history has 256 independent row exposures.
        ranked = np.round(256*raw, 10)
        delta = raw[:, None]-raw[None, :]
        sign = (delta > TOL).astype(int) - (delta < -TOL).astype(int)
        np.testing.assert_array_equal(sign, np.sign(tier[ids,None]-tier[None,ids]))
        np.testing.assert_array_equal(sign, np.sign(ranked[:, None]-ranked[None, :]))
        min_gap = min(min_gap, float(delta[sign > 0].min()))
        counts += np.bincount(sign[np.triu_indices(len(ids), 1)]+1, minlength=3)
        counts += np.bincount(sign[np.tril_indices(len(ids), -1)]+1, minlength=3)
        options = [canonical(r, i) for i in ids]
        best = min(zip(ranked, options), key=lambda x: (x[0], len(x[1]), x[1]))
        winner_by_retained.append(best)
        for state in options:
            degree[state] += len(ids)-1
    assert len(degree) == 34585
    size = {0:265, 1:525, 2:521}
    assert all(n+1 == size[len(s)] for s, n in degree.items())
    assert counts.sum() == sum(degree.values())
    next_state = {}
    for state in degree:
        if len(state) < 2:
            keep_options = (0, *state)
        else:
            keep_options = state
        score, best = min((winner_by_retained[r] for r in keep_options),
                          key=lambda x: (x[0], len(x[1]), x[1]))
        i, j = (*state, 0, 0)[:2]
        next_state[state] = best if score < round(256*grid[i,j], 10) else state
    assert next_state[target] == target
    steps = Counter()
    for state, first in next_state.items():
        assert next_state[first] == target
        steps[0 if state == target else 1 if first == target else 2] += 1
    assert steps[1] == size[len(target)]-1
    print("  directed worse/tied/better:", counts.tolist(), "min positive gain:", f"{min_gap:.9f}")
    print("  best-edit distances 0,1,2:", [steps[i] for i in range(3)])
    return min_gap


def mixture_minima():
    """All 261 x 265 simultaneous path choices conditional on warm anchor +U."""
    rows = np.array(list(product((-1., 1.), repeat=cube.WIDTH)))
    i, j = np.array(cube.PAIRS).T
    words = np.column_stack((np.ones(len(rows)), rows[:, i]*rows[:, j]))
    u, v = words[:, EDGES[U]], -words[:, EDGES[V]]
    risk = {phase: np.zeros(VALID.shape) for phase in PHASES}
    for su, sv in product((-1., 1.), repeat=2):
        subset = words[(u == su) & (v == sv)]
        masks = {s: (subset == s).astype(float) for s in (-1,1)}
        for s, t in product((-1,1), repeat=2):
            freq = (masks[s].T @ masks[t])[EDGES[:,None], EDGES[None,:]] / (len(rows)*4)
            for h in (-1.05,-.25,.25,1.05):
                p1 = cube.sigmoid(h+su+OFFSETS*s)
                p2 = cube.sigmoid(h+OFFSETS*t)
                f = (p1[:,None]+p2[None,:])/2
                for label, g in (("U", su), ("U+V", su+sv), ("V", sv)):
                    truth = cube.sigmoid(h+g)
                    risk[label] += freq*(-truth*np.log(f)-(1-truth)*np.log1p(-f))
    expected = {"U": {(0, U)}, "U+V": {(V, U), (V, V)}, "V": {(V, V)}}
    out = {}
    for phase, arr in risk.items():
        arr[~VALID[U], :] = np.inf
        least = float(arr.min())
        assert set(zip(*np.where(abs(arr-least) < TOL))) == expected[phase]
        out[phase] = least
    return out


def mixed_history(pure):
    def best_neighbor(grid, kept):
        options = [(round(256*grid[r,j], 10), canonical(r,j)) for r in kept for j in ALL[VALID[r]]]
        return min(options, key=lambda x: (x[0], len(x[1]), x[1]))[1]

    half_u = cube.ENTRIES.index((cube.U, .5))
    half_v = cube.ENTRIES.index((cube.V, -.5))
    for changed in range(1, 5):
        f = changed/4
        middle = (1-f)*pure["keep"]+f*pure["add"]
        late = (1-f)*pure["add"]+f*pure["replace"]
        add = best_neighbor(middle, (0,U))
        retire = best_neighbor(late, (U,V))
        assert add == ((U,), canonical(U,half_v), canonical(U,half_v), canonical(U,V))[changed-1]
        assert retire == (canonical(half_u,V), canonical(half_u,V), (V,), (V,))[changed-1]


def main():
    pure, entropy = cube.reduced_risks()
    cube.full_cube_check(pure)
    mixed_history(pure)
    mixture = mixture_minima()
    phase_cost = {}
    for phase, (law, target) in PHASES.items():
        print(phase)
        grid = pure[law]
        audit_graph(grid, target)
        mutable_two = float(grid[VALID].min())
        protected = float(grid[U, VALID[U]].min())
        mutable_one = float(grid[0].min())
        phase_cost[phase] = np.array([mutable_two, protected, mutable_one, mixture[phase]])-entropy[law]
        print("  excess per row (two, protected, one, mixture):", phase_cost[phase].round(12).tolist())
    for middle, last in (("U+V","V"), ("U+V","U"), ("U+V","U+V"), ("V","V"), ("U","U")):
        total = 64*(32*phase_cost["U"]+64*phase_cost[middle]+96*phase_cost[last])
        print(f"32 U, 64 {middle}, 96 {last} blocks:", total.round(6).tolist())


if __name__ == "__main__":
    main()
