"""Exact finite count sums for prospective split reviews, conditional on a fixed design."""

from itertools import product
from math import ceil, log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_21/theory"))
from check_learning import GRID, M, X

WHOLE, INCREMENT = log(20), log(10)
NAMES = ("I", "P", "T")
Z = logit(M)
SIDE = (X > 0).astype(int)


def softplus(z):
    return np.logaddexp(0.0, z)


def layout(incumbent, parent, children):
    return np.asarray([[incumbent] * 2, [parent] * 2, children], dtype=float)


def affines(offsets, base, side):
    """Return intercept differences in log scores against the common no-offset forecast."""
    relative_partition = softplus(base + offsets[:, side]) - softplus(base)
    return relative_partition.sum(axis=1)


def counts_pmf(probabilities):
    pmf = np.array([1.0])
    for p in probabilities:
        pmf = np.convolve(pmf, [1.0 - p, p])
    return pmf


def expected_loss(offsets, true_p):
    logits = Z + offsets[:, SIDE]
    return 8 * (softplus(logits) - true_p * logits).sum(axis=1)


def verify_reduction():
    offsets = layout(-0.5, 0.25, (-1, 1.5))
    idx = np.array([0, 3, 6, 1, 7, 0])
    base, side = Z[idx], SIDE[idx]
    const = affines(offsets, base, side)
    means = expit(base + offsets[2, side])
    weight = np.zeros((sum(side == 0) + 1, sum(side == 1) + 1))
    for readings in product((0, 1), repeat=len(base)):
        readings = np.array(readings)
        n = np.bincount(side, weights=readings, minlength=2)
        reduced = offsets @ n - const
        logits = base + offsets[:, side]
        direct = (readings * logits - softplus(logits)).sum(axis=1)
        np.testing.assert_allclose(reduced - reduced[0], direct - direct[0], atol=4e-15)
        weight[tuple(n.astype(int))] += np.prod(np.where(readings, means, 1 - means))
    np.testing.assert_allclose(
        weight, np.outer(counts_pmf(means[side == 0]), counts_pmf(means[side == 1]))
    )
    return len(base)


def incompatible_boundaries():
    z = Z[0]
    best = lambda busy, size: GRID[np.argmax(busy * GRID - size * softplus(z + GRID))]
    assert (best(2, 8), best(110, 120), best(112, 128)) == (-0.5, 1.5, 1.5)
    b = np.array([-1.5, 1.5, -0.5])
    # Only four readings in the affected low child, all on one release.
    ll = b[:, None] * np.arange(5) - 4 * softplus(z + b[:, None])
    s, y = ll[2] - ll[0], ll[2] - ll[1]
    assert np.array_equal(np.flatnonzero(s >= WHOLE), [4])
    assert np.array_equal(np.flatnonzero(y >= INCREMENT), [0])
    assert not np.any((s >= WHOLE) & (y >= INCREMENT))
    print("four exposed rows, feasible counts for whole / incremental", [4], [0])
    print("one-look whole then incremental gains", np.round(s, 6), np.round(y, 6))


def incremental_information():
    def binary_kl(p, q):
        return p * log(p / q) + (1 - p) * log((1 - p) / (1 - q))

    # A quarter-logit contrast exists only in the 24 exposed high-child rows per look.
    offsets = layout(-1, 0, (0, 0.25))
    t = expit(Z + offsets[2, SIDE])
    costs = expected_loss(offsets, t)
    full_info = 4 * (48 / 64) * (costs[1] - costs[2])
    design_limit = 96 * 0.25**2 / 8
    assert 0 < full_info <= design_limit
    power_ceiling = brentq(lambda v: binary_kl(v, 0.1) - full_info, 0.1, 1 - 1e-12)
    decisions, _, _, _ = matched(offsets, (0, 0.25))
    actual_power = decisions[:, 2].sum()
    np.testing.assert_array_less(actual_power, power_ceiling)
    print(
        "80% power needs nats / differing quarter-logit rows",
        binary_kl(0.8, 0.1),
        ceil(8 * binary_kl(0.8, 0.1) / 0.25**2),
    )
    print(
        "quarter-logit H4 KL / upper bound / actual power / power ceiling",
        *(f"{v:.8f}" for v in (full_info, design_limit, actual_power, power_ceiling)),
    )


