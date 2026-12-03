"""Enumerate one 64-row fresh terminal test with the true warm logit held fixed."""
from itertools import product
import math

import numpy as np


H = np.array([-1.05, -.25, .25, 1.05])
OFFSETS = np.arange(-2., 3.)
# The second number is the magnitude of an independent disjoint nuisance edge.
LAWS = {"strong AB": (1.8, 0.), "weak AB": (.75, 0.),
        "two-edge AB": (1.2, 1.2), "two-edge CD": (-1.2, 1.2),
        "quiet": (0., 0.)}


def sigmoid(x):
    return 1. / (1. + np.exp(-x))


def binomial(n, p):
    return np.array([math.comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)])


def enumerate_counts(n):
    """Condition on four h counts. Given these, only the total matches matter."""
    costs = np.logaddexp(0., H[:, None]+OFFSETS) - np.logaddexp(0., H[:, None])
    # n <= 64 keeps these exponents strictly within the binary64 range.
    evidence_terms = np.exp(OFFSETS[:, None] * np.arange(n+1))
    fair = [binomial(t, .5) for t in range(n+1)]
    tables = {}
    for name, (g, nuisance) in LAWS.items():
        probs = .5 * (sigmoid(H+g+nuisance) + sigmoid(H+g-nuisance))
        tables[name] = [[binomial(t, p) for t in range(n+1)] for p in probs]
    power = {name: 0. for name in LAWS}
    nearest = math.inf
    total_mass = 0.
    partitions = 0

    for left_count in range(n+1):
        right_count = n-left_count
        left = np.arange(left_count+1)
        right = np.arange(right_count+1)
        left_costs = np.outer(left, costs[0]) + np.outer(left_count-left, costs[1])
        right_costs = np.outer(right, costs[2]) + np.outer(right_count-right, costs[3])
        penalties = left_costs[:, None, :] + right_costs[None, :, :]
        evidence = (np.exp(-penalties) @ evidence_terms) / len(OFFSETS)
        passed = evidence >= 10.
        nearest = min(nearest, np.min(np.abs(np.log(evidence)-math.log(10))))

        # Which half contains a row and which of its two h values occurs are fair.
        masses = fair[n][left_count] * np.outer(fair[left_count], fair[right_count])
        total_mass += masses.sum()
        partitions += masses.size
        weighted_pass = masses[:, :, None] * passed
        for name, bins in tables.items():
            left_pmfs = [np.convolve(bins[0][i], bins[1][left_count-i]) for i in left]
            right_pmfs = [np.convolve(bins[2][j], bins[3][right_count-j]) for j in right]
            assert np.allclose(np.sum(left_pmfs, axis=1), 1., rtol=0., atol=1e-14)
            assert np.allclose(np.sum(right_pmfs, axis=1), 1., rtol=0., atol=1e-14)
            for i, left_pmf in enumerate(left_pmfs):
                for j, right_pmf in enumerate(right_pmfs):
                    power[name] += np.convolve(left_pmf, right_pmf) @ weighted_pass[i, j]

    assert partitions == math.comb(n+3, 3) and abs(total_mass-1.) < 1e-14
    assert nearest > 1e-11 and abs(power["two-edge AB"]-power["two-edge CD"]) < 1e-13
    return power, partitions, nearest


def enumerate_sequences(n):
    """Small independent check with original logits, features and labels on ordered rows."""
    states = list(product((-.4, .4), (-1, 1), (-1, 1), (0, 1)))
    lrs = []
    masses = {name: [] for name in LAWS}
    for base, anchor, u, y in states:
        eta = base + .65*anchor
        sign = 2*y-1
        lrs.append(sigmoid(sign*(eta+OFFSETS*u))/sigmoid(sign*eta))
        for name, (g, nuisance) in LAWS.items():
            # Average over the unobserved independent sign; labels are scored jointly.
            label_mass = .5*(sigmoid(sign*(eta+g*u+nuisance))
                             + sigmoid(sign*(eta+g*u-nuisance)))
            masses[name].append(label_mass/8)
    paths = np.array(list(product(range(len(states)), repeat=n)))
    passed = np.array(lrs)[paths].prod(axis=1).mean(axis=1) >= 10.
    assert 0 < passed.sum() < len(paths)
    power = {}
    for name, row_mass in masses.items():
        law_mass = np.array(row_mass)[paths].prod(axis=1)
        assert abs(law_mass.sum()-1.) < 1e-14
        power[name] = law_mass[passed].sum()
    return power, len(paths)


if __name__ == "__main__":
    small, _, _ = enumerate_counts(4)
    direct, paths = enumerate_sequences(4)
    discrepancy = max(abs(direct[name]-small[name]) for name in LAWS)
    assert discrepancy < 1e-14
    power, partitions, nearest = enumerate_counts(64)
    print(f"4-row check: {paths:,} ordered paths; maximum error {discrepancy:.3g}")
    print(f"64-row check: {partitions:,} count vectors; closest log threshold gap {nearest:.8g}")
    for name, p in power.items():
        print(f"{name:15s} {p:.12f}")
