"""Exact finite population sums for logit offsets on a shared, history-dependent bank."""

from itertools import combinations, product
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit, xlogy

GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
F = np.array(list(product((-1, 1), repeat=4)))  # history, X, Z, a nuisance
H, X, Z, N = F.T
TARGET = expit(0.5 * X + X * Z)
SIGNALS = np.column_stack((X, Z, N))
MAX_DELTA = GRID[-1] - GRID[0]


def risks(r, z, d):
    return np.logaddexp(0, z + d) - r * (z + d)


def kl(r, p):
    return xlogy(r, r / p) + xlogy(1 - r, (1 - r) / (1 - p))


def group(features):
    ids = np.zeros(len(X), dtype=int)
    for col in features:
        ids = 2 * ids + (SIGNALS[:, col] > 0)
    return ids


def project(r, b, features, grid):
    labels = group(features)
    out = np.zeros_like(b)
    for c in np.unique(labels):
        take = labels == c
        z = logit(b[take])
        rates = r[take]
        if grid:
            candidates = [(risks(rates, z, d).sum(), abs(d), d) for d in GRID]
            d = min(candidates)[2]
        else:
            d = brentq(lambda a: (rates - expit(z + a)).sum(), -45, 45)
        out[take] = d
    return out


def row_kl_identity(r, b, coarse, fine):
    z = logit(b)
    p = expit(z + coarse)
    q = expit(z + fine)
    gain = (risks(r, z, coarse) - risks(r, z, fine)).mean()
    projected = kl(q, p).mean()
    residual = ((r - q) * (fine - coarse)).mean()
    assert abs(gain - projected - residual) < 2e-14
    return gain, projected, residual


def geom():
    # Valid bank probabilities in each history: convex mixtures of R22 stumps at fixed base half.
    b = 0.50 + 0.075 * X + 0.025 * Z + 0.035 * H * N + 0.03 * H
    assert max(abs(b - 0.5)) < float(expit(1.5) - 0.5)
    for a in (-1, 1):
        z = H == a
        # Sum absolute coefficients plus center displacement characterizes the closed l1 hull.
        assert 0.075 + 0.025 + 0.035 + abs(0.03 * a) < expit(1.5) - 0.5
        assert abs(np.mean(b[z] * X[z] * Z[z])) < 2e-16
    root = project(TARGET, b, (), False)
    stump = project(TARGET, b, (0,), False)
    pair = project(TARGET, b, (0, 1), False)
    print(
        "evolving bank population offsets (root / X / XZ)",
        np.unique(root).round(6),
        np.unique(stump).round(6),
        np.unique(pair).round(6),
    )
    for fine in (stump, pair):
        g, pr, e = row_kl_identity(TARGET, b, root, fine)
        assert abs(e) < 5e-15
        print("continuous nested gain, KL, moment correction per row", g, pr, e)
    sg = project(TARGET, b, (0,), True)
    pg = project(TARGET, b, (0, 1), True)
    g, pr, e = row_kl_identity(TARGET, b, sg, pg)
    assert abs(e) > 1e-5
    print("grid pair vs grid X per 64: gain, KL, correction", 64 * np.array([g, pr, e]))
    amount = np.mean(risks(TARGET, logit(b), pg) - risks(TARGET, logit(b), pair))
    ceiling = np.mean((pg - pair) ** 2) / 8
    assert 0 < amount <= ceiling
    print("grid excess nats/64, Taylor bound", 64 * amount, 64 * ceiling)
    excess = kl(TARGET, expit(logit(b) + pair)).mean()
    assert excess > 0
    print("irreducible continuous XZ excess nats/64", 64 * excess)
    z2 = logit(b) + 0.12 * np.sin(X + 2 * N - Z + H)
    for fine, coarse in [((0, 1), ()), ((0, 1), (0,)), ((0, 1), (1,)), ((1, 2), (0,))]:

        def gain(z):
            bb = expit(z)
            fc = project(TARGET, bb, coarse, True)
            ff = project(TARGET, bb, fine, True)
            return np.mean(risks(TARGET, z, fc) - risks(TARGET, z, ff))

        diff = abs(gain(z2) - gain(logit(b)))
        assert diff <= np.tanh(MAX_DELTA / 4) * np.mean(abs(z2 - logit(b))) + 1e-14


