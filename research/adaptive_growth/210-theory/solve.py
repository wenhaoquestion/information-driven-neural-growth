"""Advance verification prices. Interval jets adapted from study 203."""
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

names = "p1 n1 d1 m0 m1 e0 e1 price audit0 audit1 ratio".split()
initial = list(map(Q, ".021 .010 .00128 .0064 .019 .00293 .00060 .018 .44 .50 1".split()))
plain = list(map(Q, ".026 .00347 .018 .49".split()))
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
p, n = Q(1, 8)+L*d, H-L*d
W = Q(107, 128), Q(21, 128)
M = Q(1, 64), Q(3, 64)


def line(mass, diff, single, frozen=False):
    a = A*(1 if single else 2)
    y = diff/mass if not frozen else lift(0)
    return -a*y*y, (K*int(single)+2*a*y)/h


def run(x, certify=False, fixed=False):
    paired = len(x) == len(names)
    if paired:
        p1, n1, d1, m0, m1, e0, e1, c, t0, t1, rho = x
        groups = [(p-p1, n-n1, d-d1, m0, e0, t0, lift(1), W[0], M[0]),
                  (p1, n1, d1, m1, e1, t1, rho, W[1], M[1])]
        stats = dict(zip(names, x))
    else:
        m, e, c, t = x
        groups = [(p, n, lift(d), m, e, t, lift(1), Q(1), H)]
        stats = dict(zip(("m0", "e0", "price", "audit0"), x))
    eq, U, V = [], [], []
    for l, (pl, nl, dl, ml, el, t, R, w, changed) in enumerate(groups):
        same, moved = [], []
        small = lift(0)
        gross = -fee*w
        verified = -(fee+c)*w
        if certify:
            positive(w-changed-pl-nl, R, 2-R, t, 1-t, el, dl-el)
        for sign, u, v in ((1, pl, changed-ml), (-1, nl, ml)):
            du, dv = sign*dl, -sign*el
            skip = line(u+v, du+dv, sign == 1, fixed)
            a = line(u, du, sign == 1, fixed)
            b = line(v, dv, sign == -1, fixed)
            def value(pair, mass, diff):
                return pair[0]*mass+pair[1]*h*diff
            gross += value(skip, u+v, du+dv)
            verified += value(a, u, du)+value(b, v, dv)
            def lottery(y):
                return tuple(R*((1-t)*z+t*q) for z, q in zip(skip, y))
            same.append(lottery(a))
            moved.append(lottery(b))
            if certify:
                for mass, diff in ((u, du), (v, dv)):
                    shift = h*diff/mass
                    positive(mass-L*diff, mass+(1-L)*diff, Q(63, 100)-L-shift)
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
    if not certify:
        return eq
    for y in eq:
        overlapping_zero(y)
    positive(c, Q(1, 10)-c)
    z = [lift(Q(1, 2))]
    if paired:
        z.append((z[0]-diff[0]/T)/rho)
        positive(z[1], 1-z[1])
    q = sum(R*w for *_, R, w, m in groups)
    audit = sum(t*R*w for *_, t, R, w, m in groups)
    gross = []
    for r in (0, 1):
        ref = [row[6]*zz*T*(r-L) for row, zz in zip(groups, z)]
        u = [a+b*(r-L)-ref[0] for a, b in U[0]]
        v = [a+b*(r-L)-ref[l] for l, (a, b) in enumerate(V)]
        top = u[1-r]
        positive(top, top-u[r])
        for j in v:
            positive(top-2*j)
        stats.update({key+str(r): y for key, y in zip(
            ("Uplus", "Uminus", "Vclear", "Vwarn"), [*u, *v])})
        intact = (Q(1, 8)+d*r, H-d*r)
        gross.append(sum(ref[l]*row[7]+v[l]*row[8] for l, row in enumerate(groups))
                     +sum(a*b for a, b in zip(u, intact))-fee*q-c*audit)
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
    assert len(rows) in (4, 11) and all(len(row.grad) == N for row in rows)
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
    e = d-fee/K
    half = lift(Q(1, 2))
    return run([p*W[1], n*W[1], lift(d*W[1]), lift(M[0]/2), lift(M[1]/2),
                e*W[0], e*W[1], 2*K*e, half, half, lift(1)], True, True)


def single_mode():
    # For each bit respond to the sole permitted contract at the top probe
    # magnitude. Both contracts at the lower magnitudes remain available.
    mandatory = K*d+A*d*d*(1/p+2/n)-fee
    stats = {"price": mandatory}
    for l in range(2):
        w, m = W[l], M[l]/2
        dl = d*w
        e = dl/2
        positive(m-L*e, m-(1-L)*e, Q(63, 100)-L-h*e/m)
        bare = (K*e+A*e*e*(1/(p*w+m)+2/(n*w+m)))/w
        # Free full disclosure at the smaller probe magnitude.
        small = 18*Q(3, 4)**2*h*h*(dl*dl*(1/(p*w)+1/(n*w))+2*e*e/m)/w
        positive(fee-bare, fee-small)
        stats["bare"+str(l)] = bare
        stats["small"+str(l)] = small
    return stats


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "quantity", "lower", "upper"))
    for key, stats in (("advance", enclose(initial)), ("hidden", enclose(plain)),
                       ("fixed", frozen()), ("single", single_mode())):
        for name, v in stats.items():
            out.writerow((key, name, *v.val.pair(16)))
