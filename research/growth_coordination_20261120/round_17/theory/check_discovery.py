"""Four released blocks select once; an independent FIFO of eight panels tests the frozen choice."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import log

import numpy as np
from scipy.special import expit


SEED = 170042
DRAWS = 4096
ROWS = 64
TRIPLES = list(combinations(range(12), 3))
TARGET = TRIPLES.index((1, 2, 3))
FINE = (-1.0, -0.5, -0.25, -0.125, 0.125, 0.25, 0.5, 1.0)
STRATA = np.array((-41, -25, -15, -1, 1, 15, 25, 41)) / 20.0
COORDS = np.asarray(TRIPLES).T


def entropy(p):
    return -p * np.log(p) - (1 - p) * np.log1p(-p)


def uncertainty():
    cube = np.array(list(product((-1, 1), repeat=12)), dtype=np.int8)
    z = np.tile(cube, (2, 1))
    i, j, k = COORDS
    cols = z[:, i] * z[:, j] * z[:, k]
    eta = np.repeat((-0.4, 0.4), len(cube)) + 0.65 * z[:, 0] + z[:, 1] * z[:, 2]
    for beta in (-0.25, -0.625, -1.0):
        p = expit(eta[:, None] + beta * cols)
        for name, ids in (
            ("flat", np.arange(len(TRIPLES))),
            (
                "nine possible ABC",
                [i for i, v in enumerate(TRIPLES) if 1 in v and 2 in v and 0 not in v],
            ),
        ):
            m = len(ids)
            info = np.mean(entropy(p[:, ids].mean(axis=1)) - entropy(p[:, ids]).mean(axis=1))
            # Invert H(J|estimate) <= h(e)+e log(m-1), on the increasing branch.
            low, high = 0.0, 1.0 - 1.0 / m
            for _ in range(55):
                err = (low + high) / 2.0
                if entropy(err) + err * log(m - 1) < log(m) - 256 * info:
                    low = err
                else:
                    high = err
            print("Fano", beta, name, "info per row and 256-row error floor", info, low)


def named_precision():
    beta = -0.25
    log_norm = np.logaddexp(0.0, STRATA + beta)
    p = expit(STRATA + beta)
    print("Named Fisher information per weak row", np.mean(p * (1 - p)))
    for step in (-0.5, -0.25, 0.25, 0.5):
        q = expit(STRATA + beta + step)
        divergence = step * q - np.logaddexp(0.0, STRATA + beta + step) + log_norm
        np.testing.assert_allclose(
            divergence, q * np.log(q / p) + (1 - q) * np.log((1 - q) / (1 - p))
        )
        print("Named one-sided 256-row error bound", step, np.mean(np.exp(-divergence)) ** 256)


def cells(eta20, words):
    counts = []
    for v in np.rint(20 * STRATA).astype(int):
        signed = ((eta20 == v).astype(np.int8) - (eta20 == -v)).astype(np.int8)
        # Each term contributes +1 for w=+1 and −1 for w=−1.
        total = (abs(eta20) == abs(v)).sum(axis=1)[:, None]
        projected = np.einsum("br,brp->bp", signed, words, dtype=np.int32)
        counts.append((total + projected) / 2)
    out = np.stack(counts, axis=2)
    np.testing.assert_array_equal(out.sum(axis=2), eta20.shape[1])
    return out


def estimate(counts, targets):
    # Independent constrained Newton solution to the monotone score equation.
    # Endpoint gradients and every interior residual are verified below.
    b = np.zeros_like(targets, dtype=float)
    for _ in range(9):
        q = expit(STRATA + b[..., None])
        score = (counts * q).sum(axis=2) - targets
        information = (counts * q * (1 - q)).sum(axis=2)
        b = np.clip(b - score / information, -1.0, 1.0)
    grad = (counts * expit(STRATA + b[..., None])).sum(axis=2) - targets
    assert np.max(np.abs(b - np.clip(b - grad, -1.0, 1.0))) < 1e-10
    return b


def loss_difference(counts, targets, b):
    return (counts * (np.logaddexp(0.0, STRATA + b[..., None]) - np.logaddexp(0.0, STRATA))).sum(
        axis=2
    ) - targets * b


def winners(raw, params, base):
    ranked = np.round(base[:, None] + raw, 10)
    best = ranked.argmin(axis=1)
    ix = np.arange(len(base))
    opened = ranked[ix, best] < np.round(base, 10)
    return best, np.where(opened, params[ix, best], 0.0), np.where(opened, -raw[ix, best], 0.0)


def episode_designs(rng, batch):
    z = 2 * rng.integers(2, size=(batch, 12 * ROWS, 12), dtype=np.int8) - 1
    e = 2 * rng.integers(2, size=z.shape[:2], dtype=np.int8) - 1
    u = z[..., 1] * z[..., 2]
    eta20 = 8 * e + 13 * z[..., 0] + 20 * u
    hist = z[:, : 4 * ROWS]
    i, j, k = COORDS
    words = hist[..., i] * hist[..., j] * hist[..., k]
    return z, eta20, words, rng.random(size=e.shape)


def evaluate(table, key, ids, b, train_gain, eta, z, y, moment):
    ix = np.arange(len(b))
    col = COORDS[:, ids]
    w = np.prod(np.stack([z[ix, :, j] for j in col]), axis=0)
    shifted = eta + b[:, None] * w
    row_gain = y * b[:, None] * w - np.logaddexp(0.0, shifted) + np.logaddexp(0.0, eta)
    cumulative = row_gain.reshape(len(b), 8, ROWS).sum(axis=2).cumsum(axis=1)
    exact_tuple = (ids == TARGET) & (b != 0)
    opened = b != 0
    # Integrate over an independent service block, at the selected coefficient.
    penalty = (
        np.logaddexp(0.0, STRATA + b[:, None])
        + np.logaddexp(0.0, STRATA - b[:, None])
        - 2 * np.logaddexp(0.0, STRATA)
    ).mean(axis=1) / 2
    population = 64 * (b * moment * exact_tuple - penalty)
    for horizon in (1, 8):
        c = cumulative[:, :horizon]
        crossings = abs(c) >= log(10)
        hits = crossings.any(axis=1)
        first = crossings.argmax(axis=1)
        approved = hits & (c[ix, first] > 0) & opened
        negative = hits & (c[ix, first] < 0) & opened
        ctr = table[(*key, horizon)]
        ctr.update(
            n=len(b),
            opened=int(opened.sum()),
            correct=int(exact_tuple.sum()),
            correct_pass=int((approved & exact_tuple).sum()),
            other_pass=int((approved & ~exact_tuple).sum()),
            negative=int(negative.sum()),
            timeout=int((opened & ~hits).sum()),
            absolute_correct=np.abs(b[exact_tuple]).sum(),
            absolute_other=np.abs(b[~exact_tuple & opened]).sum(),
            historical=train_gain.sum(),
            potential=population.sum(),
            service=population[approved].sum(),
            service_squared=population[approved] @ population[approved],
        )


def run():
    table = defaultdict(Counter)
    rng = np.random.default_rng(SEED)
    for start in range(0, DRAWS, 16):
        size = min(16, DRAWS - start)
        z, eta20, words, uniform = episode_designs(rng, size)
        nrows = words.shape[1]
        counts = cells(eta20[:, :nrows], words)
        eta = eta20.astype(float) / 20
        target = z[..., 1] * z[..., 2] * z[..., 3]
        for truth in (0.0, -0.25, -0.625, -1.0):
            y = (uniform < expit(eta + truth * target)).astype(np.int8)
            m = (nrows + np.einsum("br,brp->bp", 2 * y[:, :nrows] - 1, words, dtype=np.int32)) / 2
            base = (np.logaddexp(0.0, eta[:, :nrows]) - y[:, :nrows] * eta[:, :nrows]).sum(axis=1)
            # Every non-target triple has zero label moment, including H*U.
            moment = np.mean(expit(STRATA + truth) - expit(STRATA - truth)) / 2
            b = estimate(counts, m)
            fitted_loss = loss_difference(counts, m, b)
            choices = {"fitted": winners(fitted_loss, b, base)}
            name = TARGET
            named, coef, gain = winners(
                fitted_loss[:, name : name + 1], b[:, name : name + 1], base
            )
            choices["named"] = (np.full_like(named, name), coef, gain)
            grid = []
            for coef in FINE:
                grid.append(loss_difference(counts, m, np.array(coef)))
            grid = np.stack(grid, axis=2)
            for kind, indices in (("coarse", [0, 1, 6, 7]), ("fine", list(range(8)))):
                gl = grid[:, :, indices]
                pos = np.round(base[:, None, None] + gl, 10).argmin(axis=2)
                val = np.take_along_axis(gl, pos[:, :, None], axis=2)[:, :, 0]
                choices[kind] = winners(val, np.array(FINE)[indices][pos], base)
            if start == 0:
                for i in range(2):
                    xr = eta[i, :nrows, None] + words[i] * b[i]
                    direct = (np.logaddexp(0.0, xr) - y[i, :nrows, None] * xr).sum(axis=0)
                    np.testing.assert_allclose(
                        direct, base[i] + fitted_loss[i], atol=7e-12, rtol=0.0
                    )
                    assert np.all(fitted_loss[i] <= grid[i].min(axis=1) + 1e-10)
                    # Direct original-row bisection is independent of both the
                    # oriented counts and the projected Newton iteration.
                    lo, hi = -np.ones(len(TRIPLES)), np.ones(len(TRIPLES))
                    for _ in range(42):
                        midpoint = (lo + hi) / 2
                        predicted = expit(eta[i, :nrows, None] + words[i] * midpoint)
                        score = ((predicted - y[i, :nrows, None]) * words[i]).sum(axis=0)
                        lo = np.where(score < 0, midpoint, lo)
                        hi = np.where(score < 0, hi, midpoint)
                    np.testing.assert_allclose(b[i], (lo + hi) / 2, rtol=0.0, atol=5e-13)
            for kind, (selected, coef, gain) in choices.items():
                evaluate(
                    table,
                    (truth, kind),
                    selected,
                    coef,
                    gain,
                    eta[:, nrows:],
                    z[:, nrows:],
                    y[:, nrows:],
                    moment,
                )
    print("Independent episodes per row", DRAWS)
    print(
        "true beta / policy / H / open / named / named+ / other+ / lower / timeout / "
        "mean|b| named / mean|b| other / history gain / nominated pop. gain / next service gain / its SE"
    )
    for key, c in table.items():
        assert c["correct_pass"] + c["other_pass"] + c["negative"] + c["timeout"] == c["opened"]
        vals = [
            c[k] / c["n"]
            for k in ("opened", "correct", "correct_pass", "other_pass", "negative", "timeout")
        ]
        for num, den in (
            (c["absolute_correct"], c["correct"]),
            (c["absolute_other"], c["opened"] - c["correct"]),
        ):
            vals.append(num / den if den else float("nan"))
        vals.extend(c[k] / c["n"] for k in ("historical", "potential", "service"))
        vals.append(np.sqrt((c["service_squared"] / c["n"] - vals[-1] ** 2) / (c["n"] - 1)))
        print(*key, " ".join(f"{v:.5f}" for v in vals))


if __name__ == "__main__":
    uncertainty()
    named_precision()
    run()
