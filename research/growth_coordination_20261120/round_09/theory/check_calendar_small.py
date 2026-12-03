"""Audit the factorized null calendar by enumerating small resident masks."""

from collections import defaultdict
from math import comb, fsum, isclose

from check_calendar import calendar
from check_paths import B, factors, paths


def endpoint_law(early):
    if early:
        distinct = defaultdict(float)
        for age, _, count, outcome in paths():
            distinct[(age, outcome == "admit")] += count / 2**age
        return [(age, win, mass) for (age, win), mass in distinct.items()]
    admitted = sum(comb(B, k) for k in range(B+1) if factors(B, k)[1] >= 10) / 2**B
    return [(B, False, 1-admitted), (B, True, admitted)]


def mask_calendar(horizon, pair_count, early):
    """Forward probability recursion from slot starts, including partial final slots."""
    cap = min(4, pair_count)
    law = endpoint_law(early)
    assert isclose(fsum(p for _, _, p in law), 1.0, abs_tol=1e-14)
    names = ("chance_any", "chance_full", "mean_fills", "mean_starts",
             "mean_closed", "mean_terminal_reviews", "mean_abandons",
             "mean_stop_checks", "mean_shadow_rows", "mean_five_component_updates",
             "mean_served_pair_rows", "chance_shadow_prepared")
    stats = dict.fromkeys(names, 0.0)
    ends = []

    def finish(weight, mask, shadow_next):
        occupancy = mask.bit_count()
        ends.append(weight)
        stats["chance_any"] += weight * (occupancy > 0)
        stats["chance_full"] += weight * (occupancy == cap)
        stats["mean_fills"] += weight * occupancy
        stats["chance_shadow_prepared"] += weight * shadow_next

    arrivals = [defaultdict(float) for _ in range(horizon+1)]
    arrivals[0][(0, 0)] = 1.
    for elapsed, states in enumerate(arrivals):
        remaining = horizon - elapsed
        for (slot, mask), mass in states.items():
            occupied = mask.bit_count()
            skip = bool(mask & (1 << slot))
            if remaining == 0 or occupied == cap:
                stats["mean_served_pair_rows"] += mass * occupied * remaining
                finish(mass, mask, occupied < cap and not skip)
                continue
            following = (slot+1) % pair_count
            if skip:
                length = min(B, remaining)
                stats["mean_served_pair_rows"] += mass * occupied * length
                if length == B:
                    arrivals[elapsed+B][(following, mask)] += mass
                else:
                    finish(mass, mask, False)
                continue
            stats["mean_starts"] += mass
            for age, win, probability in law:
                w = mass * probability
                length = min(age, remaining)
                stats["mean_served_pair_rows"] += w * occupied * length
                stats["mean_shadow_rows"] += w * length
                if early:
                    stats["mean_stop_checks"] += w * max(0, min(length, 63)-7)
                if age > remaining:
                    finish(w, mask, True)
                    continue
                stats["mean_closed"] += w
                stats["mean_terminal_reviews"] += w * (age == B)
                stats["mean_abandons"] += w * (age < B)
                updated = mask | (1 << slot) if win else mask
                arrivals[elapsed+age][(following, updated)] += w
    assert abs(fsum(ends)-1) < 1e-12
    stats["mean_five_component_updates"] = 5*stats["mean_shadow_rows"]
    return stats


if __name__ == "__main__":
    cases = 0
    largest = (0., "")
    for pair_count in (1, 3, 4, 5):
        for horizon in (1, 7, 8, 17, 18, 63, 64, 65, 127, 128, 193, 301):
            for early in (False, True):
                expected = mask_calendar(horizon, pair_count, early)
                target = calendar(horizon, pair_count, early)
                assert expected.keys() == target.keys()
                for key, value in expected.items():
                    error = abs(target[key] - value)
                    detail = f"{key}, J={pair_count}, T={horizon}, early={early}"
                    assert isclose(target[key], value, rel_tol=2e-12, abs_tol=2e-14), (
                        detail, value, target[key], error
                    )
                    largest = max(largest, (error, detail))
                cases += 1
                if pair_count == 4 and horizon == 301:
                    print(f"early={early} E[fills]={target['mean_fills']:.12g} "
                          f"P[full]={target['chance_full']:.12g} "
                          f"E[shadow rows]={target['mean_shadow_rows']:.12g}")
    print(f"{cases} calendars x {len(expected)} fields matched, largest absolute difference {largest}")
