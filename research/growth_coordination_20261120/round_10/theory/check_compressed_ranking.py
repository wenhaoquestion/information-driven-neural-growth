"""Finite-sample full-dictionary ranking for one preselected route-zero edge."""

from itertools import combinations, product
import math
import random

import numpy as np


WIDTH = 12
RHO = -math.expm1(-math.log(2) / 256)
ALPHA = 1 - RHO
QUIET = 2048
HORIZONS = (256, 512, 1024)
MARGIN = 1e-10
PLANTED = (1, 2)


def row_laws():
    """List each label, baseline and sign cell with both chronological laws."""
    rng = random.Random(910271)
    sketch = np.array([[2 * rng.getrandbits(1) - 1 for _ in range(4)] for _ in range(WIDTH)])
    signs = np.array(list(product((-1, 1), repeat=WIDTH)))
    pairs = list(combinations(range(WIDTH), 2))
    i, j = np.array(pairs).T
    gram = sketch @ sketch.T
    z_gram = signs @ gram
    decoded = (signs[:, i] * z_gram[:, j] + signs[:, j] * z_gram[:, i] - 2 * gram[i, j]) / 8

    eta = np.array([base + .65 * signs[:, 0] for base in (-.4, .4)])
    parity = signs[:, PLANTED[0]] * signs[:, PLANTED[1]]
    p = 1 / (1 + np.exp(-eta))
    q = 1 / (1 + np.exp(-eta - 1.8 * parity))
    residuals = np.array([-p, 1 - p])
    # Order is label, baseline, sign row. Each baseline/sign cell has mass 1/8192.
    masses = [np.array([1 - prob, prob]).ravel() / p.size for prob in (p, q)]
    assert p.size == 8192
    return pairs, decoded, residuals, masses


def compare_signed_pair(gap, masses, ages):
    """Aggregate identical scalar observations, then multiply independent row MGFs."""
    values, inverse = np.unique(gap.ravel(), return_inverse=True)
    laws = [np.bincount(inverse, weights=mass, minlength=len(values)) for mass in masses]
    means = [float(law @ values) for law in laws]
    variances = [float(law @ ((values - mean) ** 2)) for law, mean in zip(laws, means)]
    assert all(abs(law.sum() - 1) < 1e-12 for law in laws)
    assert abs(means[0]) < 1e-13 and means[1] > 0
    for weights in ages:
        mean = sum(w.sum() * m for w, m in zip(weights, means))
        variance = sum((w @ w) * v for w, v in zip(weights, variances))
        tilt = mean / variance
        log_bound = tilt * MARGIN / RHO
        for w, law in zip(weights, laws):
            # log(1 + E[expm1(-tilt * w * D)]) is stable for small lag weights.
            log_bound += np.log1p(np.expm1(-tilt * w[:, None] * values) @ law).sum()
        yield math.exp(log_bound), mean / math.sqrt(variance)


def main():
    pairs, decoded, residuals, masses = row_laws()
    true = pairs.index(PLANTED)
    ages = [(ALPHA ** np.arange(n, n + QUIET), ALPHA ** np.arange(n)) for n in HORIZONS]
    results = [[] for _ in HORIZONS]
    for k, pair in enumerate(pairs):
        if pair == PLANTED:
            continue
        for direction in (-1, 1):
            gap = residuals * (decoded[:, true] + direction * decoded[:, k])
            for group, result in zip(results, compare_signed_pair(gap, masses, ages)):
                group.append(result)
    print("Changed rows | failure union bound | minimum signed mean/SD")
    for n, group, upper in zip(HORIZONS, results, (.004992, 1.330e-7, 8.91e-12)):
        assert len(group) == 130
        union = math.fsum(risk for risk, _ in group)
        lowest = min(snr for _, snr in group)
        assert union < upper
        print(f"{n:12} | {union:.11g} | {lowest:.6f}")


if __name__ == "__main__":
    main()
