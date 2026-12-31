"""Independent rational check using labeled maps and pairwise squared differences."""
from fractions import Fraction as Q
from functools import cache
from itertools import product, combinations
from pathlib import Path
import json

S = 10**9
A, B, C, D = 33000000, 48300000, 300000000, 3600000
R, L, J, K = 50371443, 50510951, 789297659, 110114
signs = (-1, 1)
rows = tuple(product(signs, repeat=2))
transfer = {'0012': 2908000, '0101': 2133000, '0102': 439000, '0121': 1066000}


def pattern(seq):
    table = {}
    return ''.join(str(table.setdefault(a, len(table))) for a in seq)


def labels(n):
    ans = sorted({pattern(a) for a in product(range(4), repeat=n)})
    assert len(ans) == (15 if n == 4 else 2795)
    return ans


small, large = labels(4), labels(8)
pairs = list(product(small, repeat=2))


def law(x, v):
    return [(7 if x == a else 1)*(7 if v == b else 1) for a, b in rows]


def fee(g, w):
    groups = {}
    for a, b in zip(g, w, strict=True):
        groups[a] = groups.get(a, 0)+b
    n = len(groups)
    return 25000000*(sum(w) if n == 4 else sum(w)-max(groups.values()) if n == 3 else 0)


def error(g, w, y):
    result = Q(0)
    for cell in set(g):
        ids = [i for i, a in enumerate(g) if a == cell]
        if len(ids) > 1:
            top = sum(w[i]*w[j]*(y[i]-y[j])**2 for i, j in combinations(ids, 2))
            result += Q(top, 50176*sum(w[i] for i in ids))
    return result


def lost(g, w):
    return sum(n for i, n in enumerate(w) if g[i] == g[i ^ 2])


def blind(g):
    return g[0] == g[1] and g[2] == g[3]


@cache
def support(col):
    return [f for f in small if all(f[i] != f[j] or col[i] == col[j]
                                    for i, j in combinations(range(4), 2))]


@cache
def odd(v, x, mixed, b):
    xs = signs if mixed else (1,)
    w = [k*(7 if a == x else 1) for a in xs for k in law(1, v)]
    y = [112*a+4*z+81*r for a in xs for z, r in rows]
    result = {h: S for h in small}
    for g in (large if mixed else small):
        val = fee(g, w)+S*error(g, w, y)+b*lost(g, w)
        for h in support(g[:4]):
            if not mixed or h in support(g[4:]):
                result[h] = min(result[h], val/sum(w))
    return {h: val+Q(fee(h, w[:4]), sum(w[:4])) for h, val in result.items()}


@cache
def price(m):
    return min(k+transfer.get(h, 0) for h, k in odd(0, 1, m, B).items())


def coupled():
    w = law(1, 0)*2
    values = [4*z+81*v for z, v in rows]*2
    best = S
    for g in large:
        val = (fee(g, w)+S*error(g, w, values)+B*lost(g, w))/sum(w)
        for a, b in product(support(g[:4]), support(g[4:])):
            # Charge only if both h tables separate Z at the actual V.
            penalty = 0
            for j in (2, 3):
                if a[j] != a[j-2] and b[j] != b[j-2] and g[j] == g[j+4]:
                    penalty += 12500000 if g[j-2] == g[j+2] else 8000000
            first = sum(Q(fee(h, w[:4]), 16) for h in (a, b))/2
            repeat = sum(odd(0, 1, False, B)[h] for h in (a, b))/2
            full = (val+penalty+first+7*repeat)/8
            best = min(best, full+Q(transfer.get(a, 0)+transfer.get(b, 0), 2))
    return best


def buckets(h, idx):
    bins = {}
    for j in idx:
        bins.setdefault(h[j], []).append(j)
    for d in (2, 1, 3):
        chosen = [(i, j) for cell in bins.values() for i, j in combinations(cell, 2)
                  if (i ^ j) == d]
        if chosen:
            return chosen+[(i,) for i in idx if all(i not in p for p in chosen)]
    return [(i,) for i in idx]


@cache
def feasible(indices, g):
    allowed = [set(small), set(small)]
    for i, row in enumerate(indices):
        allowed[row % 2].intersection_update(support(g[4*i:4*i+4]))
    return list(product(*allowed))


