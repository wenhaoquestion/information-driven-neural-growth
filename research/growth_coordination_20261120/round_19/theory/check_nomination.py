"""One isolated root review on 4 changed history blocks and 4 independent future blocks."""

from collections import Counter, defaultdict
from itertools import product
import json
from math import log

import numpy as np
from scipy.special import expit

from check_scores import GRID, aggregate


N = 4096
K = len(GRID)
ZERO = GRID.tolist().index(0.0)
LAWS = ("heterogeneous", "uniform", "hidden", "volume", "stationary")
ETA = np.array([-0.45, -0.25, 0.25, 0.45])
DIFF = np.logaddexp(0.0, ETA[:, None] + GRID) - np.logaddexp(0.0, ETA[:, None])


def true_direction(law, eta, a, b):
    offset = {
        "heterogeneous": a,
        "uniform": 1.0,
        "hidden": a * b,
        "volume": 0.0,
        "stationary": 0.0,
    }[law]
    return expit(eta + offset)


def population(law):
    v, h, a, b, nuisance = np.array(list(product((-1, 1), repeat=5))).T
    eta = 0.35 * h + 0.1 * v
    theta = true_direction(law, eta, a, b)
    disc = aggregate(v, float(law == "volume"))[2]
    g = disc[:, None] * (
        theta[:, None] * GRID
        - np.logaddexp(0.0, eta[:, None] + GRID)
        + np.logaddexp(0.0, eta[:, None])
    )
    root = 64 * g.mean(axis=0)
    split = []
    for x in (h, a, b, *([nuisance] * 9)):
        split.append(32 * (g[x < 0].mean(axis=0)[:, None] + g[x > 0].mean(axis=0)))
    return root, np.array(split)


