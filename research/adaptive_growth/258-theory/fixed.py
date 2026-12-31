"""Stopping with both predictors fixed. Backward Bernstein recursion."""
import csv
from fractions import Fraction as Q
from pathlib import Path

from certify import certify, split

cap = 16
tilt = Q(".008478")
base = Q(".26357")
L0, L1 = Q(".49266012844"), Q(".49266012845")
T0, T1 = Q("9.1073596612"), Q("9.1073596613")
m = Q(24, 25)
assert 36*(1-m*L0)**2 > 10 > 36*(1-m*L1)**2 > 0
assert T0**2 < 90*m*m < T1**2
lines = [list(map(Q, ["3.12885", "-1.17912", "-.0002", "0"])),
         list(map(Q, ["-3.31193", "1.19366", "-.05966", "-.43931"]))]


def policy():
    rule = {}
    with Path(__file__).with_name("fixed.csv").open() as f:
        for s, k, j, c, b, a in list(csv.reader(f))[1:]:
            key = int(s), int(k), int(j)
            v = tuple(Q(int(x), 10**6) for x in (c, b, a))
            assert key not in rule and sum(v) == 1 and min(v) >= 0
            rule[key] = v
    return rule


def curve(rule, s, r, visits):
    # Lower bounds for the reward relative to a constant install probability.
    B = (1-base)*(T0 if not r else T1)*(L0-r)
    A = -base*(T1 if not r else T0)*(L1-r)
    memo = {}

    def walk(k, j):
        n = cap-k
        if (k, j) in memo:
            return memo[k, j]
        visits.add((s, k, j))
        c, b, a = rule.get((s, k, j), (0 if n == 0 else 1, 0, 0))
        assert c+b+a == 1 and (not c or n > 0)
        v = [b*B+a*A-c*Q(".01")]*(n+1)
        if c:
            zero = walk(k+1, j)
            one = walk(k+1, j+1)
            for i in range(n):
                v[i] += c*Q(n-i, n)*zero[i]
                v[i+1] += c*Q(i+1, n)*one[i]
        memo[k, j] = v
        return v
    return walk(0, 0)


if __name__ == "__main__":
    rule = policy()
    visits = set()
    for r, (minus, plus, a, b) in enumerate(lines):
        assert a <= 0 and b <= 0
        assert (minus > 0 >= plus) if not r else (plus > 0 >= minus)
        for s, intact in [(-1, minus), (1, plus)]:
            values = curve(rule, s, r, visits)
            for changed in (0, 1):
                v = values[::-1] if changed else values
                gap = [x-(a+b*Q(i, cap) if changed else intact) for i, x in enumerate(v)]
                parts, depth = certify(split(split(gap)[0])[0])
                print("endpoint", r, "sign", s, "changed", changed, "pieces", parts, "max_depth", depth)
        gross = ((8-r)*minus+(16+r)*plus+8*a+Q(".8")*b)/128
        margin = gross-Q(".01")+tilt*(T1 if not r else T0)*(r-L1)
        assert margin > Q(".0001")
        print("endpoint", r, "margin above", margin*10**6//1, "millionths")
    assert set(rule) <= visits
    assert 9*(lines[0][0]-lines[0][1]-lines[1][0]+lines[1][1])/128 < Q(".621")
    print("Fixed predictors pass.")
