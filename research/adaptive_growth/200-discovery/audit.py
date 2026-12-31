"""Check all local minima with set partitions, binary tree recursion and pair distances."""
from functools import cache
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json

import paths
import side
import detour

S = 10**12
B = (0, 1)


@cache
def split(ids):
    # Choose the entire block containing the smallest remaining row.
    if not ids:
        return [()]
    return [((ids[0],)+extra,)+rest for n in range(len(ids))
            for extra in combinations(ids[1:], n)
            for rest in split(tuple(i for i in ids[1:] if i not in extra))]


def key(p, n):
    return tuple(next(j for j, block in enumerate(p) if i in block) for i in range(n))


@cache
def tree(weights, depth):
    # Weighted path length in a depth-limited binary tree, root at zero.
    if len(weights) == 1:
        return 0
    assert depth and len(weights) <= 2**depth
    half = 1 << (depth-1)
    return sum(weights)+min(tree(weights[:i], depth-1)+tree(weights[i:], depth-1)
                            for i in range(max(1, len(weights)-half), min(len(weights)-1, half)+1))


def rate(p, w, depth):
    weights = tuple(sorted(sum(w[i] for i in cell) for cell in p))
    return (tree(weights, depth)-sum(weights))*(S//40) if len(weights) > 1 else 0


def loss_fn(w, values):
    @cache
    def loss(cell):
        if len(cell) <= 1:
            return 0
        pairs = sum(w[i]*w[j]*(values[i]-values[j])**2 for i, j in combinations(cell, 2))
        return S*pairs//(224**2*sum(w[i] for i in cell))
    return loss


def record(book, k, v):
    book[k] = min(book.get(k, v), v)


def law(b, r):
    return 7 if b == r else 1


def signs(b):
    return 2*b-1


def check_even(n, u, caps):
    a, b = paths.AB[n]
    rows = list(product(B, repeat=2))
    w = [law(x, 0)*law(y, u) for x, y in rows]
    loss = loss_fn(w, [a*signs(x)+b*signs(y) for x, y in rows])
    out = [{}, {}]
    for group in split(tuple(range(4))):
        f = key(group, 4)
        for joint in split(tuple(range(len(group)))):
            # Group first words into second words.
            p = tuple(tuple(i for label in cell for i in group[label]) for cell in joint)
            g = key(p, 4)
            value = rate(group, w, caps[0])+rate(p, w, caps[1])+sum(map(loss, p))
            flags = tuple((f[c] == f[c+2], g[c] == g[c+2]) for c in B)
            for force in B:
                if not force or f[0] == f[1] and f[2] == f[3]:
                    record(out[force], flags, value//sum(w))
    assert list(map(dict, paths.even(n, u, *caps))) == out


@cache
def odd_shapes(merge):
    out = []
    for p in split(tuple(range(8))):
        if not merge and any(cell[0] < 4 <= cell[-1] for cell in p):
            continue
        labels = key(p, 8)
        allowed = []
        # Explicitly test the first partitions for sufficiency.
        for h in split(tuple(range(4))):
            if all(len({labels[i+off] for i in cell}) == 1 for off in (0, 4) for cell in h):
                allowed.append(h)
        flags = tuple(sum((1 << x) for x in B if labels[4*x+v] == labels[4*x+v+2]) for v in B)
        out.append((p, allowed, flags))
    return out


def check_odd(n, z, v, caps, merged):
    a, b = paths.AB[n]
    rows = list(product(B, repeat=3))
    w = [law(x, 0)*law(y, z)*law(l, v) for x, y, l in rows]
    marginal = [w[i]+w[i+4] for i in range(4)]
    loss = loss_fn(w, [112*signs(x)+a*signs(y)+b*signs(l) for x, y, l in rows])
    out = [{}, {}]
    for g, allowed, flags in odd_shapes(merged):
        if merged and len(g) > 2**caps[1]:
            continue
        fee = rate(g, w, caps[1]) if merged else sum(
            rate([cell for cell in g if cell[0]//4 == x], w, caps[1]) for x in B)
        value = fee+sum(map(loss, g))
        for h in allowed:
            hkey = key(h, 4)
            bill = (rate(h, marginal, caps[0])+value)//sum(w)
            record(out[0], flags, bill)
            if hkey[0] == hkey[1] and hkey[2] == hkey[3]:
                record(out[1], flags, bill)
    assert out == [{(d, e): c for d, e, c in row} for row in paths.odd(n, z, v, *caps, merged)]


@cache
def scalar_shapes(short):
    n = 4 if short else 8
    return [(p, key(p, n)) for p in split(tuple(range(n))) if len(p) <= 4]


def check_scalar(kind, t, lag, extra, caps):
    short = kind == 'plain'
    rows = list(product((0,) if short else B, B, B))
    w = [law(s, extra)*law(x, 0)*law(l, lag) for s, x, l in rows]
    loss = loss_fn(w, [28*signs(x)+63*(signs(l)+(signs(s) if kind == 'even' else 0))
                       for s, x, l in rows])
    later = loss_fn(w, [252*signs(x)+189*signs(s) for s, x, l in rows])
    out, emp = {}, [{} for _ in range(4)]
    for p, k in scalar_shapes(short):
        total = sum(rate(p, w, c) for c in caps)+sum(map(loss, p))
        if kind == 'odd' and t < 3:
            total += sum(later(tuple(i for i in cell if i % 2 == b)) for cell in p for b in B)//16
        missed = sum(w[i] for i in range(len(w)) if k[i] == k[i ^ 2])
        gone = [s for s in (range(1) if short else B)
                if all(k[s*4+2*x] == k[s*4+2*x+1] for x in B)]
        amount = sum(w[i] for i in range(len(w)) if i//4 in gone)
        record(out, (missed, amount), total)
        for force in range(4):
            if all(s in gone for s in B if force & (1 << s)):
                record(emp[force], missed, total)
    assert (out, sum(w)) == side.frontier(kind, t, caps, lag, extra)
    if kind == 'odd':
        assert (emp, sum(w)) == detour.menu(0, extra, lag, *caps, t < 3)


def verify_tables():
    assert [len(split(tuple(range(i)))) for i in (4, 8)] == [15, 4140]
    assert paths.AB == {2: (28, 63), 3: (4, 81)}
    runs = 0
    for caps in product((2, 3), repeat=2):
        for n, r in product((2, 3), (None, 0, 1)):
            check_even(n, r, caps)
            for z, m in product(B, repeat=2):
                check_odd(n, z, r, caps, m)
                runs += 1
        for t, kind in product((1, 2, 3), ('plain', 'even', 'odd')):
            refs = (None,) if t == 1 else B
            for r, q in product(refs, (None,) if kind == 'plain' else refs):
                check_scalar(kind, t, r, q, caps)
    print('Local tables verified, including', runs, 'odd menus.')



def weighted(values, ref):
    return sum(law(i, ref)*values[i] for i in B)//(2 if ref is None else 8)


@cache
def test_pair(n, t, caps, empty, nxt, extra):
    # Treat the proposed credits as certificates. For each reference
    # context subtract today's credit and verify the baseline still holds.
    if extra and empty & 4:
        base, credit = detour.empty_stage(t, caps, empty, nxt)
    else:
        base, credit = paths.stage(n, t == 1, caps, empty, nxt)
    for i, j in enumerate([0, 2, 1, 3, 4, 6, 5, 7]):
        assert 0 <= credit[i] == credit[j]
        assert all(credit[i] <= credit[i | k] for k in range(8))
    refs = (None,) if t == 1 else B
    recovered = []
    for z, v, u in product(B, refs, refs):
        vals = []
        if extra and empty & 4:
            px = min(8*nxt[1]//7, 8*nxt[2], nxt[3])
            for d in range(4):
                assert px*(7*(d & 1)+(d >> 1)) <= 8*nxt[d]
            tables, den = detour.menu(z, u, v, caps[0], caps[1], t < 3)
            innov = (S*63**2*(16 if t == 1 else 7))//(16*224**2)
            for state in range(8):
                menu = tables[(empty | state) & 3]
                vals.append(min(c+px*k for k, c in menu.items())//den+innov-credit[state])
        else:
            odd = {}
            for m, e, flag in product(B, repeat=3):
                rows = paths.odd(n, z, v, *caps[:2], m)[flag]
                odd[m, e, flag] = min(c+weighted([nxt[4*e+r], nxt[4*e+s]], v)
                                      for r, s, c in rows)
            for state in range(8):
                must = state | empty
                es = paths.even(n, u, *caps[1:])[int(must >= 4)]
                fees = []
                for flags, c in es:
                    branch = [odd[m, e, (must >> i) & 1] for i, (m, e) in enumerate(flags)]
                    fees.append(c+weighted(branch, u))
                vals.append(min(fees)-credit[state])
        recovered.append(min(vals))
    assert base == sum(recovered)//len(recovered)
    return base, credit


@cache
def test_scalar(kind, t, caps, empty, nxt):
    base, credit = side.local(kind, t, caps, empty, nxt)
    if kind == 'innovation':
        assert credit == 0 and base == (S*63**2*(16 if t == 1 else 7))//(16*224**2)
        return base, credit
    assert credit >= 0 and (not empty or credit == 0)
    refs = (None,) if t == 1 else B
    rows = []
    for lag, other in product(refs, (None,) if kind == 'plain' else refs):
        menu, den = side.frontier(kind, t, caps, lag, other)
        rows.append(min(c+nxt*d-credit*l for (d, l), c in menu.items()
                        if not empty or l == den)//den)
    assert sum(rows)//len(rows) == base
    return base, credit


def load(name):
    return json.loads(Path(name+'.json').read_text())


def masks():
    early = load('prior/88-discovery/layouts')['storage']
    levels = load('paths')
    levels.update(via=load('detour'), combined=load('side'))
    for p in range(64):
        cap = [2+int(c) for c in format(p, '06b')[::-1]]*2
        low = {title: [] for title in levels}
        for m in range(64):
            empty = [c == '0' for c in format(m, '06b')[::-1]]*2
            for title in levels:
                n = 3 if title.startswith('3') else 2
                total = 0
                future = [(0,)*8]*6
                for t in (3, 2, 1):
                    if title == 'combined':
                        if t == 3:
                            future = [0]*6
                        for j in range(6):
                            k = 'plain'
                            if empty[j+1]:
                                k = 'odd' if j % 2 else 'even'
                            if empty[j] and j % 2 == 0:
                                k = 'innovation'
                            v, future[j] = test_scalar(k, t, tuple(sorted(cap[j+1:j+3])),
                                                       empty[j], future[j])
                            total += v
                    else:
                        for j in (1, 3, 5):
                            blocked = 3*empty[j]+4*empty[j+1]
                            v, future[j] = test_pair(n, t, tuple(cap[j+1:j+4]), blocked,
                                                     future[j], title == 'via')
                            total += v
                    future = future[2:]+future[:2] if not title.endswith('local') else [(0,)*8]*6
                bill = Q(total, S)+Q(6453 if n == 2 else 5589, 1024)+Q(m.bit_count(), 8)
                if title == 'via':
                    bill = max(bill, low['2path'][-1])
                if title == 'combined':
                    bill = max(bill, low['via'][-1])
                low[title].append(max(bill, Q(early[m][n-2])))
        for title, seq in low.items():
            report = levels[title][p]
            assert Q(report['floor']) == min(seq)
            assert report['masks'] == [i for i, x in enumerate(seq) if x == min(seq)]
    print('All storage masks, port placements, transfer inequalities and minimizing mask ties verified.')


if __name__ == '__main__':
    verify_tables()
    masks()
