"""Finite decision checks using the registered formulas. No learner, data or seeds are used."""

from fractions import Fraction as F
import argparse
from itertools import combinations, product
from math import comb, exp, isclose, log
from pathlib import Path
import sys

OFFSETS = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
SIGNS = (-1, 1)


def sigmoid(z):
    return 1 / (1 + exp(-z))


def ingredients(v, h, volume=0):
    both = exp(0.8 * v + volume)
    one = 2 * exp(-0.4 * v)
    total = 1 + both + one
    return both / total, one / total, 0.35 * h + 0.10 * v


def prediction(row, offset, volume=0):
    v, h, _ = row
    both, either, u = ingredients(v, h, volume)
    north = either * sigmoid(u + offset)
    return 1 - both - either, north, either - north, both


def assignment(forecasts, k, busy=False):
    # Synthetic fixtures with equal probability use index then north as fixed ranks.
    # All differences claimed below are independent of which tied hours win.
    priorities = []
    for i, (_, n, s, b) in enumerate(forecasts):
        priorities.append((-(max(n, s) + busy * b), i, 1 if n >= s else 2))
    return [(i, direction) for _, i, direction in sorted(priorities)[:k]]


def expected_hits(actual, schedule):
    return sum(actual[i][j] for i, j in schedule)


def joint_gain(actual, reference, candidate):
    return sum(
        p * log(q / r)
        for truth, base, other in zip(actual, reference, candidate, strict=True)
        for p, r, q in zip(truth, base, other, strict=True)
    )


def controlled():
    _, high_d, _ = ingredients(-1, -1)
    _, low_d, _ = ingredients(1, -1)
    assert high_d / 2 > low_d
    print("V=-1 minimum vs V=+1 supremum of exclusive hour scores:", high_d / 2, low_d)
    p_short = sum(comb(64, k) for k in range(6)) / 2**64
    print("P(fewer than six hours of a specified V sign):", p_short)
    for name, offsets, volume in (
        ("stable", (0,), 0),
        ("direction shift", (-1, 1), 0),
        ("volume shift", (0,), 1),
        ("any legal offset", OFFSETS, 0),
    ):
        ranges = []
        for v in SIGNS:
            vals = [prediction((v, h, 1), x, volume) for h, x in product(SIGNS, offsets)]
            scores = [q[3] + max(q[1:3]) for q in vals]
            ranges.append((min(scores), max(scores)))
        if offsets != OFFSETS:
            assert ranges[0][1] < ranges[1][0]
        else:
            assert ranges[0][1] > ranges[1][0]
        print(name, "busy score ranges by V:", ranges)

    # The true +A law. Higher aggregate-discordance hours are the first six.
    rows = [(-1, 1, 1)] * 6 + [(1, 1, -1)] * 58
    actual = [prediction(row, row[2]) for row in rows]
    root = [prediction(row, 0) for row in rows]
    split = [prediction(row, -0.5 if row[2] == 1 else -1.0) for row in rows]
    reference = assignment(root, 6)
    assert reference == [(i, 1) for i in range(6)]
    assert assignment(split, 6) == [(i, 2) for i in range(6)]
    assert assignment(actual, 6) == reference
    for label, model in (("wrong leaf", split), ("true split", actual)):
        gain = joint_gain(actual, root, model)
        hits = expected_hits(actual, assignment(model, 6))
        print(
            label,
            "joint gain, root and new expected hits:",
            gain,
            expected_hits(actual, reference),
            hits,
        )
        assert gain > 1.0
    assert isclose(joint_gain(actual, root, split), 1.5157736374999873)
    assert isclose(
        expected_hits(actual, reference) - expected_hits(actual, assignment(split, 6)),
        2.23966506315495,
    )

    # All six hours relocate under one legal common refit without any orientation change.
    rows = [(-1, -1, 1)] * 6 + [(-1, 1, 1)] * 6 + [(1, -1, 1)] * 52
    old = [prediction(row, 0) for row in rows]
    new = [prediction(row, 0.125) for row in rows]
    assert all((x[1] > x[2]) == (z[1] > z[2]) for x, z in zip(old, new, strict=True))
    assert assignment(old, 6) == [(i, 2) for i in range(6)]
    assert assignment(new, 6) == [(i, 1) for i in range(6, 12)]
    print(
        "root refit 0 -> .125: all six hours switch at +.10; no hour changes its preferred direction"
    )


def bounds(a, b):
    return abs(a - b), min(max(a, b), 1 - min(a, b))


def table(a, b, shared):
    cells = (1 - a - b + shared, a - shared, b - shared, shared)
    assert min(cells) >= 0 and sum(cells) == 1
    return cells


def best(scores, k):
    return set(sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k])


def regret(scores, chosen):
    return sum(sorted(scores, reverse=True)[: len(chosen)]) - sum(scores[i] for i in chosen)


def worst_regret(intervals, chosen):
    lower = sorted(lo for i, (lo, _) in enumerate(intervals) if i in chosen)
    upper = sorted((hi for i, (_, hi) in enumerate(intervals) if i not in chosen), reverse=True)
    return sum(max(F(0), out - inside) for out, inside in zip(upper, lower))


