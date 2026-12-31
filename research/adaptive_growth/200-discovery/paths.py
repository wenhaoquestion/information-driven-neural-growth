"""Downward-rounded path bounds. All arithmetic is integral."""
from fractions import Fraction as Q
from functools import cache
from itertools import product, combinations_with_replacement
from pathlib import Path
import json

S = 10**12
B = (0, 1)
R = range(6)
AB = {2: (28, 63), 3: (4, 81)}
ZERO = (0,)*8


def symmetric(weights):
    # Global sign reversal interchanges the h restrictions at U=0 and U=1.
    flip = (0, 2, 1, 3, 4, 6, 5, 7)
    return tuple(min(weights[i], weights[j]) for i, j in enumerate(flip))


def bit(m, j):
    return m >> (j % 6) & 1


def weights(r):
    return (1, 1) if r is None else (1, 7) if r else (7, 1)


@cache
def parts(n):
    if not n:
        return [()]
    return [p+(x,) for p in parts(n-1) for x in range(max(p, default=-1)+2)]


@cache
def lengths(n, c):
    return [v for v in combinations_with_replacement(range(c), n)
            if sum(1 << (c-1-l) for l in v) <= 1 << c]


@cache
def rate(masses, c):
    return min(sum(a*b for a, b in zip(masses, ls)) for ls in lengths(len(masses), c))


def cells(p):
    return tuple(sum(1 << j for j, y in enumerate(p) if y == x) for x in set(p))


def stats(w, vals):
    mass, loss = [0], [0]
    for mask in range(1, 1 << len(w)):
        idx = [i for i in range(len(w)) if mask >> i & 1]
        a = sum(w[i] for i in idx)
        b = sum(w[i]*vals[i] for i in idx)
        c = sum(w[i]*vals[i]**2 for i in idx)
        mass.append(a)
        loss.append((a*c-b*b)*S//(a*224**2))
    return mass, loss


def price(groups, mass, cap):
    if len(groups) > 1 << cap:
        return None
    return rate(tuple(sorted((mass[m] for m in groups), reverse=True)), cap)*(S//40)


def improve(d, k, value):
    if k not in d or d[k] > value:
        d[k] = value


@cache
def odd_shapes(merged):
    out = []
    # g's decoder labels over (X,Z,V). Use disjoint books when X is known.
    pairs = (parts(8) if merged else
             (p+tuple(4+i for i in q) for p, q in product(parts(4), repeat=2)))
    for g in pairs:
        # Cheapest h is the coarsest partition refining both g slices.
        h = tuple(zip(g[:4], g[4:]))
        erased = h[::2] == h[1::2]
        nxt = sum(1 << (2*v+x) for x, v in product(B, repeat=2)
                  if g[4*x+v] == g[4*x+v+2])
        out.append((cells(h), cells(g), erased, nxt))
    return out


@cache
def odd(n, z, v, ch, cg, merged):
    a, b = AB[n]
    w = [p*q for p in weights(z) for q in weights(v)]
    mass, loss = stats([k*y for k in (7, 1) for y in w],
                       [112*x+a*r+b*s for x, r, s in product((-1, 1), repeat=3)])
    lag_mass = [a//7 for a in mass[:16]]
    choices = [{}, {}]
    for h, g, erased, nxt in odd_shapes(merged):
        if len(h) > 1 << ch or (merged and len(g) > 1 << cg):
            continue
        bill = 8*price(h, lag_mass, ch)+sum(loss[m] for m in g)
        if merged:
            bill += price(g, mass, cg)
        else:
            bill += sum(price([m for m in g if m & mask], mass, cg) for mask in (15, 240))
        for forced in range(1+erased):
            improve(choices[forced], nxt, bill//(8*sum(w)))
    return tuple(tuple((k % 4, k//4, c) for k, c in d.items()) for d in choices)


@cache
def even(n, u, cf, cj):
    a, b = AB[n]
    w = [p*q for p in (7, 1) for q in weights(u)]
    mass, loss = stats(w, [a*x+b*y for x, y in product((-1, 1), repeat=2)])
    opts = [{}, {}]
    for f, j in product(parts(4), repeat=2):
        if len(set(zip(f, j))) != len(set(f)):
            continue
        bill = price(cells(f), mass, cf)+price(cells(j), mass, cj)+sum(loss[m] for m in cells(j))
        flags = tuple((f[t] == f[t+2], j[t] == j[t+2]) for t in B)
        for forced in range(1+(f[::2] == f[1::2])):
            improve(opts[forced], flags, bill//sum(w))
    return tuple(tuple(d.items()) for d in opts)


@cache
def stage(n, initial, caps, empty, future):
    assert future == symmetric(future)
    ch, cf, cj = caps
    references = (None,) if initial else B
    rows = []
    # X preceding sign fixed to bit 0 by global sign reflection.
    for z, v in product(B, references):
        vw = weights(v)
        costs = {}
        for m, e in product(B, repeat=2):
            for r, opts in enumerate(odd(n, z, v, ch, cf, m)):
                costs[m, e, r] = min(c+(vw[0]*future[4*e+d]+vw[1]*future[4*e+k])//sum(vw)
                                      for d, k, c in opts)
        for u in references:
            uw = weights(u)
            row = []
            for state in range(8):
                force = state | empty
                row.append(min(
                    fee+(uw[0]*costs[p+(force & 1,)]+uw[1]*costs[q+((force >> 1) & 1,)])//sum(uw)
                    for (p, q), fee in even(n, u, cf, cj)[force >> 2]))
            rows.append(row)
    base = sum(r[0] for r in rows)//len(rows)
    credit = tuple(min(r[k]-r[0] for r in rows) for k in range(8))
    assert min(credit) == 0
    return base, symmetric(credit)


def bound(n, mask, ports, carry):
    total = 0
    for first in (1, 3, 5):
        future = ZERO
        for t in (3, 2, 1):
            j = first+2*(t-1)
            caps = tuple(2+bit(ports, j+d) for d in (1, 2, 3))
            empty = 3*(1-bit(mask, j))+4*(1-bit(mask, j+1))
            base, future = stage(n, t == 1, caps, empty, future if carry else ZERO)
            total += base
    return total


def main():
    storage = json.loads(Path('prior/88-discovery/layouts.json').read_text())['storage']
    ledger = {}
    for n in (2, 3):
        floors = [Q(s[n-2]) for s in storage]
        risk = Q(6453 if n == 2 else 5589, 1024)
        for carry in (False, True):
            data = []
            for ports in range(64):
                row = [max(floors[m], risk+Q(m.bit_count(), 8)+Q(bound(n, m, ports, carry), S))
                       for m in range(64)]
                lo = min(row)
                data.append(dict(floor=lo, masks=[m for m in range(64) if row[m] == lo]))
            ledger[str(n)+('path' if carry else 'local')] = data
            for k in range(7):
                v, p = min((d['floor'], p) for p, d in enumerate(data) if p.bit_count() == k)
                print(n, carry, k, p, float(v), 'above free', float(v-min(floors)), data[p]['masks'][:6])
    Path('paths.json').write_text(json.dumps(ledger, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
