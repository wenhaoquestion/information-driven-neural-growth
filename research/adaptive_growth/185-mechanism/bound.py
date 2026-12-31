"""Price the old encoder against a single menu family across its codes."""
from pathlib import Path
import ctypes as ct
from functools import lru_cache
import sys
import numpy as np

PREV = Path(__file__).resolve().parent.parent/'161-mechanism'
sys.path.insert(0, str(PREV))
from certify import Curves, ask
from bounds import axes, P
from policies import Planner, bins, CODE

C = Curves(PREV/'knots.txt', 0)
Q = ask(C.interp(C.all), C.r)
# One of four menu families must apply at a given public score.
COST = np.minimum(Q, np.array([C.base+4*C.sides[:, 8],
                              C.base+4*C.sides[:, 1],
                              C.base+4*C.sides[:, [2, 4]].min(axis=1),
                              C.missing, C.all]))
axes = lru_cache(None)(axes)
bins = lru_cache(None)(bins)


def chords(s, values):
    # Cover the complete possible posterior range, with shorter
    # chords near the expected posterior of this code.
    r = C.r
    dist = np.array([0, .002, .005, .010, .018, .032, .055, .09, .15, .24, .38, .6, .9, 1.])
    use = np.unique(np.searchsorted(r, s+np.r_[-dist, dist]).clip(0, len(r)-1))
    assert use[0] == 0 and use[-1] == len(r)-1
    k = []
    for i in use:
        k.append(i)
        while len(k) >= 3:
            a, b, d = k[-3:]
            if (values[b]-values[a])*(r[d]-r[b]) >= (values[d]-values[b])*(r[b]-r[a]):
                break
            k.pop(-2)
    t = r[k]
    y = values[k]
    slope = np.diff(y)/np.diff(t)
    left = y[:-1]-t[:-1]*slope
    return np.c_[left+slope, left], t


def anchor(lib, p, query):
    plan = Planner(lib, C.pair[1])
    res = plan.evaluate(bins(256), p, query, True, False, 12)
    return np.ascontiguousarray(res[6][:, 2:]), res[8]


def dual(lib, p, query, ref, nominal, n, coarse, families=range(5)):
    f = ct.CDLL(str(Path(lib).resolve())).dual
    f.argtypes = [ct.c_int, ct.c_int, P, ct.c_double, ct.c_int, P,
                  np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS'), P, P]
    f.restype = ct.c_longlong
    assert n >= coarse and coarse > 0 and not coarse & (coarse-1)
    cuts, groups, nodes, lines = [0], [0], [], []
    for code, s in enumerate(nominal):
        for j in (families(code) if callable(families) else families):
            coeff, loc = chords(s, COST[j])
            nodes.append(loc)
            lines.append(coeff)
            cuts.append(cuts[-1]+len(coeff))
        groups.append(cuts[-1])
    mat = np.ascontiguousarray(np.vstack(lines))
    assert mat.min() > -.61
    out = np.zeros(len(mat)+1)
    calls = f(n, coarse, axes(n), p, int(query), ref, np.array(groups, dtype=np.int32), mat, out)
    penalty = np.maximum.reduceat(out[1:], cuts[:-1]).reshape(12, -1)
    value = 6.605+.02*query+out[0]-penalty.sum(axis=0)
    return value, penalty, calls
