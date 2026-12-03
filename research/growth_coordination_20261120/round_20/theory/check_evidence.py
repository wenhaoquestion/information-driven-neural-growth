"""Finite review examples with the R20 grid, masks and four panel-end looks."""

from collections import defaultdict
from itertools import product
from math import ceil, comb, exp, floor, fsum, isclose, log


STATES = ((0, 0), (1, 0), (0, 1), (1, 1))
ETA = 0.25
UNIT = ETA / 2
BARRIER = log(10)


def sigmoid(x):
    return 1 / (1 + exp(-x))


def laws():
    d = (sigmoid(UNIT) - 0.5) / (sigmoid(ETA) - 0.5)

    def issued(offset):
        s = sigmoid(offset)
        return ((1 - d) / 2, d * s, d * (1 - s), (1 - d) / 2)

    return d, issued(-ETA), issued(ETA)


def kernel(mask, n, s):
    if mask == "complete":
        return (("B", 1.0),)
    if mask == "outage":
        return (("B", 0.25), ("N", 0.375), ("S", 0.375))
    busy = {"seen-N": n, "hidden-S": s}[mask]
    both = (7 if busy else 1) / 8
    return (("B", both), ("N", 1 - both))


def compatible(bits, mask):
    n, s = bits
    return n if mask == "N" else None, s if mask == "S" else None


def report(bits, mask):
    return bits if mask == "B" else compatible(bits, mask)


def table(q, mask):
    p = defaultdict(float)
    for bits, prob in zip(STATES, q):
        for sensor, propensity in kernel(mask, *bits):
            p[report(bits, sensor)] += prob * propensity
    assert isclose(sum(p.values()), 1)
    return p


def mass(q, observation):
    return fsum(
        prob
        for bits, prob in zip(STATES, q)
        if all(val is None or bit == val for val, bit in zip(observation, bits))
    )


def row_factors(inc, nom, mask, objective, law):
    p, s, t = (table(q, mask) for q in (law, inc, nom))
    dist = []
    for obs, prob in p.items():
        if objective == "kernel":
            ratio = t[obs] / s[obs]
        elif objective == "cc" and None in obs:
            ratio = 1.0
        else:
            ratio = mass(nom, obs) / mass(inc, obs)
        dist.append((log(ratio), prob))
    return dist


def integer_steps(dist):
    steps = defaultdict(float)
    for score, prob in dist:
        k = round(score / UNIT)
        assert abs(score - UNIT * k) < 3e-14
        steps[k] += prob
    return steps


def convolve(a, b):
    result = defaultdict(float)
    for i, x in a.items():
        for j, y in b.items():
            result[i + j] += x * y
    return result


def stop(steps, block_size=64, horizon=4):
    panel = {0: 1.0}
    for _ in range(block_size):
        panel = convolve(panel, steps)
    alive = {0: 1.0}
    ups, downs = [], []
    for _ in range(horizon):
        nxt = convolve(alive, panel)
        ups.append(fsum(v for k, v in nxt.items() if k * UNIT >= BARRIER))
        downs.append(fsum(v for k, v in nxt.items() if k * UNIT <= -BARRIER))
        alive = {k: v for k, v in nxt.items() if -BARRIER < k * UNIT < BARRIER}
    out = fsum(ups), fsum(downs), fsum(alive.values()), ups[0]
    assert isclose(sum(out[:3]), 1, abs_tol=1e-12)
    return out