def matched(offsets, truth, service_truth=None):
    # Eight native exogenous cells, six available A in each cell per shadow.
    base, side = np.repeat(Z, 6), np.repeat(SIDE, 6)
    means = expit(base + np.asarray(truth)[side])
    probs = [counts_pmf(means[side == j]) for j in range(2)]
    const = affines(offsets, base, side)
    risk = expected_loss(
        offsets, expit(Z + np.asarray(service_truth if service_truth is not None else truth)[SIDE])
    )
    still_open = np.ones((1, 1))
    decisions = np.zeros((3, 3))
    stages = np.zeros(4)
    for stage in range(1, 5):
        at_risk = np.apply_along_axis(np.convolve, 0, still_open, probs[0])
        at_risk = np.apply_along_axis(np.convolve, 1, at_risk, probs[1])
        left, right = np.ogrid[: at_risk.shape[0], : at_risk.shape[1]]
        i, p, t = [
            row[0] * left + row[1] * right - stage * value for row, value in zip(offsets, const)
        ]
        s, x, y = t - i, p - i, t - p
        np.testing.assert_allclose(s, x + y, rtol=0, atol=4e-14)
        close = (s >= WHOLE) | (s <= -WHOLE) | (stage == 4)
        fallback = (x >= WHOLE).astype(int)
        u = np.where(s >= WHOLE, 2, fallback)
        g = np.where((s >= WHOLE) & (y >= INCREMENT), 2, fallback)
        assert np.all((u == g) | ((u == 2) & (g < 2)))
        assert np.all((u != 2) | (g != 0) | (x > WHOLE - INCREMENT))
        assert np.all(~((s < WHOLE) & (x >= WHOLE)) | (y < 0))
        np.add.at(decisions, (u[close], g[close]), at_risk[close])
        stages[stage - 1] = at_risk[close].sum()
        still_open = np.where(close, 0, at_risk)
    np.testing.assert_allclose(stages.sum(), 1, atol=3e-14)
    np.testing.assert_allclose(decisions.sum(), 1, atol=3e-14)
    advantage = np.sum(decisions * (risk[:, None] - risk[None, :]))
    np.testing.assert_allclose(
        advantage, decisions[2, 0] * (risk[2] - risk[0]) + decisions[2, 1] * (risk[2] - risk[1])
    )
    return decisions, stages, risk, advantage


def main():
    assert verify_reduction() == 6
    incompatible_boundaries()
    incremental_information()
    cases = [
        ("common shift, noisy split", layout(0, 1, (0.5, 1.5)), (1, 1), None, 1),
        ("subgroup, equal parent", layout(0, 0, (-1, 1)), (-1, 1), None, 0),
        ("late subgroup, stale base", layout(0, 0.5, (0, 1.5)), (0, 1.5), None, -1),
        ("late subgroup, updated root", layout(1, 0.5, (0, 1.5)), (0, 1.5), None, -1),
        ("late subgroup ends at service", layout(0, 0.5, (0, 1.5)), (0, 1.5), (0, 0), 1),
    ]
    for title, offsets, truth, future, sign in cases:
        result, stages, risk, advantage = matched(offsets, truth, future)
        assert np.sign(advantage) == sign
        oracle_root = min(
            GRID,
            key=lambda b: expected_loss(layout(b, b, (b, b)), expit(Z + np.asarray(truth)[SIDE]))[
                0
            ],
        )
        print(title)
        print(" true best grid root", oracle_root, "I/P/T risk per 64", np.round(risk, 6))
        print(
            " U:T / G:T / T->P / T->I",
            *(
                f"{v:.8f}"
                for v in (result[2, :].sum(), result[:, 2].sum(), result[2, 1], result[2, 0])
            ),
        )
        print(
            " mean consumed stages",
            f"{stages @ np.arange(1, 5):.8f}",
            "U minus G expected service loss",
            f"{advantage:.8f}",
        )


if __name__ == "__main__":
    main()
