"""Second enumeration with cell pairs and unrounded costs. No verifier imports."""
from fractions import Fraction as Q
from functools import cache
from itertools import product, combinations
from pathlib import Path
import json

S = 10**9
B = (-1, 1)
INPUTS = tuple(product(B, repeat=2))
E = 25_000_000
M = {2: 10_000_000, 3: 6_700_000}
A = 50_000_000
D = 120_000


@cache
def partitions(n):
    # Start from every labeled map. Keep each fiber pattern once.
    labels = set()
    for f in product(range(4), repeat=n):
        if f[0] == 0:
            labels.add(tuple(f.index(i) for i in f))
    assert len(labels) == {4: 15, 8: 2795}[n]
    return sorted(labels)


def mass(ref, x):
    return 7 if ref == x else 1


def fees(f, p):
    count = [sum(w for j, w in zip(f, p) if j == k) for k in set(f)]
    return E*(0 if len(count) < 3 else sum(p)-(max(count) if len(count) == 3 else 0))


def error(f, p, v, aux=None):
    # Sum over unordered pairs with the same observation.
    cells = {}
    for i, k in enumerate(f):
        cells.setdefault((k, aux[i] if aux else 0), []).append(i)
    total = Q(0)
    for cell in cells.values():
        if len(cell) < 2:
            continue
        numer = sum(p[i]*p[j]*(v[i]-v[j])**2 for i, j in combinations(cell, 2))
        total += Q(S*numer, 224**2*sum(p[i] for i in cell))
    return total


def blind(f):
    return f[0] == f[1] and f[2] == f[3]


def lost(f, p):
    return sum(w for i, w in enumerate(p) if f[i ^ 2] == f[i])


def first_tables(second):
    # A common four-row first function must support every slice.
    for f in partitions(4):
        if all(second[i+offset] == second[j+offset]
               for i, j in combinations(range(4), 2) if f[i] == f[j]
               for offset in range(0, len(second), 4)):
            yield f


@cache
def compatible(g):
    return tuple(first_tables(g))


def even(t, ref):
    p = tuple(mass(1, x)*mass(ref, u) for x, u in INPUTS)
    options = [((0, 0), 1, 0)]
    if t == 2:
        options += [((y, 0), 7, 12_000_000) for y in B]
        options += [((0, w), 7, 11_000_000) for w in B]
        options += [(pair, 49, 1_700_000) for pair in INPUTS]
    best = None
    for (y, w), ratio, credit in options:
        coupled = y and not w
        rows = [(x, u, d*y, d*w) for d in ((1, -1) if credit else (1,))
                for x, u in INPUTS]
        totals = tuple(n*ratio for n in p)+(p if credit else ())
        current = [4*(x+a)+81*(u+b) for x, u, a, b in rows]
        future = [81*(x+a) for x, u, a, b in rows]
        n = sum(totals)
        for j in partitions(len(rows)):
            err = error(j, totals, current)
            bill = fees(j, totals)-credit*n
            if coupled:
                bill += Q(79, 100)*error(j, totals, future, [s[1] for s in rows])-D*n
            elif t == 2:
                bill += A*lost(j, totals)
            # Minimize the first fee and the transfer jointly in each W slice.
            if t == 2:
                slices = [(j, ratio+1)] if coupled else [(j[:4], ratio)]
                if w:
                    slices.append((j[4:], 1))
                first = sum(k*min(fees(f, p)+M[t]*lost(f, p) for f in compatible(js))
                            for js, k in slices)
                val = (bill+err+first)/n
            else:
                val = min((bill+fees(f, p)+M[t]*lost(f, p)+min(
                    err-A*n*blind(f), Q(21, 100)*err+D*n))/n for f in compatible(j))
            if best is None or val < best:
                best = val
    return best


def pair_charge(h, p):
    for step, price in ((2, 12_000_000), (1, 11_000_000), (3, 1_700_000)):
        paired = sum(w for i, w in enumerate(p)
                     if h[i] == h[i ^ step] and (step != 3 or w != p[i ^ step]))
        if paired:
            return price*paired
    return 0


def odd(t, v0, x0):
    best = None
    p = tuple(mass(1, z)*mass(v0, v) for z, v in INPUTS)
    for m in (0, 1):
        xs = B if m else (x0,)
        totals = [n*mass(x0, x) for x in xs for n in p]
        target = [112*x+4*z+81*v for x in xs for z, v in INPUTS]
        for g in partitions(len(target)):
            fee = min(fees(h, p)+(pair_charge(h, p) if t == 2 else -A*sum(p)*blind(h))
                      for h in compatible(g))
            bill = fees(g, totals)+error(g, totals, target)
            if t == 2:
                bill += A*lost(g, totals)
            val = bill/sum(totals)+Q(fee, sum(p))-m*M[t]
            if best is None or val < best:
                best = val
    return best


if __name__ == '__main__':
    ledger = json.loads(Path('bounds.json').read_text())
    for t in (2, 3):
        for key, values in [
            ('even', [even(t, u) for u in (B+(0,) if t == 2 else B)]),
            ('odd', [odd(t, v, x) for v, x in INPUTS]),
        ]:
            name = key+str(t)
            assert all(0 <= real-integer < 2 for real, integer in
                       zip(values, ledger[name], strict=True))
            print(name, 'exact in billionths', *(str(z) for z in values))
