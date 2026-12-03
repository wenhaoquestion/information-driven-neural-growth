"""Run the paired synthetic shift protocol in SHIFT_EN.md. Print JSON to stdout."""

import argparse
import copy
import json
import math
import random
import statistics

from branch import CalibratedGrowth


SEEDS = range(49900, 49940)
WARM = 256
SCORED = 2400
PLUS = 1 / (1 + math.exp(-1))
OFFSETS = (-2, -1, 0, 1, 2)


def retained_forecast(count, ones):
    """Rebuild a five-offset posterior directly from sufficient statistics."""
    log_weights = [
        ones * g - count * math.log((1 + math.exp(g)) / 2)
        for g in OFFSETS
    ]
    largest = max(log_weights)
    weights = [math.exp(w - largest) for w in log_weights]
    probs = [1 / (1 + math.exp(-g)) for g in OFFSETS]
    return sum(w * p for w, p in zip(weights, probs)) / sum(weights)


def aligned(tree):
    negative, _ = tree.forecast(0.5, (0,))
    positive, _ = tree.forecast(0.5, (1,))
    return (1 - negative + positive) / 2


def simulate(seed, change):
    generator = random.Random(seed)
    growing = CalibratedGrowth(1)
    frozen = None
    by_bit = [[0, 0], [0, 0]]
    delay = None
    immediate = None
    after_128 = None
    max_error = 0.0
    loss_growing = []
    loss_frozen = []

    for hour in range(1, WARM + SCORED + 1):
        if hour == WARM + 1:
            frozen = copy.deepcopy(growing)
            warm_width = len(frozen.events) + 1
            frozen.cap = warm_width
            warm_center_mass = None
            if warm_width == 1:
                w = frozen.nodes[0].weights
                warm_center_mass = math.exp(w[2] - max(w)) / sum(
                    math.exp(x - max(w)) for x in w
                )
        bit = generator.getrandbits(1)
        bits = (bit,)
        q = PLUS if bit else 1 - PLUS
        truth = q if change and hour > WARM else 0.5
        p, node = growing.forecast(0.5, bits)
        if frozen is not None:
            p_fixed, node_fixed = frozen.forecast(0.5, bits)
        y = int(generator.random() < truth)
        by_bit[bit][0] += 1
        by_bit[bit][1] += y
        if frozen is not None:
            loss_growing.append(-math.log(p if y else 1 - p))
            loss_frozen.append(-math.log(p_fixed if y else 1 - p_fixed))
            frozen.update(0.5, bits, y, node_fixed)
        old_width = len(growing.events) + 1
        growing.update(0.5, bits, y, node)
        if len(growing.events) + 1 > old_width:
            assert old_width == 1  # a repeated bit is constant below its split
            for side, (count, ones) in enumerate(by_bit):
                served, _ = growing.forecast(0.5, (side,))
                max_error = max(max_error, abs(served - retained_forecast(count, ones)))
            if hour > WARM:
                delay = hour - WARM
                immediate = aligned(growing)
        if delay is not None and hour == WARM + delay + 128:
            after_128 = aligned(growing)

    assert len(frozen.events) + 1 == warm_width
    assert len(growing.events) <= 1 and max_error < 1e-10
    # An unsplit frozen arm must have updated its calibration on every hour.
    if warm_width == 1:
        n = sum(row[0] for row in by_bit)
        k = sum(row[1] for row in by_bit)
        fixed_forecast, _ = frozen.forecast(0.5, (0,))
        assert abs(fixed_forecast - retained_forecast(n, k)) < 1e-10
    differences = [g - f for g, f in zip(loss_growing, loss_frozen)]
    return {
        "seed": seed,
        "warm_width": warm_width,
        "warm_center_posterior": warm_center_mass,
        "final_width": len(growing.events) + 1,
        "delay_after_change": delay,
        "growing_log_loss": statistics.mean(loss_growing),
        "frozen_log_loss": statistics.mean(loss_frozen),
        "difference": statistics.mean(differences),
        "difference_first_256": statistics.mean(differences[:256]),
        "difference_last_512": statistics.mean(differences[-512:]),
        "aligned_at_split": immediate,
        "aligned_128_later": after_128,
        "aligned_final": aligned(growing),
        "inheritance_max_error": max_error,
    }


def summarize(rows):
    def values(field):
        return [row[field] for row in rows if row[field] is not None]

    def mean(field):
        found = values(field)
        return statistics.mean(found) if found else None

    delays = values("delay_after_change")
    diff = mean("difference")
    half_width = 1.96 * statistics.stdev(values("difference")) / math.sqrt(len(rows))
    return {
        "seeds": len(rows),
        "warm_promotions": sum(row["warm_width"] - 1 for row in rows),
        "ever_promoted": sum(row["final_width"] - 1 for row in rows),
        "post_warm_promotions": len(delays),
        "mean_final_width": mean("final_width"),
        "delay_median_min_max": (
            [statistics.median(delays), min(delays), max(delays)] if delays else None
        ),
        "growing_log_loss": mean("growing_log_loss"),
        "frozen_log_loss": mean("frozen_log_loss"),
        "paired_difference": diff,
        "seed_normal_95_interval": [diff - half_width, diff + half_width],
        "paired_difference_first_256": mean("difference_first_256"),
        "paired_difference_last_512": mean("difference_last_512"),
        "warm_root_mass_on_zero_offset": mean("warm_center_posterior"),
        "mean_aligned_at_split": mean("aligned_at_split"),
        "mean_aligned_128_later": mean("aligned_128_later"),
        "mean_aligned_final": mean("aligned_final"),
        "inheritance_max_error": max(values("inheritance_max_error")),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-seed", action="store_true", help="include each paired result")
    args = parser.parse_args()
    entropy = -PLUS * math.log(PLUS) - (1 - PLUS) * math.log(1 - PLUS)
    result = {"oracle_gain_over_common": math.log(2) - entropy}
    for name, change in (("change", True), ("no_change", False)):
        rows = [simulate(seed, change) for seed in SEEDS]
        result[name] = summarize(rows)
        if args.per_seed:
            result[name]["rows"] = rows
    print(json.dumps(result, indent=2, allow_nan=False))
