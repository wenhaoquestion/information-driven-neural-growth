"""R19 population risks on the registered full cube and rigorous reduced-cell checks."""

from itertools import combinations, product
from math import log

import mpmath as mp
import numpy as np

GRID = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
LAWS = ("heterogeneous", "uniform", "interaction", "volume", "stationary")
SIGNS = (-1, 1)
H, A, B = 0, 1, 2
WIDTH = 12
LEAVES = [()] + [
    tuple(zip(cols, signs))
    for n in (1, 2)
    for cols in combinations(range(WIDTH), n)
    for signs in product(SIGNS, repeat=n)
]


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def full_cube(law):
    """Accumulate the four individual outcome losses on each of 8,192 cells."""
    signs = np.asarray(list(product(SIGNS, repeat=WIDTH + 1)), dtype=np.int8)
    v = signs[:, -1]
    z = 0.35 * signs[:, H] + 0.1 * v
    a, b = signs[:, A], signs[:, B]
    change = {"heterogeneous": a, "interaction": a * b, "uniform": 1}.get(law, 0)
    busy, discord = np.exp(0.8 * v), 2 * np.exp(-0.4 * v)
    true_busy = np.exp(0.8 * v + int(law == "volume"))
    rate = sigmoid(z + change)
    truth = np.stack([np.ones(len(v)), discord * rate, discord * (1 - rate), true_busy], axis=1)
    truth /= truth.sum(axis=1, keepdims=True)
    q = np.stack([np.ones(len(v)), discord, busy], axis=1)
    q /= q.sum(axis=1, keepdims=True)
    fields = np.empty((len(v), 2, len(GRID)))
    # Direct expected two binary scores of each outcome, independent of reduced formulas below.
    for i, coef in enumerate(GRID):
        s = sigmoid(z + coef)
        p = np.stack([q[:, 0], q[:, 1] * s, q[:, 1] * (1 - s), q[:, 2]], axis=1)
        fields[:, 0, i] = -truth[:, 1] * np.log(p[:, 1] / q[:, 1]) - truth[:, 2] * np.log(
            p[:, 2] / q[:, 1]
        )
        pn, ps = p[:, 1] + p[:, 3], p[:, 2] + p[:, 3]
        north = np.stack([1 - pn, pn, 1 - pn, pn], axis=1)
        south = np.stack([1 - ps, 1 - ps, ps, ps], axis=1)
        fields[:, 1, i] = -0.5 * (truth * (np.log(north) + np.log(south))).sum(axis=1)
    costs = {}
    for leaf in LEAVES:
        keep = np.ones(len(signs), dtype=bool)
        for col, val in leaf:
            keep &= signs[:, col] == val
        costs[leaf] = fields[keep].sum(axis=0) / len(signs)
    return costs


def interval_cells(law):
    """Sixteen equal cells. Nine other signs integrate out exactly on any legal leaf."""
    iv = mp.iv
    iv.dps = 42
    exp, ln = iv.exp, iv.ln
    number = iv.mpf
    grid = [number(str(c)) for c in GRID]
    cells = []
    for h, a, b, v in product(SIGNS, repeat=4):
        z = number(".35") * h + number(".10") * v
        ob = exp(number(".8") * v)
        od = 2 * exp(number("-.4") * v)
        den = 1 + ob + od
        true_ob = ob * exp(int(law == "volume"))
        true_den = 1 + true_ob + od
        delta = {"heterogeneous": a, "interaction": a * b, "uniform": 1}.get(law, 0)
        m = 1 / (1 + exp(-z - delta))
        d = od / true_den
        target_marg = [(true_ob + od * t) / true_den for t in (m, 1 - m)]
        vals = [[], []]
        for c in grid:
            s = 1 / (1 + exp(-z - c))
            vals[0].append(d * (ln(1 + exp(z + c)) - m * (z + c)))
            pred_marg = [(ob + od * t) / den for t in (s, 1 - s)]
            vals[1].append(
                -sum(mu * ln(pi) + (1 - mu) * ln(1 - pi) for mu, pi in zip(target_marg, pred_marg))
                / 2
            )
        cells.append(((h, a, b), vals))
    return cells


def reduced(costs, cells):
    # Nuisance signs only halve the mass and cannot change an optimum.
    cache = {}
    for leaf, direct in costs.items():
        informative = tuple((c, s) for c, s in leaf if c < 3)
        if informative not in cache:
            selected = [vec for atom, vec in cells if all(atom[c] == s for c, s in informative)]
            quant = [
                [sum(row[j][i] for row in selected) / 16 for i in range(len(GRID))]
                for j in range(2)
            ]
            cache[informative] = quant
            for values in quant:
                best = min(range(len(GRID)), key=lambda i: float(values[i].mid))
                assert all(values[i] > values[best] for i in range(len(GRID)) if i != best)
        factor = 2 ** (len(leaf) - len(informative))
        arr = np.array([[float(x.mid) for x in values] for values in cache[informative]]) / factor
        np.testing.assert_allclose(arr, direct, atol=1.5e-13, rtol=0)
        assert np.array_equal(arr.argmin(axis=1), direct.argmin(axis=1))
    return cache


def topologies():
    yield (None, None, None), ((),)
    for j in range(WIDTH):
        child = [((j, s),) for s in SIGNS]
        choices = [None] + [k for k in range(WIDTH) if k != j]
        for left, right in product(choices, repeat=2):
            leaves = []
            for node, split in zip(child, (left, right)):
                if split is None:
                    leaves.append(node)
                else:
                    leaves.extend(tuple(sorted(node + ((split, s),))) for s in SIGNS)
            yield (j, left, right), tuple(leaves)


