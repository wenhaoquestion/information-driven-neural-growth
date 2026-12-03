"""Allocate one panel's binary log-loss allowance over rows under a proposed probability law."""
import math

import numpy as np


def row_charges(reference, forecast):
    delta = forecast - reference
    denominator = np.where(delta > 0, 1. - reference, reference)
    return -np.log1p(-np.abs(delta) / denominator)


def optimal_rows(reference, proposal, charge_limit):
    """Return candidate-optimal issued probabilities and the common derivative threshold."""
    r, p = np.asarray(reference, dtype=float), np.asarray(proposal, dtype=float)
    if r.shape != p.shape or r.ndim != 1 or not r.size:
        raise ValueError("Expected nonempty aligned probability vectors")
    if not (np.all((r > 0.) & (r < 1.)) and np.all((p > 0.) & (p < 1.))):
        raise ValueError("All probabilities must be interior")
    if not math.isfinite(charge_limit) or charge_limit < 0:
        raise ValueError("Expected a finite nonnegative charge allowance")
    if charge_limit >= math.fsum(row_charges(r, p)):
        return p.copy(), 0.
    positive = p >= r
    a = np.where(positive, r, 1.-r)
    b = np.where(positive, p, 1.-p)
    low, high = 0., float(np.max((b-a)/a))
    out = r.copy()
    if charge_limit == 0:
        return out, high
    for _ in range(64):
        theta = (low + high) / 2.
        if theta == low or theta == high:
            break
        # Compute directly on the original outcome axis, preserving reference and proposal bounds.
        new = np.where(positive, np.maximum(r, p/(1.+theta)), np.minimum(r, (p+theta)/(1.+theta)))
        new = np.clip(new, np.minimum(p, r), np.maximum(p, r))
        if math.fsum(row_charges(r, new)) <= charge_limit:
            high, out = theta, new
        else:
            low = theta
    return out, high
