"""Check first growth at one gate after a warm-up with constant success rate 0.5.

Run from the project root with
    .venv/bin/python research/growth_coordination_20261120/theory/check_delay.py
Prints reproducible JSON. The project implementation is used only in replay().
"""
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np


EXPERTS = np.arange(-2, 3)
COST = 1 / 2048
THRESHOLD = math.log(40)
SEEDS = range(116000, 116096)
CASES = [(0, 1), (256, 1), (2048, 1), (8192, 1),
         (256, 0.75), (8192, 0.75), (256, 2), (8192, 2)]


def score(n0, k0, n1, k1, base_logit=0):
    """Count-based absolute likelihood ratios against 0.5, for many prefixes."""
    total = n0 + n1
    k = k0 + k1
    centered = k - total / 2
    # Concavity puts a fine-grid maximizer at a neighbor of the clipped MLE.
    lower, upper = base_logit - 2, base_logit + 2
    fraction = np.clip(k / total, 1 / (1 + math.exp(-lower)), 1 / (1 + math.exp(-upper)))
    offset = np.log(fraction / (1 - fraction))
    lo = np.clip(lower + np.floor(8 * (offset - lower)) / 8, lower, upper)
    hi = np.minimum(lo + 1 / 8, upper)
    best_null = np.maximum(centered * lo - total * np.log(np.cosh(lo / 2)),
                           centered * hi - total * np.log(np.cosh(hi / 2)))
    alternative = 0
    logits = base_logit + EXPERTS
    for n_side, k_side in [(n0, k0), (n1, k1)]:
        ell = ((k_side - n_side / 2)[..., None] * logits
               - n_side[..., None] * np.log(np.cosh(logits / 2)))
        alternative += np.logaddexp.reduce(ell, axis=-1) - math.log(5)
    return alternative - best_null - total * COST


def drift_ratio(signal):
    delta = math.tanh(signal / 2) / 2
    ratios = []
    for g in (1, 2):
        debt = math.log(math.cosh(g / 2)) + COST
        if g * delta > debt:
            ratios.append((debt / (g * delta - debt), g))
    return min(ratios)


def population_crossing(warm, signal, horizon, base_logit=0):
    post = np.arange(1, horizon + 1)
    n_side = (post + warm) / 2
    k1 = warm / 4 + post / (2 * (1 + math.exp(-signal)))
    scores = score(n_side, n_side - k1, n_side, k1, base_logit)
    reaches = np.flatnonzero((n_side >= 16) & (scores >= THRESHOLD))
    return int(post[reaches[0]])


def first_crossing(bits, labels, base_logit=0):
    """Return triggering visit (one-based) and score, across both periods."""
    n1 = np.cumsum(bits)
    n0 = np.arange(1, len(bits) + 1) - n1
    k1 = np.cumsum(bits * labels)
    k0 = np.cumsum(labels) - k1
    scores = score(n0, k0, n1, k1, base_logit)
    reaches = np.flatnonzero((np.minimum(n0, n1) >= 16) & (scores >= THRESHOLD))
    if len(reaches):
        i = reaches[0]
        return int(i + 1), float(scores[i])
    return None, None


def replay(bits, labels, base_logit=0, warm=0):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                           / "continuation_20261120/application/shared_offset"))
    from branch import CalibratedGrowth

    model = CalibratedGrowth(1)
    base = 1 / (1 + math.exp(-base_logit))
    warm_gain = 0
    forecast_at_change = None
    for i, (bit, y) in enumerate(zip(bits, labels)):
        path = (int(bit),)
        served, leaf = model.forecast(base, path)
        if i < warm:
            warm_gain += math.log(served / base if y else (1 - served) / (1 - base))
        if i == warm:
            forecast_at_change = served
        model.update(base, path, int(y), leaf)
        if model.events:
            event = model.events[0]
            return event["sample"], event["log_evidence"], warm_gain, forecast_at_change
    return None, None, warm_gain, forecast_at_change


def summarize(warm, signal):
    ratio, g = drift_ratio(signal)
    horizon = math.ceil(4 * (ratio * warm + 256))
    predicted = population_crossing(warm, signal, horizon)
    after = 1 / (1 + math.exp(-signal))
    delays = []
    censored = warm_splits = 0
    replay_details = None
    for seed in SEEDS:
        # Explicit PCG64. Two independent substreams make b,y draws common across cases.
        bit_seed, outcome_seed = np.random.SeedSequence(seed).spawn(2)
        bit_rng = np.random.Generator(np.random.PCG64(bit_seed))
        y_rng = np.random.Generator(np.random.PCG64(outcome_seed))
        bits = bit_rng.random(warm + horizon) < 0.5
        p = np.where(bits, after, 1 - after)
        p[:warm] = 0.5
        labels = y_rng.random(len(bits)) < p
        t, evidence = first_crossing(bits, labels)
        if seed == SEEDS.start:
            t_code, evidence_code, _, _ = replay(bits, labels)
            assert t_code == t
            error = None if t is None else abs(evidence_code - evidence)
            assert error is None or error < 1e-7
            replay_details = {"seed": seed, "absolute_visit": t,
                              "score_disagreement": error}
        if t is None:
            censored += 1
        elif t <= warm:
            warm_splits += 1
        else:
            delays.append(t - warm)
    # Avoid presenting a complete-case median for censored data.
    assert censored == 0
    return {"warm": warm, "signal": signal, "limit_ratio": round(ratio, 8),
            "first_expert_magnitude": g, "expected_counts_crossing": predicted,
            "seeds": len(SEEDS), "warm_splits": warm_splits, "censored": censored,
            "post_horizon": horizon, "post_splits": len(delays),
            "median_delay": statistics.median(delays),
            "delay_quartiles": np.quantile(delays, [0.25, 0.75]).tolist(),
            "production_replay": replay_details}


def calibrated_track(warm):
    """Deterministic bounded-discrepancy path with a useful +1 warm calibration."""
    signal, base_logit = 1, -1
    horizon = 2 * warm + 256
    bits = np.arange(warm + horizon) % 2
    labels = np.empty_like(bits)
    labels[:warm] = (np.arange(warm) // 2) % 2
    for side in (0, 1):
        post = np.flatnonzero(bits[warm:] == side) + warm
        target = 1 / (1 + math.exp(-signal * (2 * side - 1)))
        successes = np.floor(0.5 + target * np.arange(len(post) + 1))
        labels[post] = np.diff(successes)
    t, evidence = first_crossing(bits, labels, base_logit)
    code_time, code_evidence, gain, forecast = replay(bits, labels, base_logit, warm)
    assert t == code_time and t > warm and abs(code_evidence - evidence) < 1e-7
    assert gain > 0 and abs(forecast - 0.5) < 1e-8
    return {"warm": warm, "base_logit": base_logit, "post_logit_magnitude": signal,
            "forecast_at_change": forecast, "warm_mean_gain_over_incoming": gain / warm,
            "expected_counts_crossing": population_crossing(warm, signal, horizon, base_logit),
            "production_delay": code_time - warm, "score_disagreement": abs(code_evidence - evidence)}


if __name__ == "__main__":
    result = {"iid": [summarize(*case) for case in CASES],
              "calibrated_tracks": [calibrated_track(warm) for warm in (256, 4096)]}
    print(json.dumps(result, indent=2, allow_nan=False))
