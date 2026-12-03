"""Expected optimal and restricted top-six schedules over a random 64-hour issue."""

from collections import defaultdict
from itertools import combinations, product
from math import comb, fsum

import numpy as np

from check_scores import STATES, columns, losses


def expected_used(n, k, mass):
    # E[min(k, Binomial(n,mass))] computed from the lower tail.
    return k - fsum((k - j) * comb(n, j) * mass**j * (1 - mass) ** (n - j) for j in range(k))


def assigned_value(truth, forecast, n=64, k=6, metric="exclusive"):
    predicted = forecast[:, 1:3] if metric == "exclusive" else forecast @ STATES
    actual = truth[:, 1:3] if metric == "exclusive" else truth @ STATES
    side = predicted.argmax(axis=1)
    assert np.all(abs(predicted[:, 0] - predicted[:, 1]) > 1e-12)
    priority = np.max(predicted, axis=1)
    groups = defaultdict(list)
    for idx, score in enumerate(priority):
        groups[round(float(score), 14)].append(idx)
    unique = sorted(groups, reverse=True)
    assert all(x - y > 1e-12 for x, y in zip(unique, unique[1:]))
    assert all(np.ptp(priority[indices]) < 3e-15 for indices in groups.values())
    value = cumulative = earlier = 0.0
    for key in unique:
        group = np.array(groups[key])
        payoff = actual[group, side[group]]
        # The index/cardinal tie key may prefer either direction. Conditional
        # mean payoffs agree for both directions whenever they share a score.
        for direction in np.unique(side[group]):
            np.testing.assert_allclose(
                payoff[side[group] == direction].mean(), payoff.mean(), atol=4e-15, rtol=0.0
            )
        cumulative += len(group) / len(truth)
        occupied = expected_used(n, k, cumulative)
        value += (occupied - earlier) * payoff.mean()
        earlier = occupied
    assert cumulative == 1.0 and earlier == k
    return value


def rank_signature(forecast):
    p = forecast[:, 1:3]
    keys = np.round(p.max(axis=1), 14)
    return p.argmax(axis=1), np.sign(keys[:, None] - keys[None, :])


def direct_fixture():
    # Enumerate every 3-hour batch on four equally weighted features, and every
    # feasible 2-slot assignment against the forecast used for selecting.
    s = np.array([0.25, 0.7, 0.65, 0.2])
    d = np.array([0.3, 0.55, 0.7, 0.2])
    truth = np.column_stack((0.6 * (1 - d), d * s, d * (1 - s), 0.4 * (1 - d)))
    expected = assigned_value(truth, truth, 3, 2)
    total = 0.0
    for indices in product(range(4), repeat=3):
        entries = truth[list(indices), 1:3]
        brute = max(
            sum(entries[t, direction] for t, direction in zip(slots, directions))
            for slots in combinations(range(3), 2)
            for directions in product((0, 1), repeat=2)
        )
        total += brute / 4**3
    np.testing.assert_allclose(total, expected, atol=5e-15, rtol=0.0)


def run():
    direct_fixture()
    v, h, a, b = np.array(list(product((-1, 1), repeat=4))).T
    print(
        "law policy | expected exclusive hits | expected busy hits | joint excess vs truth (nats/64)"
    )
    for law in ("heterogeneous", "uniform", "hidden", "volume", "stationary"):
        truth, q, *_ = columns(v, h, a, b, law, 0.0)
        h_offset = np.where(h == -1, 0.125, -0.125)
        root_offset = float(law == "uniform")
        greedy = {
            "heterogeneous": a,
            "uniform": 1.0,
            "hidden": h_offset,
            "volume": 0.0,
            "stationary": 0.0,
        }[law]
        model = {
            "base": q,
            "refitted_root": columns(v, h, a, b, law, root_offset)[1],
            "greedy_conditional": columns(v, h, a, b, law, greedy)[1],
            "true_joint": truth,
        }
        for key, forecast in model.items():
            j = (losses(truth, forecast)[0] - losses(truth, truth)[0]).mean()
            print(
                law,
                key,
                f"{assigned_value(truth, forecast):.9f} "
                f"{assigned_value(truth, forecast, metric='busy'):.9f} {64 * j:.9f}",
            )
        if law in ("hidden", "volume"):
            other = model["greedy_conditional"] if law == "hidden" else truth
            for left, right in zip(rank_signature(q), rank_signature(other), strict=True):
                np.testing.assert_array_equal(left, right)
        if law == "hidden":
            fixed = lambda off: columns(v, h, a, b, law, off)[1]
            flat = (fixed(-1.0) + fixed(1.0)) / 2
            stump_pair = (fixed(np.where(a == 1, 1.5, 0.0)) + fixed(np.where(b == 1, 1.5, 0.0))) / 2
            for vv, hh in product((-1, 1), repeat=2):
                cell = (v == vv) & (h == hh)
                for distribution in (flat, stump_pair):
                    np.testing.assert_allclose(
                        distribution[cell & (a * b == 1)].mean(axis=0),
                        distribution[cell & (a * b == -1)].mean(axis=0),
                        atol=1e-15,
                        rtol=0.0,
                    )
                np.testing.assert_allclose(
                    flat[cell].mean(axis=0), truth[cell].mean(axis=0), atol=1e-15, rtol=0.0
                )
            for name, forecast in (("flattened", flat), ("two_stumps", stump_pair)):
                j = (losses(truth, forecast)[0] - losses(truth, truth)[0]).mean()
                print(
                    "hidden",
                    name,
                    "exclusive hits, joint excess/64",
                    assigned_value(truth, forecast),
                    64 * j,
                )


if __name__ == "__main__":
    run()
