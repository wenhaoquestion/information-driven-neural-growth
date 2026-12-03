"""An exactly calibrated valuation bin can rank two protected issues either way."""

import json
import math

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

MULT = np.array([1, 63])
K = 6
EPS = math.log1p(0.05)
G = np.array([0.6, 0.6])
Q = expit(logit(G) - [1.5, 0.125])
D = np.log((1 - Q) / (1 - G))


def score(r, p):
    return -r * np.log(p) - (1 - r) * np.log1p(-p)


def probability(c):
    return -np.expm1(np.log1p(-Q) - c)


def optimum(r):
    # Sixty-three identical weak rows force their common cost t <= EPS.
    # A clipped single-row minimizer then solves the remaining strong-row problem.
    target = np.clip(np.log((1 - Q) / (1 - r)), 0, D)

    def clipped(t):
        return np.array([min(target[0], K * EPS - (K - 1) * t), t])

    high = min(EPS, D[1])
    kink = np.clip((K * EPS - target[0]) / (K - 1), 0, high)

    def risk(t):
        return MULT @ score(r, probability(clipped(t)))

    candidate = [0.0, high, kink, min(high, target[1])]
    for lo, hi in [(0.0, kink), (kink, high)]:
        if hi > lo:
            mid = (lo + hi) / 2
            slope = -(K - 1) if K * EPS - (K - 1) * mid < target[0] else 0

            def derivative(t):
                p = probability(clipped(t))
                gradients = (p - r) / p
                return slope * gradients[0] + MULT[1] * gradients[1]

            if derivative(lo) < 0 < derivative(hi):
                candidate.append(brentq(derivative, lo, hi, xtol=1e-16))
    c = clipped(min(candidate, key=risk))
    assert np.max(c - D) <= 1e-15 and c.min() >= -1e-15
    assert max(K * c[1], c[0] + (K - 1) * c[1]) <= K * EPS + 1e-15
    return probability(c)


def main():
    def common_cost(u):
        c = np.log1p(-Q) - np.log1p(-(Q + u * (G - Q)))
        return max(K * c[1], c[0] + (K - 1) * c[1])

    casewise = probability(np.minimum(EPS, D))
    u = brentq(lambda u: common_cost(u) - K * EPS, 0, 1, xtol=1e-15)
    common = Q + u * (G - Q)
    assert MULT @ score(G, common) < MULT @ score(G, casewise)
    served = optimum(G)
    coefficient = logit(served) - logit(common)
    h = score(G, common) - score(G, served)
    gain = MULT @ h
    divergence = MULT @ (score(served, common) - score(served, served))
    assert 0 < divergence <= gain and h[0] > 0 > h[1]
    exposure = MULT @ abs(coefficient)
    radius = gain / exposure
    assert radius < 0.4
    worst = G - radius * np.sign(coefficient)
    assert abs(MULT @ (score(worst, common) - score(worst, served))) < 1e-13

    casewise_delta = MULT @ (score(G, casewise) - score(G, served))
    assert casewise_delta > 0
    calibrated = {}
    curvature = np.minimum(Q * (1 - Q), G * (1 - G))
    for strong in [0.0, 0.01, 0.6, 0.99, 1.0]:
        r = np.array([strong, (MULT.sum() * 0.6 - strong) / MULT[1]])
        assert math.isclose(MULT @ r, MULT @ G, abs_tol=1e-13)
        actual = MULT @ (score(r, common) - score(r, served))
        assert abs(actual - (gain + MULT @ ((r - G) * coefficient))) < 2e-14
        row = {"strong_rate": strong, "weak_rate": r[1], "gain": actual}
        if 0 < strong < 1:
            oracle = optimum(r)
            regret = MULT @ (score(r, served) - score(r, oracle))
            quadratic = MULT @ ((r - G) ** 2 / (2 * curvature))
            linear = MULT @ (np.abs(r - G) * np.abs(logit(G) - logit(Q)))
            assert -1e-13 <= regret <= min(quadratic, linear) + 1e-13
            approximate_regret = MULT @ (score(r, casewise) - score(r, oracle))
            approximate_bound = (math.sqrt(casewise_delta) + math.sqrt(quadratic)) ** 2
            assert approximate_regret <= approximate_bound + 1e-13
            row.update(
                approximate_regret=approximate_regret,
                approximate_bound=approximate_bound,
                oracle_probabilities=oracle.tolist(),
                oracle_regret=regret,
                quadratic_bound=quadratic,
                range_bound=linear,
            )
        calibrated[str(strong)] = row
    assert calibrated["0.01"]["gain"] < 0 < calibrated["0.6"]["gain"]
    # Even under independent Bernoulli outcomes with truth g the gain can reverse.
    realized = {}
    for rare_label in [0, 1]:
        for weak_busy in range(64):
            observed = np.array([rare_label, weak_busy / 63])
            value = MULT @ (score(observed, common) - score(observed, served))
            identity = gain + MULT @ ((observed - G) * coefficient)
            assert abs(value - identity) < 3e-14
            realized[rare_label, weak_busy] = value
    assert min(realized.values()) < 0 < max(realized.values())
    print(
        json.dumps(
            {
                "q": Q.tolist(),
                "g": G.tolist(),
                "multiplicities": MULT.tolist(),
                "casewise": casewise.tolist(),
                "subset_common_menu": common.tolist(),
                "allocator": served.tolist(),
                "proxy_gain": gain,
                "kl_lower_bound": divergence,
                "gain_per_row_under_g": h.tolist(),
                "gain_if_only_weak_rows_measured": MULT[1] * h[1],
                "total_absolute_logit_exposure": exposure,
                "sharp_uniform_error_radius": radius,
                "calibrated_laws": calibrated,
                "realized_completion_interval": [
                    min(realized.values()),
                    max(realized.values()),
                ],
            },
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
