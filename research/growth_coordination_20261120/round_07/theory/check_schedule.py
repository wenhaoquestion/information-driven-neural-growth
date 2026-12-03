"""Exact schedule and hidden-pulse checks. Standard library only; prints JSON."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
import math


def blocks(J, B, horizon, square):
    r = 0
    while True:
        start = 1 + J * B * (r * r if square else r)
        if start > horizon:
            return
        for j in range(J):
            first = start + j * B
            if first <= horizon:
                yield j, first, min(first + B - 1, horizon)
        r += 1


def next_close(t, j, J, B, square):
    c = J * B
    lag = max(0, t - 1 - j * B)
    r = (lag + c - 1) // c
    if square and r:
        r = 1 + math.isqrt(r - 1)
    return c * (r * r if square else r) + (j + 1) * B


def tiny_schedule(square):
    J, B, T = 3, 2, 37
    # At each completed nonresident window either accept or reject; state
    # multiplicities retain all possible trajectories, without large path lists.
    paths = Counter({(j, 0): 1 for j in range(J)})
    for candidate, first, final in blocks(J, B, T, square):
        updated = Counter()
        length = final - first + 1
        for (resident, work), multiplicity in paths.items():
            if candidate == resident:
                updated[resident, work] += multiplicity
            else:
                updated[resident, work + length] += multiplicity
                if length == B:
                    updated[candidate, work + length] += multiplicity
        paths = updated
    hist = Counter()
    for (_, work), multiplicity in paths.items():
        hist[work] += multiplicity
    # Flat calendar scan independent of the closed-form first opportunity.
    calendar = list(blocks(J, B, 3 * T, square))
    for t, j in product(range(1, T + 1), range(J)):
        close = next(e for k, s, e in calendar if s >= t and k == j)
        assert close == next_close(t, j, J, B, square)
        if square:
            assert close - t + 1 <= 2 * math.sqrt(J * B * (t - 1)) + 2 * J * B
    return {"J": J, "B": B, "T": T, "K": 1, "smallest_work": min(hist),
            "largest_work": max(hist), "number_of_histories": sum(hist.values()),
            "work_histogram_counting_all_accept_reject_histories": dict(sorted(hist.items()))}


def official(square):
    J, B, T, K = 16, 64, 16384, 3
    complete = list(blocks(J, B, T, square))
    assert all(e - s + 1 == B for _, s, e in complete)
    work = sum(e - s + 1 for _, s, e in complete)
    stable = sum(e - s + 1 for j, s, e in complete if j >= K)
    onsets = [2701, 5438, 8175, 10912, 13649]
    stages = []
    for t, stop in zip(onsets, onsets[1:] + [T + 1]):
        delays = [next_close(t, j, J, B, square) - t + 1 for j in range(J)]
        stages.append({"first_signal_visit": t, "last_signal_visit": stop - 1,
                       "inclusive_full_window_delay_by_id": delays,
                       "IDs_completing_by_stage_end": sum(t + d - 1 < stop for d in delays)})
    return {"sweeps": len(complete) // J, "all_scheduled_visits": work,
            "charged_pairs_if_same_three_residents": stable, "recurrence_stages": stages}


def exact_pulses():
    # Both policies precommit one slot to a bit and use the same known weak
    # symmetric calibration. The square arm's ID 1 is initially uninformative.
    # The fixed comparator precommits ID 0 before the hidden ID is drawn.
    J, B, T = 3, 2, 24
    pulses = set(range(13, 18)) | set(range(20, 25))
    probed = {i for j, s, e in blocks(J, B, T, True) if j != 1 for i in range(s, e + 1)}
    assert pulses.isdisjoint(probed)
    p, q = Fraction(7, 8), Fraction(9, 16)
    assert B * -math.log(1 - q) < math.log(10)  # even a perfect challenger cannot pass
    # Enumerate every feature triple and label on each row. Convolve the
    # resulting alignment distributions exactly, integrating all 24-row paths.
    def row(hidden, signal):
        alignment, blind = Counter(), Counter()
        for features in product((0, 1), repeat=J):
            for y in (0, 1):
                outcome = (p if y == features[hidden] else 1 - p) if signal else Fraction(1, 2)
                weight = outcome / 2**J
                alignment[int(y == features[0])] += weight
                blind[features[1], y] += weight
        assert all(blind[key] == Fraction(1, 4) for key in product((0, 1), repeat=2))
        return alignment

    distribution = Counter()
    for hidden in (0, 2):
        d = {0: Fraction(1)}
        marginals = {s: row(hidden, s) for s in (False, True)}
        for t in range(1, T + 1):
            new = Counter()
            for k, weight in d.items():
                for a, prob in marginals[t in pulses].items():
                    new[k + a] += weight * prob
            d = new
        for k, weight in d.items():
            distribution[k] += weight / 2
    assert sum(distribution.values()) == 1
    expected_k = sum(k * v for k, v in distribution.items())
    assert expected_k == T * Fraction(1, 2) + len(pulses) * (p - Fraction(1, 2)) / 2
    # Calibrated known symmetric law. q is fixed at commissioning; neither
    # predictor receives the hidden index or the on/off regime. No fitting costs.
    fixed = -math.fsum(float(mass) * (k * math.log(q) + (T - k) * math.log(1 - q))
                       for k, mass in distribution.items())
    baseline = T * math.log(2)
    square = -T / 2 * (math.log(q) + math.log(1 - q))
    assert fixed < baseline < square
    return {"J": J, "B": B, "T": T, "resident_slots_per_arm": 1,
            "hidden_ID_prior": {"0": 0.5, "2": 0.5}, "pulses": [[13, 17], [20, 24]],
            "pulse_agreement_with_hidden_bit": float(p), "fixed_q_for_its_resident_bit": float(q),
            "expected_matches_with_fixed_bit": str(expected_k),
            "blind_information_lower_bound": baseline, "precommitted_fixed_loss": fixed,
            "lower_bound_minus_fixed": baseline - fixed, "square_same_calibration_loss": square,
            "square_minus_fixed": square - fixed, "search_arm_scored_resident_evaluations": T,
            "search_arm_shadow_pairs": len(probed), "fixed_arm_scored_resident_evaluations": T,
            "fixed_arm_shadow_pairs": 0}


if __name__ == "__main__":
    out = {"official": {k: official(v) for k, v in (("dense", False), ("square", True))},
           "exhaustive_small": {k: tiny_schedule(v) for k, v in (("dense", False), ("square", True))},
           "hidden_recurrent_pulses": exact_pulses()}
    print(json.dumps(out, indent=2, allow_nan=False))
