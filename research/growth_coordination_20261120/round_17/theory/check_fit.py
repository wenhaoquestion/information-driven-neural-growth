"""Check finite-panel scalar fits and full-cube optima under every warm anchor."""

from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np


COARSE = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
FINE = np.array([-1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0])
STRENGTHS = (0.0, 0.25, 0.625, 1.0)
TERMS = ((), *combinations(range(12), 2), *combinations(range(12), 3))
PAIRS = 66
ANCHOR_ID = np.array([0, *np.repeat(np.arange(1, PAIRS + 1), 4)])
ANCHOR_COEF = np.array([0.0, *np.tile((-1.0, -0.5, 0.5, 1.0), PAIRS)])
U, T, MC = [TERMS.index(s) for s in ((1, 2), (1, 2, 3), (0, 3))]
LEGAL = (ANCHOR_ID[:, None] != np.arange(len(TERMS))) | (ANCHOR_ID[:, None] == 0)
E, M, UNIT, TRIPLE = np.array(list(product((-1.0, 1.0), repeat=4))).T
H = 0.4 * E + 0.65 * M
softplus = lambda x: np.logaddexp(0.0, x)


def sigmoid(x):
    return np.exp(-np.logaddexp(0.0, -x))


def fit(derivative):
    if derivative(-1.0) >= 0:
        return -1.0
    if derivative(1.0) <= 0:
        return 1.0
    lo, hi = -1.0, 1.0
    while hi - lo > 1e-12:
        mid = (lo + hi) / 2
        d = derivative(mid)
        if d == 0:
            return mid
        if d < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def finite_checks():
    x = np.ones(40)
    y = np.r_[np.ones(30), np.zeros(10)]

    def exercise(x, z, y, w):
        offset = z * x
        oriented = (1 + z * (2 * y - 1)) / 2
        total = w @ oriented
        phi = lambda c: w @ softplus(offset + c)
        loss = lambda c: phi(c) - w @ (oriented * (offset + c))
        slope = lambda c: w @ sigmoid(offset + c) - total
        for b in FINE:
            raw = w @ (softplus(x + b * z) - y * (x + b * z))
            assert abs(loss(b) - raw) < 1e-12
        for grid in (COARSE, FINE):
            thresholds = np.diff([phi(c) for c in grid]) / np.diff(grid)
            # Include both adjacent coefficients if the statistic equals a threshold.
            mins = grid[
                (np.r_[-np.inf, thresholds] <= total) & (total <= np.r_[thresholds, np.inf])
            ]
            costs = np.array([loss(c) for c in grid])
            np.testing.assert_array_equal(mins, grid[abs(costs - costs.min()) < 1e-12])
        return fit(slope), loss

    b, loss = exercise(x, np.ones(40), y, np.ones(40))
    assert abs(b - (np.log(3.0) - 1)) < 5e-13
    assert min(COARSE, key=loss) == 0.0 and min(FINE, key=loss) == 0.125
    assert fit(lambda c: np.sum(sigmoid(x + c) - 1)) == 1.0
    assert fit(lambda c: np.sum(sigmoid(x + c))) == -1.0
    exercise(
        x * np.linspace(-2, 3, 40),
        np.where(np.arange(40) % 3 == 0, 1.0, -1.0),
        y,
        np.linspace(0.2, 1.0, 40),
    )
    # An incumbent can share the rounded minimum with a strictly better candidate.
    assert loss(0.0) > loss(b)
    near = b + 1e-7
    assert loss(near) > loss(b) and round(float(loss(near)), 10) == round(float(loss(b)), 10)


