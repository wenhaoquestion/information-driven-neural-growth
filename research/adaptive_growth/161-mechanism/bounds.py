"""Independent upper lines and lower chords for the continuous problem."""
import ctypes as ct
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np
from flint import arb, ctx

ctx.prec = 144
P = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')


def axes(n):
    assert n > 0 and not n & (n-1)
    assert np.finfo(np.longdouble).nmant >= 63

    def rounded(a):
        x = float(a)
        assert abs(a-arb(x)) <= arb('2e-16')*abs(a)+arb('1e-33')
        return x

    root = arb(3).sqrt()
    c = (3/arb.pi()).sqrt()
    table = []
    for i in range(n+1):
        x = arb(i*8/n)
        table.append([rounded(v) for v in ((x/root).erf(), c*(1-(-x*x/3).exp()),
                                           x.erf(), (2*x*x/3).exp())])
    a = np.array(table)
    assert np.all(np.diff(a, axis=0) >= 0)
    return a


def sweep(lib, n, priors):
    f = ct.CDLL(str(Path(lib).resolve())).values
    f.argtypes = [ct.c_int, P, ct.c_double, P]
    f.restype = ct.c_long
    tab = axes(n)
    a = np.zeros((len(priors), 80))
    leaves = [f(n, tab, r, row) for row, r in zip(a, priors)]
    return a, max(leaves)

# Score knots, both clue branches and a finer mesh near certainty.
def mesh():
    scores = [Fraction(i, 100) for i in range(1, 100)]
    post = [p*a/(p*a+(1-p)*b) for a, b in ((72, 28), (28, 72))
            for p in scores]
    extra = [Fraction(i, 200) for i in range(101)]
    extra += [Fraction(i, 1000) for i in range(1, 41)]
    extra += [Fraction(1, 10**i) for i in range(4, 7)]
    return np.array(sorted(set(float(max(p, 1-p)) for p in scores+post+extra)))


def endpoint(row):
    # At certainty the closest pair always lies on the known diagonal.
    from math import sqrt, exp, pi, erf
    def part(lo, hi, t):
        mass = erf(hi/sqrt(3))-erf(lo/sqrt(3))
        moment = sqrt(3/pi)*(exp(-lo*lo/3)-exp(-hi*hi/3))
        return mass*t*t - (4/3)*moment*t
    v = part(0, .6, .2)+part(.6, 1.2, .6)+part(1.2, 80, 1)
    row[:10:2] = v
    row[1:10:2] = 1  # loose bound for opposite sign


def generate(lib, path, n=4096):
    r = mesh()
    a, leaves = sweep(lib, n, r[:-1])
    data = np.zeros((len(r), 53))
    data[:-1] = a[:, :53]
    endpoint(data[-1])
    np.savetxt(path, np.c_[r, data], fmt='%.16g')
    print(n, len(r), leaves)


if __name__ == '__main__':
    generate(*sys.argv[1:])
