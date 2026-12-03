"""Rebuild SHIFT_EN.md from prefix Bernoulli counts, without importing model code.

Run from the project root using .venv/bin/python -B followed by this file.
Prefix index k includes the first k observations. A crossing at k changes the
forecast at k+1. Ratios of prefix marginal likelihoods score whole segments
of sequential Bayesian predictions, including continued learning after warm-up.
"""

import json
import math
import random

import numpy as np


WARM = 256
SCORED = 2400
ALTERNATIVE = np.arange(-2.0, 3.0)
COMMON = np.linspace(-2.0, 2.0, 33)


def log_likelihood(trials, successes, offsets):
    return successes[:, None] * offsets - trials[:, None] * np.logaddexp(0, offsets)


def log_marginal(trials, successes):
    members = log_likelihood(trials, successes, ALTERNATIVE)
    return np.logaddexp.reduce(members, axis=1) - math.log(len(ALTERNATIVE))


def prefix_counts(flags):
    return np.r_[0, np.cumsum(flags)]


def reconstruct(seed, change):
    rng = random.Random(seed)
    high = 1 / (1 + math.exp(-1))
    n = WARM + SCORED
    bits = np.empty(n, dtype=int)
    outcomes = np.empty(n, dtype=int)
    for i in range(n):
        bits[i] = rng.getrandbits(1)
        probability = (high if bits[i] else 1 - high) if change and i >= WARM else 0.5
        outcomes[i] = rng.random() < probability

    trials = np.arange(n + 1)
    successes = prefix_counts(outcomes)
    right = prefix_counts(bits)
    right_successes = prefix_counts(bits * outcomes)
    joint = log_marginal(right, right_successes) + log_marginal(
        trials - right, successes - right_successes
    )
    common = log_marginal(trials, successes)
    null_upper = log_likelihood(trials, successes, COMMON).max(axis=1) + trials / 2048
    allowed = (right >= 16) & (trials - right >= 16)
    crossings = np.flatnonzero(allowed & (joint - null_upper >= math.log(40)))
    split = int(crossings[0]) if crossings.size else None

    if split is not None and split <= WARM:
        frozen_loss = growing_loss = joint[WARM] - joint[n]
    else:
        frozen_loss = common[WARM] - common[n]
        growing_loss = frozen_loss
        if split is not None:
            growing_loss = common[WARM] - common[split] + joint[split] - joint[n]
    return split, growing_loss / SCORED, frozen_loss / SCORED


def summarize(change):
    runs = [reconstruct(seed, change) for seed in range(49900, 49940)]
    delays = [s - WARM for s, _, _ in runs if s is not None and s > WARM]
    growing, frozen = np.array([r[1:] for r in runs]).T
    differences = growing - frozen
    mean = differences.mean()
    radius = 1.96 * differences.std(ddof=1) / math.sqrt(len(runs))
    return {
        "seeds": len(runs),
        "warm_splits": sum(s is not None and s <= WARM for s, _, _ in runs),
        "postwarm_splits": len(delays),
        "delay_min_median_max": [min(delays), float(np.median(delays)), max(delays)]
        if delays else None,
        "growing_loss": float(growing.mean()),
        "frozen_loss": float(frozen.mean()),
        "paired_difference": float(mean),
        "seed_normal_95_interval": [float(mean - radius), float(mean + radius)],
    }


if __name__ == "__main__":
    change = summarize(True)
    control = summarize(False)
    assert change["warm_splits"] == control["warm_splits"] == 0
    assert change["postwarm_splits"] == 40 and control["postwarm_splits"] == 0
    assert change["delay_min_median_max"] == [82, 292, 587]
    assert round(change["paired_difference"], 5) == -0.09528
    assert control["paired_difference"] == 0
    print(json.dumps({"change": change, "no_change": control}, indent=2))
