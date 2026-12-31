"""All moving placements and register allocations, using the #200 local menus."""
import sys
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

import numpy as np

sys.path.insert(0, 'prior/200-discovery')
import paths as p

S, B = p.S, p.B
ZERO = (p.ZERO, p.ZERO)
FLIP = (0, 2, 1, 3, 4, 6, 5, 7)
CODES = list(product(range(3), repeat=2))
SEQS = np.array(list(product(range(6), repeat=6)), dtype=np.int16)
R = range(64)


@cache
def stage(initial, code, empty, future, refine):
    # At each round the selected receiver is outside the pair, or
    # on the first or second wire of the pair for that round.
    first, second = CODES[code]
    h, f = 2+(first == 1), 2+(first == 2)
    g, j = 2+(second == 1), 2+(second == 2)
    refs = (None,) if initial else B
    rows = {}
    for z, v in product(B, refs):
        vw = p.weights(v)
        nxt = future[z]
        odd = {}
        for merged, e in product(B, repeat=2):
            for forced, choices in enumerate(p.odd(3, z, v, h, g, merged)):
                odd[merged, e, forced] = min(
                    c+(vw[0]*nxt[4*e+a]+vw[1]*nxt[4*e+b])//sum(vw)
                    for a, b, c in choices)
        for u in refs:
            uw = p.weights(u)
            row = []
            for state in range(8):
                q = state | empty
                row.append(min(
                    c+(uw[0]*odd[r+(q & 1,)]+uw[1]*odd[s+((q >> 1) & 1,)])//sum(uw)
                    for (r, s), c in p.even(3, u, f, j)[q >> 2]))
            rows[z, u, v] = row
    base = sum(row[0] for row in rows.values())//len(rows)
    if initial:
        credit = ZERO
    elif refine:
        # Orient the credit by the delayed reference u, not by the
        # current preceding X, which was fixed to bit zero in the fit.
        credit = tuple(tuple(min(
            row[FLIP[s] if u else s]-row[0]
            for (_, u, v), row in rows.items() if u ^ v == rel)
            for s in range(8)) for rel in B)
    else:
        flat = p.symmetric(tuple(min(r[s]-r[0] for r in rows.values()) for s in range(8)))
        credit = (flat, flat)
    if not refine and f == g:
        old, old_credit = p.stage(3, initial, (h, f, j), empty, future[0])
        assert old == base and (initial or old_credit == credit[0])
    # Check pointwise subtraction in both global orientations.
    for (_, u, v), row in rows.items():
        for s, a in enumerate(row):
            for reverse in B:
                mask = FLIP[s] if reverse else s
                sign = bool(u) ^ reverse
                due = credit[int(u != v)][FLIP[mask] if sign else mask]
                assert a-due >= row[0] and due >= 0
    return base, credit


@cache
def chain(orders, empties, refine):
    prices, total = ZERO, 0
    for t in (2, 1, 0):
        cost, prices = stage(t == 0, orders[t], empties[t], prices, refine)
        total += cost
    return total


def lookup(refine):
    # 9 possible cap patterns and 4 emptiness patterns per stage.
    table = np.empty((729, 64), dtype=np.int64)
    for k, codes in enumerate(product(range(9), repeat=3)):
        table[k] = [chain(codes, empties, refine)
                    for empties in product((0, 3, 4, 7), repeat=3)]
    return table


def encode(j):
    caps, empty = 0, np.zeros(64, dtype=np.int32)
    for t in range(3):
        k = (j+2*t) % 6
        a, b = SEQS[:, 2*t], SEQS[:, 2*t+1]
        first = (a == (k+1) % 6)+2*(a == (k+2) % 6)
        second = (b == (k+2) % 6)+2*(b == (k+3) % 6)
        caps = 9*caps+3*first+second
        empty = 4*empty+np.array([3-p.bit(m, k)-2*p.bit(m, k+1) for m in R])
    return caps, empty


def read(name):
    return json.loads(Path('prior/'+name+'.json').read_text())


def evaluate(refine):
    table = lookup(refine)
    costs = np.zeros((len(SEQS), 64), dtype=np.int64)
    for j in (1, 3, 5):
        s, r = encode(j)
        costs += table[s[:, None], r[None, :]]
    return costs


def main():
    storage = read('88-discovery/layouts')['storage']
    lower = read('200-discovery/paths')['3path']
    t = Q(read('200-discovery/side')[63]['floor'])
    unit = np.array([(Q(5589, 1024)+Q(i.bit_count(), 8))*S for i in R], dtype=np.int64)
    assert Q(5589, 1024)*S == unit[0]
    # All free floors in the ledger need not be integral at this
    # precision. Round down. Maximum and minimization preserve validity.
    free = np.array([int(Q(row[1])*S) for row in storage], dtype=np.int64)
    old = evaluate(False)
    new = evaluate(True)
    steps = (SEQS[:, 1:] != SEQS[:, :-1]).sum(axis=1)
    best = np.maximum(np.maximum(old, new)+unit, free)
    score = best.min(axis=1)
    ordinary = np.maximum(old+unit, free).min(axis=1)
    better = np.maximum(new+unit, free).min(axis=1)
    assert len(SEQS) == 46656
    from math import comb
    assert Counter(steps) == {i: 6*comb(5, i)*5**i for i in range(6)}
    for a in range(6):
        ix = a*9331
        assert (SEQS[ix] == a).all()
        assert Q(int(ordinary[ix]), S) == Q(lower[1 << a]['floor'])
    # Retain every extremal value and the first representative by index.
    out = {}
    for name in ['even', 'odd']+list(map(str, range(6))):
        ids = (steps == 0) & (SEQS[:, 0] % 2 == int(name == 'odd')) if name.isalpha() else steps == int(name)
        indices = np.flatnonzero(ids)
        value = int(score[ids].min())
        winners = indices[score[ids] == value]
        ix = int(winners[0])
        masks = np.flatnonzero(best[ix] == value).tolist()
        row = dict(floor=Q(value, S), ordinary=Q(int(ordinary[ids].min()), S),
                   refined=Q(int(better[ids].min()), S), schedules=len(indices),
                   tied_schedules=len(winners), first=''.join(map(str, SEQS[ix])), masks=masks)
        print(name, row['first'], float(row['floor']), float(row['ordinary']), len(winners), masks)
        out[name] = row
    assert min(score) >= int(Q(lower[63]['floor'])*S)
    obj = dict(count_two=t, all_six=lower[63]['floor'], groups=out,
               ledger=sha256(best.astype('<i8').tobytes()).hexdigest(),
               improved=int((score > ordinary).sum()))
    Path('floors.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
