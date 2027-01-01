"""Direct mixture check by subset enumeration and shortest binary trees."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import numpy as np

from separate import (S, BIG, B, ID, WORDS, ORD, ZERO, BLIND, batches, continuations,
                      fee, lost, mass, odd, replies, shapes, v, var)

ROWS = list(product(B, repeat=3))
NOISE = 81**2*7*S//(16*256**2)


def constant(g, mask):
    return all(any(i ^ mask in c for c in g if i in c) for i in range(8))


@cache
def two_words(first, second):
    # Enumerate the alternatives in the opposite direction, starting with
    # the last label and splitting its cells into first-message symbols.
    idx = {q: k for k, (q, _) in enumerate(shapes(8))}
    edges = []
    for j, (g, _) in enumerate(shapes(8)):
        if len(g) > 2**second:
            continue
        for cuts in product(*(v.split(cell) for cell in g)):
            f = tuple(sorted((s for cut in cuts for s in cut), key=min))
            if len(f) <= 2**first:
                edges.append((idx[f], j))
    return np.array(edges, dtype=int).T


@cache
def slices():
    result = []
    for h, labels in shapes(8):
        r = []
        for interval in (range(3, -1, -1), range(4, 8)):
            part = tuple(tuple(i for i, k in enumerate(interval) if k in cell) for cell in h)
            r.append(ORD[tuple(sorted(filter(bool, part), key=min))])
        result.append(15*r[0]+r[1])
    return np.array(result)


@cache
def chain(x, w, ch, cg, payment, missing):
    weights = [v.law(d, x)*v.law(y, 1)*v.law(r, w) for d, y, r in ROWS]
    now = v.loss_fn(weights, [20*y+81*r for d, y, r in ROWS])
    later = v.loss_fn(weights, [81*(3*d+4*y) for d, y, r in ROWS])
    front, end = [], []
    for g, labels in shapes(8):
        front.append(fee(g, weights, ch) if len(g) <= 2**ch and
                     (not missing or constant(g, 1) and constant(g, 4)) else 1000*S)
        end.append((fee(g, weights, cg)+var(g, now)+var(g, later)//16+
                    payment*lost(g, weights)) if len(g) <= 2**cg else 1000*S)
    f, g = two_words(ch, cg)
    out = np.full(225, BIG, dtype=np.int64)
    np.minimum.at(out, slices()[f], (np.array(front)[f]+np.array(end)[g])//sum(weights))
    return out.reshape((15, 15))


@cache
def common_menu(u, w, cf, cj):
    weights = [v.law(x, 1)*v.law(r, u)*v.law(l, w) for x, r, l in ROWS]
    score = v.loss_fn(weights, [20*x+81*(r+l) for x, r, l in ROWS])
    front, end = [], []
    for h, labels in shapes(8):
        merged = lost(h, weights, 4)
        erased = sum(sum(weights[k::2]) for k in range(2)
                     if labels[k] == labels[k+2] and labels[k+4] == labels[k+6])
        front.append((fee(h, weights, cf) if len(h) <= 2**cf else 0, merged, erased))
        end.append((fee(h, weights, cj) if len(h) <= 2**cj else 0, var(h, score), merged))
    f, g = two_words(cf, cj)
    return sum(weights), np.array(front)[f].T, np.array(end)[g].T


@cache
def test_gap(u, w, cf, cj, terms, nxt, collision):
    m, a, _, c, d = terms
    n, (first, dx, erased), (second, loss, later) = common_menu(u, w, cf, cj)
    keep = S-c
    distortion = (loss//S)*keep+((loss % S)*keep)//S
    price = nxt[3]*NOISE//S if collision else nxt[1]
    vals = first+second+dx*m-a*erased+distortion+price*later
    return int(vals.min())//n+d-nxt[4]*collision


@cache
def even(refs, cf, cj, terms, nxt, empty, downstream):
    u, y, w = refs
    xw, yw = mass((1, u)), mass((y, w))
    m, a, _, c, d = terms
    first = [(fee(f, xw, cf)+m*lost(f, xw))//sum(xw)-a*BLIND[k]
             if not empty or BLIND[k] else BIG for k, f in enumerate(WORDS)]
    start = np.array([sum(yw[j]*first[idx[j % 2]] for j in range(4))
                      for idx in product(ID, repeat=2)], dtype=np.int64)
    menu = []
    for h in WORDS:
        cells = batches(h, empty and u != 0)
        val = start.copy()
        for group in cells:
            floor = replies(refs, group, cj, c, nxt, not downstream, 0, False)
            val += sum(yw[i] for i in group)*floor
        menu.append(int(val.min())//sum(yw)+d)
    return np.array(menu)


@cache
def account(t, caps, here, adjacent, nxt, other, empty, gap, down):
    cf, cj, ch, cg = caps
    old = (0,) if t == 1 else B
    base = (*here[:3], 0, 0)
    states = [base]
    if t > 1 and not empty:
        states.append((here[0], 0, *here[2:]))
    special = down and t < 3
    totals = []
    flags = np.array(BLIND, dtype=np.int64)
    if special:
        for u, x, w in product(old, repeat=3):
            joint = chain(x, w, ch, cg, other[2], gap)
            weights = [v.law(d, x) for d in B]
            prices = []
            for d, weight in zip(B, weights):
                vals = [even((d*u, d, d*w), cf, cj, r, ZERO, empty, False) for r in states]
                prices.append(weight*(np.min(vals, axis=0)-adjacent[2]*flags))
            cost = joint*sum(weights)+prices[0][:, None]+prices[1][None, :]
            totals.append(Q(int(cost.min()), sum(weights)))
    else:
        for u, y, w, xi in product(old, B, old, B):
            companion = odd(y, w, xi, ch, cg, adjacent[0], 0, other[2])
            best = BIG
            for k, r in enumerate(states):
                row = even((u, y, w), cf, cj, r, nxt, empty, not down)
                for j, h in enumerate(WORDS):
                    if empty or down:
                        if not gap or BLIND[j]:
                            best = min(best, int(row[j])+companion[j]-adjacent[2]*BLIND[j])
                        continue
                    if not k and not gap:
                        best = min(best, int(row[j])+companion[j])
                    if BLIND[j] and (gap or t > 1):
                        alt = test_gap(u, w, cf, cj, r, nxt, len(h) == 1)
                        best = min(best, max(alt, int(row[j]))+companion[j]-adjacent[2])
            totals.append(best)
    return Q(sum(totals), len(totals)*S)


def audit():
    prices = json.loads(Path('prices.json').read_text())
    book = json.loads(Path('allocation.json').read_text())
    ix = np.indices((6,)*6).reshape(6, -1)
    moves = (ix[1:] != ix[:-1]).sum(axis=0)
    unit = 1024*S
    count = 0
    for label, table in prices.items():
        mask, ledger = int(label), book[label]
        missing = [not mask >> i & 1 for i in range(6)]*2
        params = {(t, i): tuple(r) for t, i, *r in table}
        assert len(params) == 9
        for (t, i), r in params.items():
            assert min(r) >= 0 and r[3] <= S
            if missing[i]:
                assert not any(r[:2]+r[3:])
            if t == 1:
                assert not any(r[1:])
            if missing[i+5]:
                assert not r[2]
        direct = Q(12)-3-36*Q(5, 64)**2-27*Q(81, 256)**2+Q(mask.bit_count(), 8)
        no = direct
        paths = np.full(moves.shape, int(direct*unit), dtype=np.int64)+(1+moves)*(unit//40)
        assert int(direct*unit) == direct*unit
        for t, costs in enumerate(ledger['stages'], 1):
            sums = []
            for x, y in [(-1, -1), *product(range(6), repeat=2)]:
                value = 0
                for i in (0, 2, 4):
                    j, k = (i+2) % 6, (i+4) % 6
                    caps = 2+(x == i+1), 2+(y == j), 2+(x == j), 2+(y == j+1)
                    value += account(t, caps, params[t, i], params[t, j],
                                     params.get((t+1, j), ZERO), params.get((t+1, k), ZERO),
                                     missing[i], missing[i+1], missing[j])
                assert value == Q(costs[len(sums)]), (mask, t, x, y, value, costs[len(sums)])
                count += 1
                sums.append(value)
            no += sums[0]
            assert all((v*unit).denominator == 1 for v in sums)
            paths += np.array([int(v*unit) for v in sums[1:]])[6*ix[2*t-2]+ix[2*t-1]]
        assert no == Q(ledger['decline'])
        assert [Q(int(v), unit) for v in paths[moves == 0]] == list(map(Q, ledger['stationary']))
        assert Q(int(min(paths[moves > 0])), unit) >= Q(ledger['moving'])
        print(mask, 'verified', flush=True)
    assert count == 777
    print(count, 'stage sums and', len(prices)*len(moves), 'routes verified')


if __name__ == '__main__':
    audit()
