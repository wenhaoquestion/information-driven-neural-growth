"""Transfer certificate. The second prior is the sign probability before its clue."""
from pathlib import Path
import itertools
import sys
import numpy as np

PREV = Path(__file__).resolve().parent.parent/'161-mechanism'
sys.path.insert(0, str(PREV))
from certify import Curves, S, ORD, COUNTS, SETS, PAD, ask, clue

# Abscissas in hundredths, ordinates in units of 10^-5.
KNOTS = [0, 1, 2, 4, 8, 12, 16, 20, 24, 52, 80, 99, 100]
HEIGHTS = [-59620, -58937, -58342, -57289, -55521, -54061, -52830,
           -51786, -50907, -48408, -46000, -58937, -59620]
K = np.array(KNOTS)/100
J = np.array(HEIGHTS)/100000
MULT = 450
# Extra margins in addition to those in the released curves.
EXTRA = 2e-7


def weak(c):
    """Lower costs if the table lacks a positive core point, or
    has the full core with at most two +.6 side points."""
    masks = np.array([t for t in itertools.combinations_with_replacement(range(16), 4)
                      if sum(i.bit_count() for i in t) == 4 and sum(i >= 8 for i in t) <= 2])
    whole = c.sides[:, masks].sum(axis=2).min(axis=1)
    # Pay for one missing same-sign point. Allow it to be counted
    # again among the cheapest remaining deletions, a relaxation.
    lost = c.single[:, [0, 1, 2, 6]].min(axis=1)
    price = np.array([c.sides[:, q].min(axis=1) for q in SETS])
    other = np.sort(np.repeat(c.single, ORD, axis=1), axis=1)
    more = np.c_[np.zeros(len(lost)), np.cumsum(other, axis=1)]
    counts = COUNTS[COUNTS.sum(axis=1) > 4]
    hole = (price[counts].sum(axis=1)+more[:, counts.sum(axis=1)-5].T).min(axis=0)+lost
    # Asking is relaxed to fresh table choices after either reply.
    query = ask(c.interp(c.all), c.r)
    return np.minimum(c.base+np.minimum(whole, hole), query), len(masks)


def segments(c, table, lower):
    """Upper reference line and lower chord on each half segment."""
    for sl in (slice(None, -1), slice(1, None)):
        t = c.pair[table][sl]
        for s in (c.r[sl], (c.r[:-1]+c.r[1:])/2):
            upper = t[:, 0]*s+t[:, 1]*(1-s)+PAD+EXTRA
            yield s, upper, c.interp(lower)(s)-EXTRA


def certificate(c):
    dx, dy = np.diff(KNOTS), np.diff(HEIGHTS)
    assert np.all(dy[:-1]*dx[1:] > dy[1:]*dx[:-1])
    all_cost = np.minimum(c.all, ask(c.interp(c.all), c.r))
    bad, size = weak(c)
    # The interpolation nodes agree with all vertices to machine precision.
    assert max(np.min(abs(r-c.r)) for r in K) < 1e-14
    outside = (K <= .52) | (K >= .99)
    slack = (c.interp(all_cost)(K)-EXTRA-J)[outside].min()
    lift, gap = [], []
    for s, u, d in segments(c, 1, bad):
        use = (s >= .52) & (s <= .99)
        gain = d-u
        lift.append((d+MULT*gain-np.interp(s, K, J))[use].min())
        gap.append(gain[use].min())
    assert slack > 1e-5 and min(lift) > 1e-4 and min(gap) > 4e-6
    return dict(masks=size, outside=slack, inside=min(lift), gain=min(gap))


def tail_grid(n, positive):
    """Law of X^2-Y^2 at fixed polar angle and exponential radius."""
    # For positive threshold d, integrate exp(-d/g) where g>0.
    # theta_max = pi/3 or pi/6. Left sums give upper tails.
    den = 3 if positive else 6
    theta = np.arange(n)*(np.pi/den/n)
    return 1/(4*np.cos(theta)**2-(1 if positive else 3)), 2/den


def polygon(prior, n=8192):
    """Lower E J(a) by upper bounding each expected call (a-k)+.
    Reflect negative thresholds, then use monotone angular rectangles."""
    d = np.diff(J)/np.diff(K)
    r = np.asarray(prior)
    out = J[0]+d[0]*r
    grids = [tail_grid(n, flag) for flag in (True, False)]
    for k, change in zip(K[1:-1], -np.diff(d)):
        p, b = r*(1-k), (1-r)*k
        small, large = np.minimum(p, b), np.maximum(p, b)
        threshold = 1.5*np.log(large/small)
        # Integrand decreases from its axial maximum to zero or
        # a jump at the cutoff. Include that last interval in the slack.
        def upper(grid):
            rates, width = grid
            return width*np.mean(np.exp(-threshold[..., None]*rates), axis=-1)
        pos = upper(grids[0])
        neg = np.maximum(0., upper(grids[1])-grids[1][1]/n)
        call = np.maximum(0., p-b)+small*pos-large*neg
        out = out-change*call
    return out-1e-9


def forces(c, p, n=8192):
    """Minimize the transformed bill separately over both old clue decisions."""
    h = c.interp(c.base)
    def both(r):
        return 2*(h(r)-EXTRA)+polygon(r, n)
    return np.minimum(both(p), ask(both, p))


def simple(c, p=.5, n=256):
    """A legal Pair competitor with no old optimization except rounding.
    Preserve only the orbit of the actual ordered pair for the new prior."""
    from math import sqrt, erf, exp, pi
    from policies import CODE
    edges = [8*i/n for i in range(n)]+[np.inf]
    broad, narrow, mean = np.diff(np.array(
        [(erf(x/sqrt(3)), erf(x), (2/3)*sqrt(3/pi)*(1-exp(-x*x/3)))
         for x in edges]), axis=0).T
    P = np.outer(broad, narrow)
    U = np.outer(mean, narrow)
    a, b = np.zeros(12), np.zeros(12)
    loss = 0.
    for prob in (.28, .72):
        pos = p*prob*P
        neg = (1-p)*(1-prob)*P.T
        u, v = p*prob*U, (1-p)*(1-prob)*U.T
        mass = pos+neg
        costs = np.array([.5*(t*t+z*z)*mass-(t+z)*u-(t-z)*v for t, z in CODE])
        sel = costs.argmin(axis=0)
        loss += costs.min(axis=0).sum()
        a += np.bincount(sel.ravel(), weights=pos.ravel(), minlength=12)
        b += np.bincount(sel.ravel(), weights=neg.ravel(), minlength=12)
    assert abs(a.sum()-p) < 1e-12 and abs(b.sum()-(1-p)) < 1e-12
    prior = a/(a+b)
    new = np.minimum(*[c.upper(lines)(prior) for lines in c.pair])
    return .02+2*loss+(a+b) @ new+2*EXTRA


if __name__ == '__main__':
    for opt in (0, 1):
        c = Curves(PREV/'knots.txt', opt)
        print('buyer flag', opt, certificate(c))
        print('p=.50 transformed lower', 6.605+forces(c, np.array(.5)))
        top = simple(c)
        lower = forces(c, np.array(.5))
        assert lower-top > .0045
        print('p=.50 legal Pair upper', 6.605+top)
        print('All-score strict lower from one score', (lower-top)/(1+MULT)/99)
