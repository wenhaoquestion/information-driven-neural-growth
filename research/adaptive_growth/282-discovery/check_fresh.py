"""Independent local prices via unrestricted partitions, Kraft lengths and pairwise losses."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import fresh
import moments


@cache
def codes(n):
    return tuple((m, moments.cells(m)) for m in moments.parts(n))


@cache
def fee(counts, depth):
    if len(counts) == 1:
        return 0
    # Lengths in nondecreasing order against masses in nonincreasing order.
    return min(sum((k-1)*w for w, k in zip(counts, ll))
               for ll in product(range(1, depth+1), repeat=len(counts))
               if tuple(sorted(ll)) == ll and sum(2**(depth-l) for l in ll) <= 2**depth)


def audit(t, kind, cap, full):
    if kind == 'empty':
        return Q(81, 256)**2*(1 if t == 1 else Q(7, 16))
    side = kind in ('odd', 'even')
    refs = (-1, 1) if side and t > 1 else (0,)
    signs = list(product((-1, 1) if side else (0,), (-1, 1), (-1, 1)))
    answers = []
    for lag, r in product((0,) if t == 1 else (-1, 1), refs):
        w = [(7 if z == lag else 1)*(7 if x == -1 else 1)*
             (7 if side and y == r else 1) for y, x, z in signs]
        block = {}
        for mask in range(1, 1 << len(signs)):
            ids = [i for i in range(len(signs)) if mask >> i & 1]

            def variance(cell, val):
                mass = sum(w[i] for i in cell)
                return Q(sum(w[i]*w[j]*(val(*signs[i])-val(*signs[j]))**2
                             for i in cell for j in cell if i < j), mass or 1)

            v = variance(ids, lambda y, x, z: 20*x+81*(z+y*(kind == 'even')))/65536
            if full:
                v *= Q(7, 20)
            if t != 3:
                v += variance(ids, lambda y, x, z: x)/8
                if kind == 'odd':
                    for bit in range(2):
                        v += variance([i for i in ids if i % 2 == bit],
                                      lambda y, x, z: 4*x+3*y)*Q(81, 1024)**2
            block[mask] = v
        best = 1000
        for labels, groups in codes(len(w)):
            if len(groups) > 2**cap or kind == 'absent' and labels[::2] != labels[1::2]:
                continue
            counts = tuple(sorted((sum(w[i] for i in range(len(w)) if labels[i] == k)
                                   for k in set(labels)), reverse=True))
            best = min(best, Q(fee(counts, cap), 20)+sum(block[k] for k in groups))
        answers.append(best/sum(w))
    return sum(answers)/len(answers)


if __name__ == '__main__':
    assert len(codes(8)) == 4140
    data = json.loads(Path('fresh.json').read_text())
    assert json.loads(json.dumps(fresh.certificate(audit), default=str)) == data
    print('Every local price agrees.')
