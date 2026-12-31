"""Independent numerical check via posterior threshold bisection, not strip moments."""
import csv
from fractions import Fraction as F
import json
import sys

import numpy as np

from inputs import HERE
from verify import load

END = 9.
SQ = np.sqrt(2)


def bisect(test, template):
    a, b = np.zeros_like(template), np.full_like(template, END)
    for _ in range(52):
        mid = (a+b)/2
        right = test(mid)
        a, b = np.where(right, a, mid), np.where(right, mid, b)
    return b


def moments(x, y, r):
    pos = r*np.exp(-x*x/3-y*y)
    neg = (1-r)*np.exp(-y*y/3-x*x)
    p = pos/(pos+neg)
    return 2*p*x/3, 2*(1-p)*y/3, p, (pos+neg)*4/(SQ**0*np.pi*np.sqrt(3))


def grid(r, order):
    t, w = np.polynomial.legendre.leggauss(order)

    def rule(cuts):
        a, b = cuts[:-1, ..., None], cuts[1:, ..., None]
        return (a+b+(b-a)*t)/2, (b-a)*w/2

    # Split at the appearance of a high sum, at B=k on y=0,
    # and where two cell boundaries intersect at U=V=level.
    dummy = np.ones(1)
    e = bisect(lambda x: moments(x, 0, r)[0] > SQ/3, dummy)[0]
    f = bisect(lambda x: moments(x, 0, r)[0] > 2/3, dummy)[0]

    def cross(level):
        def test(x):
            y = 1/np.maximum(2/(3*level)-1/x, 1/END)
            u, v, *_ = moments(x, y, r)
            return u > v
        return bisect(test, dummy)[0]
    cuts = np.sort(np.r_[np.arange(10), e, f, cross(SQ/3), cross(1/3)])
    xx, dx = rule(cuts)
    j = np.searchsorted(cuts, e)
    xx[j] = e+(cuts[j+1]-e)*((t+1)/2)**2
    dx[j] = (cuts[j+1]-e)*(t+1)*w/2
    x, dx = xx.ravel(), dx.ravel()

    def boundary(y):
        u, v, *_ = moments(x, y, r)
        return (u < SQ/3, v > SQ/3, u+v > 2/3, u-v < 0, u-v < 2/3, u-v < -2/3)
    sections = [bisect(lambda y: boundary(y)[j], x) for j in range(6)]
    sections += [x*0+constant for constant in (0, 1.5, 3.5, 6, END)]
    y, dy = rule(np.sort(np.array(sections), axis=0))
    return x[:, None], y, dx[:, None]*dy


def reconstruct(r, order):
    x, y, measure = grid(r, order)
    u, v, p, density = moments(x, y, r)
    weight = measure*density
    assert abs(weight.sum()-1) < 1e-10

    def quant(t):
        return np.sign(t)*np.where(abs(t) > 2/3, 1., 1/3)

    def service(a, b):
        # Integrate both sign hypotheses using the conditional amplitude and
        # its residual variance 1/3. a,b are predictions in output coordinates.
        amp, alt = 2*x/3, 2*y/3
        return (1+1/3 + p*((a-amp)**2+(b-amp)**2)/2
                + (1-p)*((a-alt)**2+(b+alt)**2)/2)

    sh, dh = quant(SQ*u), quant(SQ*v)
    out, other = quant(u+v), quant(u-v)
    rh = service((sh+dh)/SQ, (sh-dh)/SQ)
    ro = service(out, other)
    result = dict(H=float(np.sum(weight*rh)), O=float(np.sum(weight*ro)))
    q = p*(2*x/3)**2+(1-p)*(2*y/3)**2+1/3
    for g in ('ll', 'lh', 'hl', 'hh', 'pos', 'neg'):
        if len(g) == 2:
            include = ((sh == 1) == (g[0] == 'h')) & ((dh == 1) == (g[1] == 'h'))
            signed = 1. if g[0] != g[1] else 1/3
            keep = rh
        else:
            include = (out == 1) & (other == (1/3 if g == 'pos' else -1/3))
            signed = 1/3
            keep = ro
        m = weight*include
        result[g] = np.array([np.sum(m*z) for z in
                              (1, u, v, q, keep, service(signed, signed), service(signed, -signed))])
    return result


def compare(r, est, o, h):
    def check(table, key, number):
        assert float(table[key+'_lo']) <= number <= float(table[key+'_hi']), (r, key, number)

    check(o, 'pair', est['O'])
    check(h, 'risk', est['H'])
    for g in ('ll', 'lh', 'hl', 'hh', 'pos', 'neg'):
        p, u, v, q, keep, plus, minus = est[g]
        for k, x in zip('puvq', (p, u, v, q)):
            check(h if len(g) == 2 else o, g+'_'+k, x)
        if len(g) == 2:
            check(h, g+'_e0', plus-keep+.002*p)
            check(h, g+'_e1', minus-keep+.002*p)
        else:
            converted = plus if g == 'pos' else minus
            check(o, g+'_d', (converted-keep)*1.5)


def pool(estimates, plan, g):
    # Direct joint answer masses, independent of the optimizer's posterior table.
    total = np.zeros(7)
    for part in plan.split(', '):
        scores, code = part.split()
        start, end = map(int, scores.split('-'))
        for i in range(start, end+1):
            odds = [(100, 100)] if len(code) == 1 else [(72, 28), (28, 72)]
            for action, (a, b) in zip(code, odds):
                if action == 'S':
                    continue
                yes, no = a*i, b*(100-i)
                prior = F(min(yes, no), yes+no)
                sign = g if yes <= no else {'pos': 'neg', 'neg': 'pos'}.get(g, g[::-1])
                z = estimates[prior][sign]
                if yes > no:
                    z = z[[0, 2, 1, 3, 4, 6, 5]]
                total += z*(yes+no)/990000
    return total


def run():
    rows = load()
    plans = json.loads((HERE/'policy.json').read_text())
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('order class code mass keep convert delta_before_fee axis'.split())
    for order in (16, 24):
        estimates = {}
        for r, (o, h) in rows.items():
            est = estimates[r] = reconstruct(float(r), order)
            compare(r, est, o, h)
        for name, entry in plans.items():
            for g in (('ll', 'lh', 'hl', 'hh') if name == 'fixed H' else ('pos', 'neg')):
                p, u, v, q, keep, a, b = pool(estimates, entry['first'], g)
                best = min(a, b)
                writer.writerow([order, name, g, *(f'{n:.9f}' for n in
                                 (p, keep/p, best/p, (best-keep)/p)), 'sum' if a < b else 'diff'])
        sys.stdout.flush()


if __name__ == '__main__':
    run()