def binomial(n, p):
    return [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def corrected_first(inc, nom, n=64):
    """Condition on singleton and discordant counts; sum four binomial laws."""
    s, t = table(inc, "hidden-S"), table(nom, "hidden-S")
    singleton = s[0, None] + s[1, None]
    discord = s[1, 0] + s[0, 1]
    g = {o: log(t[o] / s[o]) for o in s}
    assert g[0, 0] == g[1, 1] == 0
    mass_above = 0.0
    for singles, p1 in enumerate(binomial(n, singleton)):
        dcounts = binomial(n - singles, discord / (1 - singleton))
        for nbusy, p2 in enumerate(binomial(singles, s[1, None] / singleton)):
            partial = nbusy * g[1, None] + (singles - nbusy) * g[0, None]
            for nd, p3 in enumerate(dcounts):
                p4 = binomial(nd, s[1, 0] / discord)
                pass_prob = fsum(
                    v
                    for north, v in enumerate(p4)
                    if partial + north * g[1, 0] + (nd - north) * g[0, 1] >= BARRIER
                )
                mass_above += p1 * p2 * p3 * pass_prob
    return mass_above


def corrected_horizon_bounds(inc, nom, scale=256):
    """Sandwich every score; an upper-before-lower decision is monotone."""
    s, t = table(inc, "hidden-S"), table(nom, "hidden-S")
    limits = []
    for round_score in (floor, ceil):
        steps = defaultdict(float)
        for obs, p in s.items():
            score = scale * log(t[obs] / p)
            if None not in obs:
                k = round(score)  # exactly 0 or ±ETA*scale by the symmetric grid construction
                assert abs(k - score) < 1e-10
            else:
                assert abs(score - round(score)) > 1e-8
                k = round_score(score)
            steps[k] += p
        panel = {0: 1.0}
        for _ in range(64):
            panel = convolve(panel, steps)
        barrier = ceil(BARRIER * scale)
        low, high = min(panel), max(panel)
        tail = [0.0] * (high - low + 2)
        for k in range(high, low - 1, -1):
            tail[k - low] = tail[k - low + 1] + panel.get(k, 0.0)
        alive = {0: 1.0}
        upper = 0.0
        for j in range(4):
            for k, p in alive.items():
                upper += p * tail[min(high + 1, max(low, barrier - k)) - low]
            if j < 3:
                new = {}
                for v in range(1 - barrier, barrier):
                    new[v] = fsum(p * panel.get(v - k, 0.0) for k, p in alive.items())
                alive = new
        limits.append(upper)
    assert 0 < limits[0] <= limits[1] < 0.1
    return limits


def brute(inc, nom, mask, n):
    events = row_factors(inc, nom, mask, "kernel", inc)
    acc = 0.0
    for path in product(events, repeat=n):
        score = fsum(g for g, _ in path)
        if score >= BARRIER:
            prob = 1.0
            for _, v in path:
                prob *= v
            acc += prob
    return acc


def main():
    d, lo, hi = laws()
    print(f"d={d:.12f}, unit={UNIT:.3f}")
    print("mask, objective, true law, upper by H4, lower, expiry, upper at H1, E_S[R]")
    scenarios = (
        ("complete", "cc", lo, hi),
        ("outage", "cc", lo, hi),
        ("outage", "observed", lo, hi),
        ("seen-N", "cc", lo, hi),
        ("seen-N", "observed", lo, hi),
        ("hidden-S", "cc", hi, lo),
        ("hidden-S", "observed", hi, lo),
    )
    repeated = None
    for mask, score, inc, nom in scenarios:
        dist = row_factors(inc, nom, mask, score, inc)
        mean = fsum(exp(g) * p for g, p in dist)
        for label, truth in (("S", inc), ("T", nom)):
            out = stop(integer_steps(row_factors(inc, nom, mask, score, truth)))
            print(mask, score, label, *(f"{v:.8f}" for v in (*out, mean)))
            if label == "S" and (
                mask in ("complete", "outage") or (mask, score) == ("seen-N", "observed")
            ):
                assert isclose(mean, 1) and out[0] <= 0.1
            if label == "S" and (mask, score) in (("seen-N", "cc"), ("hidden-S", "observed")):
                assert out[0] > 0.99
            if (mask, score, label) == ("outage", "observed", "S"):
                repeated = 1 - (1 - out[0]) ** 24
    print(f"24 independent null resets, one or more upper: {repeated:.8f}")
    for mask in ("complete", "outage", "seen-N", "hidden-S"):
        for a, b in ((lo, hi), (hi, lo)):
            corr = row_factors(a, b, mask, "kernel", a)
            assert isclose(fsum(exp(g) * p for g, p in corr), 1)
            if mask != "hidden-S":
                naive = row_factors(a, b, mask, "observed", a)
                assert all(isclose(x, y, abs_tol=1e-14) for (x, _), (y, _) in zip(corr, naive))
    # Saturated positive path at n=3 for a nonzero exhaustive threshold test.
    wide_lo, wide_hi = ((0.05, 0.9 * sigmoid(e), 0.9 * sigmoid(-e), 0.05) for e in (1.5, -1.5))
    assert isclose(corrected_first(wide_lo, wide_hi, 3), brute(wide_lo, wide_hi, "hidden-S", 3))
    assert 0 < brute(wide_lo, wide_hi, "hidden-S", 3) < 0.1
    print(f"hidden-S, corrected actual mask LR, one-look upper: {corrected_first(hi, lo):.8f}")
    print(
        "hidden-S, corrected H4 upper enclosure:",
        *(f"{v:.8f}" for v in corrected_horizon_bounds(hi, lo)),
    )
    single = log((hi[1] + hi[3]) / (lo[1] + lo[3]))
    assert 24 * single > BARRIER and isclose(single, UNIT)
    print(f"24-hour identical readings, null upper on north-only day: {lo[1] + lo[3]:.8f}")
    a = wide_hi[1] + wide_hi[3]
    b = wide_lo[1] + wide_lo[3]
    assert isclose(a, 1 - b)
    h = log(b / a)
    equal_risk = fsum(p for k, p in enumerate(binomial(64, 0.5)) if (2 * k - 64) * h >= BARRIER)
    assert equal_risk > 0.1
    print(f"fair observed north, equal loss risks, one-look upper: {equal_risk:.8f}")


if __name__ == "__main__":
    main()