def optimal_mixture_still_has_a_stump_correction():
    b = 0.58 + 0.10 * X + 0.13 * Z
    r = b + 0.90 * b * (1 - b) * X * Z
    assert 0.08 + 0.10 + 0.13 < expit(1.5) - 0.5
    assert (r > 0).all() and (r < 1).all()
    gradient = (b - r) / (b * (1 - b))
    for col in (np.ones_like(X), X, Z, N):
        assert abs(np.mean(gradient * col)) < 2e-15
    root = project(r, b, (), True)
    stump = project(r, b, (0,), True)
    assert set(root) == {-0.125} and set(stump) == {-0.25, 0}
    gain = np.mean(risks(r, logit(b), root) - risks(r, logit(b), stump))
    assert gain > 0
    print(
        "optimal probability mixture, low/high X residual and grid-stump gain/64",
        *[np.mean((r - b)[X == x]) for x in (-1, 1)],
        64 * gain,
    )


def nuisance_ranking():
    b = 0.95 * expit(1.5 * N) + 0.05 * 0.5
    z = logit(b)
    cost = {}
    for k in range(3):
        for cols in combinations(range(3), k):
            fitted = project(TARGET, b, cols, True)
            cost[cols] = 64 * np.mean(risks(TARGET, z, 0) - risks(TARGET, z, fitted))
    assert max(cost, key=cost.get) == (0, 2)
    assert cost[(2,)] > cost[(0, 1)] > cost[(0,)] > 0
    print(
        "irrelevant-feature bank, nats gained over bare bank per 64",
        {str(k): round(v, 8) for k, v in cost.items()},
    )


def cross_floor():
    # Swapping the ordering within a pair of cells forces at least the following pooled excess.
    def collision(r):
        return 0.5 * kl(r, np.full_like(r, r.mean())).mean()

    rates = expit(np.array([[1.5, -0.5], [-1.5, 0.5]]))
    floor_x = min(collision(v) for v in rates)
    floor_z = min(collision(v) for v in rates.T)
    print(
        "rank obstruction on true law, nats/64: X-stump, Z-stump, minimum",
        64 * floor_x,
        64 * floor_z,
        64 * min(floor_x, floor_z),
    )
    # Check all discrete legal issue mixtures below, both signs of each main effect and all grid offsets.
    minimum = float("inf")
    count = 0
    for cx, cz, cn, h_bias in product(
        (-0.12, 0.12), (-0.055, 0.055), (-0.04, 0.04), (-0.07, 0.07)
    ):
        b = 0.5 + cx * X + cz * Z + cn * H * N + h_bias * H
        for j, col in enumerate((X, Z, N)):
            for lo, hi in product(GRID, repeat=2):
                p = expit(logit(b) + np.where(col < 0, lo, hi))
                cost = kl(TARGET, p).mean()
                floor = floor_z if j == 1 else floor_x
                assert cost >= floor - 2e-14
                minimum = min(minimum, cost)
                count += 1
    print(
        "legal evolving bank / stump cases",
        count,
        "smallest measured excess nats/64",
        64 * minimum,
    )


def penalized_dead_zone():
    b = np.asarray([0.22, 0.41, 0.65, 0.78, 0.35, 0.40, 0.72, 0.55])
    z = logit(b)
    h = 0.125
    n = len(b)
    soft = lambda a: np.logaddexp(0, a)
    lower = ((soft(z) - soft(z - h)).sum() - h * h / 2) / (n * h)
    upper = ((soft(z + h) - soft(z)).sum() + h * h / 2) / (n * h)
    for k in range(n + 1):
        # Only the success count affects the ranking of candidate offsets.
        scores = [(soft(z + d).sum() - k * d + d * d / 2, abs(d), d) for d in GRID]
        assert (min(scores)[2] == 0) == (lower <= k / n <= upper)
    print("eight-row penalized zero-fit rates", lower, upper, "base mean", b.mean())
    # Every leaf is marginally calibrated despite large, independent variation of the bank over history.
    b2 = np.where(H > 0, 0.8, 0.2)
    r = np.full_like(b2, 0.5)
    assert not any(
        np.any(project(r, b2, cols, True))
        for k in range(3)
        for cols in combinations(range(3), k)
    )
    print("unrecoverable history-only error nats/64", 64 * kl(r, b2).mean())


if __name__ == "__main__":
    geom()
    optimal_mixture_still_has_a_stump_correction()
    nuisance_ranking()
    cross_floor()
    penalized_dead_zone()
