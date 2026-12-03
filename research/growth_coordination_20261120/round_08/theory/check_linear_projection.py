"""Exact support enumeration of the hidden-pair population, with no simulation."""

from itertools import combinations, product
from math import cosh, exp, fsum, log, log1p, sinh, sqrt


def sigmoid(u):
    return 1 / (1 + exp(-u))


def entropy(p):
    return -p * log(p) - (1-p) * log1p(-p)


def mixture(v):
    return (sigmoid(v-1.8) + sigmoid(v+1.8)) / 2


def direct_support(gamma):
    # Relabel by symmetry so indices 0,1,2 are the known anchor and hidden pair.
    pairs = [ij for ij in combinations(range(12), 2) if ij != (1, 2)]
    gradient = [0.0] * (1 + 12 + len(pairs))
    risks = []
    oracle = []
    for z in product((-1, 1), repeat=12):
        features = (1, *z, *(z[i]*z[j] for i, j in pairs))
        for baseline in (-.4, .4):
            u = baseline + gamma*z[0]
            p = sigmoid(baseline + .65*z[0] + 1.8*z[1]*z[2])
            risks.append(log1p(exp(u)) - p*u)
            oracle.append(entropy(p))
            residual = sigmoid(u) - p
            for i, value in enumerate(features):
                gradient[i] += residual * value
    n = len(risks)
    error = max(abs(value) / n for value in gradient)
    assert error < 2e-14
    return fsum(risks)/n, fsum(oracle)/n, error


if __name__ == "__main__":
    d = mixture(1.05) + mixture(.25) - 1
    gamma = log((d*cosh(.4) + sqrt(1 + (d*sinh(.4))**2)) / (1-d))
    risk, oracle, error = direct_support(gamma)
    p_lo, p_hi = mixture(.25), mixture(1.05)
    logit_lo, logit_hi = [log(p) - log1p(-p) for p in (p_lo, p_hi)]
    anchor_free = (logit_hi + logit_lo) / 2
    baseline_free = (logit_hi - logit_lo) / .8
    affinity = []
    relaxed = []
    for base, warm in product((-.4, .4), (-1, 1)):
        v = base + .65*warm
        p, q = sigmoid(v-1.8), sigmoid(v+1.8)
        assert abs(sigmoid(baseline_free*base + anchor_free*warm) - mixture(v)) < 1e-14
        affinity.append((2 + sqrt(2 + 2*(sqrt(p*q) + sqrt((1-p)*(1-q))))) / 4)
        relaxed.append(entropy(mixture(v)))
    excess = risk - oracle
    rate = -2*log(fsum(affinity)/4)
    print(f"Fixed-offset anchor coefficient: {gamma:.12f}")
    print(f"Max absolute gradient, 78 fitted coordinates: {error:.3g}")
    print(f"Oracle, free-baseline, fixed-baseline risk: {oracle:.12f}, "
          f"{fsum(relaxed)/4:.12f}, {risk:.12f}")
    print(f"Free-baseline coefficient, anchor coefficient: {baseline_free:.12f}, {anchor_free:.12f}")
    print(f"Fixed-baseline excess: {excess:.12f}; 10240 rows: {10240*excess:.6f}")
    print(f"Warm-only four-pair expected excess floor: {10240*excess*(1-4/55):.6f}")
    print(f"Anytime rate: {rate:.12f}; 95% realized excess floor: {10240*rate-2*log(20):.6f}")
