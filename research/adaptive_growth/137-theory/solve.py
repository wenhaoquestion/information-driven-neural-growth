"""Conditional likelihood pricing and policy certificate. Exact over Q(sqrt(10))."""
import csv
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"101-theory"))
from field import Root, root

H, fee, k = Q(1, 2), Q(1, 100), Q(9, 16)
P, m, n = Q(25, 128), Q(24, 25), Q(3, 4)
A, D = 18*(P*m*m+n*n/2), Q(62443, 6400)
L = (1-Root(0, Q(1, 6)))/m
d, U = H-L, L*(1-L)
T = 18*m*(1-m*L)
w = (D-2*A*L)/(P*T)
zp = (w-(1+k*L)/8)*Q(4, 3)
G = k*T/8
N = k*k/8*(18*m*m/(1-k*L)+9*m*m/(1+k*L))
C = {m: 9*m*m*(2-w), n: 18*n*n}
blind = {j: k*k/8*C[j]*(1/(1-k*L)+1/(1+k*L)) for j in (m, n)}


def posterior(v, h):
    return L+h*k*v/(1+h*k*L)


def line(j, u, decline, x):
    val = 18*j*j*u*u+decline*(Q(5, 2)-9*(1-j*u)**2)
    slope = 36*j*j*u+decline*18*j*(1-j*u)
    return val+(x-u)*slope


def gain(j, v, z, x):
    # Use z only on the neutral historical record after two like votes.
    val = Q(3, 4)*line(j, L, z if j == m else 0, x)
    for h in (-1, 1):
        decline = int(h == 1 and j == m)
        val += (1+h*k*x)/8*line(j, posterior(v, h), decline, x)
    return val-line(j, L, w if j == m else 0, x)-fee


def tilt(j, v):
    return gain(j, v, zp, 1)-gain(j, v, zp, 0)


def neutral(v):
    return zp-tilt(m, v)/(Q(3, 4)*T)


def penalty(j, v):
    return tilt(j, v)**2/(4*C[j])


def coefficients(j):
    return (G, N) if j == m else (0, blind[n])


def budget(j, v):
    g, a = coefficients(j)
    return fee+g*d*d+a*v*(v+2*d*d)


def reduction(j, v):
    g, a = coefficients(j)
    return (g+2*a*v)/4-budget(j, v)


def ratio(v):
    return 1/(4*(v+d*d))-1


def isolate(g, a):
    def net(v):
        return g*v+a*v*v-fee
    den = 10**24
    lo, hi = 0, den//8
    while hi-lo > 1:
        mid = (lo+hi)//2
        if net(Q(mid, den)) < 0:
            lo = mid
        else:
            hi = mid
    left, right = Q(lo, den), Q(hi, den)
    assert net(left) < 0 < net(right)
    assert L*d < left < right < Q(1, 8) < U
    return left, right


def check_identities():
    assert 0 < d < Q(1, 100) and 0 < w < 1 and 0 < zp < 1
    assert 0 < posterior(U, -1) < L < posterior(U, 1) < L*m/n < 1
    assert 0 < blind[m] < blind[n] < N and 0 < G
    assert 2*(G+2*N*U) < A < D
    # Tensor interpolation for identities of degree <= 2 in x and v.
    # Only the initial range of v matters. The neutral coin can fail later.
    for j in (m, n):
        g, a = coefficients(j)
        for v in (Q(0), Q(1, 16), Q(1, 8)):
            B = g+2*a*v
            assert g*v+a*v*v-fee == B*(v+d*d)-budget(j, v)
            for x in (Q(0), H, Q(1)):
                centered = B*(x-H)**2-budget(j, v)
                assert gain(j, v, zp, x) == centered+tilt(j, v)*(x-L)
                if j == m:
                    assert gain(j, v, neutral(v), x) == centered
        # The absolute tilt grows once past the relevant root. Bound
        # the signed quadratic by its Bernstein coefficients on [0,1/8].
        direction = -1 if j == m else 1
        low, mid, high = [direction*tilt(j, v) for v in (0, Q(1, 16), Q(1, 8))]
        assert low < 2*mid-(low+high)/2 < high
        assert max(-low, high) < 2*C[j]*L
    assert 0 < neutral(0) < zp < neutral(Q(1, 8)) < 1 < neutral(U)
    vf = fee/G
    assert 0 < vf < Q(1, 8)
    assert Q(47, 100) < posterior(vf, -1) < posterior(vf, 1) < Q(51, 100)
    assert Q(5, 2)-9*(1-n*L)**2+18*n*(1-n*L)*(Q(51, 100)-L) < 0
    assert reduction(m, 0) == budget(m, 0)*ratio(vf)


def rows():
    check_identities()
    vf = fee/G
    a, b = isolate(G, N)
    e, f = isolate(0, blind[n])
    assert b < vf < e and ratio(f) > 0
    assert tilt(m, a) < 0 < tilt(n, e)
    assert blind[n]*b*b < fee and blind[m]*f*f < fee
    for key, val in dict(contact=L, linear=G, quadratic=N, one_quadratic=blind[n],
                         blind_like_quadratic=blind[m], published_neutral=zp,
                         fixed_slope=ratio(vf), fixed_root=vf, fixed_neutral=neutral(0),
                         fixed_budget=P*budget(m, 0), neutral_at_max=neutral(U)).items():
        yield key, val, val
    for j, left, right, prefix in ((m, a, b, "full"), (n, e, f, "blind")):
        assert 0 < penalty(j, left) < penalty(j, right)
        yield prefix+"_root", left, right
        yield prefix+"_slope", ratio(right), ratio(left)
        yield prefix+"_budget", budget(j, left), budget(j, right)
        yield prefix+"_gain", reduction(j, left), reduction(j, right)
        yield prefix+"_penalty", penalty(j, left), penalty(j, right)
    yield "full_cap", P*budget(m, a), P*budget(m, b)
    yield "full_neutral", neutral(a), neutral(b)
    yield "fit_minus", posterior(b, -1), posterior(a, -1)
    yield "fit_plus", posterior(a, 1), posterior(b, 1)
    yield "one_net_at_full", blind[n]*a*a-fee, blind[n]*b*b-fee


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("quantity", "lower", "upper"))
    for name, lo, hi in rows():
        left, right = root(lo).bounds(14)[0], root(hi).bounds(14)[1]
        assert Q(left) <= lo <= hi <= Q(right) and Q(right)-Q(left) <= Q(2, 10**14)
        out.writerow((name, left, right))
