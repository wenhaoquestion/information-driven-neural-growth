"""Enumerate both misspecified-parent tests; no model or Monte Carlo sampling."""
import json
import math

import numpy as np

from check_paths import evaluate, paths


def sig(x):
    return 1 / (1 + math.exp(-x))


def probe(p, pos, neg):
    """p is served. pos, neg are true probabilities of Y=1 on the two signs."""
    B = 64
    ds = np.array([-2., -1., 1., 2.])
    plus = np.arange(B + 1)[:, None, None]
    s = np.arange(-B, B+1)[None, :, None]
    # Cell masses are path probabilities evaluated in floating-point arithmetic.
    # Index [n_positive, signed_success_sum+B] defines each merged prefix type.
    full = np.zeros((B+1, 2*B+1))
    full[0, B] = 1
    alive = full.copy()
    early_reject = 0.
    mean_visits = 0.
    mean_checks = 0.
    for t in range(1, B+1):
        mean_visits += alive.sum()
        if 8 <= t <= 63:
            mean_checks += alive.sum()
        def advance(state):
            nxt = state * (1-neg) / 2
            nxt[:, :-1] += state[:, 1:] * neg / 2
            nxt[1:] += state[:-1] * (1-pos) / 2
            nxt[1:, 1:] += state[:-1, :-1] * pos / 2
            return nxt
        full, alive = advance(full), advance(alive)
        ell = ds*s - plus*np.log1p(p*np.expm1(ds)) - (t-plus)*np.log1p(p*np.expm1(-ds))
        log4 = np.logaddexp.reduce(ell, axis=2) - math.log(4)
        if 8 <= t < B:
            reject = log4 <= -math.log(16)
            early_reject += alive[reject].sum()
            alive[reject] = 0.
    # At age 64, the endpoint test E5 >= 10 is equivalent to E4 >= 49/4.
    admit = log4 >= math.log(49/4)
    original = full[admit].sum()
    early = alive[admit].sum()
    assert abs(full.sum()-1) < 1e-12 and abs(alive.sum()+early_reject-1) < 1e-12
    false_rebound = original - early
    return {"served": p, "P_Y1_given_positive_product": pos, "P_Y1_given_negative_product": neg,
            "P_abandon": early_reject, "P_fixed_admit": original, "P_early_admit": early,
            "P_abandon_and_would_admit": false_rebound,
            "P_would_admit_given_abandon": false_rebound/early_reject if early_reject else None, "mean_visits": mean_visits,
            "mean_negative_checks": mean_checks}


if __name__ == "__main__":
    actual = probe(0.5, sig(7), sig(3))
    alignment = (sig(7) + 1 - sig(3))/2
    g = math.log(alignment / (1-alignment))
    signed = evaluate(g, paths(), False)
    assert abs(signed["P_abandon"] - actual["P_abandon"]) < 1e-12
    assert abs(signed["P_full_admission"] - actual["P_fixed_admit"]) < 1e-12
    actual.update(agreement_probability=alignment, fair_parent_equivalent_g=g)
    corrected = probe(sig(5), sig(7), sig(3))
    pos, neg = (sig(-15) + sig(5))/2, sig(-5)
    additive = probe((pos + neg)/2, pos, neg)
    assert abs(additive["P_fixed_admit"] - 0.979513) < 1e-6
    print(json.dumps({"omitted_intercept_true_interaction": actual, "restored_intercept": corrected,
                      "additive_marginal_parent": additive},
                     indent=2, allow_nan=False))
