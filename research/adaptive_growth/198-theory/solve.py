"""Enclose a root of the selective price equations by a contraction.

Only the initial guess is empirical. Every acceptance test uses intervals.
"""
import csv
import sys
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
prior = Path(__file__).resolve().parents[1]/"149-theory"
assert sha256((prior/"interval.py").read_bytes()).hexdigest() == (
    "91c716b512425a44b3a9381cd69f107c626c6d7ed17486b0e7c4cf3438ea4f44")
sys.path.insert(0, str(prior))
from interval import I, S, iv

names = "p1 n1 d1 m0 m1 e0 e1 price plus0 minus0 plus1 minus1 ratio".split()
N = len(names)
initial = list(map(Q, """
.07067 .02002 .002730 .01330436 .0434235 .001565 .0020148
.07901 .123 .794 .143 .77 1.028
""".split()))
zero = iv(0)


def lift(a):
    return a if isinstance(a, Jet) else Jet(iv(a))


class Jet:
    """Interval value and all 13 interval partial derivatives."""
    def __init__(self, val, grad=(zero,)*N):
        self.val, self.grad = val, grad

    def __neg__(self):
        return Jet(-self.val, tuple(-v for v in self.grad))

    def __add__(self, y):
        y = lift(y)
        return Jet(self.val+y.val, tuple(a+b for a, b in zip(self.grad, y.grad)))

    __radd__ = __add__

    def __sub__(self, y):
        return self+(-y)

    def __rsub__(self, y):
        return -self+y

    def __mul__(self, y):
        y = lift(y)
        return Jet(self.val*y.val, tuple(a*y.val+b*self.val
                                         for a, b in zip(self.grad, y.grad)))

    __rmul__ = __mul__

    def __truediv__(self, y):
        y = lift(y)
        z = self.val/y.val
        return Jet(z, tuple((a-z*b)/y.val for a, b in zip(self.grad, y.grad)))

    def __rtruediv__(self, y):
        return lift(y)/self


L = lift((1-iv(10).sqrt()/6)*Q(25, 24))
h = L*(1-L)
T = 18*Q(24, 25)*(1-Q(24, 25)*L)
K, A = h*T, 9*Q(24, 25)**2*h*h
d, H, fee = Q(1, 128), Q(1, 16), Q(1, 100)
p, n = Q(1, 8)+L*d, H-L*d
W = Q(107, 128), Q(21, 128)
M = Q(1, 64), Q(3, 64)


def line(mass, diff, single, frozen=False):
    a = A*(1 if single else 2)
    y = diff/mass if not frozen else lift(0)
    return -a*y*y, (K*int(single)+2*a*y)/h


def run(x, certify=False, mode="select"):
    p1, n1, d1, m0, m1, e0, e1, c, ap, am, bp, bm, ratio = x
    R = (lift(1), ratio)
    eq = []
    stats = dict(zip(names, x))
    U, V = [], []
    frozen = mode.startswith("fixed")
    committed = mode.endswith("all")
    for l, (pl, nl, dl, ml, el, tp, tm) in enumerate(
            ((p-p1, n-n1, d-d1, m0, e0, ap, am), (p1, n1, d1, m1, e1, bp, bm))):
        # Pair of coefficients for the saving at lambda and its slope.
        same, moved, delta = [], [], []
        free = lift(0)
        refit = lift(0)
        net = -fee*W[l]
        if certify:
            positive(W[l]-M[l]-pl-nl)
        for i, (u, v, t, sign) in enumerate(((pl, M[l]-ml, tp, 1), (nl, ml, tm, -1))):
            du, dv = sign*dl, -sign*el
            s = line(u+v, du+dv, i == 0, frozen)
            a = line(u, du, i == 0, frozen)
            b = line(v, dv, i == 1, frozen)
            if committed:
                b = (lift(0), Q(3, 4)*T)
            def value(pair, mass, diff):
                return pair[0]*mass+pair[1]*h*diff
            skip = value(s, u+v, du+dv)
            pay = value(a, u, du)+value(b, v, dv)-c*(u+v)
            net += pay if committed else skip
            if mode == "fixed_select" and i == 0:
                positive(skip-pay)
            elif not committed:
                eq.append(pay-skip)
            def lottery(z):
                return (R[l]*(s[0]+t*(z[0]-c-s[0])), R[l]*(s[1]+t*(z[1]-s[1])))
            delta.append((b[0]-c-s[0], b[1]-s[1]))
            same.append(lottery(a))
            moved.append(lottery(b))
            if certify:
                if i == 1:
                    positive(R[l]*t-Q(3, 4))
                if mode == "select":
                    positive(t, 1-t)
                for moved_cell, (mass, diff) in enumerate(((u, du), (v, dv))):
                    positive(mass-L*diff)
                    if mode == "fixed_select" and i == 0 and moved_cell:
                        overlapping_zero(mass+(1-L)*diff)
                    else:
                        positive(mass+(1-L)*diff)
                    shift = h*diff/mass
                    positive(Q(53, 100)-L-shift)
                    free += 18*Q(3, 4)**2*shift*shift*mass
                    refit += 18*Q(24, 25)**2*shift*shift*mass
        if certify and mode == "select":
            area = delta[0][0]*delta[1][1]-delta[1][0]*delta[0][1]
            assert area.val.sign()
            stats["det"+str(l)] = area
        if committed:
            net -= c*(W[l]-M[l]-pl-nl)
        eq.append(net)
        if certify:
            if frozen:
                free = lift(0)  # No fitting gain at the smaller magnitude.
            positive(dl, dl-el, el if not committed else dl, fee*W[l]-free)
            stats["small"+str(l)] = free/W[l]
            if committed:
                positive(fee*W[l]-refit)
        if mode == "fixed_select":
            dc, ds = (z-w for z, w in zip(*moved))
            overlapping_zero(dc-L*ds)
            positive(ds)
            moved[0] = moved[1]  # Least favorable at both rates.
        elif not committed:
            eq.extend(z-w for z, w in zip(*moved))
        U.append(same)
        V.append(moved[0])

    diff = [U[0][i][1]-U[1][i][1] for i in range(2)]
    if not committed:
        eq.extend([U[0][i][0]-U[1][i][0] for i in range(2)])
        eq.append(diff[0]-diff[1])
    if not certify:
        return eq
    for y in eq:
        overlapping_zero(y)
    positive(c, Q(1, 10)-c, ratio, 2-ratio)
    # Align the reference on zero products by using the tie at lambda.
    z = lift(Q(99, 100) if mode == "fixed_select" else Q(3, 4))
    z1 = (z-diff[0]/T)/ratio
    positive(z1, 1-z1)
    stats.update(z0=z, z1=z1)
    gross = []
    for r in (0, 1):
        ref = [R[l]*(b*T*(r-L)-c*int(committed)) for l, b in enumerate((z, z1))]
        u = [a+b*(r-L)-ref[0] for a, b in U[0]]
        v = [a+b*(r-L)-ref[l] for l, (a, b) in enumerate(V)]
        top = u[1-r]
        positive(top, top-u[r]-Q(1, 10))
        for j in v:
            positive(top-2*j)
        stats.update({key+str(r): y for key, y in zip(
            ("Uplus", "Uminus", "Vclear", "Vwarn"), [*u, *v])})
        q = sum(R[l]*W[l] for l in range(2))
        intact = (Q(1, 8)+d*r, H-d*r)
        gross.append(sum(ref[l]*W[l]+v[l]*M[l] for l in range(2))
                     +sum(a*b for a, b in zip(u, intact))-fee*q)
    overlapping_zero((1-L)*gross[0]+L*gross[1])
    B = Q(9, 128)*(U[0][0][1]-U[0][1][1])
    tilt = gross[0]-gross[1]
    positive(B, 1-B, 12-tilt, 12+tilt, 2-q)
    stats.update(curvature=B, tilt=tilt, take=q)
    return stats


