"""Enclose a saddle point for selective purchase after a noisy warning."""
import csv
import sys
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

lib = Path(__file__).resolve().parent.parent/"149-theory"
assert sha256((lib/"interval.py").read_bytes()).hexdigest() == (
    "91c716b512425a44b3a9381cd69f107c626c6d7ed17486b0e7c4cf3438ea4f44")
sys.path.insert(0, str(lib))
from interval import I, S, iv

if not __debug__:
    raise RuntimeError("Enable assertions")


def number(text):
    return iv(Q(text))


m, P, k, H, b, a, e, g, fee = map(number, (
    "24/25", "25/128", "9/128", "1/16", "7/8", "1/8", "1/4", "3/4", "1/100"))
L = (1-iv(10).sqrt()/6)/m
A = 9*m*m
T = 18*m*(1-m*L)
base = number("3321/400")
w = (number("62443/6400")-2*base*L)/(P*T)
F = b*(1-H)+e*H
det = b*g-a*e
half, eighth = number("1/2"), number("1/8")


def step(state, frozen):
    z, x, u = state
    p0, p1 = 1-L-z*(1-x), L-z*x
    assert min(p0.lo, p1.lo, z.lo, u.lo, (H*p0-u).lo) > 0
    # Subprobabilities of positive and negative product, by warning.
    plus, minus = eighth+k*L-H*(1-p0), eighth-k*L-H*p0
    p, q = b*plus+e*u, b*minus+e*(H-u)
    pp, qq = a*plus+g*u, a*minus+g*(H-u)
    assert min(p.lo, q.lo, pp.lo, qq.lo) > 0

    def need(pos, neg, mass):
        n = 0 if frozen else A*(1/pos+2/neg)
        return 2*fee*mass/(T+(T*T+4*n*fee*mass).sqrt())

    v, h = need(p, q, F), need(qq, pp, 1-F)
    theta, new_u = (g*v+e*h)/det, (a*v+b*h)/(det*L)
    delta = (v/p, v/q, h/qq, h/pp)
    assert all(0 < d.lo <= d.hi < S//50 for d in delta)
    r, s, t, y = (iv(0),)*4 if frozen else delta
    U, V = T+2*A*(r+2*s), T+2*A*(t+2*y)
    c, d = L-A*(2*s*s-r*r)/U, L-A*(2*y*y-t*t)/V
    rho = e*U*c/(g*V*d)
    W = b*U-a*rho*V
    C = (b*U*c-a*rho*V*d)/W
    new_x = half+H*C/(2*k)
    new_z = ((k-H)*L*(1-L)-theta)/((1-new_x)*(k*new_x-H*L))
    info = dict(z=z, X=x, u=u, p0=p0, p1=p1, p=p, q=q, pp=pp, qq=qq,
                v=v, h=h, theta=theta, r=r, s=s, t=t, y=y, U=U, V=V,
                c=c, d=d, rho=rho, W=W, C=C)
    return (new_z, new_x, new_u), info


def box(frozen):
    # A rational starting box. Every subsequent image stays inside it.
    def span(low, high):
        return I(number(low).lo, number(high).hi)
    state = (span(".13", ".16"), span(".71", ".73"), span(".0008", ".001"))
    for _ in range(20):
        image, _ = step(state, frozen)
        assert all(x.lo <= y.lo <= y.hi <= x.hi for x, y in zip(state, image))
        state = image
    return step(state, frozen)[1]


def policy(row, frozen):
    r, s, t, y, rho, X, W, z = [row[j] for j in ("r", "s", "t", "y", "rho", "X", "W", "z")]
    assert 0 < rho.lo < S and rho.hi < S
    if not frozen:
        assert (row["d"]-row["c"]).lo > 0
    # Neutral coin makes the incoming neutral line parallel to the negative one.
    coin = (-4*A*s*e+g*rho*(T+2*A*t))/((e+g*rho)*T)
    assert 0 < coin.lo <= coin.hi < S
    B = k*W

    def values(x):
        def gain(delta, single):
            curvature = A*(2-single)
            return ((2*curvature*delta+T*(single-w))*(x-L)
                    -curvature*delta*delta-fee)
        clear = [gain(r, 1), gain(-s, 0), gain(iv(0), coin)]
        alarm = [gain(-y, 0), gain(t, 1), gain(iv(0), coin)]
        def mix(l, j):
            return [l*i+j*rho*h for i, h in zip(clear, alarm)]
        before, after = mix(b, a), mix(e, g)
        clean = sum(mass*val for mass, val in zip((eighth+k*x, eighth-k*x, g), before))
        # Order positive, negative, neutral outflow to negative, then no change.
        return [clean+H*(after[1]-i) for i in before]+[clean]

    at0, at1 = values(iv(0)), values(iv(1))
    tilt = at0[1]-at1[0]
    M, E = (1-z)*B*(1-X)**2, z*B*(1-X)**2
    assert min(M.lo, E.lo, (base-2*P*B).lo) > 0
    for i, (lo, hi) in enumerate(zip(at0, at1)):
        const, lin = lo-tilt*L, hi-lo-B+tilt
        vertex = -lin/(2*B)
        bottom = const-B*vertex**2
        assert 0 < vertex.lo <= vertex.hi < S
        # The three equalities follow analytically from the fixed point.
        for diff, equality in ((const-E, i == 1), (const+lin+B-E, i == 0),
                               (bottom+M, i == 0)):
            if equality:
                assert diff.lo <= 0 <= diff.hi
            else:
                assert diff.lo > 0
        row["vertex"+str(i)] = vertex
        row["slack"+str(i)] = bottom+M
    take = number("1/10")
    for rate in (iv(1), rho):
        unpaid = w+take*tilt/(T*(1-take*rate))
        assert 0 < unpaid.lo <= unpaid.hi < S
    row.update(coin=coin, B=B, tilt=tilt, M=M, E=E, slope=z/(1-z),
               allowance=P*take*M, reduction=P*take*E)


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "value", "lower", "upper"))
    for frozen in (False, True):
        info = box(frozen)
        policy(info, frozen)
        for key, value in info.items():
            out.writerow(("frozen" if frozen else "full", key, *value.pair()))
