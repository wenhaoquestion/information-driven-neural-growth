"""Bracket the dynamic program with folded-normal boxes. Also give point diagnostics."""
import csv
import sys
from functools import lru_cache
from itertools import product

import numpy as np
from flint import arb, ctx

from menus import F, ROUTE, CLUE, EDIT, BUY, SCORES, plans, risk, envelope

ctx.prec = 160
K = 2**16
SCALE = 2**52
RHO = [j/4 for j in range(5)]
HULL = envelope()
BASE = float(HULL[0][1].cost(0))
# See the error budget in the paper. Bounds are per conditional continuation.
CERR, GERR = 3e-9, 6e-12


def tables():
    """Precompute the optimal continuation at dyadic sqrt(damage) knots."""
    knots = np.array([float(d) for d, _ in HULL])
    mse, ask, pair = np.array([list(map(float, l)) for _, l in HULL]).T
    intercept = mse + ask*float(CLUE) + (1-pair)*float(ROUTE)
    root = np.arange(K+1)/K * 2
    assert knots[-1] < float(EDIT)+root[-1]**2/4
    bounds, point = [], []
    for rho in RHO:
        d = float(EDIT) + rho*root**2
        h = []
        purchase = (d > float(BUY))
        for late in (False, True):
            price = np.minimum(d, float(BUY)) if late else d
            a = np.searchsorted(knots, price, side='right')-1
            h.append(intercept[a] + price*pair[a])
            buy = pair[a]*purchase if late else np.zeros_like(d)
            convert = pair[a]-buy
            # New loss, new clue, new signed, project, weighted extra old loss, buy
            point.extend([mse[a], ask[a], 1-pair[a], convert, rho*root**2*convert, buy])
        bounds.extend([*h, h[0]-h[1], buy])
    return np.array(bounds), np.array(point)


def rounded(ball):
    x = float(ball)
    assert abs(ball-arb(x)) < abs(ball)*arb('1e-15') + arb('1e-35')
    return x


def constants(n):
    """Axis factors, computed only once. Fold over signs independently given H."""
    edges = np.arange(n+1)*8/n
    masses = []
    for var2 in [3, 1]:
        cdf = [(arb(float(x))/arb(var2).sqrt()).erf() for x in edges]
        masses.append(np.array([rounded(b-a) for a, b in zip(cdf, cdf[1:])]))
        assert np.all(masses[-1] >= 0)
    joint = np.outer(*masses)

    def axis(x):
        return x, np.array([rounded((2*arb(float(t))**2/3).exp()) for t in x])
    return joint, axis(edges), axis((edges[1:]+edges[:-1])/2)


def histograms(r, constants):
    joint, (x, e), (m, f) = constants
    weights = np.rint(SCALE*(float(r)*joint + float(1-r)*joint.T)).ravel()
    assert 0 < weights.sum() <= 2*SCALE

    def hist(root, shift):
        # One bin of padding on each side for arithmetic. The center is diagnostic.
        k = np.clip(np.floor(root.ravel()*(K/2)+shift).astype(int), 0, K)
        counts = np.bincount(k, weights=weights, minlength=K+1)
        assert counts.sum() == weights.sum()
        return counts/counts.sum()

    # Left component increases in x, decreases in y. Right has reversed monotonicity.
    a, b = float(r)*e[:, None], float(1-r)*e[None, :]
    left = (2/3)*x[:, None]*a/(a+b)
    right = (2/3)*x[None, :]*b/(a+b)
    low = hist(np.minimum(left[:-1, 1:], right[1:, :-1]), -1)
    high = hist(np.minimum(left[1:, :-1], right[:-1, 1:]), 2)
    a, b = float(r)*f[:, None], float(1-r)*f[None, :]
    center = hist((2/3)*np.minimum(m[:, None]*a, m[None, :]*b)/(a+b), .5)
    return low, high, center


def continuation(n):
    const = constants(n)
    endpoints, points = tables()

    @lru_cache(None)
    def integrate(r):
        low, high, center = histograms(r, const)
        lo, hi = [(endpoints @ h).reshape(-1, 4) for h in (low, high)]
        mid = (points @ center).reshape(-1, 2, 6)
        assert np.all(lo <= hi+1e-12)
        return lo, hi, mid

    return lambda r: integrate(min(r, 1-r))


