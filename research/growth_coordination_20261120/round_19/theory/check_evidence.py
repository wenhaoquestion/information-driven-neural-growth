"""Finite directional evidence calculations for Round 19; standard library only."""

from itertools import product
from math import ceil, comb, exp, fsum, isclose, log, log1p, sqrt


BOUND = log(10)
OFFSETS = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)


def sig(x):
    return 1 / (1 + exp(-x))


def kl(p, q):
    return p * log(p / q) + (1 - p) * log((1 - p) / (1 - q))


def states(d, s, both=None):
    if both is None:
        both = (1 - d) / 2
    return (1 - both - d, d * s, d * (1 - s), both)


def marginal_ratios(s, t):
    sn, ss = s[1] + s[3], s[2] + s[3]
    tn, ts = t[1] + t[3], t[2] + t[3]
    return tuple(
        sqrt((tn / sn if n else (1 - tn) / (1 - sn)) * (ts / ss if z else (1 - ts) / (1 - ss)))
        for n, z in ((0, 0), (1, 0), (0, 1), (1, 1))
    )


def convolve(p, q):
    out = [0.0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                out[i + j] += a * b
    return out


def block_prob(d, north, size=64):
    law = [1.0]
    for _ in range(size):
        law = convolve(law, (d * (1 - north), 1 - d, d * north))
    assert isclose(fsum(law), 1.0, abs_tol=8e-14)
    return law


def first_passage(panel, threshold, horizon=4):
    radius = (len(panel) - 1) // 2
    live, pos, neg, first = [1.0], 0.0, 0.0, None
    for step in range(1, horizon + 1):
        law = convolve(live, panel)
        upper = max(0, min(len(law), radius * step + threshold))
        lower = max(0, min(len(law), radius * step - threshold + 1))
        pos += fsum(law[upper:])
        neg += fsum(law[:lower])
        live = [0.0] * lower + law[lower:upper] + [0.0] * (len(law) - upper)
        if first is None:
            first = pos
    assert isclose(pos + neg + fsum(live), 1.0, abs_tol=2e-13)
    return first, pos, neg, fsum(live)


def scarcity():
    old, new = sig(-0.5), sig(0.5)
    print("d score required_net_north mean_gain_per_64 H1_upper H4_upper H4_lower H4_timeout")
    for d in (0.5, 0.125, 0.03125, 1 / 128):
        s, t = states(d, old), states(d, new)
        h = log(marginal_ratios(s, t)[1])
        for name, amount in (("conditional", 0.5), ("marginal", h)):
            k = ceil(BOUND / amount)
            assert (k - 1) * amount < BOUND <= k * amount
            result = first_passage(block_prob(d, new), k)
            null = first_passage(block_prob(d, old), k)
            assert isclose(null[1], result[2], rel_tol=1e-10, abs_tol=1e-15)
            assert null[1] <= 0.1 and result[2] <= 0.1
            mean = 64 * d * (2 * new - 1) * amount
            print(f"{d:.7f} {name:11} {k:3d} {mean:.7f}", *[f"{v:.7g}" for v in result])


def check_recursion():
    d, north = 0.37, 0.61
    panel = block_prob(d, north, 2)
    found = first_passage(panel, 2, horizon=3)
    masses = (-1, 0, 1)
    probabilities = (d * (1 - north), 1 - d, d * north)
    upper = lower = h1 = remaining = 0.0
    for hour_path in product(range(3), repeat=6):
        mass = 1.0
        for j in hour_path:
            mass *= probabilities[j]
        score = 0
        for i, j in enumerate(hour_path):
            score += masses[j]
            if i % 2 == 1 and abs(score) >= 2:
                if score > 0:
                    upper += mass
                    if i == 1:
                        h1 += mass
                else:
                    lower += mass
                break
        else:
            remaining += mass
    assert all(isclose(a, b, abs_tol=1e-14) for a, b in zip(found, (h1, upper, lower, remaining)))


def generator_means():
    print("registered oracle vs root: law mean_discordance gain_per_64_joint gain_per_64_marginal")
    for law in ("heterogeneous", "uniform", "parity", "volume", "stationary"):
        ds = joint = marginal = 0.0
        for v, h, a, b in product((-1, 1), repeat=4):
            volume, diss = exp(0.8 * v), 2 * exp(-0.4 * v)
            denom = 1 + volume + diss
            s0 = sig(0.35 * h + 0.10 * v)
            g = {"heterogeneous": a, "uniform": 1, "parity": a * b, "volume": 0, "stationary": 0}[
                law
            ]
            s1 = sig(0.35 * h + 0.10 * v + g)
            aggregate_d = diss / (1 + volume * (exp(1.0) if law == "volume" else 1) + diss)
            ds += aggregate_d / 16
            ref, nom = (states(diss / denom, u, volume / denom) for u in (s0, s1))
            r = marginal_ratios(ref, nom)
            joint += aggregate_d * kl(s1, s0) / 16
            marginal += sum(p * log(z) for p, z in zip(nom, r)) / 16
        print(f"{law:14} {ds:.9f} {64 * joint:.9f} {64 * marginal:.9f}")


def counterexamples():
    # Conditional direction is right at S, but the true aggregate discordance is .01.
    correct_s = sig(1.5)
    fit_s, fit_t = states(0.8, correct_s), states(0.8, 0.5)
    factor = marginal_ratios(fit_s, fit_t)
    assert isclose(factor[0], factor[3]) and 64 * log(factor[0]) > BOUND
    assert 0.99**64 > 0.5
    print("Only aggregate state misspecified: P(marginal upper) >=", 0.99**64)
    # Margins at S are correct, while true direction among discordances is 5/6.
    s0 = 0.7
    s1 = sig(log(s0 / (1 - s0)) + 1.0)
    proposed = states(0.5, s1)
    ref = states(0.5, s0)
    truth = (0.35, 0.25, 0.05, 0.35)
    assert isclose(truth[1] + truth[3], ref[1] + ref[3]) and isclose(
        truth[2] + truth[3], ref[2] + ref[3]
    )
    north, south = log(s1 / s0), log((1 - s1) / (1 - s0))
    prob = fsum(
        comb(64, n) * 0.3**n * 0.7 ** (64 - n) * comb(n, k) * (5 / 6) ** k * (1 / 6) ** (n - k)
        for n in range(65)
        for k in range(n + 1)
        if k * north + (n - k) * south >= BOUND
    )
    assert prob > 0.1 and fsum(p * z for p, z in zip(truth, marginal_ratios(ref, proposed))) <= 1
    print("Correct margins only: P(conditional upper in 64 hours) =", prob)
    # Full issue-time joint law calibrated, but consecutive lag-two panels duplicate one hour.
    ref, nom = states(0.99, sig(-1.5)), states(0.99, sig(1.5))
    for f in (nom[1] / ref[1], marginal_ratios(ref, nom)[1]):
        assert 1 < f < 10 <= f**2
    assert ref[1] > 0.1
    print("Perfect duplication across two pending issues: P(upper) =", ref[1])
    # Calibrated conditional marginal probabilities can hold under arbitrary same-hour coupling.
    ref, nom = states(0.98, sig(-1.5)), states(0.98, sig(1.5))
    pn = ref[1] + ref[3]
    truth = (0.0, pn, 1 - pn, 0.0)
    f = marginal_ratios(ref, nom)
    assert isclose(fsum(p * z for p, z in zip(truth, f)), 1.0) and f[1] < 10 < f[1] ** 2
    print("Dropping the one-half under anticorrelation: false upper probability", pn)
    # Publish a complete pair only if it is north-only.
    k = ceil(BOUND / log(sig(1.5) / 0.5))
    p = sum(comb(16, j) * 0.4**j * 0.6 ** (16 - j) for j in range(k, 17))
    assert k == 5 and p > 0.8
    print("North-only pairs selectively complete: P(conditional upper) =", p)
    # With symmetric direction forecasts and fair true orientation, the expected gain is zero.
    equal = sum(comb(64, k) for k in range(35, 65)) / 2**64
    assert 2 < BOUND < 3 and equal > 0.1
    print(
        "Fair discordant directions, equal expected loss, 64 pairs: P(conditional upper) =", equal
    )


def reuse():
    # Seven fair discordant directions; predicates vary on both sides.
    all_masks = (1 << 7) - 1
    patterns = range(1, 13)
    y_vectors = range(128)
    base = 7 * log(2)
    trees = [tuple([b] * 7) for b in OFFSETS]
    trees.extend(
        tuple(hi if mask & (1 << j) else lo for j in range(7))
        for mask in patterns
        for lo in OFFSETS
        for hi in OFFSETS
    )
    assert all(0 < mask < all_masks for mask in patterns)
    loss = [
        [sum(log1p(exp(-v if y & (1 << j) else v)) for j, v in enumerate(tree)) for y in y_vectors]
        for tree in trees
    ]
    reused = fresh = 0
    for y in y_vectors:
        best = min(range(len(trees)), key=lambda z: round(loss[z][y], 10))
        if round(loss[best][y], 10) < round(base, 10):
            reused += base - loss[best][y] >= BOUND
            fresh += sum(base - x >= BOUND for x in loss[best])
    assert reused >= 24 and fresh / 128**2 <= 0.1
    print(
        f"Conditional stump winner: reused {reused}/128={reused / 128:.9f}, "
        f"fresh {fresh}/16384={fresh / 128**2:.9f}."
    )


if __name__ == "__main__":
    check_recursion()
    scarcity()
    generator_means()
    counterexamples()
    reuse()
