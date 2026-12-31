"""Charge a missing neighboring sign using the actual last two books."""
from functools import cache
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import numpy as np

from context import layers, all_scores, PAIR, EMPTY, FLIP, IDENTITY
from floors import B, p, S, R, CODES, SEQS, read, evaluate

CREDIT = 139508000
FOUR = p.parts(4)
SIGNS = (-1, 1)


@cache
def replies(first, two):
    # Lift a partition on first-word labels, possibly with a
    # separate input bit, to all physical rows.
    k = len(set(first))
    index = first+tuple(k+i for i in first) if two else first
    return [
        p.cells(tuple(labels[j] for j in index)) for labels in p.parts(k*(1+two))]


@cache
def channel(f, side, cap, modes, refs):
    weights = [1]
    for r in refs:
        weights = [x*k for x in weights for k in p.weights(r)]
    values = [sum(a*s for a, s in zip(modes, row)) for row in product(SIGNS, repeat=len(refs))]
    mass, loss = p.stats(weights, values)
    return min((sum(loss[k] for k in g)+p.price(g, mass, cap))//sum(weights)
               for g in replies(f, side) if len(g) <= 2**cap)


def first_price(book, cap, weights):
    mass, _ = p.stats(weights, [0]*4)
    return p.price(p.cells(book), mass, cap)//sum(weights)


@cache
def odd(z, v, ch, cg, forced, merged, credit):
    weights = [a*b for a in p.weights(z) for b in p.weights(v)]
    best = S
    for h in FOUR:
        if forced and h[0::2] != h[1::2]:
            continue
        lost = sum(w for i, w in enumerate(weights) if h[i] == h[i ^ 2])
        if merged:
            g = channel(h, True, cg, (112, 4, 81), (0, z, v))
        else:
            g = channel(h, False, cg, (4, 81), (z, v))
        value = first_price(h, ch, weights)+g+credit*lost//sum(weights)
        best = min(best, value)
    return best


@cache
def even(u, cf, cj, forced, credit):
    weights = [a*b for a in (7, 1) for b in p.weights(u)]
    menu = {}
    for f in FOUR:
        if forced and f[0::2] != f[1::2]:
            continue
        free = channel(f, False, cj, (4, 81), (0, u))
        hidden = min(channel(f, True, cj, (4, 4, 81), (y, 0, u)) for y in B)
        value = first_price(f, cf, weights)+min(free, hidden-credit)
        flags = tuple(f[i] == f[i+2] for i in B)
        p.improve(menu, flags, value)
    return tuple(menu.items())


def final_table(current, delayed, credit):
    z, x = current
    v, u = delayed
    z, v, u = z ^ x, v ^ x, u ^ x
    flip = FLIP if x else IDENTITY
    wu = p.weights(u)
    rows = []
    for a, b in CODES:
        ch, cf, cg, cj = 2+(a == 1), 2+(a == 2), 2+(b == 1), 2+(b == 2)
        terms = {(r, m): odd(z, v, ch, cg, r, m, credit) for r, m in PAIR}
        fresh = []
        for q in flip:
            fresh.append(min(c+(wu[0]*terms[q & 1, m]+wu[1]*terms[(q >> 1) & 1, k])//8
                             for (m, k), c in even(u, cf, cj, q >> 2, credit)))
        rows.extend([[fresh[s | e] for s in IDENTITY] for e in EMPTY])
    return np.array(rows, dtype=np.int64)


def compute():
    # With no credit the separate component floors can lose at most
    # a few rounding units compared with the ordinary local table.
    from context import reduce_stage
    for c, b in product(PAIR, repeat=2):
        gap = reduce_stage(3, c, b)-final_table(c, b, 0)
        assert gap.min() >= 0 and gap.max() <= 3, (gap.min(), gap.max())
    terminal = {(c, b): final_table(c, b, CREDIT) for c, b in product(PAIR, repeat=2)}
    return layers(3, terminal)


def main():
    assert 0 < CREDIT < Q(7, 224**2)*S
    table = compute()
    with_price = all_scores(table)
    costs = np.maximum.reduce([with_price, all_scores(layers(3)), evaluate(True), evaluate(False)])
    const = np.array([int((Q(5589, 1024)+Q(m.bit_count(), 8))*S) for m in R])
    free = np.array([int(Q(row[1])*S) for row in read('88-discovery/layouts')['storage']])
    costs = np.maximum(costs+const, free)
    steps = np.count_nonzero(SEQS[:, 1:] != SEQS[:, :-1], axis=1)
    groups = {}
    for key in ('even', 'odd', '0', '1', '2', '3', '4', '5'):
        sel = ((steps == 0) & (SEQS[:, 0] % 2 == int(key == 'odd')) if key.isalpha()
               else steps == int(key))
        low = int(costs[sel].min())
        hits = np.flatnonzero(sel & (costs.min(axis=1) == low))
        first = hits[0]
        groups[key] = dict(floor=Q(low, S), tied_schedules=len(hits),
                           first=''.join(map(str, SEQS[first])),
                           masks=np.flatnonzero(costs[first] == low).tolist())
        print(key, float(low/S), groups[key]['first'], groups[key]['masks'])
    obj = dict(credit=Q(CREDIT, S), rows=groups,
               table=sha256(table.astype('<i8').tobytes()).hexdigest(),
               ledger=sha256(costs.astype('<i8').tobytes()).hexdigest())
    Path('last.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
