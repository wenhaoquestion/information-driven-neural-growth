"""Reconstruct with #136's labeled maps and rational pairwise squared distances."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

from verify import (S, signs, rows, small, large, pairs, pattern, law, fee, error,
                    lost, blind, odd, support, buckets, feasible, verify)

data = json.loads(Path('floor.json').read_text())
M, R, B = 11000000, 50371443, 50510951
D, C = 2700000, 300000000


def reflect(h, y):
    return h if y > 0 else pattern(h[::-1])


def readout(h, v, x):
    return min(odd(v, x, k, B)[h]-k*M for k in (False, True))


def check_diag():
    for v, x, a, d, lower, rate in data['diagonals']:
        w = law(1, v)
        wt = [k*t for k in (a, d) for t in w]
        target = [112*r*x+4*z+81*j for r in signs for z, j in rows]
        ref = {p: max(readout(h, v, x)-Q(fee(h, w), 64) for h in support(p))
               for p in small}
        margin = min((Q(fee(g, wt)+B*lost(g, wt)+S*error(g, wt, target), 64)
                      -a*ref[pattern(g[:4])]-d*ref[pattern(g[4:])])/64 for g in large)
        # Baseline floors can raise the certified difference by < 1 unit.
        assert abs(lower-margin) < 3 and margin > rate == (2187500 if a == 7 else 1300000)


@cache
def children(f):
    return {''.join(p[int(i)] for i in f) for p in small}


def last():
    terminal = data['terminal']
    for u, lower in zip(signs, terminal['even'], strict=True):
        w = law(1, u)
        y = [4*x+81*q for x, q in rows]
        verify(min(Q(fee(g, w)+fee(f, w)+6696429*lost(f, w)+S*error(g, w, y), 64)
                   - R*blind(f) for g in small for f in support(g)), lower)
    for (v, x), lower in zip(rows, terminal['odd'], strict=True):
        verify(min(n-6696429*k-B*blind(h) for k in (0, 1)
                   for h, n in odd(v, x, k, 0).items()), lower)
    future = {}
    for y, xi in rows:
        w = [a*b for a in law(y, 1) for b in ([7, 1] if xi == -1 else [1, 7])]
        target = [81*(x+z)+4*r for z, x in rows for r in signs]
        prices = {g: fee(g, w)+S*error(g, w, target) for g in large}
        for f in large:
            collisions = sum(m for i, m in enumerate(w) if f[i] == f[i ^ 1])
            t = Q(fee(f, w)+6696429*collisions+min(prices[pattern(g)] for g in children(f)), 512)
            for p in support(pattern(list(zip(f[::2], f[1::2])))):
                future[y, p] = min(future.get((y, p), S), t-6835937)
    for y, p in product(signs, small):
        verify(future[y, p], terminal['supplement'][p][signs.index(y)])
    return future


def bonus(f, u):
    if not u or lost(f, [1]*4):
        return 0
    i = int(u > 0)
    if f[i] == f[3-i]:
        return 2187500
    return 1300000 if f[1-i] == f[2+i] else 0


def credit(z, w):
    return 36000000 if z == w else 29700000


def loss(u, w):
    return 50700000 if u == w else 53500000


@cache
def group(t, u, y, w, idx):
    wt = [law(y, w)[i]*a for i in idx for a in law(1, u)]
    target = [4*(x+rows[i][0])+81*(a+rows[i][1]) for i in idx for x, a in rows]
    later = [81*(x+rows[i][0]) for i in idx for x, a in rows]
    costs = [{p: 10**16 for p in pairs} for _ in range(2)]
    fresh = len(idx) == 2 and idx[0] % 2 == idx[1] % 2
    for j in (large if len(idx) == 2 else small):
        raw = error(j, wt, target)
        val = fee(j, wt)
        if t == 1 and fresh:
            val += C*error(list(zip(j, [0, 1]*4)), wt, later)-D*sum(wt)
        elif fresh:
            val += sum(sum(wt[i::2])*future[y, pattern(j[i::2])] for i in (0, 1))
        elif t == 1:
            val += sum(credit(rows[k][0], y)*7*lost(j[4*i:4*i+4], wt[4*i:4*i+4])//8
                       for i, k in enumerate(idx))
        else:
            val += R*lost(j, wt)
        for table, scale in zip(costs, (S, S-C)):
            n = val+scale*raw
            for p in feasible(idx, j):
                table[p] = min(table[p], n)
    return costs


@cache
def even(u, y, w, mode):
    p, q = law(1, u), law(y, w)
    ids = [i for i in range(4) if mode != 'repeat' or rows[i][1] == w]
    n = sum(q[i] for i in ids)*sum(p)
    best = {h: S for h in small}
    for k in range(1+(mode == 'usual')):
        start = {}
        for f, z in product(small, signs):
            v = fee(f, p)+M*lost(f, p)+sum(p)*bonus(f, u)
            if mode == 'usual':
                v += sum(p)*(D if k else -credit(z, w)*blind(f))
            start[z, f] = v
        first = {r: sum(start[rows[i][1], r[i % 2]]*q[i] for i in ids) for r in pairs}
        for h in small:
            parts = [group(2, u, y, w, g)[k] for g in buckets(h, ids)]
            best[h] = min(best[h], min(Q(first[r]+sum(v[r] for v in parts), n) for r in pairs))
    return best


@cache
def hidden(u, w):
    wt = [a*t for a in ([7, 1] if w < 0 else [1, 7]) for t in law(1, u)]
    target = [4*x+81*(a+z) for z in signs for x, a in rows]
    second = {}
    for j in large:
        v = fee(j, wt)+R*lost(j, wt)
        r = error(j, wt, target)
        second[j] = (v+S*r, v+(S-C)*r+512*D)
    best = S
    for f in large:
        first = fee(f, wt)+M*lost(f, wt)
        give = 0
        for i, z in enumerate(signs):
            a, b = f[4*i:4*i+4], sum(wt[4*i:4*i+4])
            first += b*bonus(a, u)
            give += b*credit(z, w)*blind(a)
        v = min(min(second[pattern(j)][0]-give, second[pattern(j)][1]) for j in children(f))
        best = min(best, (first+v)/Q(512))
    return best


def common():
    p, q = law(1, -1), law(1, 1)
    target = [4*x+81*a for x, a in rows]*2

    def price(j, wt):
        return min(fee(f, wt)+M*lost(f, wt) for f in support(j))
    return min(Q(fee(j, p+q)+R*lost(j, p+q)+price(j[:4], p)+price(j[4:], q)
                 +S*error(j, p+q, target), 128) for j in large)


def check_two():
    joint = common()
    verify(joint, data['joint'])
    for r, (y, w, x) in zip(data['middle'], product(signs, repeat=3), strict=True):
        assert r['context'] == [y, w, x]
        o = {h: readout(reflect(h, y), y*w, y*x) for h in small}
        net = {h: o[h]-44000000*blind(h) for h in small}
        verify(min(net[h]+v for h, v in even(0, y, w, 'all').items()), r['full'])
        clean, bad, bare = [], [], []
        for k, u in enumerate(signs):
            e = even(u, y, w, 'usual')
            verify(min(e[h]+o[h] for h in small), r['ordinary'][k])
            verify(min(e['0000']+o['0000'], hidden(u, w)+o['0011']), r['erased'][k])
            assert r['erased'][k]-r['ordinary'][k] >= loss(u, w)
            verify(min(net[h]+(even(u, y, 0, 'all')[h]+3*even(0, y, w, 'repeat')[h])/4
                       for h in small), r['partial'][k])
            e = even(u, y, w, 'all')
            i = rows.index((y, w))
            clean.append(min(e[h]+o[h] for h in small))
            bad.append(min(e[h]+o[h] for h in small if len(set(h)) != 3 or h[i] == h[i ^ 2]))
            bare.append(min(e.values()))
        verify(min(bad[i]+clean[1-i] for i in (0, 1))/2, r['unusual'])
        verify(sum(clean)/2+Q(25000000*17, 64), r['distinct'])
        verify(min(o.values())+joint*49/64, r['identical'])
        verify(sum(bare)/2+Q(S*7*81**2, 16*224**2)-17500000, r['parity'])
        ref = Q(sum(r['ordinary']), 2)
        assert r['full']-ref >= 25200000 and Q(sum(r['partial']), 2)-ref >= 17800000
        assert min(r['unusual'], r['distinct'], r['identical'])-ref >= 4000000
        assert r['parity']-ref >= 14000000

def tariff(h, same):
    return 2800000 if h == '0012' else (same*{'0101': 1170000, '0121': 105000}.get(h, 0))


def change(w, parity):
    wt = law(1, 0)*2
    y = [4*z+81*v for z, v in rows]*2
    best = S
    for g in large:
        price = Q(fee(g, wt)+S*error(g, wt, y), 32)
        for a, b in product(support(g[:4]), support(g[4:])):
            extra = 0
            for i in (0, 1):
                left, right = g[i:4:2], g[4+i::2]
                d = [k[0] == k[1] for k in (left, right)]
                same = left[1] == right[1]
                exposed = a[i] != a[i+2] and b[i] != b[i+2]
                if same and exposed:
                    extra += (12600000 if left == right else 8900000)+11000000*sum(d)
                elif any(d):
                    extra += sum(loss(z, w)//4 for z, k in zip(signs, d) if k)
                else:
                    assert exposed
                    extra += 7000000 if parity and left == right[::-1] else 2000000
            repeat = sum(odd(0, w, 0, loss(z, w))[h] for z, h in zip(signs, (a, b)))
            hcost = Q(fee(a, wt[:4])+fee(b, wt[:4]), 32)
            tr = sum(tariff(h, z == w) for z, h in zip(signs, (a, b)))
            best = min(best, (7*repeat+2*(price+hcost+extra)+8*tr)/16)
    return best


def check_one(case):
    costs = {}
    for w in signs:
        ch = change(w, case == 'parity')
        for f in small:
            val = ch if f in ('0011', '0012') else sum(
                min(v+tariff(h, z == w) for h, v in odd(0, w, f[i] == f[i+2], loss(z, w)).items())
                for i, z in enumerate(signs))/2
            costs[w, f] = val+Q(fee(f, law(1, 0)), 16)
    for rec, y in zip(data['results'][case]['first'], signs, strict=True):
        values = {}
        for h in small:
            parts = [group(1, 0, y, 0, g)[0] for g in buckets(h, range(4))]
            for p in pairs:
                n = sum(r[p] for r in parts)
                v = Q(n, 256)+(costs[-1, p[0]]+costs[1, p[1]])/2
                values[(h,)+p] = v-tariff(reflect(h, y), y == 1)
        verify(min(values.values()), rec['floor'])
        assert [list(p) for p, v in values.items() if v == min(values.values())] == rec['ties']


def totals():
    t = data['terminal']
    tail = Q(sum(t['even']), 2)+Q(sum(t['odd']), 4)
    tail += Q(sum(sum(v['ordinary']) for v in data['middle']), 16)
    for case, r in data['results'].items():
        check_one(case)
        value = Q(6357, 1024)+3*(Q(sum(v['floor'] for v in r['first']), 2)+tail)/S
        assert value == Q(r['lower']) == Q(5199, 784)+Q(r['minus_switch'])
        print(case, value, 'minus switch', r['minus_switch'])
    assert Q(data['results']['parity']['minus_switch']) > 0


if __name__ == '__main__':
    check_diag()
    future = last()
    check_two()
    totals()
