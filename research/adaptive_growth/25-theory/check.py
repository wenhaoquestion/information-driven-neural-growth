"""Reproduce PROTOCOL.md, using only exact arithmetic and synthetic laws."""
import csv
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import floor, prod
from pathlib import Path
import sys

ZERO, ONE, HALF = Q(0), Q(1), Q(1, 2)
SIGNS = (-1, 1)
CAPS = (1, 2, 3, 8)
LIMIT = 8


@cache
def strings(n):
    return tuple(product(SIGNS, repeat=n))


def path_law(d, r, n):
    """Explicit marginalization, using integers until final division."""
    if n == 0:
        return {(): ONE}
    rd, rn = r.denominator, r.numerator
    dd, dn = d.denominator, d.numerator
    denominator = 2 * (2*rd)**(n-1) * (2*dd)**n
    paths = [(s, prod(rd + rn*x*y for x, y in zip(s, s[1:])))
             for s in strings(n)]
    law = {}
    for z in strings(n):
        total = sum(w * prod(dd + dn*x*y for x, y in zip(s, z, strict=True))
                    for s, w in paths)
        law[z] = Q(total, denominator)
    assert sum(law.values()) == 1 and min(law.values()) > 0
    return law


def prefixes(d, r, laws):
    """Independent recursion for likelihood ratio and H1 predictive state."""
    values = {(): (ONE, ZERO)}
    for n, law in enumerate(laws):
        for z, mass in law.items():
            ratio, u = values[z]
            assert ratio == mass * 2**n
            if n == LIMIT:
                continue
            after = []
            for sign in SIGNS:
                factor = 1 + d*u*sign
                next_u = r * (u + d*sign) / factor
                values[z + (sign,)] = ratio * factor, next_u
                after.append(next_u**2)
            assert abs(u) <= r
            for m in CAPS:
                if m <= n:
                    continue
                weights = [sum(r**(2*i) for i in range(j)) for j in range(m+1)]
                drift = weights[m-n-1]*sum(after)/2 - weights[m-n]*u*u
                assert drift <= -u*u + 4*r*r*d*d*weights[m-1]
    return values


def timescale(d, r, m):
    h = min(m-1, 1/(d*d))
    return min(h, 1/(1-r*r)) if r < 1 else h


def check_block(laws, d, r, m):
    length = 1 + floor(timescale(d, r, m))
    assert 2 <= length <= m
    mean = raw = null = ZERO
    for z, mass in laws[length].items():
        t = (sum(z)**2 - length)//2
        mean += mass*t
        raw += mass*t*t
        null += Q(t*t, 2**length)
    assert mean == d*d*sum((length-j)*r**j for j in range(1, length))
    assert mean >= d*d*r*length**2/8
    assert null == Q(length*(length-1), 2)
    assert max(raw, null) <= 5*length**2
    return length, mean, raw, null


def schedules(n, cap):
    if not n:
        yield ()
    for first in range(1, min(n, cap)+1):
        for rest in schedules(n-first, first):
            yield (first,) + rest


def stop(t, scale):
    # Payoff triple: gross saving, expected probe count, gross saving
    # with the service feature free and exactly the same archive purchases.
    free = scale*t*t
    return max(ZERO, free - scale/2), ZERO, free


def fixed_options(laws, scale):
    """Precommitted schedules. Enumerate under H0 and reweight by (1+LR)/2."""
    options = {}
    for n in range(LIMIT+1):
        for plan in schedules(n, LIMIT):
            ratios = Counter({ONE: 1})
            for size in plan:
                extended = Counter()
                for left, count in ratios.items():
                    for p in laws[size].values():
                        extended[left*p*2**size] += count
                ratios = extended
            gross = free = total = ZERO
            for ratio, count in ratios.items():
                weight = count*(1+ratio)/2**(n+1)
                gain, _, free_gain = stop(ratio/(1+ratio), scale)
                gross += weight*gain
                free += weight*free_gain
                total += weight
            assert total == ONE and gross <= free
            if not plan or plan[0] == 1:
                assert gross == 0 and free == scale/4
            options[plan] = ((gross, Q(n), free), max(ratios))
    return options


def net(value, price):
    return value[0] - price*value[1]


def best(values, price):
    return max(values, key=lambda v: (net(v, price), -v[1]))


