"""Finite likelihood checks for one frozen Round 15 replacement review. Standard library only."""

from fractions import Fraction as F
from itertools import product
from math import comb, exp, log, prod, sqrt


def rule(s, k, t):
    """Positive masses of the observed complete valid-label vector under S, K and T."""
    if t >= 20 * s and t >= 10 * k:
        return "T"
    return "K" if k >= 20 * s else "S"


def product_law(ps):
    return {
        bits: prod(p if bit else 1 - p for p, bit in zip(ps, bits))
        for bits in product((0, 1), repeat=len(ps))
    }


def variation(p, q):
    return sum(abs(p[i] - q[i]) for i in p) / 2


def audit(s, k, t):
    assert s.keys() == k.keys() == t.keys()
    for law in (s, k, t):
        assert sum(law.values()) == 1 and min(law.values()) > 0
    actions = {i: rule(s[i], k[i], t[i]) for i in s}
    ps = {a: sum(s[i] for i in s if actions[i] == a) for a in "SKT"}
    pk_add = sum(k[i] for i in k if actions[i] == "T")
    tv = variation(t, k)
    assert ps["T"] <= min(F(1, 20), variation(t, s) / 19)
    assert ps["K"] <= min(F(1, 20), variation(k, s) / 19)
    assert ps["K"] + ps["T"] <= (1 + tv) / 20
    assert pk_add <= min(F(1, 10), tv / 9)
    affinity = sum(sqrt(float(k[i] * t[i])) for i in k)
    assert float(tv) <= sqrt(max(0, 1 - affinity ** 2)) + 1e-12
    return actions, ps, pk_add


def normalized_examples():
    eps = F(1, 10000)
    p = (1 - eps) ** 2 / 20
    s, k, t = (product_law(v) for v in ((2 * p, F(1, 2)), (1 - eps, eps),
                                           (1 - eps, 1 - eps)))
    actions, ps, _ = audit(s, k, t)
    assert actions[(1, 1)] == "T" and actions[(1, 0)] == "K"
    assert ps["T"] == ps["K"] == p
    print(f"Two rare outcomes: S departure {float(2 * p):.9f} (both branches {float(p):.9f}).")

    # Both direct gates attained on exactly the same event, under either null.
    mass_t = 1 - eps
    s, k, t = (product_law([v]) for v in (mass_t / 20, mass_t / 10, mass_t))
    _, ps, pk_add = audit(s, k, t)
    assert ps["T"] == mass_t / 20 and pk_add == mass_t / 10
    print(f"Coincident gates: P_S(add) {float(ps['T']):.6f}, P_K(add) {float(pk_add):.6f}.")

    s, k, t, truth = (product_law([v]) for v in (F(1, 25), F(2, 25), F(99, 100), F(1, 2)))
    actions, _, _ = audit(s, k, t)
    pass_prob = sum(truth[i] for i in truth if actions[i] == "T")
    means = [sum(float(truth[i]) * log(t[i] / null[i]) for i in truth) for null in (s, k)]
    assert pass_prob == F(1, 2) and max(means) < 0
    print(f"Expected-gain null: means {means[0]:.6f}, {means[1]:.6f}, P(add) {pass_prob}.")

    # Under S this is a uniform five-bit future block. Each nominee is normalized.
    s = product_law([F(1, 2)] * 5)
    k = product_law([F(51, 100)] + [F(1, 2)] * 4)
    after_selection = 0
    for target in s:
        t = product_law([F(99 if bit else 1, 100) for bit in target])
        actions, ps, _ = audit(s, k, t)
        assert ps["T"] == F(1, 32)
        if actions[target] == "T":
            after_selection += s[target]
    assert after_selection == 1
    print("One preselected nominee passes with probability 1/32; matching to the same labels gives 1.")


def sigmoid(x):
    return 1 / (1 + exp(-x))


def binomial(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def block_or_row_mixture():
    n = 256
    ps, pk, pt = [sigmoid(.25 + shift) for shift in (-1, 0, -.5)]
    w = (pk - pt) / (pk - ps)
    counts = []
    for j in range(n + 1):
        s, k, t = (p ** j * (1 - p) ** (n - j) for p in (ps, pk, pt))
        if rule(s, k, t) == "T":
            counts.append(j)
    assert counts == list(range(103, 124))
    tails = [sum(binomial(n, p, j) for j in counts) for p in (ps, pk, pt)]
    block = w * tails[0] + (1 - w) * tails[1]
    assert block <= w / 20 + (1 - w) / 10 and tails[2] > .81
    print(f"Block-level S/K mixture P(T) {block:.9f}, rowwise mixture P(T) {tails[2]:.9f}.")


def correlated_hours():
    # Independent hours. Each Bernoulli label is repeated for two settled directions.
    for n, old, new in ((40, -0.5, -1), (7, -1, 1)):
        ps, pk, pt = [sigmoid(0.25 + shift) for shift in (old, 0, new)]
        groups = {a: [] for a in "SKT"}
        for j in range(n + 1):
            s, k, t = (p ** (2 * j) * (1 - p) ** (2 * (n - j)) for p in (ps, pk, pt))
            groups[rule(s, k, t)].append(j)
        p_s = {a: sum(binomial(n, ps, j) for j in groups[a]) for a in "SKT"}
        p_k_add = sum(binomial(n, pk, j) for j in groups["T"])
        if n == 40:
            assert groups["T"] == list(range(13)) and groups["K"] == list(range(23, 41))
            assert min(p_s["K"], p_s["T"]) > .05 and p_s["K"] + p_s["T"] > .10
        else:
            assert groups["T"] == [6, 7] and p_k_add > .10
        print(f"{n} duplicated hours: P_S(T) {p_s['T']:.9f}, P_S(K) {p_s['K']:.9f}, "
              f"P_K(T) {p_k_add:.9f}.")


def informative_validity():
    ps, pk, pt = [sigmoid(.25 + shift) for shift in (-1, 0, 1)]
    n = 64
    passed = [m for m in range(1, n + 1) if rule(ps ** m, pk ** m, pt ** m) == "T"]
    assert passed == list(range(8, n + 1))
    p_add = sum(binomial(n, ps, m) for m in passed)
    assert .999 < p_add < 1
    print(f"Only successes valid: P_S(T) {p_add:.9f}.")


if __name__ == "__main__":
    normalized_examples()
    block_or_row_mixture()
    correlated_hours()
    informative_validity()
