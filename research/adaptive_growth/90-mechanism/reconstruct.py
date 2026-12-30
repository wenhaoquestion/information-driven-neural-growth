"""Independent numerical check by direct posterior rounding and product quadrature."""
import csv
from fractions import Fraction
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
BOUND = 9.


def root(increasing_test, x):
    lo, hi = np.zeros_like(x), np.full_like(x, BOUND)
    for _ in range(52):
        mid = (lo+hi)/2
        take = increasing_test(mid)
        lo, hi = np.where(take, lo, mid), np.where(take, mid, hi)
    return hi


def direct(r, count, order, initial=False):
    """Fold the two calibration directions. Avoid using any threshold tables."""
    scale = 0 if count == 3 else 1/3
    k = (1+scale)/2
    nodes, weights = np.polynomial.legendre.leggauss(order)

    def posterior(x, y):
        # Conditional likelihoods and posterior moments of the true gains.
        lp = r*np.exp(-x*x/3-y*y)
        lm = (1-r)*np.exp(-y*y/3-x*x)
        w = lp/(lp+lm)
        u, v = w*2*x/3, (1-w)*2*y/3
        q = 1/3+(4/9)*(w*x*x+(1-w)*y*y)
        return u, v, q, (lp+lm)*4/(np.sqrt(3)*np.pi)

    def panels(cuts):
        a, b = cuts[:-1, ..., None], cuts[1:, ..., None]
        return (a+b+(b-a)*nodes)/2, (b-a)*weights/2

    # Split outer panels at the start of U>k and the crossing U=V=k/2.
    # At the latter x,y must satisfy 1/x+1/y=4/(3k).
    def crossing(t):
        y = 1/np.maximum(4/(3*k)-1/t, 1/BOUND)
        u, v, _, _ = posterior(t, y)
        return u > v

    dummy = np.ones(1)
    x1 = root(lambda t: posterior(t, 0)[0] > k, dummy)
    x2 = root(crossing, dummy)
    cuts = np.sort(np.r_[np.arange(10), x1, x2])
    xx, widths = panels(cuts)
    # U=k opens at y=0 with a square-root boundary. Set x-x1 proportional
    # to the square of the outer coordinate on the affected panel.
    j = np.searchsorted(cuts, x1[0])
    t = (1+nodes)/2
    span = cuts[j+1]-cuts[j]
    if not initial:
        xx[j] = x1[0]+span*t*t
        widths[j] = span*t*weights
    x, dx = xx.ravel(), widths.ravel()

    def boundaries(y):
        u, v, _, _ = posterior(x, y)
        return [u+v > k, u-v < -k, u-v < 0, u-v < k, u < k, v > k]

    ys = [root(lambda y: boundaries(y)[j], x) for j in range(6)]
    extra = [] if initial else [x*0+v for v in (1.5, 3.5, 6.5)]
    edges = np.sort(np.vstack([x*0, *ys, *extra, x*0+BOUND]), axis=0)
    y, dy = panels(edges)
    u, v, q, density = posterior(x[:, None], y)
    weight = dy*dx[:, None]*density
    if not initial:
        assert abs(weight.sum()-1) < 1e-8
    def expect(z):
        return np.sum(weight*z)

    def quant(t):
        return np.where(abs(t) > k, 1., scale)*np.sign(t)

    b, f = u+v, u-v
    qb, qf = quant(b), quant(f)
    # Integrate the absolute risks with unit service noise and conditional A^2.
    def loss(t, z):
        return 1+q+(t*t+z*z)/2-b*t-f*z

    keep = loss(qb, qf)
    result = {'plus': expect(loss(quant(u), quant(u))),
              'minus': expect(loss(quant(v), -quant(v))), 'pair': expect(keep)}
    for s, direction in [('pos', 1), ('neg', -1)]:
        region = (qb == 1) & (abs(qf) == scale) & (direction*f > 0)
        def inside(t):
            return expect(t*region)
        inner = loss(scale, direction*scale)
        for key, z in dict(p=1., u=u, v=v, q=q, d=(inner-keep)/(1-scale),
                           i=k-u, j=k-v, keep=keep, converted=inner).items():
            result[s+'_'+key] = inside(z)
    if initial:
        result["mass_error"] = abs(weight.sum()-1)
    return result


def read_plan(count):
    return json.loads((ROOT/'bills.json').read_text())[str(count)]['hi']['Reuse']['first'].split()


def pool(count, results):
    total = {key: 0. for key in results[Fraction(1, 2)]}
    for i, plan in enumerate(read_plan(count), 1):
        assert plan in ('P', 'PP')
        for a, b in ([(1, 1)] if plan == 'P' else [(72, 28), (28, 72)]):
            p = Fraction(i, 100)
            mass = p*a+(1-p)*b
            prior = p*a/mass
            value = results[min(prior, 1-prior)]
            for key in total:
                orig = key
                if prior > .5 and '_' in key:
                    sign, field = key.split('_')
                    field = {'u': 'v', 'v': 'u', 'i': 'j', 'j': 'i'}.get(field, field)
                    orig = ('neg_' if sign == 'pos' else 'pos_')+field
                if prior > .5 and key in ('plus', 'minus'):
                    orig = 'minus' if key == 'plus' else 'plus'
                total[key] += float(mass)*value[orig]/(99*(1 if plan == 'P' else 100))
    return total


def run():
    rows = list(csv.DictReader((ROOT/'cells.csv').open()))
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('order levels source group mass keep convert excess'.split())
    for count in (3, 4):
        for order in (16, 32):
            estimates = {}
            for row in rows:
                if int(row['levels']) != count:
                    continue
                r = Fraction(row['prior'])
                result = estimates[r] = direct(float(r), count, order)
                for k, value in result.items():
                    if k+'_lo' in row:
                        assert float(row[k+'_lo']) <= value <= float(row[k+'_hi']), (
                            count, order, r, k, value, row[k+'_lo'], row[k+'_hi'])
            assert len(estimates) == 147
            for source in ('1/2', '7/1789', 'pooled'):
                rec = pool(count, estimates) if source == 'pooled' else estimates[Fraction(source)]
                for kinds in ([['pos', 'neg']] if count == 3 else [['pos'], ['neg']]):
                    p, keep, convert = [sum(rec[s+'_'+key] for s in kinds)
                                        for key in ('p', 'keep', 'converted')]
                    vals = [p, keep/p, convert/p, (convert-keep)/p]
                    out.writerow([order, count, source, '+'.join(kinds),
                                  *(f'{v:.10f}' for v in vals)])
            sys.stdout.flush()


def diagnostic():
    """Record the two failed controls from the original unsplit quadrature."""
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('nodes mass_error plus_risk mass_check interval_check'.split())
    for order in (12, 16, 24, 32, 48, 64):
        result = direct(414/953, 3, order, initial=True)
        risk, err = result['plus'], result['mass_error']
        out.writerow([order, f'{err:.3e}', f'{risk:.14f}', int(err < 1e-8),
                      int(1.83272804857 <= risk <= 1.83272819891)])


if __name__ == '__main__':
    if sys.argv[1:] == ['--initial']:
        diagnostic()
    else:
        run()
