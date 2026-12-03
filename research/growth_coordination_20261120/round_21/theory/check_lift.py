"""Reference finite-state checks for lifting a west marginal into an auxiliary joint."""

import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.special import expit, logit, rel_entr


A = np.array([0, 1, 0, 1])
B = np.array([0, 0, 1, 1])


def lift(q, m):
    q = np.asarray(q, dtype=float)
    m = np.asarray(m, dtype=float)
    masses = np.stack((1 - m, m), axis=-1)
    old = np.stack((q[..., 0] + q[..., 2], q[..., 1] + q[..., 3]), axis=-1)
    return q * (masses / old)[..., A]


def old_direction(q, offset):
    result = q.copy()
    d = q[1] + q[2]
    s = expit(np.log(q[1] / q[2]) + offset)
    result[1:3] = d * np.array([s, 1 - s])
    return result


def kl(p, q):
    return float(rel_entr(p, q).sum())


def marginal(p):
    m = p @ A
    return np.array([1 - m, m])


def simplex():
    denominator = 20
    computed = 0
    for a, b, c in product(range(1, denominator), repeat=3):
        last = denominator - a - b - c
        if last <= 0:
            continue
        q = np.array([a, b, c, last]) / denominator
        for m in (0.125, 0.4, 0.75):
            fitted = lift(q, m)
            for h0, h1 in ((0.1, 0.3), (0.75, 0.2), (0.4, 0.8)):
                rival = np.array([(1 - m) * (1 - h0), m * (1 - h1), (1 - m) * h0, m * h1])
                np.testing.assert_allclose(
                    kl(rival, q), kl(rival, fitted) + kl(fitted, q), atol=2e-15
                )
                assert kl(q, rival) + 2e-15 >= kl(q, fitted)
                np.testing.assert_allclose(
                    kl(q, fitted), kl(marginal(q), marginal(fitted)), atol=2e-15
                )
                computed += 1
    print("Pythagorean and reverse-KL checks on", computed, "simplex comparisons")


def falsifiers():
    # Positive auxiliary q for which registered offsets +.5 and +1 give exactly the same A marginal.
    target = expit(0.5)
    d = (target - 0.5) / (expit(1.0) - 0.5)
    q = np.array([(1 - d) / 2, d / 2, d / 2, (1 - d) / 2])
    lifted = lift(q, target)
    directional = old_direction(q, 1.0)
    np.testing.assert_allclose(lifted @ A, directional @ A, atol=1e-15)
    print("Same-A comparison; q, marginal lift, discordance reallocation", q, lifted, directional)
    for truth in [lifted, directional]:
        print(
            "A and joint gain of lift vs direction-only when truth is",
            "lift" if truth is lifted else "direction-only",
            kl(marginal(truth), marginal(directional)) - kl(marginal(truth), marginal(lifted)),
            kl(truth, directional) - kl(truth, lifted),
        )
    assert kl(lifted, directional) > 0.01 and kl(directional, lifted) > 0.01
    # Compare the exact A lift to a miscalibrated alternative with the right B conditional.
    q = np.full(4, 0.25)
    old = old_direction(q, 1.5)
    target = float(expit(0.125))
    # Preserve the old candidate's B conditional; set its true A marginal to the lifted target.
    truth = lift(old, target)
    new = lift(q, target)
    gain_a = kl(marginal(truth), marginal(old)) - kl(marginal(truth), marginal(new))
    gain_full = kl(truth, old) - kl(truth, new)
    assert gain_a > 0 and gain_full < 0
    print("Strict rank reversal, latent law; A gain, full gain", truth, gain_a, gain_full)
    # Two A lifts have identical statewise full and observed-A log ratios, including misspecified h.
    low = lift(q, expit(-0.25))
    for b in (-1.0, 0.125, 0.5, 1.5):
        high = lift(q, expit(b))
        np.testing.assert_allclose(
            np.log(high / low), np.log(marginal(high) / marginal(low))[A], atol=5e-16
        )
    # A north-only correction preserving aggregate masses cannot reach this A target at any offset.
    constrained = np.array([0.55, 0.15, 0.05, 0.25])
    assert 0.55 > constrained[3] + constrained[1] + constrained[2]
    print(
        "Outside the old directional family's A range",
        (0.25, 0.45),
        "attainable by the lift",
        lift(constrained, 0.55),
    )


def native():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "prototype"))
    from a_head import lift_joint, predict_a, OFFSETS

    rng = np.random.default_rng(210013)
    q = rng.dirichlet([0.7, 2.0, 3.0, 0.4], 128)
    m = np.linspace(0.001, 0.999, len(q))
    expected = lift(q, m)
    np.testing.assert_allclose(lift_joint(q, m), expected, atol=4e-16, rtol=2e-15)
    features = rng.integers(0, 2, (len(m), 2), dtype=np.uint8)
    for i, b in enumerate(OFFSETS):
        issued = predict_a((0, i), m, features)
        np.testing.assert_allclose(issued, expit(logit(m) + b), atol=4e-16, rtol=2e-15)
        np.testing.assert_allclose(lift_joint(q, issued), lift(q, issued), atol=4e-16, rtol=2e-15)
    np.testing.assert_allclose(expected @ A, m, atol=3e-16)
    np.testing.assert_allclose(expected.sum(axis=1), 1, atol=3e-16)
    print(
        "Shared lift used by the public calendar and prototype verified on",
        len(q),
        "auxiliary tables and all eleven root offsets.",
    )


if __name__ == "__main__":
    simplex()
    falsifiers()
    native()
