"""Replay an informative, already calibrated root on stratified two-phase data."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "continuation_20261120/application/shared_offset"))
from branch import CalibratedGrowth


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def softplus(z):
    return math.log1p(math.exp(z))


def delay_ratio():
    # Z is equally likely to be -1 or +1. The post-change offset is signed 1.
    d = (sigmoid(0) + sigmoid(2)) / 2 - 0.5
    costs = []
    for g in (1, 2):
        cost = sum(softplus(z + g) - softplus(z) for z in (-1, 1)) / 2 - g / 2
        costs.append((cost + 1 / 2048) / g)
    first = min(costs)
    return first / (d - first)


def replay(warm):
    model = CalibratedGrowth(1)
    warm_gain = 0
    # Each consecutive group of four contains every (incoming logit, gate).
    # Within each stratum cumulative successes round the phase-specific target.
    for i in range(4 * warm):
        local = i if i < warm else i - warm
        z = (-1, 1)[local // 2 % 2]
        bit = local % 2
        visits = local // 4
        base = sigmoid(z)
        target = base if i < warm else sigmoid(z + (2 * bit - 1))
        y = math.floor((visits + 1) * target + 0.5) - math.floor(visits * target + 0.5)
        served, leaf = model.forecast(base, (bit,))
        if i < warm:
            warm_gain += math.log(2 * (served if y else 1 - served))
        model.update(base, (bit,), y, leaf)
        if model.events:
            assert i >= warm, "unexpected warm-up promotion"
            return i + 1 - warm, warm_gain / warm
    raise AssertionError("no promotion by the end of the replay")


if __name__ == "__main__":
    predicted = delay_ratio()
    print("W       predicted T/W   observed T   observed T/W   warm gain vs 0.5")
    for warm in (256, 4096, 16384):
        delay, gain = replay(warm)
        print(f"{warm:5}   {predicted:13.6f}   {delay:10}   {delay / warm:12.6f}   {gain:.6f}")
