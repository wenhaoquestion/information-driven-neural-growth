"""Join the even account and its neighboring first word at each request."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, 'prior/112-discovery')
import certify as a
sys.path.insert(0, 'prior/200-discovery')
import paths as p

S = 10**9
BIT = S//40
DEN = 224**2
VAR = S*7*81**2//(16*DEN)
B = (-1, 1)
R = tuple(product(B, repeat=2))
P = a.parts(4)
N = len(P)
MAX = 10*S
BLIND = tuple(a.blind(h) for h in P)
EVEN = (0, 2, 4)
ZERO = a.ZERO


def prices(m):
    rows = {}
    for line in Path('prior/112-discovery/prices.txt').read_text().splitlines()[1:]:
        mask, t, i, *v = map(int, line.split())
        if mask == m:
            rows[t, i] = a.Price(*v)
    return rows


def cap(loc, j):
    return 2+(loc == j % 6)


def cells(part, w):
    m = [0]*(max(part)+1)
    for c, n in zip(part, w):
        m[c] += n
    return tuple(sorted(m, reverse=True))


def fee(part, w, depth):
    return BIT*p.rate(cells(part, w), depth)


@cache
def partitions(count):
    return [(r, p.cells(r)) for r in p.parts(count)]


def risk(stats, groups):
    return sum(stats[1][mask] for mask in groups)//1000


@cache
def odd(v, x, cap_h, cap_g, out):
    # Reference z fixed positive. Return the cost at each possible h,
    # separately for f separating X at fixed U and merging X.
    w = a.weights(1, v)
    result = []
    for merged in (False, True):
        xs = B if merged else (x,)
        weights = tuple(a.mass(t, x)*k for t in xs for k in w)
        values = [112*t+4*z+81*r for t in xs for z, r in R]
        stats = p.stats(weights, values)
        row = [MAX]*N
        for g, groups in partitions(len(weights)):
            if len(groups) > 2**cap_g:
                continue
            req = a.key(tuple(zip(g[:4], g[4:]))) if merged else a.key(g)
            val = (fee(g, weights, cap_g)+risk(stats, groups)+out*a.lost(g, weights))//sum(weights)
            for h in a.choices(req):
                k = P.index(h)
                row[k] = min(row[k], val)
        result.append(tuple(c+fee(h, w, cap_h)//sum(w) for c, h in zip(row, P)))
    return tuple(result)


def grouping(h, disclose=False):
    for step in (2, 1, 3):
        if step != 2 and disclose:
            break
        groups = [(k, k ^ step) for k in range(4) if k < (k ^ step) and h[k] == h[k ^ step]]
        if groups:
            return tuple(groups+[(k,) for k in range(4) if all(k not in g for g in groups)])
    return tuple((k,) for k in range(4))


@cache
def compatible(part, group):
    indices = []
    for j in (0, 1):
        cols = [part[4*k:4*k+4] for k, i in enumerate(group) if i % 2 == j]
        req = a.key(tuple(zip(*cols))) if cols else (0,)*4
        indices.append([P.index(h) for h in a.choices(req)])
    return tuple(i*N+j for i, j in product(*indices))


@cache
def data(u, y, w, group, depth, terminal):
    # Require both J slices to be supported by the same f at fixed W.
    wt = tuple(a.weights(y, w)[i]*n for i in group for n in a.weights(1, u))
    values = [4*(x+R[i][0])+81*(r+R[i][1]) for i in group for x, r in R]
    stats = p.stats(wt, values)
    fresh = len(group) == 2 and group[0] ^ group[1] == 2
    if fresh:
        val = [81*(x+R[i][0]) for i in group for x, _ in R]
        forward = [p.stats(wt[k::2], val[k::2]) for k in (0, 1)]
    rows = []
    for j, groups in partitions(len(wt)):
        if len(groups) > 2**depth:
            continue
        extra = sum(risk(forward[k], p.cells(j[k::2])) for k in (0, 1)) if fresh else 0
        if fresh and terminal:
            assert [R[i][0] for i in group] == list(B)
            extra = sum(sum(wt[r::2])*terminal(y)[a.key(j[r::2])] for r in (0, 1))
        dx = a.lost(j, wt)
        rows.append((fee(j, wt, depth), risk(stats, groups), dx, extra, compatible(j, group)))
    return sum(wt), fresh, rows


@cache
def reply(u, y, w, group, depth, c, A, k, d, equipped, advance, terminal):
    total, fresh, rows = data(u, y, w, group, depth, terminal)
    best = [MAX]*(N*N)
    for bits, loss, dx, residual, ids in rows:
        value = bits+loss*(S-c)//S
        if fresh:
            if terminal:
                assert equipped
                value += residual
            elif equipped:
                value += residual*k//S-d*total
            else:
                value += advance*total
        else:
            value += dx*A
        value //= total
        for i in ids:
            if value < best[i]:
                best[i] = value
    assert max(best) < MAX
    return np.array(best, dtype=np.int64)


@cache
def costs(u, y, w, cf, cj, equipped, downstream, m, incoming, future, mode, past, advance, terminal):
    # One minimum per H. A collision into an empty site is handled
    # here by charging the residual innovation and disclosing W.
    A, c, d = incoming
    if mode != 'reserve':
        c = d = 0
    else:
        A = 0
    wt, q = a.weights(1, u), a.weights(y, w)
    allowed = [((fee(f, wt, cf)+m*a.lost(f, wt))//sum(wt)-A*blind
                if equipped or blind else MAX) for f, blind in zip(P, BLIND)]
    first = np.array([sum(q[i]*allowed[idx[i % 2]] for i in range(4))
                      for idx in product(range(N), repeat=2)], dtype=np.int64)
    ans = []
    for h in P:
        if mode == 'lost' and not a.blind(h):
            ans.append(MAX)
            continue
        value = first.copy()
        for group in grouping(h, mode == 'lost'):
            mass = sum(q[k] for k in group)
            value += mass*reply(u, y, w, group, cj, c, *future, downstream, advance, terminal)
        ans.append(int(value.min())//sum(q)+d+(VAR-past)*(mode == 'lost'))
    return tuple(ans)


def getflags(row):
    return row.A, row.c, row.D


@cache
def block(t, cf, cj, ch, cg, equipped, next_even, next_odd, here, adj, future, odd_future, past, advance, terminal):
    # adj = i+2, attached H is sent by i+1. Its other reference
    # is the previous sign at i+2, denoted xi.
    refs = (0,) if t == 1 else B
    modes = ('base',) if t == 1 else ('base', 'reserve' if equipped else 'lost')
    results = []
    for u, y, w, xi in product(refs, B, refs, B):
        h0, h1 = odd(y*w, y*xi, ch, cg, odd_future.B)
        e = [costs(u, y, w, cf, cj, equipped, next_even, here.M, getflags(here),
                   getflags(future), mode, past, advance, terminal) for mode in modes]
        row = []
        for l, h in enumerate(P):
            if not next_odd and not BLIND[l]:
                continue
            k = P.index(h if y == 1 else a.key(h[::-1]))
            o = min(h0[k], h1[k]-adj.M)-adj.B*BLIND[l]
            row.append(min(r[l] for r in e)+o)
        results.append(min(row))
    return Q(sum(results), len(results)*S)


def local(m, t, i, loc, dest, rows, shift=(0, 0), terminal=None):
    j, k = (i+2) % 6, (i+4) % 6
    args = (cap(loc, i+1), cap(dest, j), cap(loc, j), cap(dest, i+3))
    return block(t, *args, (m >> i) & 1, (m >> j) & 1, (m >> (i+1)) & 1,
                 rows[t, i], rows[t, j], rows.get((t+1, j), ZERO), rows.get((t+1, k), ZERO),
                 shift[t-2] if t > 1 and not (m >> i) & 1 else 0,
                 shift[t-1] if t < 3 and not (m >> j) & 1 else 0, terminal)


def bound(m, seq, rows, shift=(0, 0)):
    fees = [sum(local(m, t, i, *seq[2*t-2:2*t], rows, shift) for i in EVEN) for t in (1, 2, 3)]
    return Q(5589, 1024)+Q(m.bit_count(), 8)+sum(fees), fees


if __name__ == '__main__':
    for m in (63, 47, 31, 27):
        row = prices(m)
        for site in range(-1, 6):
            value, fees = bound(m, (site,)*6, row)
            print(m, site, float(value), [float(r) for r in fees], flush=True)
