"""Check an exclusive-hit regret guarantee from absolute observed-law KL."""

from itertools import product

import numpy as np
from channels import MASKS, channel, divergence, joint, registered


def top_slots(p, k):
    wins = p[:, 1:3].argmax(axis=1)
    priority = p[np.arange(len(p)), 1 + wins]
    hours = np.argsort(-priority, kind="stable")[:k]
    return hours, 1 + wins[hours]


def hits(p, assignment):
    return p[assignment].sum()


def pinned_propensity(p, q, k):
    pi = k[:, :4].diagonal()
    floor = min(pi)
    # Thin labeled complete records to constant probability. Keep all other records masked.
    thin = np.zeros((9, 5))
    thin[:, 4] = 1.0
    for j in range(4):
        if pi[j] > 0:
            thin[j, 4] = 1 - floor / pi[j]
            thin[j, j] = floor / pi[j]
    np.testing.assert_allclose(
        k @ thin, np.column_stack((np.eye(4) * floor, np.full(4, 1 - floor)))
    )
    np.testing.assert_allclose(
        divergence(p @ k @ thin, q @ k @ thin), floor * divergence(p, q), atol=6e-16
    )
    return floor


def observations_and_decisions():
    rows = 0
    for law, mask in product(("heterogeneous", "stationary", "volume"), MASKS):
        truth, _, h, a = registered(law)
        k = channel(mask)
        for coeff in (0, 1.5, a, -a, np.where(h > 0, a, -1.5)):
            q = registered(law, coeff)[1]
            floor = pinned_propensity(truth, q, k)
            gain = divergence(truth @ k, q @ k)
            latent = divergence(truth, q)
            assert np.all(gain + 1e-15 >= floor * latent)
            for slots in (1, 3, 6):
                delta = hits(truth, top_slots(truth, slots)) - hits(truth, top_slots(q, slots))
                assert (
                    -1e-15 <= delta <= min(slots, np.sqrt(2 * slots * gain.sum() / floor)) + 1e-13
                )
                if mask in ("outage", "complete") and law != "volume":
                    assert delta <= np.sqrt(2 * slots * gain.sum()) + 1e-13
                rows += 1
    print(
        "All", rows, "directly enumerated forecast, mask and assignment-budget comparisons passed."
    )


def known_and_unknown_aggregate():
    north = np.array([[1, 0], [0, 1], [1, 0], [0, 1]])
    for eps in [0.1, 0.01, 0.001]:
        d = 1 - eps**2
        p = joint((1 - d) / 2, (1 - d) / 2, d, 0.5 + eps)[None, :]
        q = joint((1 - d) / 2, (1 - d) / 2, d, 0.5 - eps**2)[None, :]
        hits_lost = hits(p, top_slots(p, 1)) - hits(p, top_slots(q, 1))
        bound = np.sqrt(2 * divergence(p @ north, q @ north)[0])
        print(
            "Correct shared aggregate, north alone: epsilon, regret, bound, ratio",
            eps,
            hits_lost,
            bound,
            hits_lost / bound,
        )
        assert 0 < hits_lost <= bound and (eps > 0.001 or hits_lost / bound > 0.998)

    def independent(n, s):
        return np.array([[(1 - n) * (1 - s), n * (1 - s), (1 - n) * s, n * s]])

    p = independent(0.99, 0.001)
    q = independent(0.99, 0.999)
    loss = divergence(p @ north, q @ north).item()
    regret = hits(p, top_slots(p, 1)) - hits(p, top_slots(q, 1))
    assert abs(loss) < 1e-15 and abs(regret - 0.989) < 1e-15
    print("Unknown aggregate, north alone: observed KL and expected hit regret", loss, regret)


if __name__ == "__main__":
    observations_and_decisions()
    known_and_unknown_aggregate()
