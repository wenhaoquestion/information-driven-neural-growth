"""Exact coefficient and frontier checks in Q(sqrt(10)), plus root isolation."""
import csv
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"101-theory"))
from field import Root, root


H, fee, k = Q(1, 2), Q(1, 100), Q(9, 16)
P, m, n = Q(25, 128), Q(24, 25), Q(3, 4)
A = 18*(P*m*m+n*n/2)
D = Q(62443, 6400)
L = (1-Root(0, Q(1, 6)))/m
d, V = H-L, L*(1-L)
T = 18*P*m*(1-m*L)
w = (D-2*A*L)/T
G = k*T/8
N = k*k/8*(A/(1-k*L)+(A-9*P*m*m)/(1+k*L))
z_old = (w-(1+k*L)/8)*Q(4, 3)


def posterior(v, h):
    return L+h*k*v/(1+h*k*L)


def line(t, decline, x):
    val = A*t*t+decline*P*(Q(5, 2)-9*(1-m*t)**2)
    slope = 2*A*t+decline*18*P*m*(1-m*t)
    return val+(x-t)*slope


def gain(v, z, x):
    total = Q(3, 4)*line(L, z, x)
    for h in (-1, 1):
        total += (1+h*k*x)/8*line(posterior(v, h), int(h == 1), x)
    return total-line(L, w, x)-fee


def neutral(v):
    return (gain(v, 0, 0)-gain(v, 0, 1))/(Q(3, 4)*T)


def surplus(v):
    return G*v+N*v*v-fee


def curvature(v):
    return G+2*N*v


def allowance(v):
    return fee+G*d*d+N*v*(v+2*d*d)


def improvement(v):
    return curvature(v)/4-allowance(v)


def ratio(v):
    return 1/(4*(v+d*d))-1


def check_polynomials():
    assert 0 < d < Q(1, 100) and 0 < N < 1
    assert 0 < w < 1 and 0 < z_old < 1
    assert 0 < posterior(V, -1) < L < posterior(V, 1) < L*m/n < 1
    assert 2*curvature(V) < A < D
    # Both identities have degree at most two in v and x.
    for v in (Q(0), V/2, V):
        z = neutral(v)
        for x in (Q(0), H, Q(1)):
            assert gain(v, z, x) == curvature(v)*(x-H)**2-allowance(v)
            assert gain(v, z_old, x)-gain(v, z, x) == Q(3, 4)*T*(z_old-z)*(x-L)
        assert surplus(v) == curvature(v)*(v+d*d)-allowance(v)
    # Degree-two Bernstein coefficients on [0,V].
    ends = neutral(0), neutral(V)
    center = 2*neutral(V/2)-sum(ends)/2
    assert 0 < ends[0] < center < ends[1] < 1
    assert gain(0, z_old, 0) == G*L*L-fee > 0
    assert gain(0, z_old, H) == G*d*d-fee
    assert allowance(0) == fee+G*d*d
    assert improvement(0) == allowance(0)*ratio(fee/G)
    return center


def isolate():
    # Bracket the zero-surplus variance by rationals of denominator 10^24.
    den = 10**24
    lo, hi = 0, den//4
    while hi-lo > 1:
        mid = (lo+hi)//2
        if surplus(Q(mid, den)) < 0:
            lo = mid
        else:
            hi = mid
    a, b = Q(lo, den), Q(hi, den)
    assert surplus(a) < 0 < surplus(b)
    assert L*d < a < b < fee/G < V
    return a, b


def rows():
    center = check_polynomials()
    a, b = isolate()
    mix = (G*L**2-fee)/fee
    fixed = ratio(fee/G)
    assert 0 < mix < fixed < ratio(b)
    # Holding installation decisions fixed, the unpaid fit can cancel
    # the paid slope error at a cost K*take**2/(1-take).
    C = A-9*P*m*m*w
    assert z_old < neutral(a) and C > 0

    def penalty(v):
        return (Q(3, 4)*T*(z_old-neutral(v)))**2/(4*C)

    assert 0 < penalty(a) < penalty(b) < Q(1, 10000)
    assert Q(3, 4)*T*(neutral(b)-z_old)/(2*C) < 1-L
    assert 0 < allowance(a) < allowance(b) < allowance(V)
    for name, val in dict(contact=L, prior_variance_max=V, linear=G,
                          quadratic=N, mixture_slope=mix, fixed_slope=fixed,
                          fixed_variance=fee/G, fixed_budget=allowance(0),
                          fixed_plateau=improvement(0), neutral_zero=neutral(0),
                          bernstein_middle=center, neutral_max=neutral(V),
                          saturation_budget=allowance(V), plateau=improvement(V)).items():
        yield name, val, val
    yield "root", a, b
    yield "optimal_slope", ratio(b), ratio(a)
    yield "first_budget", allowance(a), allowance(b)
    yield "first_gain", improvement(a), improvement(b)
    yield "take_per_allowance", 1/allowance(b), 1/allowance(a)
    yield "neutral_first", neutral(a), neutral(b)
    yield "fit_minus", posterior(b, -1), posterior(a, -1)
    yield "fit_plus", posterior(a, 1), posterior(b, 1)
    yield "refit_penalty", penalty(a), penalty(b)
    # A strict improvement even with the whole unpaid branch frozen.
    v = Q(3, 50)
    tilt = Q(3, 4)*T*(z_old-neutral(v))
    critical = H-tilt/(2*curvature(v))
    assert D > curvature(v)-tilt and H < critical < 1
    rate = gain(v, z_old, 1)/(-gain(v, z_old, critical))
    assert fixed < rate < ratio(b)
    yield "paid_only_critical", critical, critical
    yield "paid_only_rate", rate, rate


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("quantity", "lower", "upper"))
    for name, lo, hi in rows():
        left, right = root(lo).bounds(14)[0], root(hi).bounds(14)[1]
        assert Q(left) <= lo <= hi <= Q(right) and Q(right)-Q(left) <= Q(2, 10**14)
        out.writerow((name, left, right))