def positive(*values):
    for v in values:
        assert lift(v).val.lo > 0, lift(v).val


def overlapping_zero(y):
    assert y.val.lo <= 0 <= y.val.hi, y.val

def seed(values):
    return [Jet(iv(v), tuple(iv(int(i == j)) for j in range(N)))
            for i, v in enumerate(values)]


def middle(a):
    return Q(a.lo+a.hi, 2*S)


def inverse(rows):
    # Invert a rational midpoint matrix by row operations.
    aug = [[middle(t) for t in f.grad]+[Q(int(i == j)) for j in range(N)]
           for i, f in enumerate(rows)]
    for i in range(N):
        row = next(j for j in range(i, N) if aug[j][i])
        aug[i], aug[row] = aug[row], aug[i]
        aug[i] = [t/aug[i][i] for t in aug[i]]
        for j in range(N):
            if j != i:
                aug[j] = [a-aug[j][i]*b for a, b in zip(aug[j], aug[i])]
    assert all(row[i] == 1 for i, row in enumerate(aug))
    return [row[N:] for row in aug]


def newton(x):
    rows = run(seed(x))
    return [Q(round((xi-sum(w*middle(y.val) for w, y in zip(col, rows)))*S), S)
            for xi, col in zip(x, inverse(rows))]


def selective():
    center = initial
    for _ in range(6):
        center = newton(center)
    point = run(seed(center))
    pre = inverse(point)
    radius = Q(1, 10**24)
    box = [I(iv(z-radius).lo, iv(z+radius).hi) for z in center]
    domain = run(seed(box))
    def norm(v):
        return Q(max(-v.lo, v.hi), S)
    for i, row in enumerate(pre):
        r = sum(iv(w)*f.val for w, f in zip(row, point))
        err = [iv(int(i == j))-sum(iv(w)*f.grad[j] for w, f in zip(row, domain))
               for j in range(N)]
        assert norm(r) < radius/100 and sum(map(norm, err)) < Q(1, 100)
    return run(seed(box), True)


def required(frozen):
    # Split the informative unchanged cells proportionally to bit frequency.
    c = K*d-fee
    if not frozen:
        c += A*d*d*(1/p+2/n)
    return run([p*W[1], n*W[1], lift(d*W[1]), lift(M[0]/2), lift(M[1]/2),
                lift(0), lift(0), c]+[lift(1)]*5, True, "fixed_all" if frozen else "all")


def fixed_select():
    e = d-fee/K
    c = K*e/(n+H-(1-L)*e)
    t = T*L/(T*L+c)
    positive(t, 1-t)
    e1, e0 = e*Q(9, 20), e*Q(11, 20)
    m0, m1 = M[0]-(1-L)*e0, M[1]-(1-L)*e1
    return run([lift(Q(3, 50)), K*e1/c-m1, e1+fee*W[1]/K, m0, m1,
                e0, e1, c, lift(0), t, lift(0), t, lift(1)], True, "fixed_select")


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "quantity", "lower", "upper"))
    for key, stats in (("all", required(False)), ("select", selective()),
                       ("fixed_all", required(True)), ("fixed_select", fixed_select())):
        for name, v in stats.items():
            out.writerow((key, name, *v.val.pair(15)))
