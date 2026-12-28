"""Exact challenges from PROTOCOL.md. Python 3.12, standard library."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from math import comb, gcd, prod
import sys


HALF = Q(1, 2)
COST = Q(1, 36)
SIZES = (1, 2, 3, 4, "inf")
PARTS = ("123", "12|3", "13|2", "1|23", "1|2|3")


@cache
def cells(part):
    return tuple(tuple(int(i)-1 for i in block) for block in part.split("|"))


def joint(m, u):
    law = tuple(r*HALF + sign*s for r, s in zip(m, u, strict=True)
                for sign in (-1, 1))
    assert min(law) > 0 and sum(law) == 1
    return law


def table(part, p):
    return [sum(p[2*i+y] for i in block) for block in cells(part) for y in (0, 1)]


def rank(rows):
    basis = {}
    for row in rows:
        v = list(map(Q, row))
        for i in range(len(v)):
            if not v[i]:
                continue
            if i not in basis:
                basis[i] = [x/v[i] for x in v]
                break
            v = [x - v[i]*y for x, y in zip(v, basis[i], strict=True)]
    return len(basis)


def brute(part, p, k):
    """Assessor only. Score every training sequence and test atom."""
    route = {2*i+y: block for block in cells(part) for i in block for y in (0, 1)}
    total = Q(0)
    for train in product(range(len(p)), repeat=k):
        probability = prod(p[t] for t in train)
        for test, mass in enumerate(p):
            ys = [t % 2 for t in train if route[t] == route[test]]
            prediction = Q(sum(ys), len(ys)) if ys else HALF
            total += probability * mass * (prediction - test % 2)**2
    return total


@cache
def terms(k, m):
    """f(m), d(m) and their derivatives for mass m, 0 < m <= 1."""
    if k == "inf":
        return Q(0), 1/m, Q(0), -1/m**2
    f = d = df = dd = Q(0)
    for j in range(1, k+1):
        # Multiply Bin(k,m)[j] by m/(4j) or (1+1/j)/m.
        def power(a):
            b = k-j
            scale = comb(k, j)
            val = scale * m**a * (1-m)**b
            grad = a * val / m
            if b:
                grad -= b * scale * m**a * (1-m)**(b-1)
            return val, grad

        v, dv = power(j+1)
        f += v / (4*j)
        df += dv / (4*j)
        v, dv = power(j-1)
        d += v * Q(j+1, j)
        dd += dv * Q(j+1, j)
    return f, d, df, dd


def loss(part, m, u, k):
    risk = Q(1, 4)
    for block in cells(part):
        f, d, _, _ = terms(k, sum(m[i] for i in block))
        risk += f - d * sum(u[i] for i in block)**2
    return risk


def prices(old, new, m, u, sizes=SIZES, enumerate_all=False):
    p = joint(m, u)
    result = {}
    for k in sizes:
        a, b = (loss(part, m, u, k) for part in (old, new))
        if enumerate_all and k != "inf":
            assert (a, b) == (brute(old, p, k), brute(new, p, k))
        result[str(k)] = dict(keep=a, change=b, gain=a-b,
                              decision="change" if a-b > COST else "keep")
    return result


def compressed():
    # Columns in order (1,0), (1,1), (2,0), (2,1), (3,0), (3,1).
    rows = [[HALF * (x == i) for x in range(3) for _ in range(2)]
            for i in range(3)]
    for indices in ((2,), (3,), (0, 5), (1, 4)):
        rows.append([HALF * (i in indices) for i in range(6)])
    assert all(sum(col) == 1 for col in zip(*rows))
    return rows


def one_example(log):
    """Use only observable probabilities. The first three are half masses."""
    m1, m2, m3, _, half_y2, _, half_flipped = log
    u2 = 2 * half_y2 - m2
    delta = 2 * half_flipped - m1 - m3
    return 2 * m2 * (m1 - m3) - 4 * u2 * delta


def witness():
    rows = compressed()
    ranks = [rank(rows), rank(rows + [[0, 1]*3])]
    assert ranks == [5, 6]
    m = (Q(1, 3),)*3
    worlds, curve = [], []
    for j in range(-14, 15):
        t = Q(j, 120)
        u = (t+Q(1, 24), -Q(1, 12), t-Q(1, 24))
        p = joint(m, u)
        log = [sum(x*y for x, y in zip(row, p, strict=True)) for row in rows]
        if not curve:
            first = log
        assert log == first
        full = abs(j) == 10
        scores = prices("12|3", "1|23", m, u, enumerate_all=full)
        assert one_example(log) == scores["1"]["gain"] == COST
        if full:
            worlds.append(dict(t=t, scores=scores))
        curve.append([t] + [scores[str(k)]["gain"] for k in SIZES])
    for k in ("2", "inf"):
        assert worlds[0]["scores"][k]["gain"] < COST < worlds[1]["scores"][k]["gain"]
    return dict(ranks=ranks, log=first, worlds=worlds, curve=curve)


def controls():
    m = (Q(1, 4),)*4
    logs, results = [], []
    for pattern in ((-1, 1, -1, 1), (1, -1, -1, 1)):
        u = tuple(Q(i, 16) for i in pattern)
        logs.append(table("12|3|4", joint(m, u)))
        results.append(prices("123|4", "12|3|4", m, u))
    assert logs[0] == logs[1] and results[0] == results[1]

    m = (HALF, HALF)
    worlds = []
    for delta in (Q(0), Q(3, 16)):
        u = (-delta, delta)
        assert table("12", joint(m, u)) == [HALF, HALF]
        worlds.append(prices("12", "1|2", m, u, sizes=(2, "inf")))
    for k in ("2", "inf"):
        assert worlds[0][k]["gain"] < COST < worlds[1][k]["gain"]
    return dict(coarse_log=logs[0], both=results[0], old_only=worlds)


def required(old, new, k):
    # Work in (m,u) coordinates, an invertible linear change.
    def same(part, i, j):
        return int(any(i in b and j in b for b in cells(part)))

    if k == 1:
        block = [[same(new, i, j) - same(old, i, j) for j in range(3)]
                 for i in range(3)]
    else:
        block = [[int(i in b) for i in range(3)]
                 for b in set(cells(old)) ^ set(cells(new))]
    zero = [0]*3
    return [v + zero for v in block] + [zero + v for v in block]


def directions():
    for z in product(range(-2, 3), repeat=3):
        if gcd(*z) == 1 and next(v for v in z if v) > 0:
            yield z


def crossings(old, new, k):
    """Each yield is two gradient rows obtained from a pair of exact ties."""
    for n in range(3, 13):
        for a in range(1, n-1):
            for b in range(1, n-a):
                m = [Q(i, n) for i in (a, b, n-a-b)]
                blocks = [(sign, block, *terms(k, sum(m[i] for i in block)))
                          for part, sign in ((old, 1), (new, -1))
                          for block in cells(part)]
                gap = COST - sum(s*f for s, _, f, *_ in blocks)
                if not gap:
                    continue
                for z in directions():
                    data = [(s, block, d, df, dd, sum(z[i] for i in block))
                            for s, block, _, d, df, dd in blocks]
                    coeff = -sum(s*d*w*w for s, _, d, _, _, w in data)
                    if gap * coeff <= 0:
                        continue
                    r = gap / coeff
                    if any(4*r*z[i]**2 >= m[i]**2 for i in range(3)):
                        continue
                    # Average gradients at ±sqrt(r) z and divide their
                    # difference by 2 sqrt(r). Both combinations are rational.
                    even, odd = [Q(0)]*6, [Q(0)]*6
                    for s, block, d, df, dd, w in data:
                        for i in block:
                            even[i] += s*(df - dd*r*w*w)
                            odd[3+i] -= 2*s*d*w
                    yield even, odd


def challenge():
    records = []
    for old, new in product(PARTS, repeat=2):
        if all(any(set(b) <= set(c) for c in cells(new)) for b in cells(old)):
            continue
        for k in SIZES:
            span = [[1, 1, 1, 0, 0, 0]]
            target = span + required(old, new, k)
            need = rank(target)
            count = 0
            for pair in crossings(old, new, k):
                count += 1
                assert rank(target + list(pair)) == need
                for row in pair:
                    if rank(span + [row]) > len(span):
                        span.append(row)
                if len(span) == need:
                    break
            records.append([old, new, k, count, len(span), need])
    return records


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O to enable exact comparisons.")
    result = dict(price=COST, sizes=SIZES, witness=witness(),
                  controls=controls(), ranks=challenge())
    print(json.dumps(result, default=str, separators=(",", ":")))
