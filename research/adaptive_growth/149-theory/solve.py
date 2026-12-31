"""Enclose the critical radii, contact distributions and policy constants."""
import csv
import sys
from fractions import Fraction as F

from interval import iv, crossing

m, n, P, k, fee, H = (iv(F(z)) for z in ("24/25", "3/4", "25/128", "9/16", "1/100", "1/2"))
L = (1-iv(10).sqrt()/6)/m
U = L*(1-L)
T = 18*m*(1-m*L)
D = iv(F(62443, 6400))
A = 18*(P*m*m+H*n*n)
w = (D-2*A*L)/(P*T)
zp = (w-(1+k*L)/8)*4/3
Cm, Cn = 9*m*m*(2-w), 18*n*n
RADII = ("0", "1/10", "1/8", "1/4", "2/5", "1")


def coefficients(mode, early):
    if mode == "same":
        g = iv(0)
        a = b = P*Cm+H*Cn if early else Cn
    else:
        g = T*k/8
        a, b = 18*m*m, 9*m*m
        if early:
            g, a, b = P*g, P*a+H*Cn, P*b+H*Cn
        if mode == "frozen":
            a = b = iv(0)
    return g, a, b


def price(par, alpha):
    g, left, right = par
    u, t = 1-k*alpha, 1+k*alpha
    N = k*k/8*(left/u+right/t)
    derivative = k*k*k/8*(left/u**2-right/t**2)
    v = 2*fee/(g+(g*g+4*fee*N).sqrt())
    B = g+2*N*v
    c = L-derivative*v*v/B
    return v, B, c


def endpoint(d):
    return L+d*(1-2*L), U*(1-2*d)


def critical(par):
    def diff(two_d):
        alpha, end = endpoint(two_d/2)
        return price(par, alpha)[0]-end
    return crossing(diff)/2


def support(par, d, alpha):
    v, B, c = price(par, alpha)
    ae, ve = endpoint(d)
    target = v+(L-c)*alpha
    top = ve+(L-c)*ae
    if (target-top).sign() > 0:
        return ae, None
    Y, J = c+d/2, H+d*c

    def level(x):
        return -d*c+L*(x-c-d+2*d*c/x)

    left = p1 = iv(0)
    if (target-level(J)).sign() > 0:
        regime = "ends"
        X = J
        s = 1-(top-target)/(1-X)**2
        p1 = L-(1-s)*X
    elif (target-level(Y)).sign() > 0:
        regime = "zero"
        a = c+d+(target+d*c)/L
        X = (a+(a*a-8*d*c).sqrt())/2
        s = 1-L/X
    else:
        regime = "split"
        X = Y
        s = 1-((L-d)*c-target)/(c-d/2)**2
        left = ((1-s)*X-L)/d
    p0, right = s-p1, 1-s-left
    induced = L-d+2*d*(p0+left)
    row = dict(alpha=alpha, cov=v, B=B, pivot=c, contact=X, at_zero=p0,
               at_one=p1, at_left=left, at_right=right, slope=(1-s)/s)
    return induced, (regime, row)


def line(j, t, z, x):
    return 18*j*j*(2*x*t-t*t)+z*(iv(5)/2-9*(1-j*t)**2+18*j*(1-j*t)*(x-t))


def finish(mode, early, d, row):
    alpha, v, B, c, X = [row[k] for k in ("alpha", "cov", "B", "pivot", "contact")]
    s = row["at_zero"]+row["at_one"]
    up = L+k*v/(1+k*alpha)
    down = L-k*v/(1-k*alpha)
    assert (down-iv(1)/4).sign() > 0 and (L*m/n-up).sign() > 0
    if mode == "frozen":
        up = down = L

    def service(t, z, x):
        if mode == "same":
            z = w
        strong = line(m, t, z, x)
        single = line(n, t, 0, x)
        if early:
            return P*strong+H*single
        return single if mode == "same" else strong

    def gain(x, y):
        return ((1-k*y)/8*service(down, 0, x)+(1+k*y)/8*service(up, 1, x)
                +iv(3)/4*service(L, zp, x)-service(L, w, x)-fee)

    b = B*(1+d-2*X)-(gain(iv(1), iv(1))-gain(iv(0), iv(0)))
    width = B*(X*X-2*d*c)
    M, E = s*width, (1-s)*width
    assert all(value.sign() > 0 for value in (M, E, row["at_zero"], row["at_right"]))
    assert (A-2*B).sign() > 0
    for x, y, target in ((iv(0), d, E), (X, X-d, -M)):
        gap = gain(x, y)+b*(x-L)-target
        assert gap.lo <= 0 <= gap.hi
    row.update(tilt=b, budget=M, gain=E, low_fit=down, high_fit=up)
    if mode != "same":
        # Alternative implementation. Correct only the neutral paid coin.
        z = zp+4*b/(3*(P*T if early else T))
        if z.lo > 0 and (1-z).lo > 0:
            row.update(paid_coin=z, linear_cap=M if early else P*M)
    return row


def solve(mode, early, d):
    par = coefficients(mode, early)
    if (d-critical(par)).sign() > 0:
        return "off", {"slope": iv(0)}
    alpha = crossing(lambda z: z-support(par, d, z)[0])
    induced, (regime, row) = support(par, d, alpha)
    assert (induced-alpha).lo <= 0 <= (induced-alpha).hi
    return regime, finish(mode, early, d, row)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "timing", "delta", "support", "quantity", "lower", "upper"))
    for mode in ("full", "frozen", "same"):
        for early in (False, True):
            timing = "advance" if early else "select"
            cutoff = critical(coefficients(mode, early))
            out.writerow((mode, timing, "", "threshold", "radius", *cutoff.pair()))
            for d in RADII:
                regime, row = solve(mode, early, iv(F(d)))
                for key, value in row.items():
                    out.writerow((mode, timing, d, regime, key, *value.pair()))
