"""Population price of mixing two fixed corrections on a balanced Round 18 panel."""

from itertools import product
from math import exp, log

import numpy as np
from scipy.special import expit, rel_entr


ROWS = 64
ALLOWANCES = (0.01, 0.05, 0.20)


def forecasts(coordinates, law):
    """Column order is exogenous sign, main sign, AB, ABC, DEF."""
    e, h, u, v, w = np.asarray(coordinates).T
    base = 0.4 * e + 0.65 * h + u
    old = 0.0 if law == "emergence" else -0.625 * v
    new = {"replacement": -0.625 * w, "reversal": 0.625 * v, "emergence": -0.25 * v}[law]
    return expit(base + old), expit(base + new)


def relative_entropy(prob, other):
    return rel_entr(prob, other) + rel_entr(1 - prob, 1 - other)


def worst_rows(r, p, fraction):
    d = np.where(p >= r, (p - r) / (1 - r), (r - p) / r)
    return -np.log1p(-fraction * d)


def mean_gain(theta, r, p, fraction):
    m = r + fraction * (p - r)
    return (relative_entropy(theta, r) - relative_entropy(theta, m)).mean()


def opening(r, p, allowance):
    budget = ROWS * allowance / 2
    charge = lambda a: ROWS * np.mean(worst_rows(r, p, a))
    if charge(1) <= budget:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(58):
        mid = (lo + hi) / 2
        if charge(mid) <= budget:
            lo = mid
        else:
            hi = mid
    assert charge(lo) <= budget and budget - charge(lo) < 2e-13
    return lo


def run():
    # All 32 combinations have equal mass under the registered independent signs.
    balanced = np.repeat(list(product((-1, 1), repeat=5)), 2, axis=0)
    full = np.array(list(product((-1, 1), repeat=13)), dtype=np.int8).T
    e, h, a, b, c, d, f, g = full[:8]
    projected = np.column_stack((e, h, a * b, a * b * c, d * f * g))
    _, counts = np.unique(projected, axis=0, return_counts=True)
    assert len(counts) == 32 and np.all(counts == 256)
    print("Price and utility on a balanced first panel after a frozen change")
    print("law per_row_B lambda W(1) oracle_gain protected_gain fraction_taken loss_if_restored")
    for law in ("replacement", "reversal", "emergence"):
        r, p = forecasts(balanced, law)
        all_r, all_p = forecasts(projected, law)
        raw = ROWS * mean_gain(p, r, p, 1.0)
        delta = p - r
        score = np.sum(delta**2 / (r * (1 - r)))
        adverse = np.where(p >= r, delta / (1 - r), -delta / r).sum()
        opening_share = opening(r, p, 0.05)
        g = ROWS * mean_gain(p, r, p, opening_share)
        w = worst_rows(r, p, opening_share).sum()
        print(
            "valid fraction required for positive mean capital gain, infinitesimal / opening:",
            law,
            adverse / (adverse + score),
            w / (w + g),
        )
        for allowance in ALLOWANCES:
            share = opening(r, p, allowance)
            m = r + share * (p - r)
            loss = np.maximum(np.log(r / m), np.log((1 - r) / (1 - m)))
            charge = worst_rows(r, p, share)
            np.testing.assert_allclose(charge, loss, atol=7e-16)
            protected = ROWS * mean_gain(p, r, p, share)
            restored = -ROWS * mean_gain(r, r, p, share)
            np.testing.assert_allclose(
                protected, ROWS * mean_gain(all_p, all_r, all_p, share), atol=2e-13
            )
            assert share * raw - 1e-13 <= protected <= raw + 1e-13
            assert 0 < restored <= sum(charge) + 1e-13
            print(
                f"{law} {allowance:g} {share:.9f} {worst_rows(r, p, 1.0).sum():.8f} "
                f"{raw:.8f} {protected:.8f} {protected / raw:.6f} {restored:.8f}"
            )
        # A panel switches as one shared regime coin, so outcomes may be dependent
        # unconditionally. Optimal marginal log loss uses its regime probability.
        prior = 0.25
        theta = (1 - prior) * r + prior * p
        optimal = ROWS * mean_gain(theta, r, p, prior)
        affordable = min(prior, opening(r, p, 0.05))
        print(
            "quarter-regime feasible optimum, saving, free cash needed at 1/4 and at 1",
            affordable,
            ROWS * mean_gain(theta, r, p, affordable),
            2 * worst_rows(r, p, prior).sum(),
            2 * worst_rows(r, p, 1.0).sum(),
        )
        print(
            "one-quarter chance of new regime: native reference / optimum / full proposal savings",
            law,
            0.0,
            optimal,
            ROWS * mean_gain(theta, r, p, 1.0),
        )
        for share in np.linspace(0, 1, 33):
            excess = optimal - ROWS * mean_gain(theta, r, p, share)
            np.testing.assert_allclose(
                excess, np.sum(relative_entropy(theta, r + share * (p - r))), atol=2e-14
            )
    # Conditional reference-null bound with a protected capital floor.
    for budget in (3.2, 0.1):
        print(
            "P_reference(ever gain >= log 10) upper",
            budget,
            -np.expm1(-budget) / (10 - exp(-budget)),
        )
    # Finite exact stopped tree for an adaptive reservation account (no missing).
    # We branch on the two labels, vary the reference and proposal, stop on a
    # threshold, and sum original reference probabilities and pathwise log gain.
    budget = 0.1
    threshold = log(1.08)
    leaves = []

    def visit(step, capital, mass, kl_total):
        gain = capital - budget
        if step == 5 or gain >= threshold:
            leaves.append((mass, gain, kl_total))
            return
        r = 0.30 if step % 2 == 0 else 0.58
        p = 0.75 if capital >= budget else 0.10
        d = (p - r) / (1 - r) if p >= r else (r - p) / r
        share = min(1.0, -np.expm1(-capital / 2) / d)
        m = r + share * (p - r)
        k = relative_entropy(r, m)
        for true, mixed in ((r, m), (1 - r, 1 - m)):
            new_capital = capital + log(mixed / true)
            assert new_capital >= -1e-14
            visit(step + 1, new_capital, mass * true, kl_total + k)

    visit(0, budget, 1.0, 0.0)
    weights, gains, kls = np.array(leaves).T
    np.testing.assert_allclose(
        [weights.sum(), weights @ np.exp(gains), weights @ (gains + kls)],
        [1, 1, 0],
        atol=2e-15,
        rtol=0.0,
    )
    hit = weights[gains >= threshold].sum()
    bound = -np.expm1(-budget) / (exp(threshold) - exp(-budget))
    assert 0 < hit <= bound < exp(-threshold)
    print(
        "5-step reference-null tree: hit, protected bound, mean loss, expected sum of KL",
        hit,
        bound,
        -weights @ gains,
        weights @ kls,
    )
    # Two alternatives for one fixed slot; break a reference tie toward row 0.
    budget = 0.001
    reference = np.array([0.5, 0.5])
    proposal = np.array([0.4, 0.6])
    share = -np.expm1(-budget / 4) / 0.2
    mixed = reference + share * (proposal - reference)
    y = np.array([1, 0])
    assert reference.argmax() == 0 and mixed.argmax() == 1
    excess = np.where(y, np.log(reference / mixed), np.log((1 - reference) / (1 - mixed))).sum()
    np.testing.assert_allclose(excess, budget / 2, atol=4e-16, rtol=0.0)
    print(
        "fixed-slot tie: budget, exposure, realized excess, selected hits lost",
        budget,
        share,
        excess,
        y[reference.argmax()] - y[mixed.argmax()],
    )


if __name__ == "__main__":
    run()
