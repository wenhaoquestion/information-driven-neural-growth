"""Joint reference calculation. No service rules or search results imported."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

import numpy as np

from floors import B, CODES, FLIP, R, S, SEQS, encode, evaluate, p, read

PAIR = tuple(product(B, repeat=2))  # reference z,x (or v,u)
EMPTY = (0, 3, 4, 7)
IDENTITY = tuple(range(8))


def reduce_stage(n, current, delayed, future=None, opening=False):
    # future[v,u,...,s] is a vector of later bills across later cap/mask
    # choices at incoming state s. v,u are the ACTUAL current delayed bits.
    z, x = current
    v, u = delayed if delayed is not None else (None, None)
    flip = FLIP if x else IDENTITY
    ur, vr = (u ^ x, v ^ x) if u is not None else (None, None)
    wu, wv = p.weights(ur), p.weights(vr)
    result = []
    for first, second in CODES:
        h, f = 2+(first == 1), 2+(first == 2)
        g, j = 2+(second == 1), 2+(second == 2)
        # Minimize the odd book for each merge, next e, forcing
        # condition, and U. Both g slices must use a compatible h.
        odd = {}
        for m, e, forced in product(B, repeat=3):
            options = p.odd(n, z ^ x, vr, h, g, m)[forced]
            for a in B:
                if future is None:
                    price = min(c for _, _, c in options)
                else:
                    price = np.minimum.reduce([
                        c+(wv[0]*future[x, a ^ x, ..., flip[4*e+d0]]
                           +wv[1]*future[1-x, a ^ x, ..., flip[4*e+d1]])//sum(wv)
                        for d0, d1, c in options])
                odd[m, e, forced, a] = price
        values = []
        for required in (EMPTY if opening else IDENTITY):
            q = flip[required]
            menu = p.even(n, ur, f, j)[q >> 2]
            vals = [c+(wu[0]*odd[r+(q & 1, 0)]+wu[1]*odd[s+((q >> 1) & 1, 1)])//sum(wu)
                    for (r, s), c in menu]
            values.append(min(vals) if future is None else np.minimum.reduce(vals))
        if opening:
            result.extend(values)
        else:
            for missing in EMPTY:
                result.append(np.stack([values[s | missing] for s in IDENTITY], axis=-1))
    return np.stack(result)


def layers(n, terminal=None):
    # shapes (...,36,8) and (...,36,36,8) carry all later
    # combinations of cap pairs and empty-register pairs.
    last = {(c, b): reduce_stage(n, c, b) for c in PAIR for b in PAIR} if terminal is None else terminal
    totals = []
    for a, b in product(PAIR, repeat=2):
        middle = []
        for c in PAIR:
            tab = np.broadcast_to(last[c, b], (2, 2, 36, 8))
            middle.append(reduce_stage(n, b, a, tab))
        # c is two transitions after the corresponding V,U at one.
        # 25=7*7/2+1/2 and 7=(7+7)/2 after cancellation.
        future = np.stack([
            sum((25 if z == v else 7)*(25 if x == u else 7)*m
                for (z, x), m in zip(PAIR, middle))//1024 for v, u in PAIR
        ]).reshape(2, 2, 36, 36, 8)
        totals.append(reduce_stage(n, a, None, future, opening=True))
    # Symmetry is checked at the whole-chain level.
    for k, item in enumerate(totals):
        assert np.array_equal(item, totals[15-k])
    return sum(totals)//16


def all_scores(table):
    result = np.zeros((len(SEQS), 64), dtype=np.int64)
    for start in (1, 3, 5):
        codes, missing = encode(start)
        idx = [(4*((codes//9**k) % 9))[:, None]+((missing//4**k) % 4)[None, :]
               for k in (2, 1, 0)]
        result += table[tuple(idx)]
    return result


def summary(n):
    table = layers(n)
    bill = all_scores(table)
    raw = bill.min()
    free = np.array([int(Q(row[n-2])*S) for row in read('88-discovery/layouts')['storage']])
    storage = np.array([m.bit_count()*(S//8) for m in R])
    bill += storage+int(Q(6453 if n == 2 else 5589, 1024)*S)
    assert raw > 0 and bill.min() > 6*S and bill.max() < 12*S
    if n == 3:
        weaker = evaluate(True)+storage+int(Q(5589, 1024)*S)
        print(n, 'least improvement over earlier table', int((bill-weaker).min()))
        bill = np.maximum(bill, weaker)
        bill = np.maximum(bill, evaluate(False)+storage+int(Q(5589, 1024)*S))
    bill = np.maximum(bill, free)
    score = bill.min(axis=1)
    universal = Q(read('200-discovery/side')[63]['floor']) if n == 2 else Q(0)
    moves = np.count_nonzero(SEQS[:, 1:] != SEQS[:, :-1], axis=1)
    rows = {}
    for key in ('even', 'odd', '0', '1', '2', '3', '4', '5'):
        sel = ((moves == 0) & (SEQS[:, 0] % 2 == int(key == 'odd')) if key.isalpha()
               else moves == int(key))
        low = int(score[sel].min())
        win = np.flatnonzero(sel & (score == low))
        i = win[0]
        rows[key] = dict(conditional=Q(low, S), floor=max(universal, Q(low, S)),
                         schedules=len(win), first=''.join(map(str, SEQS[i])),
                         masks=np.flatnonzero(bill[i] == low).tolist())
        print(n, key, float(low/S), len(win), rows[key]['first'], rows[key]['masks'])
    return dict(rows=rows, table=sha256(table.astype('<i8').tobytes()).hexdigest(),
                ledger=sha256(bill.astype('<i8').tobytes()).hexdigest())


if __name__ == '__main__':
    obj = {n: summary(n) for n in (2, 3)}
    Path('context.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')
