"""Pointwise cost certificates and fixed-table control."""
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


def control(c):
    # Independent signs. Missing any one of the twenty core points?
    b = c.interp(c.base)(S)
    u = c.upper(c.pair[1])(S)
    a = ask(c.interp(c.all))
    gap = (np.minimum(a, c.interp(c.missing)(S))-u).mean()
    assert gap > 8e-5
    rows = np.searchsorted(c.r, S-1e-10)
    assert np.max(np.abs(c.r[rows]-S)) < 1e-14
    e = c.sides[rows]
    # Otherwise four extra entries. Replace (0,9) by (1,8)
    # by diminishing returns. Tally all other side allocations.
    alt = []
    for t in itertools.combinations_with_replacement(range(16), 4):
        if sum(i.bit_count() for i in t) != 4 or (0 in t and 9 in t) or set(t) <= {1, 8}:
            continue
        alt.append((np.minimum(a, b+e[:, t].sum(axis=1))-u).mean())
    assert min(alt) > 3.4e-5
    assert (a-np.maximum(u, u[::-1])).min() > .002
    # All sides use +.6 or -.6. By symmetry any mixture ties.
    old = np.minimum(2*b, ask(lambda p: 2*c.interp(c.base)(p)))
    top = c.upper(c.full)
    old_hi = np.minimum(2*top(S), ask(lambda p: 2*top(p)))
    return dict(missing=gap, allocations=len(alt), other=min(alt),
                old=np.array([old.mean(), old_hi.mean()]),
                new=np.array([(b+4*e[:, 8]).mean(), u.mean()]))


def demand(lib, c, buyer):
    import ctypes as ct
    from fractions import Fraction as Q
    from bounds import P, axes
    # Cauchy-Schwarz after both clues, before exposure to old labels.
    un = Q(0)
    for p in (Q(i, 100) for i in range(1, 100)):
        for x, y in itertools.product([Q(7, 25), Q(18, 25)], repeat=2):
            a, b = p*x*y, (1-p)*(1-x)*(1-y)
            un += Q(3, 4)*a*b/(a+b)/99
    assert un > Q(903, 10000)
    margin = c.margin(c.cover, .0012)
    assert margin > -.000105
    # Covering tables can switch to the average reference with probability
    # 1/1000. Uncovered tables keep their decoder and buy in expensive gaps.
    n = 512
    grid = axes(n)
    f = lib.holes
    f.argtypes = [ct.c_int, P, ct.c_double, ct.c_double, P]
    f.restype = None
    r = np.linspace(.09, .5, 83)
    a = np.zeros((len(r)-1, 4))
    for l, h, t in zip(r, r[1:], a):
        f(n, grid, l, h, t)
    residual = (a.min(axis=1)-1.2e-6*(r[1:]*(1-r[1:])-.0875)).min()
    assert residual > 2e-8
    # One universal nonbuyer can replace any buyer, row by row in
    # expectation, by using the better of two global reference policies.
    gap = c.margin(buyer.all)
    assert gap > -.00016
    # A same-table option can save much less than this transfer bound.
    return dict(variance_lower=float(un), cover=margin, unsafe=residual,
                combined_upper=-gap, purchase_lower=1.2e-6*(float(un)-.0875))