def adaptive_solver(d, cap, scale, values):
    # History identity carries no information. Sort the histories and
    # reflect each so its first sign is +1. Both worlds have this symmetry.
    @cache
    def node(state):
        ratio = prod((values[z][0] for z in state), start=ONE)
        t = ratio/(1+ratio)
        moves = []
        for z in sorted(set(state) | {()}):
            if len(z) == cap:
                continue
            other = list(state)
            if z:
                other.remove(z)
            positive = (1+t*d*values[z][1])/2
            children = [tuple(sorted(other + [z + (s,) if z else (1,)]))
                        for s in SIGNS]
            moves.append((positive, *children))
        return stop(t, scale), moves

    @cache
    def solve(remaining, price, state=()):
        ending, moves = node(state)
        if remaining == 0:
            return ending
        choices = [ending]
        for prob, neg, pos in moves:
            left = solve(remaining-1, price, neg)
            right = solve(remaining-1, price, pos)
            gain, count, free = ((1-prob)*x + prob*y
                                 for x, y in zip(left, right, strict=True))
            choices.append((gain, 1+count, free))
        return best(choices, price)

    return solve


def threshold(optimize):
    """Largest gross / expected count, with immediate stop worth zero."""
    price = ZERO
    while True:
        value = optimize(price)
        if net(value, price) == 0:
            assert value[1] == 0
            if price:
                assert net(optimize(price/2), price/2) > 0
            return price
        assert net(value, price) > 0 and value[1] > 0
        price = value[0]/value[1]


def case(d, r, tables):
    laws = [path_law(d, r, n) for n in range(LIMIT+1)]
    values = prefixes(d, r, laws)
    a = d*d*r
    # Use units of a^2 throughout, except at r=0 where all service gains
    # vanish and prices are absolute.
    scale = ONE if a else ZERO
    fixed = fixed_options(laws, scale)
    for m in CAPS:
        info = a*a*timescale(d, r, m)
        if m >= 2:
            tables["blocks"].writerow((d, r, m, *check_block(laws, d, r, m)))
        solve = adaptive_solver(d, m, scale, values)
        for n in range(LIMIT+1):
            legal = [item for plan, item in fixed.items()
                     if sum(plan) <= n and (not plan or plan[0] <= m)]
            packed = values[(1,)*m][0]**(n//m)*values[(1,)*(n % m)][0]
            assert max(item[1] for item in legal) == packed

            def preset(price):
                return best((item[0] for item in legal), price)

            pre = threshold(preset)
            adapt = threshold(lambda price: solve(n, price))
            assert ZERO <= pre <= adapt <= 4*info
            possible = bool(a) and packed**2 > 2*packed+1
            assert (pre > 0) == (adapt > 0) == possible
            key = (d, r, m, n)
            tables["thresholds"].writerow((*key, a*a, info, packed, pre, adapt))
            for price in sorted({ZERO, Q(1, 1024), Q(1, 64), ONE, 4*info}):
                p, b = preset(price), solve(n, price)
                assert ZERO <= net(p, price) <= net(b, price)
                assert p[0] <= p[2] and b[0] <= b[2]
                assert (net(b, price) > 0) == (price < adapt)
                assert (net(p, price) > 0) == (price < pre)
                assert ZERO <= b[1] <= n
                if r == 0 or m == 1 or n == 0:
                    assert b == p == stop(HALF, scale)
                tables["policies"].writerow((*key, price, ZERO, -scale/4, ZERO,
                                             net(p, price), p[1], p[2]-price*p[1],
                                             net(b, price), b[1], b[2]-price*b[1]))
        solve.cache_clear()


COLUMNS = {
    "blocks": "d r m length mean1 second1 second0",
    "thresholds": "d r m n a_squared I max_LR fixed_price adaptive_price",
    "policies": ("d r m n price keep edit singletons fixed fixed_count fixed_free "
                 "adaptive adaptive_count adaptive_free"),
}


def main(destination):
    from contextlib import ExitStack
    destination.mkdir(parents=True, exist_ok=False)
    with ExitStack() as files:
        tables = {}
        for name, columns in COLUMNS.items():
            f = files.enter_context((destination / (name + ".csv")).open(
                "x", encoding="ascii", newline=""))
            tables[name] = csv.writer(f, lineterminator="\n")
            tables[name].writerow(columns.split())
        for d, r in product((Q(1, 4), HALF), (ZERO, HALF, ONE)):
            case(d, r, tables)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("Use python3.12 -B check.py NEW_OUTPUT_DIRECTORY")
    main(Path(sys.argv[1]))
