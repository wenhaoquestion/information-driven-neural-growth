"""Exact change in exclusive (or ordinary) hits, measured in half-hit units."""
import itertools


def alternatives(g_hour, r_hour, g_direction, r_direction, north, south, exclusive=True):
    """Enumerate timing, orientation and total for feasible binary completions of one hour."""
    if north not in (0, 1, None) or south not in (0, 1, None):
        raise ValueError("Missing direct binary observations must use None")
    if g_direction not in (0, 1) or r_direction not in (0, 1):
        raise ValueError("Directions must use 0 for north and 1 for south")
    gh, rh = int(g_hour), int(r_hour)
    if gh not in (0, 1) or rh not in (0, 1):
        raise ValueError("Hour selection must be binary")
    states = itertools.product((0, 1) if north is None else (north,),
                               (0, 1) if south is None else (south,))
    results = []
    for y in states:
        g = y[g_direction] * (1-y[1-g_direction]) if exclusive else y[g_direction]
        r = y[r_direction] * (1-y[1-r_direction]) if exclusive else y[r_direction]
        timing = (gh-rh) * (g+r)
        direction = (gh+rh) * (g-r)
        total = 2 * (gh*g-rh*r)
        assert timing + direction == total
        results.append((timing, direction, total))
    return tuple(results)


def sharp_bounds(hours, exclusive=True):
    """Independent per-hour completions; bounds for each estimand returned separately."""
    low = [0, 0, 0]
    high = [0, 0, 0]
    known = [0, 0, 0]
    for hour in hours:
        points = alternatives(*hour, exclusive=exclusive)
        for k in range(3):
            low[k] += min(p[k] for p in points)
            high[k] += max(p[k] for p in points)
            if None not in hour[-2:]:
                known[k] += points[0][k]
    return {key: dict(zip(("timing", "direction", "total"), (x/2 for x in values), strict=True))
            for key, values in (("complete_pairs", known), ("lower", low), ("upper", high))}