def rank(eta, z, disc, north):
    base = (disc * (np.logaddexp(0.0, eta) - north * eta)).sum(axis=1)
    n = len(eta)
    counts = []
    positives = []
    hot = (z > 0).astype(np.int8)
    for x in ETA:
        mask = disc & (abs(eta - x) < 1e-12)
        counts.append(mask.sum(axis=1))
        positives.append(np.einsum("br,brp->bp", mask, hot, dtype=np.int32))
    all_n = np.stack(counts, axis=-1)
    hi_n = np.stack(positives, axis=-1)
    all_y = (disc & north).sum(axis=1)
    hi_y = np.einsum("br,brp->bp", disc & north, hot, dtype=np.int32)
    root_loss = base[:, None] + all_n @ DIFF - all_y[:, None] * GRID
    high = hi_n @ DIFF - hi_y[..., None] * GRID
    low = (all_n[:, None, :] - hi_n) @ DIFF - (all_y[:, None] - hi_y)[..., None] * GRID
    costs = base[:, None, None, None] + low[:, :, :, None] + high[:, :, None, :]
    eligible = (hi_n.sum(axis=-1) > 0) & ((all_n[:, None, :] - hi_n).sum(axis=-1) > 0)
    costs = np.where(eligible[:, :, None, None], costs, np.inf)
    allcost = np.round(np.concatenate([root_loss, costs.reshape(n, -1)], axis=1), 10)
    incumbent = allcost[:, ZERO]
    best = allcost.argmin(axis=1)
    case = np.arange(n)
    best = np.where(allcost[case, best] < incumbent, best, ZERO)
    parent = np.round(root_loss, 10).argmin(axis=1)
    # Rank the parent as a candidate on this common history with no edit on a tie.
    parent = np.where(allcost[case, parent] < incumbent, parent, ZERO)
    split = best >= K
    pos = np.maximum(best - K, 0)
    predicate = pos // (K * K)
    left = np.where(split, (pos // K) % K, best)
    right = np.where(split, pos % K, best)
    return split, predicate, left, right, parent, root_loss, costs


def run():
    rng = np.random.default_rng(190037)
    result = defaultdict(Counter)
    pop = {law: population(law) for law in LAWS}
    for start in range(0, N, 32):
        v = 2 * rng.integers(2, size=(32, 512), dtype=np.int8) - 1
        z = 2 * rng.integers(2, size=(32, 512, 12), dtype=np.int8) - 1
        main_sign = z[:, :, 0]
        eta = 0.35 * main_sign + 0.1 * v
        aggregate_u = rng.random(v.shape)
        direction_u = rng.random(v.shape)
        case = np.arange(len(z))
        for law in LAWS:
            disc = aggregate_u < aggregate(v, float(law == "volume"))[2]
            north = direction_u < true_direction(law, eta, z[:, :, 1], z[:, :, 2])
            split, j, b0, b1, parent, root_loss, stump_loss = rank(
                eta[:, :256], z[:, :256], disc[:, :256], north[:, :256]
            )
            if start == 0:
                # Literal row log loss, including both distinct fitted children.
                i = 0
                local = np.where(z[i, :256, j[i]] > 0, GRID[b1[i]], GRID[b0[i]])
                raw = (
                    disc[i, :256]
                    * (
                        np.logaddexp(0.0, eta[i, :256] + local)
                        - north[i, :256] * (eta[i, :256] + local)
                    )
                ).sum()
                stored = stump_loss[i, j[i], b0[i], b1[i]] if split[i] else root_loss[i, b0[i]]
                np.testing.assert_allclose(raw, stored, rtol=0, atol=1e-12)
                # Check all 11 root and 12 x 121 ordered stump scores directly.
                # Child losses are separable in the raw row objective.
                logits = eta[i, :256, None] + GRID
                per = disc[i, :256, None] * (
                    np.logaddexp(0.0, logits) - north[i, :256, None] * logits
                )
                np.testing.assert_allclose(per.sum(axis=0), root_loss[i], rtol=0.0, atol=1e-12)
                for pred in range(12):
                    high = z[i, :256, pred] > 0
                    lo_cost = per[~high].sum(axis=0)
                    hi_cost = per[high].sum(axis=0)
                    np.testing.assert_allclose(
                        lo_cost[:, None] + hi_cost[None, :],
                        stump_loss[i, pred],
                        rtol=0.0,
                        atol=1e-12,
                    )
            offset = np.where(z[case, 256:, j] > 0, GRID[b1, None], GRID[b0, None])
            fresh_eta = eta[:, 256:]

            def gains(b):
                return disc[:, 256:] * (
                    north[:, 256:] * b
                    - np.logaddexp(0.0, fresh_eta + b)
                    + np.logaddexp(0.0, fresh_eta)
                )

            g = gains(offset).reshape(len(z), 4, 64).sum(axis=-1).cumsum(axis=1)
            pg = gains(GRID[parent, None]).reshape(len(z), 4, 64).sum(axis=-1).cumsum(axis=1)
            crossing = abs(g) >= log(10)
            first = crossing.argmax(axis=1)
            has = crossing.any(axis=1)
            opened = split | (b0 != ZERO)
            passed = has & (g[case, first] > 0) & opened
            assert not np.any(has & ~opened)
            negative = has & (g[case, first] < 0) & opened
            fresh = g[case, first] - pg[case, first]
            roots, stumps = pop[law]
            potential = np.where(split, stumps[j, b0, b1], roots[b0])
            parent_gain = roots[parent]
            best_cost = np.where(split, stump_loss[case, j, b0, b1], root_loss[case, b0])
            ctr = result[law]
            ctr.update(
                n=len(z),
                opens=int(opened.sum()),
                splits=int(split.sum()),
                h=int((split & (j == 0)).sum()),
                a=int((split & (j == 1)).sum()),
                ab=int((split & np.isin(j, [1, 2])).sum()),
                pass_all=int(passed.sum()),
                pass_split=int((passed & split).sum()),
                pass_ab=int((passed & split & np.isin(j, [1, 2])).sum()),
                pass_beating_parent=int((passed & split & (fresh > 1e-10)).sum()),
                pass_pop_better=int((passed & split & (potential > parent_gain + 1e-10)).sum()),
                lower=int(negative.sum()),
                timeout=int((opened & ~has).sum()),
                structural_history=(root_loss[case, parent] - best_cost).sum(),
                structural_fresh=(potential - parent_gain).sum(),
                next_gain=potential[passed].sum(),
            )
    for c in result.values():
        assert c["pass_all"] + c["lower"] + c["timeout"] == c["opens"]
    print(
        json.dumps(
            dict(
                seed=190037,
                episodes=N,
                history_blocks=4,
                horizon=4,
                rows_per_block=64,
                by_law=result,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
