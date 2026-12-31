"""Second verifier using #200's subset partitions, binary trees and pair distances."""
from functools import cache
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, 'prior/200-discovery')
import audit as v

S, BIG = 10**9, 10**10
B = (-1, 1)
FOUR = tuple(product(B, repeat=2))
WORDS = v.split(tuple(range(4)))
ORD = {h: k for k, h in enumerate(WORDS)}
ID = range(15)
ZERO = (0,)*5
BLIND = tuple(all(any(i in cell and i+1 in cell for cell in h) for i in (0, 2)) for h in WORDS)
M3, A3, B3 = 6696429, 50371443, 50510951


def read(name):
    return json.loads(Path(name+'.json').read_text())


def fee(word, w, cap):
    return v.rate(word, w, cap)//1000


def var(word, loss):
    return sum(map(loss, word))//1000


def lost(word, w, step=2):
    return sum(w[i] for cell in word for i in cell if i ^ step in cell)


def mass(ref):
    return tuple(v.law(x, ref[0])*v.law(r, ref[1]) for x, r in FOUR)


@cache
def shapes(size):
    return [(p, v.key(p, size)) for p in v.split(tuple(range(size)))]


def continuations(word):
    for labels in v.split(tuple(range(len(word)))):
        yield tuple(tuple(k for c in label for k in word[c]) for label in labels)


@cache
def refine(names):
    return tuple(i for i, f in enumerate(WORDS) if
                 all(len({names[k] for k in cell}) == 1 for cell in f))


@cache
def support(cols, group):
    ids = []
    for b in B:
        pos = [r for r, g in enumerate(group) if FOUR[g][1] == b]
        ids.append(refine(tuple(tuple(cols[4*r+i] for r in pos) for i in range(4))))
    return tuple(15*i+j for i, j in product(*ids))


