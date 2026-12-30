"""Rational certificates enclosing the exact radical rules. No fitted grid."""
import csv
from fractions import Fraction as Q

A = Q(3321, 400)       # quadratic saving under two probes and mandatory use
M = Q(24, 25)          # posterior magnitude after two same-direction votes
P = Q(25, 128)         # mass of these records
COST = {"late": Q(5, 2), "optional": Q(2), "mandatory": Q(0)}
SCALE = 10**15


def slope(menu):
    """Secant of the optimized saving between retentions zero and one."""
    return A + sum(w*max(0, COST[menu]-9*(1-m)**2)
                   for w, m in [(P, M), (Q(1, 2), Q(3, 4))])


def bracket(c, d):
    if not c:
        return d/(2*A), d/(2*A)
    i, j = 0, SCALE
    while j-i > 1:
        k = (i+j)//2
        if 9*(1-M*Q(k, SCALE))**2 > c:
            i = k
        else:
            j = k
    return Q(i, SCALE), Q(j, SCALE)


def mix(r, d):
    return (d-2*A*r)/(P*18*M*(1-M*r))


def outward(value, upper=False):
    n = value*SCALE
    units = n.__ceil__() if upper else n.__floor__()
    assert units >= 0
    return f"{units//SCALE}.{units%SCALE:015d}"


def certify(menu, benchmark):
    c, d = COST[menu], slope(benchmark)
    l, h = bracket(c, d)
    assert 0 < l <= h < 1
    if c:
        assert 9*(1-M*l)**2 > c > 9*(1-M*h)**2
        assert 9*(1-Q(3, 4)*h)**2 > c
        assert d*M < 2*A  # mix is strictly decreasing
        assert 0 < mix(h, d) < mix(l, d) < 1
    w = mix(l, d)
    assert 0 <= w <= 1
    lower = d*l-A*l*l
    # Rational policy at l uses single reads with probability w in tied cells.
    # At l they are slightly suboptimal unless the formula is exact.
    upper = lower + w*P*(9*(1-M*l)**2-c)
    assert 0 <= upper-lower < Q(1, 10**13)
    return (menu, benchmark, d, l, h, w, mix(h, d), outward(lower), outward(upper, True))


if __name__ == "__main__":
    with open("certificates.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("menu reference slope left right skip_left skip_right lower upper".split())
        for mode in COST:
            writer.writerow(certify(mode, "late"))
        for mode in ("optional", "mandatory"):
            writer.writerow(certify(mode, mode))