def native_fit_check():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from amplitude_head import AmplitudeHead

    head = AmplitudeHead(12, "fitted_h8", 2, 24)
    head.anchor_id = head.entries.index((1, 2, 1.0))
    head._choose_terms()
    head.incumbent_id, head.incumbent_coef = T, 0.375
    rng = np.random.default_rng(170042)
    z = rng.choice(np.array([-1, 1], dtype=np.int8), size=(83, 12))
    q = sigmoid(0.4 * rng.choice([-1.0, 1.0], size=len(z)) + 0.65 * z[:, 0])
    x = np.log(q) - np.log1p(-q) + z[:, 1] * z[:, 2]
    y = rng.binomial(1, sigmoid(x - 0.625 * z[:, 1] * z[:, 2] * z[:, 3]))
    for weights in (None, np.linspace(0.1, 1.0, len(y))):
        w = np.ones(len(y)) if weights is None else weights
        base, betas, losses, inc = head._fit_options(q, z, y, weights, head._scored)
        direct_loss = lambda eta: w @ (softplus(eta) - y * eta)
        assert abs(base - direct_loss(x)) < 1e-12
        assert abs(inc - direct_loss(x + 0.375 * z[:, TERMS[T]].prod(axis=1))) < 1e-12
        for j, (cols, b) in enumerate(zip(head._terms, betas, strict=True)):
            phi = z[:, cols].prod(axis=1)
            g = lambda c: (w * phi) @ (sigmoid(x + c * phi) - y)
            ref = fit(g)
            assert abs(b - ref) < 1.1e-12
            assert abs(losses[j] - direct_loss(x + b * phi)) < 1e-12
    print("Native grouped fit agrees on 220 columns with and without row weights.")


def reduced(strength):
    truth = H + UNIT - strength * TRIPLE
    p = sigmoid(truth)
    entropy = np.mean(softplus(truth) - p * truth)
    base = np.mean(softplus(H) - p * H)
    moment = np.zeros(len(TERMS))
    moment[[U, T, MC]] = [np.mean(p * z) for z in (UNIT, TRIPLE, M * UNIT * TRIPLE)]
    if not strength:
        moment[[T, MC]] = 0.0
    shape = (len(ANCHOR_ID), len(TERMS))
    fits, optimum = np.zeros(shape), np.zeros(shape)
    grid_risks = {v: np.zeros(shape) for v in FINE}
    for alpha in (0.0, 0.5, 1.0):
        ids = np.flatnonzero(np.abs(ANCHOR_COEF) == alpha)
        x = H + alpha * UNIT
        curvature = lambda b: np.mean(softplus(x + b * TRIPLE) - softplus(H))
        derivative = lambda b: np.mean(TRIPLE * sigmoid(x + b * TRIPLE))
        baseline = base - ANCHOR_COEF[ids] * moment[ANCHOR_ID[ids]]
        for m in np.unique(moment):
            cols = np.flatnonzero(moment == m)
            b = fit(lambda v: derivative(v) - m) if m else 0.0
            fits[np.ix_(ids, cols)] = b
            optimum[np.ix_(ids, cols)] = (baseline + curvature(b) - b * m)[:, None]
        for b in FINE:
            grid_risks[b][ids, :] = baseline[:, None] + curvature(b) - b * moment
    return fits, optimum, grid_risks, entropy, moment


def sign_cells():
    # Directly count the two candidate signs on each main/exogenous stratum of
    # the full cube. Integrate the true Bernoulli means within each cell.
    z = np.array(list(product((-1.0, 1.0), repeat=12)))
    words = np.array([z[:, t].prod(axis=1) for t in TERMS], dtype=float).T
    out = []
    for e, m in product((-1.0, 1.0), repeat=2):
        x = words[z[:, 0] == m]
        base = 0.4 * e + 0.65 * m
        pos = (x > 0).astype(float)
        left = pos[:, : PAIRS + 1]

        def sums(weight):
            a, b = weight @ left, weight @ pos
            ab = (weight[:, None] * left).T @ pos
            return [
                q[ANCHOR_ID] / 8192
                for q in (ab, a[:, None] - ab, b - ab, weight.sum() - a[:, None] - b + ab)
            ]

        mass = sums(np.ones(len(x)))
        positive = {s: sums(sigmoid(base + x[:, U] - s * x[:, T])) for s in STRENGTHS}
        for j, (a_sign, b_sign) in enumerate(product((1, -1), repeat=2)):
            out.append(
                (
                    base + a_sign * ANCHOR_COEF[:, None],
                    b_sign,
                    mass[j],
                    {s: positive[s][j] for s in STRENGTHS},
                )
            )
    return out


