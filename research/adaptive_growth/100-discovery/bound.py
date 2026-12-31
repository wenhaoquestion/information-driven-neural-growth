"""Exact lower certificates for arbitrary adaptive prefix trees of depth two."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from pathlib import Path

SIGNS = (-1, 1)
PAIRS = tuple(product(SIGNS, repeat=2))
C = Q(5199, 784)
W = Q(6357, 1024)


def mass(x, old):
    return 7 if x == old else 1


@cache
def partitions(n):
    if n == 1:
        return ((0,),)
    return tuple(p+(c,) for p in partitions(n-1) for c in range(min(4, max(p)+2)))


def ignores_old(p):
    return p[0] == p[1] and p[2] == p[3]


def widths(p, weights, variable):
    """Least numerator of expected second-bit use. Denominator is sum(weights)."""
    if max(p) < 2:
        return 0
    if max(p) == 3 or not variable:
        return sum(weights)
    counts = [0, 0, 0]
    for c, m in zip(p, weights):
        counts[c] += m
    return sum(weights)-max(counts)


def scatter(p, weights, values):
    n, s = [0]*4, [0]*4
    ss = 0
    for c, m, v in zip(p, weights, values):
        n[c] += m
        s[c] += m*v
        ss += m*v*v
    return ss-sum(Q(a*a, b) for a, b in zip(s, n) if b)


def erased(p, weights):
    return sum(m for i, m in enumerate(weights) if p[i] == p[i ^ 2])


@cache
def odd_lines(x0, z0, v0, closed, mixed, variable):
    """One U slice. If f distinguishes X, grant X to both endpoints."""
    xs = SIGNS if mixed else (x0,)
    zv = [mass(z, z0)*mass(v, v0) for z, v in PAIRS]
    weights = [mass(x, x0)*n for x in xs for n in zv]
    values = [112*x+4*z+81*v for x in xs for z, v in PAIRS]
    denominator = sum(weights)
    best = {}
    for h in partitions(4):
        if closed and not ignores_old(h):
            continue
        hbits = widths(h, zv, variable)*sum(mass(x, x0) for x in xs)
        n = 1+max(h)
        ids = [i*n+c for i in range(len(xs)) for c in h]
        for g in partitions(n*len(xs)):
            words = tuple(g[i] for i in ids)
            key = hbits+widths(words, weights, variable), erased(words, weights)
            r = scatter(words, weights, values)
            if key not in best or r < best[key]:
                best[key] = r
    return [(r/(224**2*denominator), Q(bits, denominator), Q(loss, denominator))
            for (bits, loss), r in best.items()]


@cache
def odd(x0, z0, v0, closed, mixed, price, shadow, variable):
    return min(r+price*n+shadow*d for r, n, d in odd_lines(x0, z0, v0, closed, mixed, variable))


@cache
def even_lines(x0, u0, variable):
    weights = [mass(x, x0)*mass(u, u0) for x, u in PAIRS]
    values = [4*x+81*u for x, u in PAIRS]
    den = sum(weights)
    for_f = []
    for f in partitions(4):
        for j in partitions(4):
            if len(set(zip(f, j))) > len(set(f)):  # j must be a function of f
                continue
            bits = widths(f, weights, variable)+widths(j, weights, variable)
            for_f.append((f, scatter(j, weights, values)/(224**2*den),
                          Q(bits, den), Q(erased(j, weights), den)))
    return for_f


@cache
def stage(t, price, next_x, next_z, variable):
    # The loss of U cannot depend on V. The loss of V can depend on U.
    olds = (0,) if t == 1 else SIGNS
    rows = []
    for x0, u0, z0, v0 in product(SIGNS, olds, SIGNS, olds):
        prob = [Q(mass(u, u0), 8 if u0 else 2) for u in SIGNS]
        odds = {(b, m): odd(x0, z0, v0, b, m, price, next_z, variable)
                for b, m in product(range(2), repeat=2)}
        table = {}
        for f, r, n, d in even_lines(x0, u0, variable):
            cost = r + price*n + next_x*d
            for b, c in product(range(2), repeat=2):
                val = cost + sum(prob[i]*odds[closed, f[i] == f[i+2]]
                                 for i, closed in enumerate((b, c)))
                for a in range(1+int(ignores_old(f))):
                    key = a, prob[0]*b+prob[1]*c
                    table[key] = min(val, table.get(key, val))
        rows.append(table)
    base = sum(row[0, 0] for row in rows)/len(rows)
    ax = min(row[1, 0]-row[0, 0] for row in rows)
    az = min((val-row[0, 0]-a*ax)/b for row in rows
             for (a, b), val in row.items() if b)
    assert min(ax, az) >= 0
    assert all(val >= row[0, 0]+a*ax+b*az for row in rows
               for (a, b), val in row.items())
    return base, ax, az


def proof(price, unrestricted_from=1):
    ax = az = 0
    steps = {}
    for t in (3, 2, 1):
        base, ax, az = stage(t, price, ax, az, t >= unrestricted_from)
        steps[t] = (base, ax, az)
    raw = W+3*sum(r[0] for r in steps.values())
    storage = []
    for m in range(64):
        lower = W-Q(6-m.bit_count(), 8)
        for i in (0, 2, 4):
            ax = az = 0
            for t in (3, 2, 1):
                b, ax, az = stage(t, price, ax, az, t >= unrestricted_from)
                j = i+2*(t-1)
                lower += b
                if not m >> (j % 6) & 1:
                    lower += ax
                    ax = 0
                if not m >> ((j-1) % 6) & 1:
                    lower += az
                    az = 0
        storage.append(lower)
    assert storage[-1] == raw
    all_second = W+12*price+3*(steps[2][0]+steps[3][0])
    return dict(stages=steps, all_sites=raw, best_partial=min(storage[:-1]),
                all_sites_full_second_request=all_second, storage=storage)


def main():
    assert len(partitions(4)) == 15 and len(partitions(8)) == 2795
    price = Q(1, 40)
    data = {'cap_two': proof(price), 'fixed_through_t2': proof(price, 3),
            'higher_price': proof(Q(23, 500))}
    row = data['cap_two']
    assert row['all_sites'] < C < row['all_sites_full_second_request']
    for name, r in data.items():
        lower = min(r['storage'])
        print(name, lower, r['storage'].index(lower), 'from edit', lower-C)
        if name != 'cap_two':
            assert lower > C
    Path('bound.json').write_text(json.dumps(data, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
