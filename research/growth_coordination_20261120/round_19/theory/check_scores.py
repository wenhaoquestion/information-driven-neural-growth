"""Direct four-state risk, joint/conditional identity and marginal-score curvature."""

from itertools import product
from math import log

import numpy as np
from scipy.special import expit, rel_entr


GRID = np.array([-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5])
STATES = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])


def joint(quiet, both, discord, direction):
    return np.stack(
        np.broadcast_arrays(quiet, discord * direction, discord * (1 - direction), both), axis=-1
    )


def losses(true, predicted):
    joint_loss = -(true * np.log(predicted)).sum(axis=-1)
    actual = true @ STATES
    marg = predicted @ STATES
    marginal_loss = -(actual * np.log(marg) + (1 - actual) * np.log1p(-marg)).mean(axis=-1)
    return joint_loss, marginal_loss


def aggregate(v, shift=0.0):
    exp_both = np.exp(0.8 * v + shift)
    exp_discord = 2 * np.exp(-0.4 * v)
    total = 1 + exp_both + exp_discord
    return 1 / total, exp_both / total, exp_discord / total


def columns(v, h, a, b, law, offset):
    eta = 0.35 * h + 0.1 * v
    direction = expit(eta + offset)
    true_offset = {
        "heterogeneous": a,
        "uniform": 1.0,
        "hidden": a * b,
        "volume": 0.0,
        "stationary": 0.0,
    }[law]
    t = expit(eta + true_offset)
    truth = joint(*aggregate(v, float(law == "volume")), t)
    return truth, joint(*aggregate(v), direction), t, direction


def cube_checks():
    v, h, a, b = np.array(list(product((-1, 1), repeat=4))).T
    _, _, d = aggregate(v)
    # Compare two arbitrary depth-two leaf functions under all five laws.
    left = np.where(h == 1, np.where(a == 1, 0.5, -0.125), np.where(b == -1, -1.0, 0.25))
    right = np.where(a == 1, 0.125, -0.25)
    for law in ("heterogeneous", "uniform", "hidden", "volume", "stationary"):
        t, q, s, old = columns(v, h, a, b, law, left)
        _, p, _, new = columns(v, h, a, b, law, right)
        conditional_gains = np.stack(
            [
                np.zeros_like(old),
                np.log(new / old),
                np.log((1 - new) / (1 - old)),
                np.zeros_like(old),
            ],
            axis=-1,
        )
        np.testing.assert_allclose(np.log(p / q), conditional_gains, atol=7e-16, rtol=0.0)
        disc = t[:, 1] + t[:, 2]
        directional = disc * (rel_entr(s, old) + rel_entr(1 - s, 1 - old))
        agg_t = t[:, [0, 3, 1]].copy()
        agg_q = q[:, [0, 3, 1]].copy()
        agg_t[:, -1] = disc
        agg_q[:, -1] = d
        agg_div = rel_entr(agg_t, agg_q).sum(axis=-1)
        np.testing.assert_allclose(
            rel_entr(t, q).sum(axis=-1), agg_div + directional, rtol=0.0, atol=4e-16
        )
        banks = [losses(t, columns(v, h, a, b, law, offset)[1]) for offset in GRID]
        risks = np.array(banks)  # grid by objective by row
        root = risks.mean(axis=-1)
        # Only compare H children to show the two loss projections in the same families.
        child = np.stack([risks[:, :, h == i].mean(axis=-1) for i in (-1, 1)])
        for k, criterion in enumerate(("joint", "marginal")):
            opt = np.argmin(root[:, k])
            child_opt = np.argmin(child[:, :, k], axis=1)
            child_offset = np.where(h == -1, GRID[child_opt[0]], GRID[child_opt[1]])
            fitted = columns(v, h, a, b, law, child_offset)[1]
            gain = losses(t, columns(v, h, a, b, law, GRID[opt])[1])[k] - losses(t, fitted)[k]
            joint_delta = (
                losses(t, columns(v, h, a, b, law, GRID[opt])[1])[0] - losses(t, fitted)[0]
            )
            print(
                law,
                criterion,
                "root and H child offsets",
                GRID[opt],
                GRID[child_opt],
                "criterion gain/64; joint gain/64",
                64 * gain.mean(),
                64 * joint_delta.mean(),
            )
        print(law, "aggregate KL/64", 64 * agg_div.mean(), "discordant proportion", disc.mean())


def local_comparisons():
    for c, d, u in ((0.25, 0.5, 0.5), (0.495, 0.01, 0.6), (0.025, 0.95, 0.3)):
        quiet = 1 - c - d
        true = joint(quiet, c, d, u)
        north, south = true @ STATES
        relative = d * u * (1 - u) * 0.5 * (1 / (north * (1 - north)) + 1 / (south * (1 - south)))

        def gap(offset):
            p = joint(quiet, c, d, expit(log(u / (1 - u)) + offset))
            j = rel_entr(true, p).sum()
            actual = true @ STATES
            pred = p @ STATES
            m = (rel_entr(actual, pred) + rel_entr(1 - actual, 1 - pred)).mean()
            assert -1e-15 <= m <= j + 1e-15
            return j, m

        eps = 0.001
        left = np.asarray(gap(-eps))
        right = np.asarray(gap(eps))
        numerical = (left + right) / (eps * eps)
        np.testing.assert_allclose(numerical[1] / numerical[0], relative, atol=5e-8, rtol=0.0)
        for offset in GRID:
            gap(offset)
        print(
            "joint and average marginal local curvature",
            c,
            d,
            u,
            d * u * (1 - u),
            relative * d * u * (1 - u),
            "fraction",
            relative,
        )
    # A matched-aggregate example where one wrong direction forecast beats another
    # on joint loss and loses on average marginal loss, despite common true optimum.
    errors = []
    for c, d, u, b in ((0.475, 0.05, 0.55, 1.0), (0.1, 0.8, 0.65, 0.125)):
        true = joint(1 - c - d, c, d, u)
        shifted = joint(1 - c - d, c, d, expit(log(u / (1 - u)) + b))
        errors.append(np.subtract(losses(true, shifted), losses(true, true)) * 0.5)
    joint_gap, marg_gap = errors[0] - errors[1]
    assert joint_gap > 0 and marg_gap < 0
    print("matched aggregates, opposite ranking; per-hour joint and marginal excesses", errors)


if __name__ == "__main__":
    cube_checks()
    local_comparisons()

    # A historically genuine split can qualify only because its common
    # recalibration transfers. Right child has less amplitude than the parent.
    def history_loss(n, k, b):
        return n * np.logaddexp(0.0, b) - k * b

    n, k = (16, 16), (14, 10)
    parent = GRID[np.argmin(history_loss(sum(n), sum(k), GRID))]
    children = [GRID[np.argmin(history_loss(nc, kc, GRID))] for nc, kc in zip(n, k)]
    assert (parent, *children) == (1.0, 1.5, 0.5)
    history_increment = history_loss(sum(n), sum(k), parent) - sum(
        history_loss(nc, kc, coef) for nc, kc, coef in zip(n, k, children)
    )
    future_vs_old = history_loss(32, 24, 0) - history_loss(32, 24, children[1])
    future_vs_parent = history_loss(32, 24, parent) - history_loss(32, 24, children[1])
    assert history_increment > 0 and future_vs_old > log(10) and future_vs_parent < 0
    print(
        "split advantage over fitted parent on history; fresh advantages over old and parent",
        history_increment,
        future_vs_old,
        future_vs_parent,
    )
