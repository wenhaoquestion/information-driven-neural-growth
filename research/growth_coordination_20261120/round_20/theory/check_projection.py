"""Population projections on the registered grid and an adverse random-outage panel."""

from itertools import product

import numpy as np
from scipy.special import expit, logit

from channels import GRID, MASKS, channel, expected_losses, joint, registered


def fit(rows, groups):
    """Fit one grid offset per group, preserving zero at a rounding tie."""
    best = np.empty(len(groups), int)
    for group in np.unique(groups):
        part = groups == group
        means = rows[:, part].mean(axis=1).round(12)
        winner = int(np.argmin(means))
        zero = int(np.where(GRID == 0)[0][0])
        best[part] = zero if means[zero] == means[winner] else winner
    return best


def evaluate(rows, selection):
    return rows[selection, np.arange(len(selection))].mean()


def native_laws():
    for law, mask in product(("heterogeneous", "stationary", "volume"), MASKS):
        truth, _, h, a = registered(law)
        k = channel(mask)
        losses = [expected_losses(truth, registered(law, b)[1], k) for b in GRID]
        metrics = {key: np.array([s[key] for s in losses]) for key in losses[0]}
        zero = np.full(len(h), 5)
        print(
            law,
            mask,
            "H- A-/+, H+ A-/+ offsets; gain nats/64 on own criterion and latent full data",
        )
        for name, row in metrics.items():
            if name == "latent":
                continue
            groups = 2 * (h > 0) + (a > 0)
            chosen = fit(row, groups)
            offsets = [GRID[chosen[np.where(groups == g)[0][0]]] for g in range(4)]
            # Any root or stump is nested in these four cells. This computes capacity.
            for simpler in (np.zeros_like(h), h, a):
                assert evaluate(row, chosen) <= evaluate(row, fit(row, simpler)) + 2e-12
            gain = 64 * (evaluate(row, zero) - evaluate(row, chosen))
            true_gain = 64 * (
                evaluate(metrics["latent"], zero) - evaluate(metrics["latent"], chosen)
            )
            print(" ", name, offsets, f"{gain:.8f}", f"{true_gain:.8f}")
            if (
                law == "heterogeneous"
                and name in ("observed", "with_kernel")
                and mask != "hidden_south"
            ):
                np.testing.assert_array_equal(GRID[chosen], a)
            if mask == "complete":
                np.testing.assert_array_equal(chosen, fit(metrics["latent"], groups))
            if law == "stationary" and name == "with_kernel":
                np.testing.assert_array_equal(chosen, zero)
            if law == "volume" and mask in ("outage", "complete") and name == "complete_only":
                np.testing.assert_array_equal(chosen, zero)


def adverse():
    k = channel("outage")
    d = np.array([0.4, 0.4])
    c = np.array([0.05, 0.05])
    actual_c = np.array([0.59, 0.05])
    s = np.array([0.8, 0.75])
    truth = joint(1 - d - actual_c, actual_c, d, s)
    forecasts = np.array([joint(1 - d - c, c, d, expit(logit(s) + b)) for b in GRID])
    raw = [expected_losses(truth, x, k) for x in forecasts]
    risks = {name: np.array([r[name] for r in raw]) for name in raw[0]}
    complete = fit(risks["complete_only"], np.arange(2))
    parent = fit(risks["observed"], np.zeros(2))
    split = fit(risks["observed"], np.arange(2))
    np.testing.assert_array_equal(GRID[complete], [0, 0])
    np.testing.assert_array_equal(GRID[split], [-0.5, 0])
    print("Two-cell adverse case, per 64 with 32 per type")
    print(
        "complete offsets, observed root, observed children",
        GRID[complete],
        GRID[parent],
        GRID[split],
    )
    for ref in [complete, parent]:
        gains = {
            key: 64 * (evaluate(matrix, ref) - evaluate(matrix, split))
            for key, matrix in risks.items()
        }
        print("initial offsets", GRID[ref], "gains", gains)
        assert gains["observed"] > 0
    # With 32 per group and 6 slots, all 6 chosen by a given model are of its best type.
    for name, ids in (("complete", complete), ("observed root", parent), ("observed split", split)):
        predictions = forecasts[ids, np.arange(2), 1:3]
        member, side = np.unravel_index(predictions.argmax(), predictions.shape)
        print(name, "priorities", predictions.max(axis=1), "true hits", 6 * truth[member, 1 + side])
        assert (member, side) == (int(name == "observed split"), 0)
    assert evaluate(risks["latent"], split) > evaluate(risks["latent"], complete)


if __name__ == "__main__":
    native_laws()
    adverse()