@cache
def column(t, u, y, w, idx):
    # Keep the two incoming treatments side by side. Costs are unnormalized.
    targets = [4*(a+rows[i][0])+81*(b+rows[i][1]) for i in idx for a, b in rows]
    future = [81*(a+rows[i][0]) for i in idx for a, _ in rows]
    mass = [law(y, w)[i]*n for i in idx for n in law(1, u)]
    risk = [{k: 10**16 for k in pairs} for _ in range(2)]
    a, c, d = (28875000, C, D) if t == 1 else (R, J, K)
    for g in (large if len(idx) == 2 else small):
        raw = error(g, mass, targets)
        val = fee(g, mass)
        if len(idx) == 2 and idx[0] % 2 == idx[1] % 2:
            val += c*error(list(zip(g, [0, 1]*(len(g)//2))), mass, future)-d*sum(mass)
        else:
            val += a*lost(g, mass)
        for r, scale in zip(risk, (S, S-C)):
            total = val+raw*scale
            for k in feasible(idx, g):
                r[k] = min(r[k], total)
    return risk


@cache
def menu(t, u, y, w, case, upgrade=0):
    wt = law(y, w)
    ids = [i for i in range(4) if case != 'repeat' or rows[i][1] == w]
    n = [sum(wt[i] for i in ids if i % 2 == k) for k in (0, 1)]
    p = law(1, u)
    opts = []
    for reserved in range(1+int(case == 'usual')):
        first = {}
        for f in small:
            base = Q(fee(f, p), sum(p))
            if t == 1:
                base += (upgrade if upgrade and f in ('0011', '0012') else
                         sum(price(f[i] == f[i+2]) for i in (0, 1))/2)
            else:
                base += Q(11000000*lost(f, p), sum(p))
                if case == 'usual':
                    base += D if reserved else -A*blind(f)
            first[f] = base
        totals = {k: sum(m*first[f] for m, f in zip(n, k))*sum(p) for k in pairs}
        scores = {}
        for h in small:
            parts = [column(t, u, y, w, g)[reserved] for g in buckets(h, ids)]
            scores[h] = min(totals[k]+sum(r[k] for r in parts) for k in pairs)/(sum(n)*sum(p))
        opts.append(scores)
    return {h: min(v[h] for v in opts) for h in small}


def verify(real, floor):
    assert 0 <= real-floor < 6, (real, floor)


def main():
    d = json.loads(Path('bound.json').read_text())
    full = coupled()
    for name, change in [('opening', full), ('no_charge', 0)]:
        for y, integer in zip(signs, d[name], strict=True):
            vals = menu(1, 0, y, 0, 'start', change)
            verify(min(v-transfer.get(pattern(h[::-1]) if y < 0 else h, 0)
                       for h, v in vals.items()), integer)
    assert len(d['middle']) == 8
    for item, context in zip(d['middle'], product(signs, repeat=3), strict=True):
        y, w, x = context
        assert tuple(item['context']) == context
        scores = {}
        for h in small:
            r = pattern(h[::-1]) if y == -1 else h
            scores[h] = min(odd(w*y, x*y, m, L)[r]-11000000*m for m in range(2))-B*blind(h)
        verify(min(scores[h]+v for h, v in menu(2, 0, y, w, 'fair').items()), item['both'])
        for i, u in enumerate(signs):
            usual = menu(2, u, y, w, 'usual')
            repeat = menu(2, 0, y, w, 'repeat')
            mix = menu(2, u, y, 0, 'balanced')
            verify(min(scores[h]+usual[h] for h in small), item['ordinary'][i])
            verify(min(scores[h]+(3*repeat[h]+mix[h])/4 for h in small), item['partial'][i])
        assert 2*item['both']-sum(item['ordinary']) >= 50000000
        assert sum(item['partial'])-sum(item['ordinary']) >= 32000000
    for i, u in enumerate(signs):
        p = law(1, u)
        val = S
        for g in small:
            loss = error(g, p, [4*a+81*b for a, b in rows])/sum(p)
            for f in support(g):
                bits = Q(fee(f, p)+fee(g, p)+6696429*lost(f, p), sum(p))
                val = min(val, bits+min(S*loss-R*blind(f), (S-J)*loss+K))
        verify(val, d['even3'][i])
    for (v, x), value in zip(rows, d['odd3'], strict=True):
        verify(min(n-6696429*m-L*blind(h) for m in range(2)
                   for h, n in odd(v, x, m, 0).items()), value)
    per = sum(Q(sum(d[k]), len(d[k])) for k in ('opening', 'even3', 'odd3'))
    per += Q(sum(sum(item['ordinary']) for item in d['middle']), 16)
    assert Q(d['lower']) == Q(6357, 1024)+3*per/S
    assert Q(d['shortfall']) == Q(5199, 784)-Q(d['lower'])
    print('All rational local minima verified. Coupled odd minimum in billionths', full)
    print('Global lower', d['lower'], 'shortfall', d['shortfall'])


if __name__ == '__main__':
    main()
