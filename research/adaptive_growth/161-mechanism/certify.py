"""Pointwise cost certificates and fixed-table control."""
from pathlib import Path
import itertools
import numpy as np

PAD = 3e-8
ORD = np.array([2, 4, 2, 2, 4, 2, 2, 2])
S = np.arange(1, 100)/100
SETS = [[m for m in range(16) if m.bit_count() == k] for k in range(5)]
COUNTS = np.array([a for a in itertools.combinations_with_replacement(range(5), 4)
                   if sum(a) >= 4])


def clue(p):
    w = .28+.44*p
    return w, .72*p/w, .28*p/(1-w)


def ask(f, p=S):
    w, high, low = clue(p)
    return .02+w*f(high)+(1-w)*f(low)


def grouped(single, sides, covered=False, missing=False):
    cand = SETS if not covered else [[0], [2, 4], *SETS[2:]]
    price = np.array([sides[:, group].min(axis=1) for group in cand])
    counts = COUNTS
    if covered:
        counts = counts[counts[:, 0] > 0]
    if missing:
        counts = counts[counts.sum(axis=1) > 4]
    sorted_cost = np.sort(np.repeat(single, ORD, axis=1), axis=1)
    more = np.c_[np.zeros(len(single)), np.cumsum(sorted_cost, axis=1)]
    return (price[counts].sum(axis=1)+more[:, counts.sum(axis=1)-4].T).min(axis=0)


class Curves:
    def __init__(self, path, buy):
        data = np.loadtxt(path)
        r, d = data[:, 0], data[:, 1:]
        x = d[:0:-1].copy()
        x[:, :10] = x[:, [1, 0, 7, 6, 9, 8, 3, 2, 5, 4]]
        x[:, 10:12] = x[:, [11, 10]]
        x[:, 13:21] = x[:, [16, 17, 18, 13, 14, 15, 20, 19]]
        for k in (21, 37):
            x[:, k:k+16] = x[:, [k+int(f'{i:04b}'[::-1], 2) for i in range(16)]]
        self.r = np.r_[1-r[:0:-1], r]
        d = np.vstack([x, d])
        self.pair = [d[:, j+2*buy:j+2*buy+2] for j in (2, 6)]
        self.full = d[:, :2]
        self.base = self.full[:, 0]*self.r+self.full[:, 1]*(1-self.r)-d[:, 12]-PAD
        self.single = d[:, 13:21]
        j = 21 + 16*buy
        self.sides = d[:, j:j+16]
        self.cover = self.base+grouped(self.single, self.sides, covered=True)
        self.missing = self.base+grouped(self.single, self.sides, missing=True)
        self.all = self.base+grouped(self.single, self.sides)
        self.buy = buy

    def interp(self, curve):
        return lambda r: np.interp(r, self.r, curve)

    def upper(self, lines):
        def ev(r):
            return (lines[:, 0]*r[..., None]+lines[:, 1]*(1-r[..., None])).min(axis=-1)+PAD
        return ev

    def margin(self, curve, slope=0):
        # At each prior interval use the same reference policy throughout
        # each half, with the closer endpoint's observation partition.
        gap = []
        for sl in (slice(None, -1), slice(1, None)):
            for r in (self.r[sl], (self.r[1:]+self.r[:-1])/2):
                ref = (self.pair[0][sl]+self.pair[1][sl])/2
                gap.append(self.interp(curve)(r) - slope*r*(1-r)
                           - ref[:, 0]*r-ref[:, 1]*(1-r)-PAD)
        # Interpolation error for the quadratic subtracted above.
        return np.min(gap)-slope*np.max(np.diff(self.r))**2/16


def test(cur):
    ref = cur.upper(cur.pair[1])
    f = cur.interp(cur.all)
    base = cur.interp(cur.base)
    g = cur.interp(cur.missing)
    print('cover,miss,any', cur.margin(cur.cover, .001), cur.margin(cur.missing), cur.margin(cur.all))
    print('ask vs plus', np.min(ask(f) - ref(S)), np.min(ask(base) - ref(S)))
    print('exclude missing', np.mean(np.minimum(ask(f), g(S)) - ref(S)))
    print('any vs ref', np.mean(np.minimum(ask(f), f(S)) - ref(S)))
    print('clue vs worst 0', np.min(ask(f) - base(S)-4*cur.interp(cur.sides[:, 0])(S)))
    print('clue vs worst 1', np.min(ask(f) - base(S)-4*cur.interp(cur.sides[:, SETS[1]].max(axis=1))(S)))
    print('control', np.mean(cur.sides[np.searchsorted(cur.r, S-1e-10)], axis=0))


if __name__ == '__main__':
    import sys
    for buy in [0, 1]:
        test(Curves(sys.argv[1], buy))
