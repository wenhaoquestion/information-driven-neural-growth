"""Bound an observable stopping policy over the full error intervals."""
import csv
from fractions import Fraction as Q
from math import comb
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

K = 21
unit = 10**6
root = Path(__file__).resolve().parent
rule = {}
with (root/"policy.csv").open() as f:
    for k, j, c, b, a in list(csv.reader(f))[1:]:
        key = int(k), int(j)
        v = tuple(Q(int(x), unit) for x in (c, b, a))
        assert key not in rule and sum(v) == 1 and min(v) >= 0
        rule[key] = v


def coefficients():
    # Feed fictitious replies after stopping. At depth 21 condition on
    # the number of ones. All orders with that count are equiprobable.
    reached = [Q(1)]
    leaves = [[Q(0)]*(K+1) for _ in range(3)]
    seen = set()
    for k in range(K+1):
        nxt = [Q(0)]*(k+2)
        for j, w in enumerate(reached):
            if not w:
                continue
            seen.add((k, j))
            c, b, a = rule.get((k, j), (1, 0, 0))
            assert not c or k < K
            nxt[j] += w*c
            nxt[j+1] += w*c
            for h in range(K-k+1):
                p = w*Q(comb(K-k, h), comb(K, j+h))
                for row, x in zip(leaves, (b, a, k*(a+b))):
                    row[j+h] += p*x
        reached = nxt
    assert set(rule) <= seen and not any(reached)
    assert all(b+a == 1 and 3 <= n <= K for b, a, n in zip(*leaves))
    return leaves


def split(v):
    a, b = [], []
    while v:
        a.append(v[0])
        b.append(v[-1])
        v = [(x+y)/2 for x, y in zip(v, v[1:])]
    return a, b[::-1]


def certify(v, level=0):
    if min(v) >= 0:
        return 1, level
    assert level < 16
    (a, b), (c, d) = [certify(part, level+1) for part in split(v)]
    return a+c, max(b, d)


def verify():
    m = Q(24, 25)
    L0, L1 = Q(".49266012844"), Q(".49266012845")
    T0, T1 = Q("9.1073596612"), Q("9.1073596613")
    assert 36*(1-m*L0)**2 > 10 > 36*(1-m*L1)**2 > 0
    assert T0**2 < 90*m*m < T1**2
    install, one, counts = coefficients()
    for r in (0, 1):
        B, A = [(Q("4.962261"), Q("-.252645")),
                (Q("-5.140427"), Q(".245019"))][r]
        assert B <= (L0-r)*(T0 if not r else T1)+18*m*m*(Q(".06")*(L0-r)-Q(".0009"))
        assert A <= 9*m*m*(Q(".06")*(r-L1)-Q(".0009"))
        v = [B*b+A*a-n/100 for b, a, n in zip(install, one, counts)]
        for changed in (0, 1):
            curve = v[::-1] if changed else v
            intercept = [[Q("4.7106"), Q("-.0001")],
                         [Q("-5.0154"), Q("-.0792")]][r][changed]
            slope = Q("-.5071") if r and changed else 0
            gap = [x-intercept-slope*Q(i, K) for i, x in enumerate(curve)]
            pieces, depth = certify(split(split(gap)[0])[0])
            print("endpoint", r, "changed", changed, "pieces", pieces, "max_depth", depth)
    tilt = Q(".063335")
    for r, base in enumerate((
        (8*Q("4.7106")-8*Q(".0001"))/128,
        (-7*Q("5.0154")-8*Q(".0792")-Q(".8")*Q(".5071"))/128,
    )):
        margin = base-Q(".01")+tilt*(T1 if not r else T0)*(r-L1)
        assert margin > Q(".00023")
        print("endpoint", r, "margin above", margin*10**6//1, "millionths")
    assert 9*Q("9.726")/128 < Q(".684")
    print("Continuum certificate passes.")


if __name__ == "__main__":
    verify()
