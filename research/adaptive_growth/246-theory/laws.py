"""Ordered rational experiments. Internal masses are in units of 1/128."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
pairs = tuple(product((-1, 0, 1), repeat=2))
zeros = [p for p in pairs if 0 in p]
W = (107, 21)
tenth = Q(1, 10)


def check(rows, r):
    clean, marg, stats = defaultdict(Q), defaultdict(Q), defaultdict(Q)
    for (c, d, f), (m, u) in rows.items():
        assert c in pairs and d in pairs and f in (0, 1)
        assert isinstance(m, Q) and m > 0 and isinstance(u, Q) and 0 <= u <= Q(1, 4)
        clean[c] += m
        for j, v in enumerate(d):
            marg[j, v] += m
        s = int(c != d)
        stats[s, 0] += m
        stats[s, 1] += f*m
        stats[s, 2] += u*m
    for a, b in pairs:
        def vote(i, j):
            return 8 if i == 0 else (7 if i == j else 1)
        assert clean[a, b] == sum(Q((1+r*i*j)*vote(a, i)*vote(b, j), 8)
                                  for i, j in product((-1, 1), repeat=2))
    for j, v in product((0, 1), (-1, 0, 1)):
        assert marg[j, v] == (32 if v else 64)
    for s, n, w in [(0, 120, 15), (1, 8, 6)]:
        assert [stats[s, j] for j in range(3)] == [n, w, n*tenth]


def channel(rows, k, counts=False):
    from math import comb
    out = defaultdict(Q)
    for (c, d, f), (m, u) in rows.items():
        p = u if c == d else 1-u
        if counts:
            for j in range(k+1):
                out[d, f, j] += m*comb(k, j)*p**j*(1-p)**(k-j)
        else:
            for word in product((0, 1), repeat=k):
                j = sum(word)
                out[d, f, word] += m*p**j*(1-p)**(k-j)
    assert sum(out.values()) == 128
    return dict(out)


def simple(r, paid):
    # Sign removed from the clean table. Split each flow over orientations.
    removed = 2*r-1
    rows = {}

    def put(i, f, change, mass, u, turn=-1):
        for a in (-1, 1):
            c = (a, a*removed) if change else (a, a*i)
            d = (a*turn, a*turn*i) if change else c
            assert int(c != d) == change and (c, d, f) not in rows
            rows[c, d, f] = (Q(mass, 2), u)

    if not paid:
        # More intact mass on the removed sign. On the opposite sign use
        # two distinct changed origins for each fixed destination.
        v = Q(5063, 22000)
        z = Q(33, 50)/v
        put(removed, 1, 0, 8, Q(59, 400))
        put(removed, 1, 1, Q(5, 2), Q(7, 125))
        put(-removed, 1, 0, 7, tenth)
        put(-removed, 1, 1, z, v)
        put(-removed, 1, 1, Q(7, 2)-z, Q(0), 1)
        put(1, 0, 0, 9, tenth)
        for i in (-1, 1):
            put(i, 0, 1, 1, Q(0))
        for c in zeros:
            rows[c, c, 0] = (Q(32 if c == (0, 0) else 16), Q(12-8*Q(59, 400)-16*tenth, 96))
    else:
        # A rational perturbation of the truthful advance test in study 215.
        for f in (0, 1):
            h = Q(49, 100)
            a, b, d = Q(".0216"), Q(".0098"), Q(".00134")
            if not f:
                a, b, d = (16+h)/128-a, (8-h)/128-b, Q(1, 128)-d
            t = (Q(".02326") if f else Q(".00656"))
            t += (r-h)*(Q(".00066") if f else Q(".00303"))
            changes = (6 if f else 2)
            for i in (1, -1):
                intact = 128*((a if i == 1 else b)+i*(r-h)*d)
                shift = i*removed*W[f]*Q(1, 2500)
                put(i, f, 0, intact, tenth+shift/intact)
                put(i, f, 1, changes-128*t if i == 1 else 128*t, tenth)
            for c in zeros:
                m = W[f]-changes-128*(a+b)
                rows[c, c, f] = (m/(3 if c == (0, 0) else 6), tenth)
    check(rows, r)
    return rows


def record(writer, name, r, weight, rows):
    check(rows, r)
    for (c, d, f), (m, u) in sorted(rows.items()):
        writer.writerow((name, r, weight, *c, *d, f, m/128, u))


def header():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("law r weight c1 c2 d1 d2 warning probability error".split())
    return writer


def previous():
    # Validate the released one-audit example under the new cap.
    from hashlib import sha256
    path = Path(__file__).resolve().parents[1]/"234-theory"/"witness.csv"
    assert sha256(path.read_bytes()).hexdigest() == (
        "843ba79adafe6ef980901ced50077cc20e1bf15903884ce55edcd57a0fbf3839")
    data = [defaultdict(lambda: [Q(0), Q(0)]) for _ in (0, 1)]
    with path.open() as f:
        for *args, p in list(csv.reader(f))[1:]:
            r, a, b, i, j, l, bit = map(int, args)
            key = ((a, b), (i, j), l)
            data[r][key][bit != int((a, b) != (i, j))] += 128*Q(p)
    rows = [{key: (x+y, y/(x+y)) for key, (x, y) in t.items()} for t in data]
    for r, t in enumerate(rows):
        check(t, r)
    assert max(u for t in rows for m, u in t.values()) == Q(17, 90)
    assert channel(rows[0], 1) == channel(rows[1], 1)
    assert channel(rows[0], 2) != channel(rows[1], 2)


if __name__ == "__main__":
    previous()
    w = header()
    for paid in (False, True):
        a, b = [simple(r, paid) for r in (0, 1)]
        if not paid:
            for k in range(4):
                assert (channel(a, k) == channel(b, k)) == (k <= 2)
        for r, rows in enumerate((a, b)):
            record(w, "paid" if paid else "two", r, 1, rows)
