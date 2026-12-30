"""Cross-check paths symbolically and the local lower bounds by full truth tables."""
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITES = range(6)


def dependencies(mask, cut):
    """All possible raw dependencies, with specified send events removed."""
    paid = [set() for i in SITES]
    sent, seen = {}, {}
    for t in range(4):
        inputs = [paid[i] | {(i, t)} for i in SITES]
        for h in range(2):
            msg = []
            for i in SITES:
                sent[i, t, h] = inputs[i]
                msg.append(set() if (i, t, h) in cut else inputs[i])
            inputs = [v | msg[i-1] for i, v in enumerate(inputs)]
        for i in SITES:
            paid[i] = inputs[i] if mask >> i & 1 else set()
            seen[i, t] = inputs[i]
    return sent, seen


def paths():
    # Block i = 0 by rotational symmetry. Raw dependencies overestimate any code.
    for mask in range(64):
        sent, _ = dependencies(mask, set())
        for t in (1, 2, 3):
            f, g = (0, t, 0), (0, t, 1)
            x, u, w, z = (0, t), (4, t-1), (3, t-1), (5, t)
            hidden = {x, u, w, z, (4, t), (3, t)}
            assert sent[f] & hidden <= ({x, u} if mask & 1 else {x})
            assert sent[g] & hidden <= ({x, u, w, z} if mask & 32 else {x, u, z})
            _, e = dependencies(mask, {f})
            _, b = dependencies(mask, {g})
            _, both = dependencies(mask, {f, g})
            assert not (e[2, t] & hidden)
            assert not (both[1, t] & hidden)
            if t == 1:
                _, full = dependencies(mask, set())
                assert not ({x, (0, 2)} & e[4, 2])
                assert not ({z, (5, 2)} & b[3, 2])
                assert (x in full[4, 2]) == bool(mask & 4)
                assert (z in full[3, 2]) == bool(mask & 2)
    print('Causal paths verified for all masks.')


def subset(values):
    """Sums over all subsets of the sixteen possible input rows."""
    result = np.zeros(65536, dtype=np.int64)
    for j, v in enumerate(values):
        n = 1 << j
        result[n:2*n] = result[:n] + v
    return result


def gains(mass, target):
    # Floor and ceiling of (sum m y)^2 / sum m for each subset. Empty gives 0.
    a = subset(mass*target)**2
    b = np.maximum(subset(mass), 1)
    return (a+b-1)//b, a//b


def split(bounds, left, right):
    return np.stack([b[left]+b[right] for b in bounds])


def local(context, joint):
    """Upper and lower bounds on explained sums, all 16 x 65536 functions."""
    x, u, w, z = np.array(list(product((-1, 1), repeat=4)), dtype=np.int64).T
    mass = np.prod([np.where(v == s, 7, 1)
                    for v, s in zip((x, u, w, z), context)], axis=0)
    even, odd = 4*x + 81*u, 112*x + 81*w + 4*z
    even_gain, odd_gain = gains(mass, even), gains(mass, odd)
    constant = mass @ (even**2 + odd**2)
    words = np.arange(65536, dtype=np.int64)
    no_w = (words & 0x3333) == ((words >> 2) & 0x3333)
    states = list(product((0, 1), repeat=4))
    top = {key: np.array([-1, -1]) for key in states}
    # Future odd receiver gets X,U,W for free. Partition only the two Z values.
    if joint:
        constant += mass @ ((81*x)**2 + (81*z)**2)
        d_gain = gains(mass, 81*z)
        d = np.zeros((2, 65536), dtype=np.int64)
        for j in range(0, 16, 2):
            pair = 3 << j
            d += split(d_gain, words & pair, (~words) & pair)
        no_d = d[:, :1]
        c_gain = gains(mass, 81*x)
    for f in range(0, 65536, 1):
        # Exactly one truth value per (X,U), repeated across (W,Z).
        if (f ^ (f >> 1)) & 0x7777:
            continue
        needs_u = (f & 0x0f0f) != ((f >> 4) & 0x0f0f)
        benefit = split(even_gain, f, f ^ 65535)[:, None]
        benefit = benefit + split(odd_gain, words & f, (~words) & f)
        benefit += split(odd_gain, words & ~f, (~words) & (65535 ^ f))
        for c, d_paid in product((0, 1), repeat=2):
            value = benefit
            if joint:
                bit = f if c else 0
                add = sum(split(c_gain, bit & group, (~bit) & group)
                          for group in (0x0f0f, 0xf0f0))
                value = value + add[:, None] + (d if d_paid else no_d)
            for allowed, best in [(0, value[:, no_w].max(axis=1)), (1, value.max(axis=1))]:
                for a in range(int(needs_u), 2):
                    key = (a, allowed, c, d_paid)
                    top[key] = np.maximum(top[key], best)
    # The largest squared numerator is at most (4096 * 197)^2, within int64.
    return {key: [Q(int(constant-v), int(sum(mass))*224**2) for v in pair]
            for key, pair in top.items()}


def check_tables(certificate):
    for label in ['joint', 'first', 'last']:
        prev = (-1, 1) if label == 'last' else (0,)
        cases = [local(context, label == 'joint')
                 for context in product((-1, 1), prev, prev, (-1, 1))]
        for record in certificate['blocks']:
            key = tuple(record['bits'])
            lo, hi = (sum(case[key][i] for case in cases)/len(cases) for i in (0, 1))
            assert lo <= Q(record[label]) <= hi and hi-lo < Q(1, 500000)
    print('All 48 block entries enclosed by full truth-table bounds.')


if __name__ == '__main__':
    paths()
    check_tables(json.loads((HERE/'certificate.json').read_text()))
