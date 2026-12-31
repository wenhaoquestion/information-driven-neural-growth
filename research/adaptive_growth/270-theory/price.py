"""Verify the complete endpoint laws and price one or two batches."""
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
    for name in ("fixed",):
        for r in (0, 1):
            keys = [key for key in groups if key[:2] == (name, r)]
            assert len(keys) == 12
            assert sum(weights[key] for key in keys) == 1
            for key in keys:
                for sign in (-1, 1):
                    rows = {((a*sign, b*sign), (i*sign, j*sign), l): pair
                            for ((a, b), (i, j), l), pair in groups[key].items()}
                    validate(r, rows)
                    for (c, d, f), (w, u) in rows.items():
                        t = u if c == d else 1-u
                        tables[name, f, d][r][t] += weights[key]*w/2
    assert len(groups) == 24
    return tables


def price(x, y, fit):
    # Lower test mass for each word. Subtract the lower fee on continuation.
    s = (1-high)*x+low*y
    if not s:
        return Q(0), Q(0)
    d = y-x
    h = high*(1-high)
    return (Q("9.10736")*h*max(0, d)+fit*(9 if d > 0 else 18)*m*m*h*h*d*d/s, s*fee)


def word(rows, k, j):
    return [sum(w*t**j*(1-t)**(k-j) for t, w in row.items()) for row in rows]


def by_first_length(rows, cap, fit, batches):
    # H[k,j] is the contribution of ONE ordered prefix. At a second
    # batch of length b count all suffix orders before maximizing.
    H = {(k, j): price(*word(rows, k, j), fit)
         for k in range(cap+1) for j in range(k+1)}
    initial = H[0, 0][1]
    options = []
    for k in range(cap+1):
        value = -k*initial
        for j in range(k+1):
            upper = cap-k if k and batches == 2 else 0
            best = max(sum(comb(b, i)*H[k+b, j+i][0] for i in range(b+1))
                       -b*H[k, j][1] for b in range(upper+1))
            value += comb(k, j)*best
        options.append(value)
    return options


def verify():
    tables = experiments()
    print("cap,batches,fits,warning,first_negative,first_positive,upper_millionths")
    for cap in (16, 21):
        for batches, fit in ((1, True), (2, False), (2, True)):
            for f in (0, 1):
                value = 0
                first = []
                for d in pairs:
                    rows = tables["fixed", f, d]
                    if 0 in d:
                        assert rows[0] == rows[1]
                    elif d[0] == 1:
                        assert rows == tables["fixed", f, (-1, -d[1])]
                        scores = by_first_length(rows, cap, fit, batches)
                        value += 2*max(scores)
                        first.append(scores.index(max(scores)))
                limit = -(-value*10**6//W[f])
                if not fit:
                    assert limit < 10000
                print(cap, batches, "free" if fit else "fixed", f, *first, limit, sep=",")


if __name__ == "__main__":
    verify()
