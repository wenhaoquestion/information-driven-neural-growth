"""Joint endpoint certificate. Integer local transfers, rational route totals."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

from endpoints import stats3
from joined import (a, p, S, B, P, EVEN, BLIND, ZERO, VAR, cap, costs, risk,
                    getflags, odd, partitions, fee)

TRIPLES = list(product(B, repeat=3))
BASE = 9-36*Q(20, 256)**2-27*Q(81, 256)**2
PLACES = [(-1, -1), *product(range(6), repeat=2)]


def parameters():
    data = json.loads(Path('prices.json').read_text())
    result = {}
    for label, table in data.items():
        m = int(label)
        assert a.orbit(m) == m
        rows = {}
        for t, i, *r in table:
            assert len(r) == 5 and min(r) >= 0 and r[3] <= S
            if t == 1:
                assert r[1:] == [0]*4
            if not (m >> i & 1):
                assert r[0] == r[1] == r[3] == r[4] == 0
            if not (m >> ((i-1) % 6) & 1):
                assert r[2] == 0
            rows[t, i] = a.Price(*r, 0, 0, 0, 0, 0)
        assert set(rows) == set(product(range(1, 4), EVEN))
        result[m] = rows
    return result


@cache
def coarser(h, depth):
    return tuple(tuple(r[x] for x in h) for r, _ in partitions(1+max(h))
                 if max(r) < 2**depth)


@cache
def bridge(x0, w0, ch, cg, outgoing, absent):
    # The preceding sign of Y is positive. D,Y,W vary simultaneously.
    wt = [a.mass(d, x0)*a.mass(y, 1)*a.mass(w, w0) for d, y, w in TRIPLES]
    current = stats3(wt, [(0, y, w) for d, y, w in TRIPLES])
    delayed = stats3(wt, [(0, 0, 3*d+4*y) for d, y, w in TRIPLES])
    right = {}
    for g, cells in partitions(8):
        if max(g) < 2**cg:
            right[g] = (fee(g, wt, cg)+risk(current, cells)+risk(delayed, cells)//16
                        +outgoing*a.lost(g, wt))
    menu = {}
    for h, _ in partitions(8):
        if max(h) >= 2**ch:
            continue
        if absent and any(h[r] != h[r ^ 1] or h[r] != h[r ^ 4] for r in range(8)):
            continue
        value = fee(h, wt, ch)+min(right[g] for g in coarser(h, cg))
        # In the even calculation reflect to make D positive.
        pair = P.index(a.key(h[:4][::-1])), P.index(a.key(h[4:]))
        menu[pair] = min(menu.get(pair, 10*S), value//sum(wt))
    return menu


@cache
def common(u, w, cf, cj):
    # Empty relay or a proved incoming collision. Disclose Y.
    wt = [a.mass(x, 1)*a.mass(r, u)*a.mass(v, w) for x, r, v in TRIPLES]
    stats = stats3(wt, [(0, x, r+v) for x, r, v in TRIPLES])
    right = {j: (fee(j, wt, cj), risk(stats, cells),
                 sum(n for k, n in enumerate(wt) if j[k] == j[k ^ 4]))
             for j, cells in partitions(8) if max(j) < 2**cj}
    menu = {}
    for f, _ in partitions(8):
        if max(f) >= 2**cf:
            continue
        bits = fee(f, wt, cf)
        merge = sum(n for k, n in enumerate(wt) if f[k] == f[k ^ 4])
        blind = sum(n for k, n in enumerate(wt)
                    if all(f[z] == f[z ^ 2] for z in range(k % 2, 8, 2)))
        for j in coarser(f, cj):
            second, loss, lost = right[j]
            key = loss, merge, blind, lost
            menu[key] = min(menu.get(key, 1000*S), bits+second)
    return sum(wt), tuple((*k, val) for k, val in menu.items())


@cache
def combined(u, w, cf, cj, here, future, reserve, collision):
    n, rows = common(u, w, cf, cj)
    c, d, credit = (here.c, here.D, 0) if reserve else (0, 0, here.A)
    marginal = future.c*VAR//S if collision else future.A
    value = min(bits+loss*(S-c)//S+here.M*merge-credit*blind+marginal*lost
                for loss, merge, blind, lost, bits in rows)
    return value//n+d-future.D*collision


def modes(t, equipped):
    if t == 1:
        return ('base',)
    return ('base', 'reserve') if equipped else ('reveal',)


def across(t, caps, equipped, absent, here, adj, other):
    cf, cj, ch, cg = caps
    assert adj.M == 0
    old = (0,) if t == 1 else B
    results = []
    for x0, u0, w0 in product(old, repeat=3):
        even = []
        for x in B:
            options = [costs(x*u0, x, x*w0, cf, cj, equipped, False, here.M,
                             getflags(here), (0, 0, 0), mode, 0, 0, None)
                       for mode in modes(t, equipped)]
            even.append([min(vals)-adj.B*BLIND[k] for k, vals in enumerate(zip(*options))])
        w = [a.mass(x, x0) for x in B]
        menu = bridge(x0, w0, ch, cg, other.B, absent)
        results.append(min(Q(value)+Q(sum(w[k]*even[k][key[k]] for k in (0, 1)), sum(w))
                           for key, value in menu.items()))
    return Q(sum(results), len(results)*S)


@cache
def account(t, caps, equipped, down, absent, here, adj, future, other):
    if not down and t < 3:
        return across(t, caps, equipped, absent, here, adj, other)
    cf, cj, ch, cg = caps
    old = (0,) if t == 1 else B
    results = []
    for u, y, w, xi in product(old, B, old, B):
        h0, h1 = odd(y*w, y*xi, ch, cg, other.B)
        vals = []
        for mode in modes(t, equipped):
            even = costs(u, y, w, cf, cj, equipped, down, here.M, getflags(here),
                         getflags(future), mode, 0, 0, None)
            for r, h in enumerate(P):
                z = r if y == 1 else P.index(a.key(h[::-1]))
                companion = min(h0[z], h1[z]-adj.M)
                if equipped and down:
                    if mode == 'base' and not absent:
                        vals.append(even[r]+companion)
                    if BLIND[r] and (absent or t > 1):
                        second = combined(u, w, cf, cj, here, future,
                                          mode == 'reserve', max(h) == 0)
                        vals.append(max(even[r], second)+companion-adj.B)
                elif not absent or BLIND[r]:
                    vals.append(even[r]+companion-adj.B*BLIND[r])
        results.append(min(vals))
    return Q(sum(results), len(results)*S)


def calculate(m, rows, t, i, l, d):
    j, k = (i+2) % 6, (i+4) % 6
    caps = cap(l, i+1), cap(d, j), cap(l, j), cap(d, j+1)
    return account(t, caps, bool(m >> i & 1), bool(m >> j & 1),
                   not (m >> (i+1) & 1), rows[t, i], rows[t, j],
                   rows.get((t+1, j), ZERO), rows.get((t+1, k), ZERO))


def ledger():
    result = {}
    for m, rows in parameters().items():
        costs_by_stage = [[sum(calculate(m, rows, t, i, l, d) for i in EVEN)
                           for l, d in PLACES] for t in (1, 2, 3)]
        start = BASE+Q(m.bit_count(), 8)
        no = start+sum(r[0] for r in costs_by_stage)
        stable = [start+Q(1, 40)+sum(r[1+7*i] for r in costs_by_stage) for i in range(6)]
        moving = start+Q(2, 40)+sum(min(r[1:]) for r in costs_by_stage)
        print(m, *[round(float(x), 9) for x in (no, min(stable), moving)], flush=True)
        result[m] = dict(stages=costs_by_stage, decline=no, stationary=stable, moving=moving)
    Path('allocation.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    ledger()
