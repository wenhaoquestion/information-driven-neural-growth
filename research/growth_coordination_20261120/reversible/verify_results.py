"""Audit the seeded one-bit study with batch counts, independent of live model code.

Run this file with the project .venv/bin/python -B. A prefix likelihood is a
joint probability through its final observation. Subtracting its log value at
the start and end of an interval gives that arm's prequential log loss.
"""

import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np


HERE = Path(__file__).resolve().parent
WARM, PULSE, SCORED = 256, 512, 2400
SEEDS = range(53200, 53240)
ARMS = ("hard", "frozen", "reversible")
CONTRASTS = ((0, 1), (2, 0), (2, 1))
PERIODS = {
    "first_512": (WARM, WARM + PULSE),
    "remaining_1888": (WARM + PULSE, WARM + SCORED),
    "all": (WARM, WARM + SCORED),
}


def batch_evidence(trials, successes, offsets):
    return successes[:, None] * offsets - trials[:, None] * np.logaddexp(0, offsets)


def marginal(trials, successes):
    grid = np.arange(-2., 3.)
    return np.logaddexp.reduce(batch_evidence(trials, successes, grid), axis=1) - math.log(5)


def accumulated(values):
    return np.r_[0, np.cumsum(values)]


def reconstruct(seed, condition):
    n = WARM + SCORED
    stream = random.Random(seed)
    bits = np.empty(n, dtype=int)
    labels = np.empty(n, dtype=int)
    plus = 1 / (1 + math.exp(-1))
    for row in range(n):
        bits[row] = stream.getrandbits(1)
        probability = .5
        if row >= WARM and (condition == "lasting" or
                            (condition == "transient" and row < WARM + PULSE)):
            probability = plus if bits[row] else 1 - plus
        labels[row] = stream.random() < probability

    trials, successes = np.arange(n + 1), accumulated(labels)
    right, right_ones = accumulated(bits), accumulated(bits * labels)
    root = marginal(trials, successes)
    branches = marginal(right, right_ones) + marginal(trials - right, successes - right_ones)
    null = batch_evidence(trials, successes, np.linspace(-2., 2., 33)).max(axis=1) + trials / 2048
    eligible = (right >= 16) & (trials - right >= 16)
    crossings = np.flatnonzero(eligible & (branches - null >= math.log(40)))
    split = int(crossings[0]) if len(crossings) else None

    hard, mixture = root.copy(), root.copy()
    if split is not None:
        # The branch is a fresh choice after the split-row label, even though
        # its internal offset histories include that label and earlier ones.
        hard[split:] = root[split] + (branches[split:] - branches[split])
        mixture[split:] = np.logaddexp(root[split:], hard[split:]) - math.log(2)
    frozen = hard if split is not None and split <= WARM else root
    return split, np.stack([hard, frozen, mixture]), hard - root


def require_close(actual, expected, tolerance, label):
    difference = np.max(np.abs(np.asarray(actual) - np.asarray(expected)))
    if not (difference <= tolerance):
        raise AssertionError(f"{label} discrepancy {difference:g} exceeds {tolerance:g}")
    return float(difference)


def postwarm_losses(seed, condition):
    """Return (absolute 1-based split row or None, cumulative loss by arm).

    Each dict value is a NumPy array indexed by scored visit 0 through 2400.
    Index 0 is zero. Both the split row and its label precede the first
    child forecast, even for a split exactly at the scoring boundary.
    """
    split, logs, _ = reconstruct(seed, condition)
    return split, {arm: path[WARM] - path[WARM:] for arm, path in zip(ARMS, logs)}


def main():
    saved = HERE / "results.json"
    reported = json.loads(saved.read_text())
    receipt = {
        "results_sha256": hashlib.sha256(saved.read_bytes()).hexdigest(),
        "method": "Batch log marginal likelihoods from independently regenerated Bernoulli counts",
        "seeds_inclusive": [SEEDS[0], SEEDS[-1]],
        "checkpoints_scored_visits": [PULSE, SCORED],
        "conditions": {},
    }
    max_seed_error = max_summary_error = max_weight_error = 0.
    for condition in ("lasting", "transient", "control"):
        section = reported["conditions"][condition]
        values = {name: [] for name in PERIODS}
        promotions = 0
        for seed, row in zip(SEEDS, section["seeds"], strict=True):
            assert row["seed"] == seed
            split, logs, odds = reconstruct(seed, condition)
            assert row["hard_split_samples"] == ([] if split is None else [split])
            promotions += int(split is not None)
            for period, (start, end) in PERIODS.items():
                total = logs[:, start] - logs[:, end]
                recorded = [row["loss_sum"][period][arm] for arm in ARMS]
                error = require_close(total, recorded, 1e-8, f"{seed} {condition} {period} total")
                max_seed_error = max(max_seed_error, error)
                values[period].append(total / (end - start))
            for s in (PULSE, 1024, SCORED):
                weight = row["child_weight_after_update"][str(s)]
                if split is None or split > s + WARM:
                    assert weight is None
                else:
                    inferred = math.exp(-float(np.logaddexp(0, -odds[s + WARM])))
                    max_weight_error = max(max_weight_error,
                                           require_close(inferred, weight, 1e-9, "gate weight"))
            eligible = split is not None and split <= WARM + PULSE and odds[WARM + PULSE] > 0
            assert eligible == row["eligible_for_return_at_512"]
            later = np.flatnonzero(odds[(WARM + PULSE + 1):] <= 0) if eligible else []
            assert row["first_return_delay"] == (int(later[0] + 1) if len(later) else None)
        deltas = {}
        for period in PERIODS:
            reference = np.asarray(values[period])
            deltas[period] = {}
            summary = section["summary"]["loss"][period]
            for a, b in CONTRASTS:
                pair = f"{ARMS[a]}_minus_{ARMS[b]}"
                sample = reference[:, a] - reference[:, b]
                mean = float(sample.mean())
                radius = 1.96 * sample.std(ddof=1) / math.sqrt(len(sample))
                bound = summary["paired_differences"][pair]["nats_per_visit"]
                error = require_close([mean, mean - radius, mean + radius],
                                      [bound["mean"], *bound["normal_95_interval"]],
                                      1e-10, f"{condition} {period} {pair}")
                max_summary_error = max(max_summary_error, error)
                deltas[period][pair] = mean
        receipt["conditions"][condition] = {"promotions": promotions,
                                            "paired_mean_nats_per_visit": deltas}
    receipt.update(
        status="PASS", matched_streams=len(SEEDS) * 3,
        max_abs_seed_period_loss_error_nats=max_seed_error,
        max_abs_paired_summary_error_nats_per_visit=max_summary_error,
        max_abs_child_weight_error=max_weight_error,
    )
    out = HERE / "verification.json"
    out.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    print(f"{receipt['matched_streams']} streams passed; maximum loss error {max_seed_error:.4g} nats")


if __name__ == "__main__":
    main()
