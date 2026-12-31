"""Verify the complete endpoint laws and price both restricted policy classes."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
pairs = tuple(product((-1, 0, 1), repeat=2))
W = (107, 21)
low, high = Q(".49266012844"), Q(".49266012845")
m = Q(24, 25)
assert 36*(1-m*low)**2 > 10 > 36*(1-m*high)**2 > 0
assert Q("9.10736")**2 > 90*m*m
fee = Q(1, 100)


def read():
    groups = defaultdict(dict)
    weights = {}
    with Path(__file__).with_name("tests.csv").open() as f:
        for name, r, idx, w, a, b, c, d, flag, mass, u in list(csv.reader(f))[1:]:
            key = name, int(r), int(idx)
            assert weights.setdefault(key, Q(w)) == Q(w) > 0
            t = (int(a), int(b)), (int(c), int(d)), int(flag)
            assert t not in groups[key]
            groups[key][t] = Q(mass), Q(u)
    return groups, weights


def validate(r, rows):
    source, delivered, totals, wrong = (defaultdict(Q) for _ in range(4))
    for (c, d, f), (w, u) in rows.items():
        assert c in pairs and d in pairs and f in (0, 1)
        assert w > 0 and 0 <= u <= Q(1, 4)
        source[c] += w
        for i in range(2):
            delivered[i, d[i]] += w
        totals[c != d, f] += w
        wrong[c != d] += u*w
    for i, j in pairs:
        expected = Q(16+9*r*i*j, 2) if i*j else (32 if i == j else 16)
        assert source[i, j] == expected
    for i, j in product(range(2), range(-1, 2)):
        assert delivered[i, j] == (32 if j else 64)
    assert totals == {(0, 0): 105, (0, 1): 15, (1, 0): 2, (1, 1): 6}
    assert wrong == {0: 12, 1: Q(4, 5)}


def experiments():
    groups, weights = read()
    tables = defaultdict(lambda: [defaultdict(Q), defaultdict(Q)])
    for name in ("batch", "cap"):
        for r in (0, 1):
            keys = [key for key in groups if key[:2] == (name, r)]
            assert len(keys) == (8 if name == "batch" else 10)
            assert sum(weights[key] for key in keys) == 1
            for key in keys:
                for sign in (-1, 1):
                    rows = {((a*sign, b*sign), (i*sign, j*sign), l): pair
                            for ((a, b), (i, j), l), pair in groups[key].items()}
                    validate(r, rows)
                    for (c, d, f), (w, u) in rows.items():
                        t = u if c == d else 1-u
                        tables[name, f, d][r][t] += weights[key]*w/2
    assert len(groups) == 36
    return tables


def price(x, y):
    # Lower test mass for each word. Subtract the lower fee on continuation.
    s = (1-high)*x+low*y
    if not s:
        return Q(0), Q(0)
    d = y-x
    h = high*(1-high)
    return (Q("9.10736")*h*max(0, d)+(9 if d > 0 else 18)*m*m*h*h*d*d/s, s*fee)


def word(rows, k, j):
    return [sum(w*t**j*(1-t)**(k-j) for t, w in row.items()) for row in rows]


def adaptive(rows, cap):
    layer = []
    for k in reversed(range(cap+1)):
        next_layer = []
        for j in range(k+1):
            stop, charge = price(*word(rows, k, j))
            if k < cap:
                stop = max(stop, layer[j]+layer[j+1]-charge)
            next_layer.append(stop)
        layer = next_layer
    return layer[0]


def batch(rows):
    fee0 = price(*word(rows, 0, 0))[1]
    candidates = []
    for k in range(76):
        gross = sum(comb(k, j)*price(*word(rows, k, j))[0] for j in range(k+1))
        candidates.append(gross-k*fee0)
    # Reveal the exact bias for a lower fee than any longer contract.
    oracle = sum(price(rows[0].get(t, 0), rows[1].get(t, 0))[0]
                 for t in set(rows[0]) | set(rows[1]))
    candidates.append(oracle-76*fee0)
    return max(candidates), candidates.index(max(candidates))


def bounds():
    tables = experiments()
    print("comparison,warning,upper_millionths,record_millionths")
    for mode in ("cap4", "cap6", "batch"):
        for f in (0, 1):
            value = 0
            for d in pairs:
                rows = tables[mode[:3] if mode != "batch" else mode, f, d]
                if 0 in d:
                    assert rows[0] == rows[1]
                elif d[0] == 1:
                    assert rows == tables["batch" if mode == "batch" else "cap", f, (-1, -d[1])]
                    if mode == "batch":
                        best, _ = batch(rows)
                    else:
                        best = adaptive(rows, int(mode[-1]))
                    value += 2*best
            limit = -(-value*10**6//W[f])
            assert limit < 10000
            print(mode, f, limit, 10000, sep=",")
    # Fixed installations with both reads whenever installed.
    assert 18*m*m*Q(1, 16)*(Q(1, 7)+Q(1, 16))/128 < Q(".0017")


if __name__ == "__main__":
    bounds()
