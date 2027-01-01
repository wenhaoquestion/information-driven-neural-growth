"""Independent forward enumeration of the candidate lower certificate."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from pathlib import Path

B = (0, 1)
P = tuple(product(B, repeat=2))
share, advance = Q(4, 5), Q(1, 125)


def sign(x):
    return x+x-1


def freq(v, prior):
    return 7 if v == prior else 1


def norm(p):
    cells = sorted(set(p), key=p.index)
    return tuple(cells.index(i) for i in p)


@cache
def splits(s, slots):
    if not s:
        return ((),)
    if not slots:
        return ()
    out = []
    m = s
    while m:
        if m & (s & -s):
            for rest in splits(s-m, slots-1):
                out.append((m,)+rest)
        m = (m-1) & s
    return tuple(out)


@cache
def compress(src, must):
    # Enumerate maps of the actual first-stage symbols, not of the source.
    n = len(set(src))
    out = []
    for cells in splits((1 << n)-1, 4):
        dst = tuple(next(i for i, block in enumerate(cells) if block >> a & 1) for a in src)
        if not must or len(set(zip(dst, must))) == len(set(dst)):
            out.append(dst)
    return tuple(out)


def tables(keep):
    return compress(tuple(range(4)), (0, 0, 1, 1) if keep else ())


@cache
def tree(row, depth=2):
    if len(row) == 1:
        return 0
    if depth == 0:
        return 10**12
    return sum(row)+min(tree(row[:i], depth-1)+tree(row[i:], depth-1) for i in range(1, len(row)))


@cache
def price(t, mass, val):
    bins = [[0, 0] for _ in set(t)]
    for i, m, z in zip(t, mass, val):
        bins[i][0] += m
        bins[i][1] += m*z
    leaves = tuple(sorted(a for a, b in bins))
    bits = tree(leaves)-sum(mass) if len(leaves) > 1 else 0
    d = sum(m*z*z for m, z in zip(mass, val))-sum(Q(b*b, a) for a, b in bins)
    return (Q(bits, 40)+d/1024)/sum(mass)


def send(t, w):
    return price(t, w, (0,)*4)


def law(z, r):
    return tuple(freq(a, z)*freq(b, r) for a, b in P)


def separate(r):
    k = law(0, r)
    return min(send(t, k)+price(t, k, tuple(9*sign(v) for _, v in P)) for t in tables(True))


@cache
def delayed(u, w, group, codes, charge):
    k = law(0, u)
    wt = tuple(freq(b, w)*n for b in group for n in k)
    val = tuple(9*(sign(a)+sign(b)) for b in group for _, a in P)
    # Words depend on W and on the first symbol, always preserving X.
    obs = norm(tuple((b, j) for b in group for j in codes[b]))
    keep = tuple(x for b in group for x, _ in P)
    best = Q(10)
    for t in compress(obs, keep):
        v = price(t, wt, val)
        if charge and len(group) == 2:
            # Match a row in one W half to a still available row in the other.
            avail = [4, 5, 6, 7]
            for i in range(4):
                for j in avail:
                    if t[i] == t[j]:
                        assert wt[i] == wt[j] and keep[i] == keep[j]
                        v += charge*2*wt[i]/sum(wt)
                        avail.remove(j)
                        break
        best = min(best, v)
    return best


def first_two(u, w, fraction, debit):
    p, q = law(0, u), law(0, w)
    prior = [Q(freq(b, w), sum(freq(k, w) for k in B)) for b in B]
    ans = Q(10)
    for h in tables(True):
        rd = send(h, q)+min(price(g, q, tuple(9*sign(v) for _, v in P))
                            for g in compress(h, (0, 0, 1, 1)))
        for codes in product(tables(True), repeat=2):
            cost = sum(prior[b]*send(codes[b], p) for b in B)
            for j in set(h):
                group = tuple(a for i, (_, a) in enumerate(P) if h[i] == j)
                mass = Q(sum(m for i, m in enumerate(q) if h[i] == j), sum(q))
                cost += mass*delayed(u, w, group, codes, debit)
            ans = min(ans, cost+(1-fraction)*rd)
    return ans


@cache
def link(y, u, split):
    p = law(0, u)
    left = (y,) if split else B
    wt = tuple(freq(b, y)*n for b in left for n in p)
    val = tuple(4*sign(x)+4*sign(b)+9*sign(a) for b in left for x, a in P)
    ans = Q(10)
    for f in tables(False):
        src = norm(tuple((b, c) for b in left for c in f))
        loss = min(price(j, wt, val) for j in compress(src, ()))
        m = sum(p[i] for i in range(4) if f[i] == f[i ^ 2])
        ans = min(ans, send(f, p)+loss+advance*m/sum(p))
    return ans


@cache
def side(y, w, x, h):
    q = law(y, w)
    val = tuple(4*sign(b)+9*sign(a) for b, a in P)
    best = min(price(g, q, val) for g in compress(h, ()))
    obs = norm(tuple((a, c) for a in B for c in h))
    wt = tuple(freq(a, x)*n for a in B for n in q)
    v = tuple(16*sign(a)+z for a in B for z in val)
    return send(h, q)+min(best, min(price(g, wt, v) for g in compress(obs, ()))-advance)


def end(u, y, w, x):
    q = law(y, w)
    return min(side(y, w, x, h)+sum(m*link(y, u, h[i] != h[i ^ 2])
                                    for i, m in enumerate(q))/sum(q) for h in tables(False))


data = json.loads(Path('floor.json').read_text())
margin = share*(separate(None)-separate(0))
a = first_two(None, None, 0, margin)
b = sum(first_two(u, w, share, 0) for u, w in P)/4+share*separate(0)
c = sum(end(*ctx) for ctx in product(B, repeat=4))/16
d = Q(6453, 1024)+Q(6, 8)+3*(a+b+c)
assert [a, b] == list(map(Q, data['early']['8']))
assert [c, d] == list(map(Q, data['credits']['8']))
assert d > Q(536628226009, 72000000000)
print('Forward verification', a, b, c, d, float(d))
