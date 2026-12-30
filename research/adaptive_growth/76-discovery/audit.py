"""Independent full-table check of the coupled relaxation in bounds.py.

The subset-sum and raw dependency checks adapt the earlier audit.py in
64-discovery at 5c3d6a077363bfa3df57028995ca9d580d1a17aa.
"""
from fractions import Fraction as Q
from itertools import product
import json

import numpy as np

import bounds

SITES = range(6)
PRECISION = 4096


def dependencies(mask, cut):
    paid = [set() for i in SITES]
    sent, seen = {}, {}
    for t in range(4):
        inputs = [paid[i] | {(i, t)} for i in SITES]
        for hop in (1, 2):
            msg = []
            for i in SITES:
                sent[i, t, hop] = inputs[i]
                msg.append(set() if (i, t, hop) in cut else inputs[i])
            inputs = [v | msg[i-1] for i, v in enumerate(inputs)]
        for i in SITES:
            paid[i] = inputs[i] if mask >> i & 1 else set()
            seen[i, t] = inputs[i]
    return sent, seen


def paths():
    # Block i=0 suffices by rotation. Free the width of all uncut sends.
    for mask in range(64):
        sent, full = dependencies(mask, set())
        for t in (1, 2, 3):
            f, g, h, j = (0, t, 1), (0, t, 2), (5, t, 1), (1, t, 2)
            x, u, w, z = (0, t), (4, t-1), (3, t-1), (5, t)
            even, odd = {x, u, (4, t)}, {z, w, (3, t)}
            assert sent[f] & (even | odd) <= ({x, u} if mask & 1 else {x})
            assert sent[g] & (even | odd) <= ({x, u, w, z} if mask & 32 else {x, u, z})
            assert not (dependencies(mask, {f, g})[1][1, t] & (even | odd))
            assert not (dependencies(mask, {f})[1][2, t] & (even | odd))
            for cut, dest, hidden, fresh, old, mid, through in (
                    ((f, j), 2, even, x, u, 0, 2), ((h, g), 1, odd, z, w, 5, 1)):
                assert (old in full[dest, t]) == bool(mask >> mid & 1)
                for edge in cut:
                    _, see = dependencies(mask, {edge})
                    assert not (see[dest, t] & hidden)
                    if t < 3:
                        later = dest+2, t+1
                        assert not ({fresh, (fresh[0], t+1)} & see[later])
                        assert (fresh in full[later]) == bool(mask >> through & 1)
    print('All four send cuts verified on all masks and deadlines.')


def sums(values):
    result = np.zeros(65536, dtype=np.int64)
    for j, v in enumerate(values):
        n = 1 << j
        result[n:2*n] = result[:n] + v
    return result


def explained(mass, values):
    # Fixed-point floor for the explained sum in each possible cell.
    # Max numerator 4096*(4096*197)^2 < 2^63.
    return PRECISION*sums(mass*values)**2 // np.maximum(sums(mass), 1)


def local(context):
    x, u, w, z = np.array(list(product((-1, 1), repeat=4)), dtype=np.int64).T
    mass = np.prod([np.where(v == s, 7, 1) for v, s in zip((x, u, w, z), context)], axis=0)
    targets = (4*x+81*u, 112*x+81*w+4*z, 81*x, 81*z)
    e, o, c, d = [explained(mass, target) for target in targets]
    const = [int(mass @ (target*target))*PRECISION for target in targets]
    g = np.arange(65536, dtype=np.int64)
    no_w = (g & 0x3333) == ((g >> 2) & 0x3333)
    odd_next = 0
    for j in range(0, 16, 2):
        pair = 3 << j
        odd_next += d[g & pair]+d[(~g) & pair]
    scores = {}
    for f in range(65536):
        if (f ^ (f >> 1)) & 0x7777:
            continue
        needs_u = (f & 0x0f0f) != ((f >> 4) & 0x0f0f)
        even = e[f] + e[65535 ^ f]
        even_next = sum(c[f & group]+c[(~f) & group] for group in (0x0f0f, 0xf0f0))
        odd = o[g & f]+o[(~g) & f]+o[g & ~f]+o[(65535 ^ f) & (~g)]
        options = {}
        for j, l in product(range(3), repeat=2):
            benefit = j*odd+l*odd_next
            options[j, l, 0] = benefit[no_w].max()
            options[j, l, 1] = benefit.max()
        for a, b in product((0, 1), repeat=2):
            if needs_u and not a:
                continue
            for key in product(range(3), repeat=4):
                i, j, k, l = key
                total = int(i*even+k*even_next+options[j, l, b])
                index = (a, b, key)
                scores[index] = max(total, scores.get(index, -1))
    # Number of cells is at most 2,4,4,16 for each of four outputs.
    denom = int(mass.sum())*PRECISION
    result = {}
    for index, value in scores.items():
        key = index[-1]
        v = sum(x*y for x, y in zip(key, const))-value
        rounding = sum(x*y for x, y in zip(key, (2, 4, 4, 16)))
        result[index] = Q(v-rounding, denom), Q(v, denom)
    return result


def check_weights():
    for first in (True, False):
        old = (0,) if first else (-1, 1)
        cases = [local(ctx) for ctx in product((-1, 1), old, old, (-1, 1))]
        assert len(cases[0]) == 4*81
        for a, b, key in cases[0]:
            lo, hi = [sum(row[a, b, key][i] for row in cases)/len(cases) for i in (0, 1)]
            assert lo <= bounds.narrow(a, b, first)[key] <= hi
    print('Enclosed 648 weighted minima with 16 x 65536 truth tables per context.')


def direct_price(u, forbid):
    # Optimize the scalar bill directly at a given price, without a slot frontier.
    best = 100
    for mask in range(64):
        bill = Q(5589, 1024)+Q(mask.bit_count(), 8)
        for i in (0, 2, 4):
            shifted = ((mask >> i) | (mask << (6-i))) & 63
            bill += min(Q(cost, bounds.SCALE)+u*n for seq, n, cost in bounds.chain(shifted)
                        if not any(seq[t-1] for t in forbid))
        best = min(best, bill)
    return best


if __name__ == '__main__':
    paths()
    check_weights()
    rows = json.loads((bounds.HERE/'bounds.json').read_text())['cases']
    assert direct_price(Q(rows[0]['upper']), []) == Q(5199, 784)
    assert direct_price(0, [1]) > Q(5199, 784)
    print('Verified the strict price boundary and second-request obstruction.')
