"""Integer certificate on prefix 11. See PAIR.md for the two replaced blocks."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import grouped as g
from grouped import B, P, S, EVEN, a, cap

SPECIAL = {27: 0, 47: 2}
NEW = json.loads(Path('prices.json').read_text())
TARIFF = Q(1, 40)
BASE = Q(891, 100)-27*Q(27, 80)**2
PLACES = list(product(range(6), repeat=2))


def multiplier(m, fit):
    if fit and str(m) in NEW:
        shifts, terms = NEW[str(m)]
        rows = {(t, i): a.Price(*v, 0, 0, 0, 0, 0) for t, i, *v in terms}
    else:
        shifts = [20_000_000]*2
        rows = {k: a.Price(*(v if j == 3 else v*87//100 for j, v in enumerate(row[:5])),
                           0, 0, 0, 0, 0) for k, row in g.prices(m).items()}
    if fit and m in SPECIAL:
        j = SPECIAL[m]+2
        for t in (1, 2):
            rows[t, j] = rows[t, j]._replace(M=0)
    assert len(shifts) == 2 and all(0 <= v <= g.VAR for v in shifts)
    assert set(rows) == set(product((1, 2, 3), EVEN))
    for (t, i), v in rows.items():
        assert min(v) >= 0 and v.c <= S
        if t == 1 or not m >> i & 1:
            assert not (v.A or v.c or v.D)
        if t == 1 or not m >> ((i-1) % 6) & 1:
            assert not v.B
    return rows, tuple(shifts)


@cache
def options(ch, cg):
    # By reflection fix the previous sign at i+1 positive.
    states = list(product(B, repeat=3))  # r, Y, W
    wt = [a.mass(y, 1) for r, y, w in states]
    assert sum(wt) == 32
    odd = g.p.stats(wt, [4*y+27*w for r, y, w in states])
    delay = [g.p.stats(wt[k::2], [27*(4*y+3*r) for r, y, w in states[k::2]]) for k in (0, 1)]
    table = {}
    for word, cells in g.partitions(8):
        if len(cells) > 2**min(cg, ch):
            continue
        extra = sum(g.risk(delay[k], g.p.cells(word[k::2])) for k in (0, 1))//16
        cost = g.fee(word, wt, cg)+g.risk(odd, cells)+extra
        key = (a.lost(word, wt), a.key(word[:4]), a.key(word[4:]))
        table[key] = min(table.get(key, cost), cost)
    return [(d, c, [tuple(P.index(f) for f in a.choices(j)) for j in js])
            for (d, *js), c in table.items()]


@cache
def joint(cf, cj, ch, cg, m, b):
    # For either r, keep a single H over Y,W refining g at that r.
    # Old tables use r=+1, hence reverse signs in the first slice.
    e = [g.costs(0, y, 0, cf, cj, True, False, m, (0, 0, 0), (0, 0, 0),
                 'base', 0, 0, None) for y in B]
    wt = a.weights(1, 0)
    fees = [g.fee(h, wt, ch)//sum(wt) for h in P]
    plus = [v+c for v, c in zip(e[1], fees)]
    minus = [e[0][P.index(a.key(h[::-1]))]+c for h, c in zip(P, fees)]
    best = min(c+d*b+16*(min(minus[z] for z in left)+min(plus[z] for z in right))
               for d, c, (left, right) in options(ch, cg))
    return Q(best, 32*S)


@cache
def follow(cf, cj, ch, cg, adj, nxt, b):
    # The previous relay already pays for information lost about the
    # delayed pair. Disclose the second lag, with no erasure penalty.
    res = []
    for u, y, w, xi in product(B, repeat=4):
        h0, h1 = g.odd(y*w, y*xi, ch, cg, b)
        e = g.costs(u, y, w, cf, cj, False, True, 0, (0, 0, 0), g.getflags(nxt),
                    'reveal', 0, 0, None)
        val = []
        for r, h in enumerate(P):
            z = P.index(h if y == 1 else a.key(h[::-1]))
            val.append(e[r]+min(h0[z], h1[z]-adj.M)-adj.B*g.BLIND[r])
        res.append(min(val))
    return Q(sum(res), 16*S)


def phase(m, t, loc, dest, fit=True):
    rows, shift = multiplier(m, fit)
    total = Q(0)
    for i in EVEN:
        j, k = (i+2) % 6, (i+4) % 6
        caps = (cap(loc, i+1), cap(dest, j), cap(loc, j), cap(dest, i+3))
        if fit and t == 1 and SPECIAL.get(m) == i:
            assert all(m >> z & 1 for z in (i, i+1, (j+1) % 6, k)) and not m >> j & 1
            assert rows[1, j].M == rows[2, j].M == 0
            total += joint(*caps, rows[1, i].M, rows[2, k].B)
        elif fit and t == 2 and SPECIAL.get(m, -4)+2 == i:
            total += follow(*caps, rows[2, j], rows[3, j], rows[3, k].B)
        else:
            total += g.local(m, t, i, loc, dest, rows, shift)
    return total


def main():
    masks = sorted(set(a.orbit(i) for i in range(64)))
    cases = {}
    for m in masks:
        start = BASE+Q(m.bit_count(), 8)
        raw = start+sum(phase(m, t, -1, -1, False) for t in (1, 2, 3))
        no = [phase(m, t, -1, -1) for t in (1, 2, 3)]
        paid = [[phase(m, t, x, y) for x, y in PLACES] for t in (1, 2, 3)]
        fixed = [start+TARIFF+sum(v[7*j] for v in paid) for j in range(6)]
        move = start+2*TARIFF+sum(map(min, paid))
        cases[m] = dict(scaled=raw, narrow=no, locations=paid, constant=fixed,
                        decline=start+sum(no), moving_floor=move)
    summary = {}
    for key in ('scaled', 'decline', 'constant', 'moving_floor'):
        data = {m: min(d[key]) if key == 'constant' else d[key] for m, d in cases.items()}
        low = min(data.values())
        summary[key] = dict(low=low, masks=[m for m in data if data[m] == low])
        print(key, float(low), summary[key]['masks'])
    Path('relay.json').write_text(json.dumps(dict(summary=summary, cases=cases),
                                             default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
