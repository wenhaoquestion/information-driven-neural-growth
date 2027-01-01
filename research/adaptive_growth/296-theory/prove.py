"""Rational proof using count probabilities and degree-16 Bernstein bounds."""
import csv
from fractions import Fraction as Q
from math import comb, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
cap = 16
m, P = Q(24, 25), Q(25, 128)
C = 9*m*m
W = (107, 21)
eta = Q("-.935013666")
scale = 10**24
s = isqrt(10*scale**2)
assert s*s < 10*scale**2 < (s+1)**2
lo, hi = Q(s, scale), Q(s+1, scale)
L = (1-hi/6)/m, (1-lo/6)/m
T = 3*m*lo, 3*m*hi
bounds = [
    (4728251, -27515, 4728254, -17215, -46537, 2629134),
    (-5025151, 11731, 11734, -76608, 267, -3249427),
]
bounds = [tuple(Q(n, 10**6) for n in row) for row in bounds]


def read():
    with (root/"plans.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            flag, w, d0, d1, d2, zero = map(int, row[:6])
            assert len(row) == 8 and flag in (0, 1) and w > 0 and 0 <= zero <= 2
            d = tuple(Q(x, 10000) for x in (d0, d1, d2))
            assert all(0 < L[0]+x < L[1]+x < 1 for x in d)
            pair = [text.split("/") for text in row[6:]]
            for parts in pair:
                a = len(parts)-1
                for part in parts:
                    length = len(part)-1
                    assert 0 <= length <= cap-a and (a or not length)
                    assert set(part) <= set("012")
            yield flag, Q(w, 10**9), d, zero, pair


def gain(i, d):
    # Against the dual at L. Enclose both sides before taking differences.
    values = []
    for t in T:
        for l in L:
            v = C*d*(2*(i-l)-d)
            values.append(2*v if d < 0 else v+t*(i-l))
    return min(values), max(values)


def price(rules, i, f, sign):
    # sign index 0 for negative, 1 for positive. Lift each leaf to degree 16.
    result = [Q(0)]*(cap+1)
    for flag, w, shifts, zero, pair in rules:
        if flag != f:
            continue
        paid = [gain(i, d) for d in shifts]
        parts = pair[sign]
        a = len(parts)-1
        for j, part in enumerate(parts):
            length = len(part)-1
            n = a+length
            for h, label in enumerate(part):
                g = paid[int(label)][0]-paid[zero][1]-Q(n, 100)
                factor = w*g*comb(a, j)*comb(length, h)
                for b in range(cap-n+1):
                    k = j+h+b
                    result[k] += factor*Q(comb(cap-n, b), comb(cap, k))
    return result


def split(b):
    left, right = [], []
    while b:
        left.append(b[0])
        right.append(b[-1])
        b = [(x+y)/2 for x, y in zip(b, b[1:])]
    return left, right[::-1]


def certify(b, depth=0):
    if min(b) > 0:
        return 1, depth, min(b)
    assert depth < 20 and min(b[0], b[-1]) > 0
    (n, j, x), (o, k, y) = [certify(part, depth+1) for part in split(b)]
    return n+o, max(j, k), min(x, y)


def verify():
    rules = list(read())
    kappa = [sum(w for f, w, *_ in rules if f == flag) for flag in (0, 1)]
    assert all(0 < k < Q("1.2") for k in kappa)
    A, D = Q(3321, 400), Q(62443, 6400)
    assert Q(".886") < (D-2*A*L[1])/(P*T[1])
    assert (D-2*A*L[0])/(P*T[0]) < Q(".887")
    assert Q(".886")+eta/100 > 0 and Q(".887") < 1-max(kappa)/100
    print("Rates in billionths", *(int(k*10**9) for k in kappa))
    print("Endpoint warning product changed pieces depth slack_floor_in_billionths")
    J = 0
    for i, (a, d, M, c0, c1, e) in enumerate(bounds):
        assert M >= max(a, d, 0)
        for f, c in enumerate((c0, c1)):
            assert c+max(0, e/4) <= M/2
            for sign, floor in enumerate((a, d)):
                coefficients = price(rules, i, f, sign)
                for changed in (0, 1):
                    b = coefficients[::-1] if changed else coefficients
                    residual = [v-(c+e*j/cap if changed else floor) for j, v in enumerate(b)]
                    first_quarter = split(split(residual)[0])[0]
                    n, k, slack = certify(first_quarter)
                    print(i, f, 2*sign-1, changed, n, k, slack*10**9//1)
        zero = sum(W[f]*w*(gain(i, shifts[z])[0]-Q(1, 100))
                   for f, w, shifts, z, _ in rules)
        mix = min(eta*t*(i-l) for t in T for l in L)
        gross = (16-9*i)*a+(16+9*i)*d-8*M+2*c0+6*c1+Q(".8")*e
        margin = (gross+zero)/128+mix
        print("Margin floor in billionths", i, margin*10**9//1)
        assert margin > Q(30, 10**6)
        J += (1-2*i)*9*(a-d)/128
    print("Curvature", J)
    assert 0 < J < 1 and P*J/4 < 1 and P*J/100 < A/2


if __name__ == "__main__":
    verify()
