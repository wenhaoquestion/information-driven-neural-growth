"""Exact finite-epoch binomial-walk bounds at the eventual-growth boundary.

Calculate a sufficient crossing event for the implemented root score. This is
a lower bound on the test's power. The calculation integrates over all paths
of the match count up to its first passage, without sampling rare successes.
"""
import math

import numpy as np


def bernoulli_step(mass, p):
    new = np.zeros(len(mass) + 1)
    new[:-1] += mass * (1 - p)
    new[1:] += mass * p
    return new


def evaluate(epoch):
    c = 1 / 2048
    a = 0.5 + math.log(math.cosh(0.5)) + c
    critical = math.expm1(a / 2) / math.expm1(0.5)
    theta = 0.5
    tilted = critical * math.exp(theta * (1 - a))
    assert abs(tilted + (1 - critical) * math.exp(-theta * a) - 1) < 1e-14
    n_max = math.ceil(128 * (1 + math.log(epoch)))
    threshold = math.log(40) + math.log(epoch) + math.log(epoch + 1)
    witness_level = threshold + 2 * math.log(5)
    fine_margin = math.log(math.cosh(0.125 / 2)) / 0.125
    survival = tilted_survival = fair = np.ones(1)
    certified = walk_hit = tilted_hit = round_trip = 0.0
    for n in range(1, n_max + 1):
        survival = bernoulli_step(survival, critical)
        tilted_survival = bernoulli_step(tilted_survival, tilted)
        fair = bernoulli_step(fair, 0.5)
        k = math.ceil(witness_level + a * n)
        if k > n:
            continue
        # Each surviving path can first cross on this step at precisely k.
        hit = survival[k]
        tilt_hit = tilted_survival[k]
        survival[k] = tilted_survival[k] = 0.0
        walk_hit += hit
        tilted_hit += tilt_hit
        round_trip += tilt_hit * math.exp(-theta * (k - a * n))
        # Conditional on the entire match path, B and Y are individually fair.
        # Intersect the fine-null center band with both side-count conditions.
        lo = math.ceil(n * (0.5 - fine_margin))
        hi = math.floor(n * (0.5 + fine_margin))
        null_zero = fair[lo:hi + 1].sum()
        poor_side = min(1.0, 2 * fair[:16].sum())
        certified += hit * max(0, null_zero - poor_side)
    assert abs(round_trip / walk_hit - 1) < 1e-10
    return n_max, critical, float(certified), tilted_hit


if __name__ == "__main__":
    print("epoch   length   P(cross) lower bound   epoch x bound   tilted walk P(hit)")
    for epoch in (100, 10**4, 10**8, 10**16, 10**32):
        n, p, bound, hit = evaluate(epoch)
        print(f"{epoch:.0e}   {n:5}   {bound:.9g}   {epoch * bound:.9f}   {hit:.9f}")