def main():
    shapes = list(topologies())
    assert len(LEAVES) == 289 and len(shapes) == 1729
    for law in LAWS:
        direct = full_cube(law)
        small = reduced(direct, interval_cells(law))
        for j, name in enumerate(("conditional", "marginal")):
            r = min(small[()][j], key=lambda v: float(v.mid))
            best = {leaf: min(v[j]) for leaf, v in direct.items()}
            scores = [
                (tuple_id, leaves, sum(best[k] for k in leaves)) for tuple_id, leaves in shapes
            ]
            oracle = [
                min(loss for _, leaves, loss in scores if len(leaves) == size)
                for size in range(1, 5)
            ]
            opts = np.array(
                [
                    GRID[x]
                    for x in [
                        direct[()][j].argmin(),
                        direct[((H, -1),)][j].argmin(),
                        direct[((H, 1),)][j].argmin(),
                    ]
                ]
            )
            expected_root = 1.0 if law == "uniform" else 0.0
            if law in ("heterogeneous", "interaction"):
                expected_h = (0.125, -0.125 if j == 0 else 0.0)
            elif law == "volume" and j == 1:
                expected_h = (0.125, 0.0)
            else:
                expected_h = (expected_root, expected_root)
            assert tuple(opts) == (expected_root, *expected_h)
            # Interval positivity for the structural H effect, with exact equalities
            # for redundant features following separately by independent fair signs.
            h_cost = sum(min(small[((H, s),)][j], key=lambda x: float(x.mid)) for s in SIGNS)
            if len(set(expected_h)) > 1:
                assert r - h_cost > 0
            gain = np.array(oracle[0]) - np.array(oracle)
            stump = {rank[0]: loss for rank, leaves, loss in scores if len(leaves) == 2}
            winners = [k for k, value in stump.items() if abs(value - min(stump.values())) < 1e-10]
            if law == "heterogeneous":
                assert winners == [A]
            elif law == "interaction" or (law == "volume" and j == 1):
                assert winners == [H]
                h_tree = [loss for rank, _, loss in scores if rank[0] == H]
                assert max(h_tree) - min(h_tree) < 2e-13
            else:
                assert winners == list(range(WIDTH))
            if law == "interaction":
                assert abs(gain[3] / 2 - gain[2]) < 2e-13
                full_winners = [rank for rank, _, loss in scores if abs(loss - oracle[3]) < 1e-10]
                assert sorted(full_winners) == [(A, B, B), (B, A, A)]
            print(
                law,
                name,
                "root,H-,H+",
                *opts,
                "root loss",
                round(oracle[0], 12),
                "H gain",
                round(float((r - h_cost).mid), 12),
                "2/3/4-leaf gains",
                *gain[1:].round(12),
            )
            if law == "volume" and j == 1:
                lo = direct[((H, -1),)]
                print(
                    "volume marginal H edit, added conditional loss",
                    lo[0, GRID.index(0.125)] - lo[0, GRID.index(0.0)],
                )
            if law == "uniform":
                print(
                    "uniform gain apparent against base", direct[()][j, GRID.index(0.0)] - oracle[0]
                )
    hidden_information()
    finite_panel()


def hidden_information():
    h, v = np.asarray(list(product(SIGNS, repeat=2))).T
    z = 0.35 * h + 0.1 * v
    d = 2 * np.exp(-0.4 * v) / (1 + np.exp(0.8 * v) + 2 * np.exp(-0.4 * v))
    m = np.stack([sigmoid(z - 1), sigmoid(z + 1)])
    mean = m.mean(axis=0)
    entropy = lambda p: -p * np.log(p) - (1 - p) * np.log1p(-p)
    info = np.mean(d * (entropy(mean) - entropy(m).mean(axis=0)))
    floor = np.mean(d * entropy(mean))
    root = np.mean(d * (np.logaddexp(0, z) - mean * z))
    assert abs(root - floor + info - 0.052438113364199) < 2e-15
    print(
        "discordance, weighted CMI, best hidden stump mixture, root mismatch",
        d.mean(),
        info,
        floor,
        root - floor,
    )
    for signs in (np.ones(4, dtype=bool), h < 0, h > 0):
        c = 0.0
        for _ in range(8):
            fit = sigmoid(z[signs] + c)
            c -= sum(d[signs] * (fit - mean[signs])) / sum(d[signs] * fit * (1 - fit))
        print("continuous mean-matching correction", c)
    print(
        "four-block support failure root/child, direction laws",
        *[2 * (1 - d.mean() * k / 2) ** 256 - (1 - d.mean() * k) ** 256 for k in (1.0, 0.5)],
    )
    print(
        "expected 64-hour / 256-hour H-stump gain on interaction",
        *[n * 0.0001625743201864 for n in (64, 256)],
        "gate",
        log(10),
    )


def finite_panel():
    # On one constant base stratum, store (discordant count, north count) by A.
    def loss(cases, north, b):
        return cases * np.logaddexp(0, 0.45 + b) - north * (0.45 + b)

    def best(k, n):
        return min((loss(k, n, b), b) for b in GRID)

    balanced, child = best(4, 2), best(2, 1)
    assert balanced[1] == child[1] == -0.5 and balanced[0] == 2 * child[0]
    single, extra = best(5, 3), best(3, 2)
    assert single[1] == 0 and extra[1] == 0.25
    gain = single[0] - child[0] - extra[0]
    future = loss(4, 2, single[1]) - loss(2, 1, child[1]) - loss(2, 1, extra[1])
    assert gain > 0.0697 and future < -0.0202
    print("finite parity panel, extra row: historical/fresh gain", gain, future)


if __name__ == "__main__":
    main()
