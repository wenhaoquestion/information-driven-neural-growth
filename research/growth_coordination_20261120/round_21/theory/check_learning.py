"""Finite-sample certificates for an isolated free root under one-meter subgroup drift."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_19" / "theory"))
from check_scores import GRID, columns


ROUNDING = 1.01e-10
BARRIER = np.log(10.0)
RIVALS = 11 + 11 * 11 * 10  # 11 constants; 11 non-X predicates, 110 distinct unequal pairs each
V, H, X = np.array(list(product((-1, 1), repeat=3))).T
Q = columns(V, H, X, X, "stationary", 0)[1]
M = Q[:, 1] + Q[:, 3]
T = expit(logit(M) + X)
AVERAGED = (expit(logit(M) - 1) + expit(logit(M) + 1)) / 2


def increment_distribution(truth, numerator, denominator):
    increments = np.r_[np.log(numerator / denominator), np.log((1 - numerator) / (1 - denominator))]
    mass = np.r_[truth, 1 - truth] / len(truth)
    return increments, mass


def moment(increments, weights, powers):
    return np.exp(-powers[:, None] * increments) @ weights


def nomination(n):
    increments, w = increment_distribution(T, T, AVERAGED)
    powers = np.arange(1, 501) / 1000
    logmom = np.log(moment(increments, w, powers))
    cutoff = (np.log(RIVALS / powers) - n * logmom - powers * ROUNDING) / (1 + powers)
    fail = RIVALS * np.exp(-cutoff) + np.exp(n * logmom + powers * (cutoff + ROUNDING))
    best = fail.argmin()
    x_support_failure = 2.0 ** (1 - n)
    x_wins = 1 - fail[best] - x_support_failure
    bad_sign = 0.0
    for x in (-1, 1):
        part = X == x
        affinity = np.mean(np.sqrt(T[part] * M[part]) + np.sqrt((1 - T[part]) * (1 - M[part])))
        bad_sign += np.exp(ROUNDING / 2) * ((1 + affinity) / 2) ** n
    return x_wins, x_wins - bad_sign, cutoff[best], powers[best]


def confirmation(n):
    """Conservative pathwise crossing lower bound under the true subgroup law."""
    records = []
    powers = np.arange(1, 4001) / 1000
    for low, high in product(GRID[GRID < 0], GRID[GRID > 0]):
        predicted = expit(logit(M) + np.where(X < 0, low, high))
        increments, w = increment_distribution(T, predicted, M)
        mgf = moment(increments, w, powers)
        # Bound an early lower crossing using the supermartingale exp(-sG).
        safe = powers[mgf < 1 - 2e-13]
        assert len(safe)
        lower = np.exp(-safe[-1] * BARRIER)
        timeout = np.exp(np.min(powers * BARRIER + n * np.log(mgf)))
        lower_bound = max(0.0, 1 - lower - timeout)
        records.append((lower_bound, low, high, 64 * (w @ increments)))
    return records


def known(seed, start):
    return sum(
        sha256(f"R21-A|{seed}|{t}|{h}".encode()).digest()[0] >= 64
        for t in range(start, start + 4)
        for h in range(64)
    )


def false_branch():
    # Positive-probability finite history/plausible confirmation on the stationary registered law.
    m = M[(H == 1) & (V == -1)][0]
    counts = np.array([6, 17])
    n = 24

    def losses(k, size):
        ps = expit(logit(m) + GRID[:, None])
        return -k * np.log(ps) - (size - k) * np.log1p(-ps)

    children = GRID[losses(counts, n).argmin(axis=0)]
    parent = GRID[losses(counts.sum(), 2 * n).argmin()]
    np.testing.assert_array_equal(children, [-1, 1])
    assert parent == 0
    issued = expit(logit(m) + children)
    gain = sum(counts * np.log(issued / m) + (n - counts) * np.log((1 - issued) / (1 - m)))
    expected = 64 * np.mean(m * np.log(issued / m) + (1 - m) * np.log((1 - issued) / (1 - m)))
    assert gain > BARRIER and expected < 0
    print(
        "Stationary, one prospective block: 4-history gain, fresh gain, true nats saved/64",
        4 * gain,
        gain,
        expected,
    )


if __name__ == "__main__":
    n = 192
    a, b, c, s = nomination(n)
    passes = confirmation(n)
    print(
        "At 192 known A labels: P(X chosen) lower, P(both signs correct and X) lower, cutoff, Chernoff s",
        a,
        b,
        c,
        s,
    )
    print("Weakest certified H4 pass, its two offsets and true gain/64", min(passes))
    print("Worst signed population gain/64", min(x[-1] for x in passes))
    assert a > 0.697 and b > 0.554 and min(x[-1] for x in passes) > 0
    # A fixed zero root is freed after the release of origin 59.
    for delay in (1, 2):
        certificates = []
        for seed in range(92100, 92124):
            hist, fresh = known(seed, 56), known(seed, 59 + delay)
            pass_bound = min(q[0] for q in confirmation(fresh))
            win, sign, *_ = nomination(hist)
            certificates.append([hist, fresh, win, sign, pass_bound, sign * pass_bound])
        print(
            "Delay, history and future known rows; bounds on X, signed X, H4 given signed X, joint success",
            delay,
        )
        print("min/max across 24 fixed hash designs")
        print(np.min(certificates, axis=0))
        print(np.max(certificates, axis=0))
    false_branch()
