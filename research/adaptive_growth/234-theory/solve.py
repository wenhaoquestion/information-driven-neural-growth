"""Targeted audit errors. Interval jet implementation adapted from study 215."""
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

names = "p1 n1 d1 m0 m1 e0 mix error audit0 audit1 ratio g0 g1".split()
initial = list(map(Q, ".026 .006 .00138 .009 .023 .00197 .98 .001578 .46 .51 1.01 .00058 -.0001".split()))
plain = list(map(Q, ".028 .002 .0015 .49".split()))
zero = iv(0)


def lift(a):
    return a if isinstance(a, Jet) else Jet(iv(a))


class Jet:
    """Interval value and partials. The four-variable case uses the first four."""
    def __init__(self, val, grad=(zero,)*len(names)):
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

W = Q(107, 128), Q(21, 128)
M = Q(1, 64), Q(3, 64)


def line(mass, diff, single, frozen=False):
    a = A*(1 if single else 2)
    y = diff/mass if not frozen else lift(0)
    return -a*y*y, (K*int(single)+2*a*y)/h


def run(x, certify=False, fixed=False):
    paired = len(x) == len(names)
    error = x[7] if paired else x[2]
    delta = d-error
    add, miss = (1-H)*error, H*error
    p, n = Q(1, 8)+miss+L*delta, H-add-L*delta
    cap = H+add-miss
    if paired:
        p1, n1, d1, m0, m1, e0, mix, _, t0, t1, rho, g0, g1 = x
        slope = g1-g0
        changed = M[1]+g0+L*slope
        groups = [(p-p1, n-n1, delta-d1, m0, e0, t0, lift(1), W[0], cap-changed),
                  (p1, n1, d1, m1, lift(0), t1, rho, W[1], changed)]
        stats = dict(zip(names, x))
    else:
        m, e, _, t = x
        groups = [(p, n, delta, m, e, t, lift(1), Q(1), cap)]
        slope = lift(0)
        stats = dict(zip(("m0", "e0", "error", "audit0"), x))
    eq, U, V = [], [], []
    for l, (pl, nl, dl, ml, el, t, R, w, changed) in enumerate(groups):
        same, moved = [], []
        small = lift(0)
        gross = -fee*w
        verified = -2*fee*w
        if certify:
            positive(w-changed-pl-nl, R, 2-R, t, 1-t, dl)
        for sign, u, v in ((1, pl, changed-ml), (-1, nl, ml)):
            difference = slope if l else -slope
            du, dv = (dl, difference-el) if sign == 1 else (-dl-difference, el)
            skip = line(u+v, du+dv, sign == 1, fixed)
            a = line(u, du, sign == 1, fixed)
            b = line(v, dv, sign == -1, fixed)
            if l and sign == -1:
                b = (lift(0), T*mix)
            def value(pair, mass, diff):
                return pair[0]*mass+pair[1]*h*diff
            gross += value(skip, u+v, du+dv)
            verified += value(a, u, du)+value(b, v, dv)
            def lottery(y):
                return tuple(R*((1-t)*z+t*q) for z, q in zip(skip, y))
            same.append(lottery(a))
            moved.append(lottery(b))
            if certify:
                positive(sign*du, sign*(du+dv))
                if not l or sign == 1:
                    positive(-sign*dv)
                for mass, diff, budget in ((u, du, miss), (v, dv, add)):
                    shift = h*diff/mass
                    positive((Q(3, 5) if fixed else Q(63, 100))-L-shift)
                    # Either endpoint can accommodate the assigned mislabels.
                    positive(mass-L*diff-budget, mass+(1-L)*diff-budget)
                    small += 18*Q(3, 4)**2*shift*shift*mass
        eq.extend([gross, verified])
        eq.extend(a-b for a, b in zip(*moved))
        U.append(same)
        V.append(moved[0])
        if certify:
            stats["small"+str(l)] = small/w if not fixed else lift(0)
            positive(fee-stats["small"+str(l)])
            if not fixed:
                positive(-same[0][0])
    if paired:
        diff = [U[0][i][1]-U[1][i][1] for i in range(2)]
        eq.extend([U[0][i][0]-U[1][i][0] for i in range(2)])
        eq.append(diff[0]-diff[1])
        # Reported changes have equal relative scores across flags at 0.
        gap = V[1][0]-V[0][0]-L*(V[1][1]-V[0][1]+diff[0])
        eq.extend([gap, g1+miss])
    if not certify:
        return eq
    for y in eq:
        overlapping_zero(y)
    positive(error, d-error, Q(1, 500)-error)
    z = [lift(Q(1, 2))]
    if paired:
        z.append((z[0]-diff[0]/T)/rho)
        positive(z[1], 1-z[1], mix, 1-mix, g0, add-g0)
    q = sum(R*w for *_, R, w, m in groups)
    audit = sum(t*R*w for *_, t, R, w, m in groups)
    gross = []
    for r in (0, 1):
        ref = [row[6]*zz*T*(r-L) for row, zz in zip(groups, z)]
        u = [a+b*(r-L)-ref[0] for a, b in U[0]]
        v = [a+b*(r-L)-ref[l] for l, (a, b) in enumerate(V)]
        top = u[1-r]
        positive(top, -u[r])
        if paired and r:
            positive(v[1]-v[0])
        for j in v:
            positive(top-2*j)
        # Worst gain per unit reduction in the targeting budgets.
        relief = (1-H)*(top-v[0])+H*(v[-1]-u[r])
        positive(relief-2)
        stats["relief"+str(r)] = relief
        stats.update({key+str(r): y for key, y in zip(
            ("Uplus", "Uminus", "Vclear", "Vwarn"), [*u, *v])})
        reported_intact = (Q(1, 8)+miss+delta*r, H-add-delta*r)
        constant = sum(ref[l]*row[7]+v[l]*(row[8]+(r-L)*(slope if l else -slope))
                       for l, row in enumerate(groups))
        gross.append(constant
                     +sum(a*b for a, b in zip(u, reported_intact))-fee*(q+audit))
    overlapping_zero((1-L)*gross[0]+L*gross[1])
    B = Q(9, 128)*(U[0][0][1]-U[0][1][1])
    tilt = gross[0]-gross[1]
    positive(B, 1-B, 12-tilt, 12+tilt, 2-q, audit-Q(2, 5))
    stats.update(curvature=B, tilt=tilt, take=q, checked=audit, z0=z[0], z1=z[-1])
    return stats


def positive(*values):
    for v in values:
        assert lift(v).val.lo > 0, lift(v).val


def overlapping_zero(y):
    assert y.val.lo <= 0 <= y.val.hi, y.val


def seed(values):
    N = len(values)
    return [Jet(iv(v), tuple(iv(int(i == j)) for j in range(N)))
            for i, v in enumerate(values)]


def middle(a):
    return Q(a.lo+a.hi, 2*S)


def inverse(rows):
    N = len(rows)
    assert len(rows) in (4, 13) and all(len(row.grad) == N for row in rows)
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


def enclose(initial):
    N = len(initial)
    center = initial
    for _ in range(9):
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


def frozen():
    error = d-3*fee/(2*K)
    delta = d-error
    cap = H+(1-2*H)*error
    return run([cap/2, delta-fee/K, error, lift(Q(1, 2))], True, True)


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "quantity", "lower", "upper"))
    for key, stats in (("full", enclose(initial)), ("hidden", enclose(plain)),
                       ("fixed", frozen())):
        for name, v in stats.items():
            out.writerow((key, name, *v.val.pair(16)))
