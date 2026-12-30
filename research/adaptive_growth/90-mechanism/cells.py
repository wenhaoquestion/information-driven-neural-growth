"""Bound folded calibration cells by strips using separated threshold tests."""
import csv
import sys
from fractions import Fraction as F
import numpy as np
from flint import arb, ctx

ctx.prec = 144
# Includes the omitted tails and arithmetic. See the numerical audit.
PAD = 1e-8


def priors():
    result = set()
    for i in range(1, 100):
        for l, r in ((1, 1), (72, 28), (28, 72)):
            s = F(i*l, i*l+(100-i)*r)
            result.add(min(s, 1-s))
    assert len(result) == 147
    return sorted(result)


def rounded(b):
    x = float(b)
    assert abs(arb(x)-b) < arb('2e-16')*abs(b)+arb('1e-31')
    return x


def axes(n):
    """Folded CDF and first two incomplete moments at dyadic cuts."""
    x = np.arange(n+1)*(8/n)
    square = [arb(float(t))**2 for t in x]
    e = np.array([rounded((2*s/3).exp()) for s in square])

    def normal(d):
        root = arb(d).sqrt()
        c = (d/arb.pi()).sqrt()
        rows = []
        for t, s in zip(x, square):
            p = (arb(float(t))/root).erf()
            w = c*(-s/d).exp()
            rows.append((rounded(p), rounded(c-w), rounded((d*p/2-t*w))))
        return np.array(rows).T
    broad, narrow = normal(3), normal(1)
    return x, e, broad, narrow


class Strips:
    def __init__(self, grid, prior):
        self.x, e, self.wide, self.thin = grid
        self.r = float(prior)
        self.s = float(1-prior)
        self.a, self.b = self.r*e, self.s*e
        self.i = np.arange(len(e)-1)
        self.end = self.i*0 + len(self.i)
        self.start = self.i*0
        self.X = np.diff(self.wide, axis=1)
        self.Y = np.diff(self.thin, axis=1)[0]

    def below(self, left, right):
        """Rows of y in [0,cut] satisfying right(y)<left(x), right increasing."""
        # Pad both sides for products, including cancellation near zero.
        assert np.all(np.diff(right) > 0)
        xlo = np.minimum(left[:-1], left[1:])
        xhi = np.maximum(left[:-1], left[1:])
        pad = 2e-14*(1+np.maximum(abs(xlo), abs(xhi)))
        lo = np.searchsorted(right, xlo-pad)-1
        hi = np.searchsorted(right, xhi+pad)
        return np.maximum(lo, 0), np.minimum(hi, len(self.i))

    def moments(self, start, end):
        """Per-strip unnormalized integrals of 1, |u|, |v| and A^2."""
        y = self.thin[0, end]-self.thin[0, start]
        p, u, s = self.r*self.X*y
        v0, v, t = self.s*self.Y*(self.wide[:, end]-self.wide[:, start])
        p += v0
        return np.array((p, (2/3)*u, (2/3)*v, p/3+(4/9)*(s+t)))

    def corners(self, lo, hi):
        x, A, B = self.x, self.a, self.b
        ul = (2/3)*x[:-1]*A[:-1]/(A[:-1]+B[hi])
        uh = (2/3)*x[1:]*A[1:]/(A[1:]+B[lo])
        vl = (2/3)*x[lo]*B[lo]/(A[1:]+B[lo])
        vh = (2/3)*x[hi]*B[hi]/(A[:-1]+B[hi])
        return ul, uh, vl, vh

    def mixed(self, lower, upper, k):
        """Intersect y above lower and below upper. Also bound signed integrals."""
        l, h = lower[0], np.maximum(lower[0], upper[1])
        a = np.minimum(lower[1], h)
        b = np.maximum(a, upper[0])
        inner = self.moments(a, b).sum(axis=1)
        outer = self.moments(l, h).sum(axis=1)
        p, u, v, _ = inner
        signed = np.array([u+v-k*p, k*p-u, k*p-v])
        more = np.column_stack((signed, signed))
        for lo, hi in ((l, a), (b, h)):
            mass = self.moments(lo, hi)[0]
            ul, uh, vl, vh = self.corners(lo, hi)
            # Unclassified cells may contribute nothing. Count both possibilities.
            more[:, 0] += np.minimum(0, [ul+vl-k, k-uh, k-vh]) @ mass
            more[:, 1] += np.maximum(0, [uh+vh-k, k-ul, k-vl]) @ mass
        return np.vstack([np.column_stack((inner, outer)), more])

    def hinge(self, cut, a, b, k, upper_tail=False):
        """Integrate (a|u|+b|v|-k)+ using exact moments off the boundary."""
        lo, hi = cut
        p, u, v, _ = self.moments(hi, self.end) if upper_tail else self.moments(self.start, lo)
        safe = (a*u+b*v-k*p).sum()
        # Bound the omitted positive part on the undecided strip by corner extrema.
        ul, uh, vl, vh = self.corners(lo, hi)
        um, vm = uh if a >= 0 else ul, vh if b >= 0 else vl
        mass = self.moments(lo, hi)[0]
        error = np.sum(np.maximum(0, a*um+b*vm-k)*mass)
        return np.array([safe, safe+error])

    def solve(self, levels):
        x, A, B = self.x, self.a, self.b
        a = 0 if levels == 3 else 1/3
        k = (1+a)/2
        l = 1.5*k
        # B and V increase through their thresholds with y. Other events face down.
        plus = self.below(A*(x-l), B*(x+l))
        minus = self.below(A*(x+l), B*(x-l))
        zero = self.below(A*x, B*x)
        mag = self.below(-A*(x-l), B*(x-l))
        ucut = self.below(A*(x-l), B*l)
        vcut = self.below(A*l, B*(x-l))
        high = self.mixed(np.maximum(mag, plus), zero, k)
        low = self.mixed(np.maximum(mag, zero), minus, k)
        # The first two rows correspond to either precommitted sign.
        eu, ev = (2/3)*self.wide[1, -1]*np.array([self.r, self.s])
        single_u = self.hinge(ucut, 1, 0, k)
        single_v = self.hinge(vcut, 0, 1, k, True)
        biggest = ev + self.hinge(zero, 1, -1, 0)
        tails = (self.hinge(mag, 1, 1, k, True) + self.hinge(plus, 1, -1, k)
                 + self.hinge(minus, -1, 1, k, True))
        improvement = np.array([2*a*eu+2*(1-a)*single_u, 2*a*ev+2*(1-a)*single_v,
                                2*a*biggest+(1-a)*tails])
        risk = 2+a*a-improvement[:, ::-1]
        return np.vstack([risk, high, low])


def run(n):
    assert n in (4096, 16384)
    grid = axes(n)
    out = csv.writer(sys.stdout, lineterminator='\n')
    fields = ['plus', 'minus', 'pair'] + [s+f for s in ('pos_', 'neg_') for f in 'puvqdij']
    out.writerow(['levels', 'prior'] + [f+'_'+d for f in fields for d in ('lo', 'hi')])
    for r in priors():
        strips = Strips(grid, r)
        for levels in (3, 4):
            data = strips.solve(levels)
            assert np.all(data[:, 0] <= data[:, 1]+1e-12)
            bounds = data + np.array([-PAD, PAD])
            out.writerow([levels, r, *(f'{z:.11f}' for z in bounds.ravel())])


if __name__ == '__main__':
    run(int(sys.argv[1]))
