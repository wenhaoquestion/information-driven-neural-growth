"""Possible first threshold crossings for a frozen insertion with any binary missing labels."""
import math
from fractions import Fraction


def _first_true(lo, hi, predicate):
    """First true integer in a monotone range, or hi + 1 when all are false."""
    stop = hi + 1
    while lo < stop:
        mid = (lo + stop) // 2
        if predicate(mid):
            stop = mid
        else:
            lo = mid + 1
    return lo


def reachable(blocks, step, horizon=8, threshold=math.log(10)):
    """Return achievable upper/lower first crossings and survival at each release."""
    if not (math.isfinite(step) and step > 0 and math.isfinite(threshold) and threshold > 0):
        raise ValueError("The lattice spacing and barrier must be finite and positive")
    if not isinstance(horizon, int) or horizon < 1:
        raise ValueError("The horizon must be a positive integer")
    offset = Fraction(0)
    exact_step = Fraction(step)
    boundary = Fraction(threshold)
    low, high = 0, 0
    answer = []
    for release, (known, missing_minimum, missing_count) in enumerate(blocks, start=1):
        if release > horizon:
            break
        if not (math.isfinite(known) and math.isfinite(missing_minimum)
                and isinstance(missing_count, int) and missing_count >= 0):
            raise ValueError("Invalid block evidence")
        offset += Fraction(known) + Fraction(missing_minimum)
        upper = lower = False
        if low <= high:
            high += missing_count
            def value(index):
                return offset + exact_step * index
            lower = value(low) <= -boundary
            upper = value(high) >= boundary
            first_inside = _first_true(low, high, lambda k: value(k) > -boundary)
            first_upper = _first_true(low, high, lambda k: value(k) >= boundary)
            low, high = first_inside, first_upper - 1
        answer.append({"release": release, "upper": upper, "lower": lower, "alive": low <= high})
    return answer