# Cost bounds Reuse, Late, paired gain and Late purchase probability.
# Point vectors contain initial loss, weighted old loss, new loss, first and
# second clue rates, signed route counts (separate edits), edit and buy rates.
def evaluate(ask, acts, i, free, integrate):
    rho = RHO[i]
    limits = np.zeros((2, 4))
    point = np.zeros((2, 9))
    point[:, 3] = ask
    limits[:, :2] = (.804 if free else .604) + ask*float(CLUE)
    for mass, r, pair in acts:
        w = float(mass)
        old = float(risk(r, pair))
        limits[:, :2] += w*((1+rho)*old + (not pair)*float(ROUTE))
        point[:, 0] += w*old
        point[:, 1] += w*rho*old
        point[:, 5] += w*(not pair)
        if pair and not free:
            lo, hi, mid = integrate(r)
            limits[0] += w*lo[i]
            limits[1] += w*hi[i]
            point[:, 1] += w*mid[i, :, 4]
            point[:, [2, 4, 6, 7, 8]] += w*mid[i][:, [0, 1, 2, 3, 5]]
        else:
            limits[:, :2] += w*BASE
            point[:, 2] += w*BASE
    radius = np.array([CERR, CERR, GERR, CERR])
    limits[0] -= radius
    limits[1] += radius
    limits[:, 2:] = np.maximum(limits[:, 2:], 0)
    bills = ((.804 if free else .604) + point[:, :3].sum(axis=1)
             + point[:, 3:5].sum(axis=1)*float(CLUE)
             + point[:, 5:7].sum(axis=1)*float(ROUTE)
             + point[:, 7]*float(EDIT) + point[:, 8]*float(BUY))
    assert np.all(limits[0, :2] <= bills) and np.all(bills <= limits[1, :2])
    return limits, point, bills


def optimize(i, free, integrate):
    totals, estimates = np.zeros((2, 4)), np.zeros((2, 10))
    possible = [[], []]
    for p in SCORES:
        limits, point, bills = map(np.array, zip(*(
            evaluate(ask, acts, i, free, integrate) for ask, acts in plans(p))))
        best = limits[:, :, :2].min(axis=0)
        totals[:, :2] += best/99
        # Gain of the reuse optimum's first plan bounds the gap below,
        # gain of the late optimum's first plan bounds it above.
        for k in range(2):
            eligible = limits[:, 0, k] <= best[1, k]
            if eligible.sum() > 1:
                possible[k].append(int(p*100))
            totals[k, 2] += (min if k == 0 else max)(limits[eligible, k, 2])/99
            if k == 1:
                totals[0, 3] += min(limits[eligible, 0, 3])/99
                totals[1, 3] += max(limits[eligible, 1, 3])/99
            pick = np.argmin(bills[:, k])
            estimates[k] += np.r_[bills[pick, k], point[pick, k]]/99
    assert totals[0, 2]-1e-13 <= estimates[0, 0]-estimates[1, 0] <= totals[1, 2]+1e-13
    return totals, estimates, possible


def run(n):
    assert n in (256, 512, 1024)
    integrate = continuation(n)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('rho policy low high gap_low gap_high buy_low buy_high ambiguous '
                 'bill initial return_weighted new ask1 ask2 single1 single2 project buy'.split())
    for i, rho in enumerate(RHO):
        for free in (False, True):
            totals, estimates, possible = optimize(i, free, integrate)
            for k, name in enumerate(['Four'] if free else ['Reuse', 'Late']):
                def bracket(j):
                    a, b = totals[:, j]
                    return [f'{max(0, a-1e-13):.14f}', f'{b+1e-13:.14f}']
                out.writerow([rho, name, *bracket(k),
                              *(bracket(2) if name == 'Reuse' else ['', '']),
                              *(bracket(3) if name == 'Late' else ['', '']),
                              ' '.join(map(str, possible[k])),
                              *(f'{x:.12f}' for x in estimates[k])])


if __name__ == '__main__':
    run(int(sys.argv[1]))
