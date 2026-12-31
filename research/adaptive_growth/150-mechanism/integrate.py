"""Folded Gaussian rectangle integration. One table covers both stages."""
import ctypes as ct
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np
from flint import arb, ctx

ctx.prec = 144
P = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
PRIORS = sorted(set(min(r,1-r) for i in range(1,100) for a,b in
                    ((1,1),(72,28),(28,72)) for r in [Q(i*a,i*a+(100-i)*b)]))
assert len(PRIORS)==147
CAPS = np.array([0.,.04,.08,.12,.16])


def axes(n):
    assert n>0 and not n&(n-1)
    assert np.finfo(np.longdouble).nmant>=63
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
                                           x.erf(),(2*x*x/3).exp())])
    a = np.array(table)
    assert np.all(np.diff(a,axis=0)>=0)
    return a


def run(lib, table, caps, first):
    f = ct.CDLL(str(Path(lib).resolve())).integrate
    f.argtypes = [ct.c_int,P,ct.c_double,P,ct.c_int,P]
    f.restype = ct.c_long
    assert caps.shape==(3,5,2)
    raw = np.zeros((147,49,2))
    work = []
    for prior, row in zip(PRIORS,raw):
        work.append(f(len(table)-1,table,float(prior),caps,int(first),row))
    assert np.min(raw[:,:,1]-raw[:,:,0])>=-1e-12
    print('stage',1 if first else 2,'leaves',sum(work),'max',max(work),file=sys.stderr)
    return raw, max(work)
