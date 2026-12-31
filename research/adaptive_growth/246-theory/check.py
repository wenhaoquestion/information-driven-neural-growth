"""Standalone CSV audit. Uses no experiment constructors or search routines."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parent
signs = (-1, 1)
pairs = tuple(product((-1, 0, 1), repeat=2))


def coin(p, word):
    b = F(1)
    for bit in word:
        b *= p if bit else 1-p
    return b


def toy():
    gaps = []
    for k in (1, 2, 3):
        total = 0
        for word in product(range(2), repeat=k):
            left = coin(0, word)+2*coin(F(3, 4), word)
            right = coin(1, word)+2*coin(F(1, 4), word)
            total += abs(left-right)
        gaps.append(total/6)
    assert gaps == [0, 0, F(1, 4)]
    print("Public coin exercise, ordered TV:", *gaps)


def clean():
    votes = {}
    for source in signs:
        dist = Counter()
        for x, z, noise in product(signs, repeat=3):
            y = noise*(x if source == 1 else z)
            v = 0 if x == z else x*y
            dist[v] += F(7 if noise == 1 else 1, 32)
        votes[source] = dist
    expected = [Counter(), Counter()]
    for a, b in product(signs, repeat=2):
        for i, j in pairs:
            m = votes[a][i]*votes[b][j]
            expected[0][i, j] += m/4
            if a == b:
                expected[1][i, j] += m/2
    return expected


def read(name):
    weights, groups = {}, defaultdict(list)
    with (root/name).open() as f:
        for v in csv.DictReader(f):
            key = int(v["r"]), v["law"]
            a = F(v["weight"])
            assert weights.setdefault(key, a) == a > 0
            c, d = [(int(v[j+"1"]), int(v[j+"2"])) for j in ("c", "d")]
            groups[key].append((c, d, int(v["warning"]), F(v["probability"]), F(v["error"])))
    return weights, groups


def validate(rows, r, ref):
    assert len({(c, d, l) for c, d, l, m, u in rows}) == len(rows)
    supply, delivered = Counter(), [Counter(), Counter()]
    warnings, wrong = Counter(), Counter()
    for c, d, l, m, u in rows:
        assert c in pairs and d in pairs and l in (0, 1)
        assert m > 0 and 0 <= u <= F(1, 4)
        supply[c] += m
        for j in range(2):
            delivered[j][d[j]] += m
        warnings[c != d, l] += m
        wrong[c != d] += m*u
    assert supply == ref[r]
    assert all(t == {-1: F(1, 4), 1: F(1, 4), 0: F(1, 2)} for t in delivered)
    for s in (0, 1):
        masses = [warnings[s, l]*128 for l in (0, 1)]
        assert masses == ([2, 6] if s else [105, 15])
        assert wrong[s]*1280 == sum(masses)


def distance(t):
    return sum(abs(t[0][j]-t[1][j]) for j in set(t[0]) | set(t[1]))/2


def audit():
    ref = clean()
    w, g = read("endpoints.csv")
    assert set(g) == set(product(range(2), ("two", "paid")))
    assert all(t == 1 for t in w.values())
    for (r, _), rows in g.items():
        validate(rows, r, ref)
    a, b = read("mixture.csv")
    assert len(b) == 17
    assert [sum(wt for (s, _), wt in a.items() if r == s) for r in (0, 1)] == [1, 1]
    for (r, _), rows in b.items():
        validate(rows, r, ref)
    for title, count in [("two", 2), ("mixed", 3)]:
        tests = [[], []]
        if title == "two":
            for r in (0, 1):
                tests[r].extend(g[r, title])
        else:
            # Expand each law with uniform simultaneous sign flip and swap.
            for key, rows in b.items():
                r, _ = key
                for s, j in product(signs, range(2)):
                    def perm(x):
                        return s*x[j], s*x[1-j]
                    copy = [(perm(c), perm(d), l, m, u) for c, d, l, m, u in rows]
                    validate(copy, r, ref)
                    tests[r].extend((c, d, l, m*a[key]/4, u) for c, d, l, m, u in copy)
        # Cache equal biases only after validating deterministic tuple functions.
        tables = []
        for rows in tests:
            rep = Counter()
            for c, d, l, m, u in rows:
                rep[d, l, u if c == d else 1-u] += m
            tables.append(rep)
        tv = []
        for k in range(5):
            law = [Counter(), Counter()]
            for r in (0, 1):
                for (d, l, p), m in tables[r].items():
                    for word in product(range(2), repeat=k):
                        law[r][d, l, word] += m*coin(p, word)
                assert sum(law[r].values()) == 1
            tv.append(distance(law))
            assert (tv[-1] == 0) == (k <= count)
        assert tv[3] >= F(1, 3200) if title == "two" else tv[4] >= F(21, 128000)*F(5, 8)
        print(title, "ordered TV at k=0..4:", *(str(t) for t in tv))
    print("Checked all 68 mixture components including zero counts and both error budgets.")
    return [g[r, "paid"] for r in (0, 1)]


def service(y):
    # One request. Integrate exact squared loss over signs and source noise.
    result = []
    for both in (0, 1):
        total = both*F(5, 2)
        for x, z, source, flip in product(signs, repeat=4):
            yhat = F(3, 8)*((1+y)*x+both*(1-y)*z)
            actual = (x if source == 1 else z)*flip
            total += (1+source*y)*(7 if flip == 1 else 1)*(yhat-actual)**2
        result.append(total)
    return min(result)


def reprice(paid):
    # Cross-check only. The outward bounds are produced separately by price.py.
    L = (1-F("3.162277660168379331998893544433")/6)*F(25, 24)
    with (root/"prices.csv").open() as f:
        for low, k, price, clear, warn in list(csv.reader(f))[1:]:
            assert int(price) == (int(low)+1)*10000
            k = int(k)
            for l, cap in enumerate((int(clear), int(warn))):
                obs = [Counter(), Counter()]
                for r in (0, 1):
                    for c, d, flag, mass, u in paid[r]:
                        if flag != l:
                            continue
                        p = u if c == d else 1-u
                        for j in range(k+1):
                            obs[r][d, j] += mass*comb(k, j)*p**j*(1-p)**(k-j)
                for strength in (F(0), F(3, 4), F(24, 25)):
                    bill = F(0)
                    for j, x in obs[0].items():
                        y = obs[1][j]
                        t = (1-L)*x+L*y
                        bill += t*service(strength*L*y/t)
                    gain = 10**6*(service(strength*L)-bill*128/(21 if l else 107))
                    assert gain < cap < int(price)
                    if strength == F(24, 25):
                        assert cap-1 < gain
    print("Repriced both warning states and three probe magnitudes by explicit service losses.")


if __name__ == "__main__":
    toy()
    reprice(audit())
