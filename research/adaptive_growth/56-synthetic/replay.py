"""Exact evaluation from raw sign triples after verifying the decision seal."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product

import machines as m

# Enclosures wider than half a unit in the last displayed place in #47.
ONE = F("30.545112331734")
PLAN = F("30.479394253354")
EPS = F(1, 10**12)
C, INSTALL = F(5, 32), F(1, 2)


@cache
def outcomes(act):
    """Group only after masking the missing sign. Counts per 32 in I,S."""
    seen = Counter()
    for x, z, y in product((-1, 1), repeat=3):
        obs = x if act != "Z" else 0, z if act != "X" else 0, y
        for w, source in enumerate((x, z)):
            seen[obs, w] += 7 if y == source else 1
    out = []
    for x, z, y in sorted({obs for obs, w in seen}):
        if act == "B":
            idx = 0 if x == z else (1 if y == x else 2)
        else:
            idx = int(y != x+z)
        out.append((idx, x, z, y, *(seen[(x, z, y), w] for w in (0, 1))))
    return out


@cache
def weights(act):
    return tuple(tuple(sum(row[4+w] for row in outcomes(act) if row[0] == j)
                       for w in (0, 1)) for j in range(3 if act == "B" else 2))


def evaluate(key, rows):
    """Conditional visits by forward recursion. Use the sealed coefficients."""
    n = len(rows)
    left, right = [0]*n, [0]*n
    mass = [(0, 0)]*n
    mass[key[0]] = (1, 1)
    edges = [list(zip(targets, weights(act), strict=True))
             for act, targets, *_ in rows]
    for t in range(m.T):
        i_next, s_next = [0]*n, [0]*n
        for i, (a, b) in enumerate(mass):
            left[i] = left[i]*32 + a
            right[i] = right[i]*32 + b
            for j, (l, h) in edges[i]:
                i_next[j] += a*l
                s_next[j] += b*h
        assert sum(i_next) == sum(s_next) == 32**(t+1)
        mass = list(zip(i_next, s_next))
    unit = 32**(m.T-1)
    assert sum(left) == sum(right) == m.T*unit
    loss = F(0)
    count = used = 0
    for i, (act, targets, u, v, den) in enumerate(rows):
        a, b = left[i], right[i]
        if not a+b:
            continue
        used += 1
        assert 4*(a+b)*u == (3*a*den if act != "Z" else 0)
        assert 4*(a+b)*v == (3*b*den if act != "X" else 0)
        if act == "B":
            count += a+b
        residual = sum((a*l+b*h)*(den*y-u*x-v*z)**2
                       for _, x, z, y, l, h in outcomes(act))
        loss += F(residual, 32*den**2)
    error, reads = loss/(2*unit), F(count, 2*unit)
    bill = error + C*reads + INSTALL*(key[4] >= 0)
    assert bill >= (PLAN if key[4] >= 0 else ONE) - EPS
    assert abs(bill-ONE) > EPS
    return bill, error, reads, used


def search():
    tables = m.verified()
    prices = {k: evaluate(k, rows) for k, rows in tables.items()}
    bill, _, reads, _ = prices[m.EXAMPLE]
    assert reads == 2*(1-F(1, 2**64))
    assert bill == F(19225, 512)-F(313, 2**73)
    return tables, prices



def backward(rows):
    """Independent 17-state check. Derive edges directly from the rule."""
    from math import lcm

    n = len(rows)
    assert n == 17
    unit = lcm(*(row[-1] for row in rows))**2
    totals = []
    for world in (0, 1):
        values = [0]*n
        scale = unit
        steps = []
        for i, (act, targets, u, v, den) in enumerate(rows):
            level = i-8
            assert act == ("B" if abs(level) <= 1 else ("X" if level > 0 else "Z"))
            stage = 0
            edges = Counter()
            for x, z, y in product((-1, 1), repeat=3):
                weight = 7 if (x, z)[world] == y else 1
                if act == "B":
                    delta = 0 if x == z else (2 if x == y else -2)
                else:
                    sign = 1 if level > 0 else -1
                    correct = (x if level > 0 else z) == y
                    delta = sign*(1 if correct else (-1 if abs(level) == 8 else -2))
                edges[min(16, max(0, i+delta))] += weight
                stage += weight*(den*y-u*x-v*z)**2*(unit//den**2)
            steps.append((stage+5*unit*(act == "B"), edges))
        for _ in range(64):
            values = [(stage*(scale//unit) + sum(w*values[j] for j, w in edges.items()))
                      for stage, edges in steps]
            scale *= 32
        totals.append(F(values[8], scale) + INSTALL)
    assert totals[0] == totals[1]
    return totals[0]


def report():
    tables, prices = search()
    wins = [k for k in prices if prices[k][0] < ONE]
    rank = lambda k: (prices[k][0], k)
    first = min(wins, key=lambda k: (prices[k][-1], *rank(k)))
    assert first == (8, 1, 2, 1, 1, 2)
    assert prices[first][-1] == 17
    assert backward(tables[first]) == prices[first][0]
    print("Verified", len(tables), "controllers. Strict wins over unrestricted One:", len(wins))
    print("Three-state example verified. Double reads 2(1-2^-64), bill 19225/512-313/2^73.")
    print("Allocated states | ports | tested | wins | tied best | reached | (m,u,d,e,r,s)"
          " | error | double reads | read charges | bill | One minus bill")
    for size in m.M:
        for two in [False, True]:
            pool = [k for k in prices if k[0] == size and (k[4]>=0) == two]
            key = min(pool, key=rank)
            bill, loss, reads, used = prices[key]
            print(2*size+1, 1+two, len(pool), sum(k in wins for k in pool),
                  sum(prices[k][0] == bill for k in pool), used, key,
                  *(format(n, ".12f") for n in (loss, reads, C*reads, bill, ONE-bill)), sep=" | ")
    for k in (first, min(wins, key=rank)):
        bill, _, _, used = prices[k]
        other = min((x for x in prices if x[4] == -1 and prices[x][-1] <= used), key=rank)
        print("Selected", k, "matched One", other)
        print(f"Matched saving {prices[other][0]-bill:.12f}, above Plan {bill-PLAN:.12f}")
        # The reference is rounded. Round budgets DOWN after subtracting EPS.
        for label, scale in [("total", 1), ("per state", used), ("per bit", (used-1).bit_length())]:
            safe = (ONE-bill-EPS)*10**10//scale
            print(f"Conservative {label} budget {F(safe, 10**10):.10f}")
    print("17-state witness. Signed level, read, successor levels, X and Z weights (rounded)")
    for j, (act, dst, u, v, den) in enumerate(tables[first]):
        print(j-8, act, tuple(i-8 for i in dst), f"{F(u, den):.10f} {F(v, den):.10f}")


if __name__ == "__main__":
    report()
