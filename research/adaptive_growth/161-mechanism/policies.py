"""Feasible two-stage encoders. All costs here omit 6.605 common to all."""
import sys
from pathlib import Path
import numpy as np
from bounds import ct, P, axes
from certify import Curves, S, clue, ask, PAD

# Each orbit has two or four ordered signs. The last coordinate is
# measured relative to the sign of the larger coordinate.
CODE = np.array([(a/5, b/5) for a in (1, 3, 5) for b in range(-a, a+1, 2)])
PLUS = (CODE[:, 1] > 0).astype(int)


def bins(n):
    # n-1 finite bins of width 8/n and one overflow bin
    tab = axes(n)[:, :3].copy()
    tab[-1] = (1, np.sqrt(3/np.pi), 1)
    tab[:, 1] *= 2/3
    return np.ascontiguousarray(np.diff(tab, axis=0))


def lower(lib, c):
    f = ct.CDLL(str(Path(lib).resolve())).reveal
    f.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P, P]
    f.restype = ct.c_double
    n = 256
    tab = axes(n)
    # Lower costs on a public grid before the second clue.
    g = c.interp(c.all)
    y = np.minimum(c.all, ask(g, c.r))
    r = np.ascontiguousarray(c.r)
    z = c.interp(c.base)
    independent = np.mean(np.minimum(2*z(S), ask(lambda p: 2*z(p)))+
                          np.minimum(g(S), ask(g)))
    def informed(p):
        return 2*z(p)+np.array([f(n, tab, x, len(r), r, y) for x in p])-PAD
    return independent, np.minimum(informed(S), ask(informed)).mean()


class Planner:
    def __init__(self, lib, lines):
        self.f = ct.CDLL(str(Path(lib).resolve())).assign
        self.f.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P, P]
        self.f.restype = None
        self.lines = lines

    def best(self, priors):
        # Minimize over legal label partitions computed for other priors.
        # The coefficient pair is the cost conditional on each hidden sign.
        def line(r):
            v = self.lines[None, :, 1]+r[:, None]*(self.lines[:, 0]-self.lines[:, 1])
            return self.lines[np.argmin(v, axis=1)]
        _, hi, lo = clue(priors)
        A, B = line(hi), line(lo)
        skip = line(priors)
        query = .02+A*np.array([.72, .28])+B*np.array([.28, .72])
        t = query-skip
        ask2 = t[:, 0]*priors+t[:, 1]*(1-priors) < 0
        return np.where(ask2[:, None], query, skip), ask2

    def evaluate(self, grid, p, ask1, shared, indexed, steps):
        s = np.full(len(CODE), p)
        policy = np.c_[CODE, np.zeros((len(CODE), 2))]
        best = None
        for j in range(steps):
            out = np.zeros_like(policy)
            self.f(len(grid), grid, p, int(ask1), policy, out)
            assert abs(out[:, :2].sum()-1) < 1e-11
            weights = out[:, :2].sum(axis=1)
            if shared:
                s = np.divide(out[:, 0], weights, out=s, where=weights > 0)
            t = np.where(indexed & (PLUS == 0), 1-s, s)
            lines, ask2 = self.best(t)
            val = lines[:, 0]*t+lines[:, 1]*(1-t)
            old = .5*np.dot((CODE**2).sum(axis=1), weights)
            old -= (out[:, 2]*CODE.sum(axis=1)+out[:, 3]*(CODE[:, 0]-CODE[:, 1])).sum()
            new = np.dot(weights, val-.02*ask2)
            queries = np.dot(weights, ask2)
            total = 2*old+new+.02*(ask1+queries)
            if best is None or total < best[0]:
                best = (total, old, new, int(ask1), queries, j, policy.copy(), out, s.copy(), ask2)
            if not shared:
                lines = np.repeat(val[:, None], 2, axis=1)
            elif indexed:
                lines[PLUS == 0] = lines[PLUS == 0, ::-1]
            if np.array_equal(lines, policy[:, 2:]):
                break
            policy[:, 2:] = lines
        return best

    def run(self, shared, indexed, n=256):
        grid = bins(n)
        rows = []
        for p in S:
            options = [self.evaluate(grid, p, a, shared, indexed,
                                     7 if shared else 2) for a in (False, True)]
            rows.append(min(options, key=lambda row: row[0]))
        return rows


if __name__ == '__main__':
    lib, path = sys.argv[1:]
    for buy in (0, 1):
        c = Curves(path, buy)
        print('lower', np.array(lower(lib, c))+6.605, flush=True)
        for shared in [False, True]:
            for indexed in [False, True]:
                v = Planner(lib, c.pair[1]).run(shared, indexed)
                print(buy, shared, indexed, 6.605+np.mean([t[0] for t in v]),
                      np.array([t[1:6] for t in v]).mean(axis=0), flush=True)