def frechet():
    groups = [(F(".60"), F(".45"), F(".44")), (F(".55"), F(".45"), F(".02"))]
    groups += [(F(".09"), F(".09"), F(".01"))] * 8
    actual = [table(a, b, t) for a, b, t in groups]
    independent = [table(a, b, a * b) for a, b, _ in groups]
    plug, oracle = assignment(independent, 1), assignment(actual, 1)
    assert plug == [(0, 1)] and oracle == [(1, 1)] and assignment(actual, 1, busy=True) == plug
    assert expected_hits(actual, oracle) - expected_hits(actual, plug) == F(".37")
    print(
        "two-hour comparison in a ten-hour panel: plug-in scores",
        [max(q[1:3]) for q in independent[:2]],
        "true exclusive scores",
        [max(q[1:3]) for q in actual[:2]],
    )
    print("independence joint excess NLL on this panel:", -joint_gain(actual, actual, independent))
    # The two exact busy scores tie. Forming product cells and adding them in
    # binary64 can move reconstructed busy scores to opposite sides of the tie.
    north, shared = 0.4, 0.125
    binary_base, binary_product = [], []
    for south in (0.29, 0.18):
        q = (1 - north - south + shared, north - shared, south - shared, shared)
        n, s = q[1] + q[3], q[2] + q[3]
        assert n == north and s == south
        binary_base.append(q)
        binary_product.append(((1 - n) * (1 - s), n * (1 - s), (1 - n) * s, n * s))
    assert assignment(binary_base, 1, busy=True) == [(0, 1)]
    assert assignment(binary_product, 1, busy=True) == [(1, 1)]
    print(
        "reconstructed binary64 north busy scores at an original tie:",
        [q[1] + q[3] for q in binary_product],
    )
    for eps in (F(".01"), F(".0001")):
        a = F(1, 2)
        xs = [(a + 2 * eps, a - eps, a - 2 * eps), (a + eps, a - eps, eps)]
        qs = [table(i, j, t) for i, j, t in xs]
        ps = [table(i, j, i * j) for i, j, _ in xs]
        assert min(min(q) for q in qs) > 0
        assert assignment(ps, 1) == [(0, 1)] and assignment(qs, 1) == [(1, 1)]
        assert expected_hits(qs, [(1, 1)]) - expected_hits(qs, [(0, 1)]) == a - 4 * eps
    # Vary all attainable overlap endpoints independently. Check every subset and K.
    marginals = [(F(1, 2), F(1, 2)), (F(2, 5), F(2, 3)), (F(4, 5), F(1, 5)), (F(1, 3), F(3, 4))]
    intervals = [bounds(a, b) for a, b in marginals]
    for (a, b), (lo, hi) in zip(marginals, intervals, strict=True):
        for shared, score in ((min(a, b), lo), (max(0, a + b - 1), hi)):
            assert max(table(a, b, shared)[1:3]) == score
    vertices = list(product(*intervals))
    checks = 0
    for k in range(len(marginals) + 1):
        for subset in combinations(range(len(marginals)), k):
            chosen = set(subset)
            brute = max(regret(scores, chosen) for scores in vertices)
            assert brute == worst_regret(intervals, chosen)
            guaranteed = all(
                intervals[i][0] > intervals[j][1] or (intervals[i][0] == intervals[j][1] and i < j)
                for i in chosen
                for j in range(len(marginals))
                if j not in chosen
            )
            assert guaranteed == all(best(scores, k) == chosen for scores in vertices)
            checks += 1
    print(
        "Fréchet endpoint schedules and exact max regret:",
        checks,
        "subsets x",
        len(vertices),
        "vertices",
    )


def native():
    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from analysis_common import candidates, tie_ranks
    from tree_head import GRID, predict

    assert tuple(GRID) == OFFSETS
    ranks = tie_ranks()[0]
    target = [(-1, 1, 1)] * 6 + [(1, 1, -1)] * 58
    switch = [(-1, -1, 1)] * 6 + [(-1, 1, 1)] * 6 + [(1, -1, 1)] * 52
    for rows, left, right in (
        (target, 0, 0),
        (target, -1, -0.5),
        (target, -1, 1),
        (switch, 0, 0),
        (switch, 0.125, 0.125),
    ):
        base = np.array([prediction(row, 0) for row in rows])
        features = np.array([[a > 0] for _, _, a in rows], dtype=np.uint8)
        low, high = (0, OFFSETS.index(left)), (0, OFFSETS.index(right))
        tree = low if low == high else (1, 0, low, high)
        actual = predict(tree, base, features)
        expected = [prediction(row, right if row[2] > 0 else left) for row in rows]
        np.testing.assert_allclose(actual, expected, atol=2e-16, rtol=0)
        directed, order, _ = candidates(actual[:, 1:3], ranks)
        assignments = {2 * i + j - 1 for i, j in assignment(expected, 6)}
        assert set(directed[order[:6]]) == assignments
    print("native predict and SHA-ranked exclusive schedule agree for all five fixture functions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--native",
        action="store_true",
        help="also check the registered stateless predictor and schedule",
    )
    args = parser.parse_args()
    controlled()
    frechet()
    if args.native:
        native()