@cache
def terminal(y):
    best = {v.key(h, 4): BIG for h in WORDS}
    for xi in B:
        states = list(product(B, repeat=3))
        w = [v.law(r, y)*v.law(x, 1)*v.law(t, xi) for r, x, t in states]
        loss = v.loss_fn(w, [81*(r+x)+4*t for r, x, t in states])
        for f, labels in shapes(8):
            first = fee(f, w, 3)+M3*lost(f, w, 1)
            tail = min(fee(j, w, 2)+var(j, loss) for j in continuations(f) if len(j) <= 4)
            # Varying a lag pair within a J slice must not change either
            # first word when the final fresh bit is fixed.
            for h in WORDS:
                if all(len({labels[2*i+r] for i in cell}) == 1 for cell in h for r in (0, 1)):
                    v.record(best, v.key(h, 4), (first+tail)//sum(w)-6835937)
    return best


def final():
    for u in B:
        w = mass((1, u))
        loss = v.loss_fn(w, [4*x+81*r for x, r in FOUR])
        result = min((fee(f, w, 3)+fee(j, w, 3)+M3*lost(f, w)+var(j, loss))//64
                     -A3*BLIND[i] for i, f in enumerate(WORDS) for j in continuations(f))
        assert result == 6835937
    terms = [min(odd(y, w, xi, 3, 3, M3, B3, 0)) for y, w, xi in product(B, repeat=3)]
    return Q(3, S)*(6835937+Q(sum(terms), 8))


@cache
def odd(y, w, xi, ch, cg, m, b, out):
    lags = mass((y, w))
    ans = []
    for k, h in enumerate(WORDS):
        best = BIG
        for merge in (False, True):
            fresh = B if merge else (xi,)
            weights = [v.law(t, xi)*weight for t in fresh for weight in lags]
            loss = v.loss_fn(weights, [112*t+4*z+81*r for t in fresh for z, r in FOUR])
            # Start from the h cells and join them to produce g.
            inputs = tuple(tuple(i+4*r for i in cell) for r in range(len(fresh)) for cell in h)
            val = min((fee(g, weights, cg)+var(g, loss)+out*lost(g, weights))//sum(weights)
                      for g in continuations(inputs) if len(g) <= 2**cg)
            best = min(best, val-m*merge)
        ans.append(best+fee(h, lags, ch)//sum(lags)-b*BLIND[k])
    return tuple(ans)


@cache
def menu(u, y, w, group, cap):
    # No global reflection of the adjacent odd table. Generate every J
    # partition by choosing subsets containing the first unused item.
    pq = mass((1, u))
    q = mass((y, w))
    weights = [q[r]*a for r in group for a in pq]
    rows = [(*FOUR[r], x, t) for r in group for x, t in FOUR]
    loss = v.loss_fn(weights, [4*(a+x)+81*(b+t) for a, b, x, t in rows])
    fresh = len(group) == 2 and FOUR[group[0]][1] == FOUR[group[1]][1]
    sums = [81*(a+x) for a, b, x, t in rows]
    forward = [v.loss_fn(weights[i::2], sums[i::2]) for i in (0, 1)]
    data, origin, choices = [], [], []
    for j, labels in shapes(len(weights)):
        if len(j) > 2**cap:
            continue
        res = exact = 0
        if fresh:
            for i in (0, 1):
                cells = tuple(tuple(k//2 for k in cell if k % 2 == i) for cell in j)
                cells = tuple(sorted(filter(bool, cells), key=min))
                res += var(cells, forward[i])
                if u:
                    exact += sum(weights[i::2])*terminal(y)[v.key(cells, 4)]
        idx = support(labels, group)
        origin.extend([len(data)]*len(idx))
        choices.extend(idx)
        data.append((fee(j, weights, cap), var(j, loss), lost(j, weights), res, exact))
    return (fresh, sum(weights), np.array(data, dtype=np.int64).T,
            np.array(origin, dtype=np.int32), np.array(choices, dtype=np.int32))


@cache
def replies(refs, group, cj, c, nxt, empty, advance, replace):
    fresh, n, (bits, err, dx, extra, last), origin, dest = menu(*refs, group, cj)
    # Products of the unnormalized errors and prices can exceed int64.
    def scale(term, r):
        return (term//S)*r+((term % S)*r)//S
    value = bits+scale(err, S-c)
    if not fresh:
        value += nxt[1]*dx
    elif replace:
        value += last
    elif empty:
        value += n*advance
    else:
        value += scale(extra, nxt[3])-n*nxt[4]
    best = np.full(225, BIG, dtype=np.int64)
    np.minimum.at(best, dest, (value//n)[origin])
    assert max(best) < BIG
    return best


def batches(h, reveal):
    for axis in (0, 1, 2):
        pairs = [(i, j) for cell in h for i in cell for j in cell if i < j and
                 (FOUR[i][1] == FOUR[j][1] if axis == 0 else
                  FOUR[i][0] == FOUR[j][0] if axis == 1 else True)]
        if pairs or reveal:
            return pairs+[(i,) for i in range(4) if all(i not in pair for pair in pairs)]
    return [(i,) for i in range(4)]


@cache
def even(t, refs, cf, cj, here, nxt, empty, down, replace):
    u, y, w = refs
    p, q = mass((1, u)), mass((y, w))
    best = np.full(15, BIG, dtype=np.int64)
    for special in range(1+(t > 1)):
        reveal = special and empty
        m, a, _, c, d = here
        c = c if special else 0
        per = [(fee(f, p, cf)+m*lost(f, p))//sum(p)-a*(not special)*BLIND[k]
               if not empty or BLIND[k] else BIG for k, f in enumerate(WORDS)]
        start = np.array([sum(q[j]*per[idx[j % 2]] for j in range(4))
                          for idx in product(ID, repeat=2)], dtype=np.int64)
        for k, h in enumerate(WORDS):
            if reveal and not BLIND[k]:
                continue
            val = start.copy()
            for group in batches(h, reveal):
                terms = replies(refs, group, cj, c, nxt, down, 20000000*(t < 3), replace)
                val += sum(q[r] for r in group)*terms
            add = 81**2*7*S//(16*224**2)-20000000 if reveal else special*d
            best[k] = min(best[k], val.min()//sum(q)+add)
    return best


@cache
def evaluate(t, cf, cj, ch, cg, here, adj, nxt, other, empty, down, gap, replace):
    old = (0,) if t == 1 else B
    totals = []
    for u, y, w, xi in product(old, B, old, B):
        first = even(t, (u, y, w), cf, cj, here, nxt, empty, down, replace)
        second = odd(y, w, xi, ch, cg, adj[0], adj[2], other[2])
        totals.append(min(int(first[k])+second[k] for k in ID if not gap or BLIND[k]))
    return Q(sum(totals), S*len(totals))


def phase(mask, t, loc, dest, new_m=None, replace=False):
    price = {}
    for line in Path('prior/112-discovery/prices.txt').read_text().splitlines()[1:]:
        m, tt, i, *args = map(int, line.split())
        if m == mask:
            price[tt, i] = tuple(args[:5])
    if new_m:
        price[1, 2] = (new_m, 0, 0, 0, 0)
    empty = [not (mask & (1 << j)) for j in range(6)]*2
    result = Q(0)
    for i in (0, 2, 4):
        result += evaluate(t, 2+(loc == i+1), 2+(dest == (i+2) % 6), 2+(loc == (i+2) % 6),
                           2+(dest == (i+3) % 6), price[t, i], price[t, (i+2) % 6],
                           price.get((t+1, (i+2) % 6), ZERO), price.get((t+1, (i+4) % 6), ZERO),
                           empty[i], empty[i+2], empty[i+1], replace)
    return result


def main():
    base, end = read('proof'), read('routes')
    for y in B:
        assert {''.join(map(str, h)): v for h, v in terminal(y).items()} == end['extra'][str(y)]
    for seq, spec in end['tests'].items():
        for j in range(3):
            val = (final() if j == 2 and spec['terminal'] else
                   phase(63, j+1, *map(int, seq[2*j:2*j+2]), spec['M'], j == 1 and spec['terminal']))
            assert val == Q(spec['phases'][j]), (seq, j, val, spec)
    print('Verified special routes and both terminal tables.', flush=True)
    for mask, table in base['phases'].items():
        for t, x, y in product(range(3), range(6), range(6)):
            val = phase(int(mask), t+1, x, y)
            assert val == Q(table[t][x][y], base['scale']), (mask, t, x, y, val)
    print('Verified all 2592 phase entries from partitions by subsets.')


if __name__ == '__main__':
    main()
