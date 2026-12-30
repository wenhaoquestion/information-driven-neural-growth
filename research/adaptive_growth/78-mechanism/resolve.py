"""Refine ambiguous first choices using strips, without histogram binning."""
import csv
import sys
from pathlib import Path

import numpy as np
from flint import arb

from integrate import (HULL, RHO, SCORES, F, BUY, EDIT, plans, rounded,
                       evaluate, continuation)

INITIAL = list(csv.DictReader(Path(__file__).with_name('initial.csv').open()))
CUT = np.array([float(t) for t, l in HULL])
COST = np.array([float(l.cost(t)) for t, l in HULL])
HC = np.interp(float(BUY), CUT, COST)


def axes():
    # More detail near the origin. All coordinates are exact dyadics.
    x = np.r_[np.arange(0, 2.5, 1/2048), np.arange(2.5, 4, 1/512),
              np.arange(4, 8, 1/128), 8.]
    e = np.array([rounded((2*arb(float(t))**2/3).exp()) for t in x])
    def mass(v):
        cdf = [(arb(float(t))/arb(v).sqrt()).erf() for t in x]
        return np.array([rounded(b-a) for a, b in zip(cdf, cdf[1:])])
    return x, e, mass(3), mass(1)


def strip_expectation(r, rho, axis):
    r = min(r, 1-r)
    x, e, broad, narrow = axis
    lo, hi = np.zeros(2), np.zeros(2)
    b = float(1-r)*e[None, :]
    for j in range(0, len(x)-1, 64):
        rows = slice(j, j+64)
        nodes = slice(j, j+65)
        prob = (float(r)*np.outer(broad[rows], narrow)
                + float(1-r)*np.outer(narrow[rows], broad))
        a = float(r)*e[nodes, None]
        u = (2/3)*x[nodes, None]*a/(a+b)
        v = (2/3)*x[None, :]*b/(a+b)
        for target, root in (
                (lo, np.minimum(u[:-1, 1:], v[1:, :-1])),
                (hi, np.minimum(u[1:, :-1], v[:-1, 1:]))):
            h = np.interp(float(EDIT)+rho*root**2, CUT, COST)
            target[0] += np.sum(prob*h)
            target[1] += np.sum(prob*np.minimum(HC, h))
    # Includes tails, interval endpoint and summation roundoff.
    return lo-1e-8, hi+1e-8


def refine(i, p, rough, axis):
    all_plans = list(plans(p))
    bounds = np.array([evaluate(q, a, i, False, rough)[0][:, :2] for q, a in all_plans])
    for k in (0, 1):
        choices = np.flatnonzero(bounds[:, 0, k] <= bounds[:, 1, k].min())
        assert list(choices) == [0, 2]  # skip/pair, inspect/pair after either reply
    result = []
    for j in (0, 2):
        ask, acts = all_plans[j]
        assert all(b for a, r, b in acts)
        current = evaluate(ask, acts, i, False, rough)[1][0, 0]
        first = (1+RHO[i])*current + .020*ask + .604
        result.append(first+sum(float(a)*np.array(strip_expectation(r, RHO[i], axis))
                                for a, r, b in acts))
    assert all(np.all(bounds[j, 0] < val[0]) and np.all(val[1] < bounds[j, 1])
               for j, val in zip((0, 2), result))
    return result[0][0]-result[1][1], result[0][1]-result[1][0]


def run():
    rough, axis = continuation(1024), axes()
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['rho', 'policy', 'inspect_from', 'inspect_through', 'pairs_only',
                  'refined_score', 'skip_minus_ask_lower', 'skip_minus_ask_upper'])
    for i, rho in enumerate(RHO):
        uncertain = sorted({int(s) for row in INITIAL if float(row['rho']) == rho
                            for s in row['ambiguous'].split()})
        refined = {}
        for s in uncertain:
            if s < 50:
                refined[s] = refine(i, F(s, 100), rough, axis)
        for k, name in enumerate(['Reuse', 'Late', 'Four']):
            inspect = []
            resolved = []
            for p in SCORES:
                candidates = list(plans(p))
                intervals = np.array([evaluate(q, a, i, name == 'Four', rough)[0][:, k % 2]
                                      for q, a in candidates])
                opt = np.flatnonzero(intervals[:, 0] <= intervals[:, 1].min())
                s = int(100*min(p, 1-p))
                if len(opt) > 1:
                    assert list(opt) == [0, 2] and k < 2 and s in refined
                    a, b = (v[k] for v in refined[s])
                    assert a > 0 or b < 0, (rho, name, s, a, b)
                    resolved = [s, f'{a-1e-10:.10f}', f'{b+1e-10:.10f}']
                    choice = 2 if a > 0 else 0
                else:
                    choice, = opt
                ask, acts = candidates[choice]
                assert all(b for a, r, b in acts)
                if ask:
                    inspect.append(int(p*100))
            if inspect:
                assert inspect == list(range(inspect[0], 101-inspect[0]))
            out.writerow([rho, name, *(inspect[:1]+inspect[-1:] or ['', '']),
                          1, *(resolved or ['', '', ''])])
        sys.stdout.flush()


if __name__ == '__main__':
    run()