def direct(cells, strength, b):
    risk = np.zeros(LEGAL.shape)
    slope = np.zeros(LEGAL.shape)
    for anchor, sign, mass, yes in cells:
        eta = anchor + sign * b
        risk += mass * softplus(eta) - yes[strength] * eta
        slope += sign * (mass * sigmoid(eta) - yes[strength])
    return risk, slope


def check_population():
    cells = sign_cells()
    anchor = np.flatnonzero((ANCHOR_ID == U) & (ANCHOR_COEF == 1.0))[0]
    half = np.flatnonzero((ANCHOR_ID == U) & (ANCHOR_COEF == 0.5))[0]
    triples = np.arange(1 + PAIRS, len(TERMS))
    pairs = np.arange(1, 1 + PAIRS)
    # Column zero denotes empty and hence always has coefficient zero.
    allowed = LEGAL.copy()
    allowed[:, 0] = False
    for s in STRENGTHS:
        fits, optimum, grid, entropy, mu = reduced(s)
        raw, score = direct(cells, s, fits)
        err = np.max(abs(raw[allowed] - optimum[allowed]))
        assert err < 5e-13
        kkt = np.where(
            fits == -1.0,
            np.minimum(score, 0.0),
            np.where(fits == 1.0, np.maximum(score, 0.0), score),
        )
        assert np.max(abs(kkt[allowed])) < 2e-13
        for b in FINE:
            raw, _ = direct(cells, s, b)
            err = max(err, np.max(abs(raw[allowed] - grid[b][allowed])))
        assert err < 5e-13
        np.testing.assert_allclose(
            direct(cells, s, 0.0)[0][:, 0], grid[0.0][:, 0], rtol=0, atol=5e-13
        )
        unrelated = triples[triples != T]
        assert np.all(fits[:, unrelated] == 0.0) and np.all(
            optimum[:, T] <= optimum[:, unrelated].T + 2e-14
        )
        id_best_pair = np.where(ANCHOR_ID == U, MC, U)
        pair_best = np.min(np.where(LEGAL[:, pairs], optimum[:, pairs], np.inf), axis=1)
        np.testing.assert_allclose(
            pair_best, optimum[np.arange(len(ANCHOR_ID)), id_best_pair], rtol=0, atol=5e-14
        )

        def winner(g, idx):
            return min(g, key=lambda b: grid[b][idx, T])

        coarse, fine = winner(COARSE, anchor), winner(FINE, anchor)
        empty = grid[0.0][anchor, T]
        print(f"strength {s:g}  entropy {entropy:.12f}  max full-cube risk error {err:.2g}")
        print(
            "  correct anchor: coarse/fine/fit triple and excess",
            [
                (round(float(b), 12), round(float(r - entropy), 12))
                for b, r in (
                    (coarse, grid[coarse][anchor, T]),
                    (fine, grid[fine][anchor, T]),
                    (fits[anchor, T], optimum[anchor, T]),
                )
            ],
        )
        print(
            "  gains per 64 rows (true, coarse, best fitted pair), pair coefficient",
            *(
                round(float(v), 12)
                for v in (
                    64 * (empty - entropy),
                    64 * (empty - grid[coarse][anchor, T]),
                    64 * (empty - optimum[anchor, MC]),
                    fits[anchor, MC],
                )
            ),
        )
        print("  target and induced-pair moments", mu[T], mu[MC])
        for i in (0, half):
            print(
                "  anchor coefficient",
                ANCHOR_COEF[i],
                "fit, coarse, fine and fitted excess",
                fits[i, T],
                winner(COARSE, i),
                winner(FINE, i),
                optimum[i, T] - entropy,
            )
    print("Distinct legal anchor/residual tuples (including empty)", int(LEGAL.sum()))
    h = H + UNIT
    for lo, hi in ((0.0, 0.5), (0.5, 1.0), (0.0, 0.125), (0.125, 0.25), (0.25, 0.5)):
        threshold = np.mean(softplus(h + hi * TRIPLE) - softplus(h + lo * TRIPLE)) / (hi - lo)
        boundary = fit(lambda b: np.mean(TRIPLE * sigmoid(h + b * TRIPLE)) - threshold)
        print("  population transition", lo, hi, "at target magnitude", boundary)


if __name__ == "__main__":
    finite_checks()
    native_fit_check()
    check_population()
