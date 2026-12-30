"""Search for two-state certificates. All optimization arithmetic is rational."""
import csv
from fractions import Fraction as F
from functools import cache
from math import comb

STEPS = 10**12
DESIGNS = [(8, 0), (4, 1), (0, 2)]  # shifted, target
MODES = ["late", "early", "optional"]  # early install, mandatory or optional use


@cache
def counts(n, x):
    return {(j, m-j): F(comb(n, m)*comb(m, j)*(16+3*x)**j*(16-3*x)**(m-j)
                       * 32**(n-m), 64**n)
            for m in range(n+1) for j in range(m+1)}


@cache
def likelihood(s, t, p8, x):
    law = {h+k: a*b for h, a in counts(s, p8).items() for k, b in counts(t, x).items()}
    assert sum(law.values()) == 1
    return law


def oracle(x):
    return F(max(9*(4+abs(x))**2, 248+18*x*x), 16)


def response(u, mode):
    # Sunk fee reduces the saving of keeping one by 8/16 after early installation.
    fee = 8 if mode == "optional" else 0
    if mode == "early" or 248+18*u*u > 9*(4+abs(u))**2-fee:
        return "both", (248-18*u*u)/16, 36*u/16
    assert u > 0
    return "X", (144-fee-9*u*u)/16, (72+18*u)/16


def risk_pair(design, mode, r, save=None):
    low = likelihood(*design, 1, -1)
    high = likelihood(*design, 3, 4)
    a, b = oracle(-1), oracle(4)
    for h, left in low.items():
        right = high[h]
        u = (4*(1-r)*right-r*left)/(r*left+(1-r)*right)
        action, c, d = response(u, mode)
        a -= left*(c-d)
        b -= right*(c+4*d)
        if save is not None:
            save[h] = action, u
    return a, b


def bracket(design, mode):
    i, j = 0, STEPS
    while j-i > 1:
        k = (i+j)//2
        l, h = risk_pair(design, mode, F(k, STEPS))
        if l > h:
            i = k
        else:
            j = k
    return F(i, STEPS), F(j, STEPS)


def rounded(v, up=False):
    units = (v*STEPS).__ceil__() if up else (v*STEPS).__floor__()
    sign = "-" if units < 0 else ""
    return f"{sign}{abs(units)//STEPS}.{abs(units)%STEPS:012d}"


def solve(design, mode, target_rules):
    a, b = bracket(design, mode)
    A, B = {}, {}
    l0, h0 = risk_pair(design, mode, a, A)
    l1, h1 = risk_pair(design, mode, b, B)
    d0, d1 = l0-h0, l1-h1
    assert d0 > 0 > d1
    # Draw the rule at a with weight w. Reconstruct w exactly from a and b.
    w = -d1/(d0-d1)
    upper = w*l0+(1-w)*l1
    assert upper == w*h0+(1-w)*h1
    lower = max(a*l0+(1-a)*h0, b*l1+(1-b)*h1)
    assert 0 <= upper-lower < F(1, STEPS)
    jumps = [h for h in A if A[h][0] != B[h][0]]
    if design == (0, 2):
        assert not jumps
        for (_, _, j, k), (action, u) in A.items():
            target_rules.writerow([mode, j, k, action, rounded(u)])
    return [mode, *design, rounded(a), rounded(b), rounded(lower),
            rounded(upper, True), len(jumps)]


if __name__ == "__main__":
    with open("bounds.csv", "w", newline="") as f, open("target.csv", "w", newline="") as g:
        table, rules = (csv.writer(file, lineterminator="\n") for file in (f, g))
        table.writerow("timing shifted target left right lower upper switches".split())
        rules.writerow("timing plus minus read u_at_left_floor".split())
        for timing in MODES:
            for allocation in DESIGNS:
                table.writerow(solve(allocation, timing, rules))
