"""Cross-check terminal partitions, then recover a dual certificate without context.layers."""
from functools import cache
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import numpy as np

import floors as f
import last
# The pinned #200 checker enumerates sets of cells, splits trees
# recursively and uses pairwise squared distances.
import audit as a

B, S = (0, 1), 10**12
FOUR = a.split(tuple(range(4)))
MASKS = range(64)


@cache
def second(cap, coeffs, refs):
    rows = list(product(B, repeat=len(refs)))
    weights, targets = [], []
    for row in rows:
        w = 1
        for x, y in zip(row, refs):
            w *= a.law(x, y)
        weights.append(w)
        targets.append(sum(c*a.signs(x) for c, x in zip(coeffs, row)))
    risk = a.loss_fn(weights, targets)
    best = {}
    if len(refs) == 3:
        candidates = ((g, allowed) for g, allowed, flags in a.odd_shapes(True))
    else:
        candidates = ((g, [h for h in FOUR if all(
            any(set(x) <= set(y) for y in g) for x in h)]) for g in FOUR)
    for reply, allowed in candidates:
        if len(reply) > 2**cap:
            continue
        price = (a.rate(reply, weights, cap)+sum(map(risk, reply)))//sum(weights)
        for word in allowed:
            a.record(best, word, price)
    return best


def menus():
    a.verify_tables()
    for ch, cg, z, v, forced, merged in product((2, 3), (2, 3), B, B, B, B):
        w = [a.law(x, z)*a.law(y, v) for x, y in product(B, repeat=2)]
        replies = (second(cg, (112, 4, 81), (0, z, v)) if merged else
                   second(cg, (4, 81), (z, v)))
        costs = []
        for h in FOUR:
            k = a.key(h, 4)
            if forced and (k[0] != k[1] or k[2] != k[3]):
                continue
            hidden = sum(w[i] for i in range(4) if k[i] == k[i ^ 2])
            costs.append(a.rate(h, w, ch)//64+replies[h]+last.CREDIT*hidden//64)
        assert min(costs) == last.odd(z, v, ch, cg, forced, merged, last.CREDIT)
    for cf, cj, u, forced in product((2, 3), (2, 3), B, B):
        w = [a.law(x, 0)*a.law(y, u) for x, y in product(B, repeat=2)]
        prices = {}
        for h in FOUR:
            k = a.key(h, 4)
            if forced and (k[0] != k[1] or k[2] != k[3]):
                continue
            key = k[0] == k[2], k[1] == k[3]
            c = second(cj, (4, 81), (0, u))[h]
            for y in B:
                c = min(c, second(cj, (4, 4, 81), (y, 0, u))[h]-last.CREDIT)
            a.record(prices, key, c+a.rate(h, w, cf)//64)
        assert prices == dict(last.even(u, cf, cj, forced, last.CREDIT))
    print('Last stage passed by reverse partition enumeration.')


@cache
def step(t, code, missing, nxt):
    # Form conditional minima, with coordinates oriented so X's
    # preceding sign is minus. Check both potential labelings.
    a1, a2 = divmod(code, 3)
    ch, cf, cg, cj = 2+(a1 == 1), 2+(a1 == 2), 2+(a2 == 1), 2+(a2 == 2)
    refs = (None,) if t == 1 else B
    contexts = {}
    for z, v, u in product(B, refs, refs):
        charge = {}
        for m, e, forced in product(B, repeat=3):
            if t == 3:
                val = last.odd(z, v, ch, cg, forced, m, last.CREDIT)
            else:
                odd = f.p.odd(3, z, v, ch, cg, m)[forced]
                val = min(c+a.weighted([nxt[z][4*e+d], nxt[z][4*e+k]], v) for d, k, c in odd)
            charge[m, e, forced] = val
        values = []
        for state in range(8):
            r = state | missing
            if t == 3:
                menu = [(((a, False), (b, False)), fee)
                        for (a, b), fee in last.even(u, cf, cj, r >> 2, last.CREDIT)]
            else:
                menu = f.p.even(3, u, cf, cj)[r >> 2]
            values.append(min(c+a.weighted([charge[m, e, (r >> i) & 1]
                                              for i, (m, e) in enumerate(key)], u)
                              for key, c in menu))
        contexts[z, v, u] = values
    base = sum(w[0] for w in contexts.values())//len(contexts)
    if t == 1:
        return base, f.ZERO
    credit = []
    for rel in B:
        line = [S]*8
        for (_, v, u), vals in contexts.items():
            if u ^ v == rel:
                for i, val in enumerate(vals):
                    j = f.FLIP[i] if u else i
                    line[j] = min(line[j], val-vals[0])
        credit.append(tuple(line))
    return base, tuple(credit)


def alternate():
    # For each chain, keep only the guaranteed excess at fixed delayed
    # reference signs. Charge the average baseline independently at each step.
    idx = np.zeros((len(f.SEQS), 3), dtype=np.int32)
    mem = np.zeros((64, 3), dtype=np.int32)
    for col, start in enumerate((1, 3, 5)):
        for t in range(3):
            j = start+2*t
            for hop in (1, 2):
                site = f.SEQS[:, 2*t+hop-1]
                idx[:, col] *= 3
                idx[:, col] += np.where(site == (j+hop) % 6, 1,
                                        np.where(site == (j+hop+1) % 6, 2, 0))
            mem[:, col] *= 4
            mem[:, col] += [sum((1 << k) for k in B if not (m >> ((j+k) % 6) & 1))
                            for m in MASKS]
    table = np.zeros((729, 64), dtype=np.int64)
    for codes, ms in product(range(729), MASKS):
        future = f.ZERO
        for t in (3, 2, 1):
            miss = (0, 3, 4, 7)[(ms//4**(3-t)) % 4]
            fee, future = step(t, (codes//9**(3-t)) % 9, miss, future)
            table[codes, ms] += fee
    scores = sum(table[ix[:, None], m[None, :]] for ix, m in zip(idx.T, mem.T))
    scores += np.array([int((Q(5589, 1024)+Q(i.bit_count(), 8))*S) for i in MASKS])
    seq = np.count_nonzero(f.SEQS[:, :-1] != f.SEQS[:, 1:], axis=1)
    targets = json.loads(Path('last.json').read_text())['rows']
    for key, target in targets.items():
        subset = ((seq == 0) & (f.SEQS[:, 0] % 2 == int(key == 'odd')) if key.isalpha()
                  else seq == int(key))
        price = Q(int(scores[subset].min()), S)
        print(key, 'alternative floor', float(price), 'difference', price-Q(target['floor']))
        assert price >= Q(target['floor'])
    print('Every extremal floor certified by the simpler credit calculation.')


if __name__ == '__main__':
    menus()
    alternate()
