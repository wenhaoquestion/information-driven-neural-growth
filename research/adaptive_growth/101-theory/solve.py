"""Construct the exact lower and upper witnesses. Write one CSV to stdout."""
import csv
import sys
from fractions import Fraction as Q

from field import Root, root

m, n = Q(24, 25), Q(3, 4)
P, K = Q(25, 128), Q(9, 16)
A = 18*(P*m*m+n*n/2)
H = (-1, 0, 1)


def advantage(y):
    return Q(5, 2)-9*(1-y)**2


def g(t):
    return A*t*t+P*max(0, advantage(m*t))+max(0, advantage(n*t))*Q(1, 2)


D = g(Q(1))
lam = (1-Root(0, Q(1, 6)))/m


def mass(h, x):
    return Q(3, 4) if h == 0 else (1+h*K*x)/8


t = {h: lam*(1+h*K)/(1+h*K*lam) for h in H}


def line(u, w):
    b = 2*A*u+w*18*P*m*(1-m*u)
    return A*u*u+w*P*advantage(m*u)-u*b, b


def polynomial(z):
    # Expand the weighted sum of the three fitted lines.
    a = b = c = 0
    for h, w in zip(H, (0, z, 1)):
        i, j = line(t[h], w)
        p, d = mass(h, Q(0)), h*K/8
        a += p*i
        b += p*j+d*i
        c += d*j
    return a, b, c


def residual(z):
    _, b, c = polynomial(z)
    return b+c-D


def certificate():
    assert A == Q(3321, 400) and D == Q(62443, 6400)
    assert 0 < t[-1] < t[0] == lam < t[1] < lam*m/n < 1
    assert advantage(m*lam) == 0 and advantage(n*t[1]) < 0
    w = (D-2*A*lam)/(18*P*m*(1-m*lam))
    assert 0 < w < 1
    base = D*lam-g(lam)
    assert line(lam, w) == (-base, D)

    r0, r1 = residual(0), residual(1)
    assert r0 < 0 < r1
    z = -r0/(r1-r0)
    a, b, c = polynomial(z)
    assert 0 < z < 1 and b+c == D and b > 0 and 0 < 2*c < A
    linked = D*lam-sum(mass(h, lam)*g(t[h]) for h in H)
    assert linked == -a and 0 < linked < base
    fee = base-linked
    assert fee-c/4 < 0

    # Cost of forcing the same installation probability across records
    # on double concordant probes, even with a record-dependent refit.
    gap = P*min(mass(1, lam)*advantage(m*t[1]),
                -mass(-1, lam)*advantage(m*t[-1]))
    # With optional use a mistaken installation can cost just the flat fee.
    optional_gap = min(gap, P*mass(1, lam)/2)
    assert 0 < optional_gap < gap < fee
    return dict(lambda_prior=lam, no_history_skip=w, minus=t[-1], plus=t[1],
                residual_zero=r0, residual_one=r1, linked_neutral_skip=z,
                alpha=a, beta=b, gamma=c, no_history=base, unrelated=base,
                linked=linked, unrelated_fee=0, linked_fee=fee,
                midpoint_gain=fee-c/4, fixed_purchase_gap=gap,
                optional_fixed_purchase_gap=optional_gap)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    table = csv.writer(sys.stdout, lineterminator="\n")
    table.writerow(("quantity", "constant", "sqrt10", "lower", "upper"))
    for name, number in certificate().items():
        v = root(number)
        table.writerow((name, v.a, v.b, *v.bounds()))
