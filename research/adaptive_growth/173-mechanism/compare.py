"""Bills, cancellation bounds and coverage of the strict separation argument."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from certificate import (Curves, PREV, certificate, forces, simple, segments,
                         tail_grid, MULT, S, ask, clue, EXTRA)
from bounds import ct, P, axes
from policies import CODE, lower
from audit import quadrature


def combined(no, buy):
    # Score can commit the table with orientation sign(p-1/2).
    # The reference skips the new clue. Upper-bound excess relative to
    # any Pair buyer by 0.000016 + 0.0015*(.5-s)_+ for p >= .5.
    lower_cost = np.minimum(buy.all, ask(buy.interp(buy.all), buy.r))
    cap = max((u-v-.0015*np.maximum(0., .5-x)).max()
              for x, u, v in segments(no, 1, lower_cost))
    assert cap < .000016
    # Full old evidence, including the clue, maximizes the expected hinge.
    def hinge(r, n=8192):
        lo, hi = np.minimum(r, 1-r), np.maximum(r, 1-r)
        d = 1.5*np.log(hi/lo)
        def angle(positive):
            g, size = tail_grid(n, positive)
            return size*np.mean(np.exp(-d[:, None]*g), axis=1)
        err = angle(False)-1/(3*n)
        return np.maximum(0., .5-r)+.5*(lo*angle(True)-hi*err)+1e-9
    w, a, b = clue(np.maximum(S, 1-S))
    wrong = w*hinge(a)+(1-w)*hinge(b)
    return dict(cap=cap, hinge=wrong.mean(), maximum=.000016+.0015*wrong.mean())


def control(c):
    # Ordinary nearest fits on the old task and no dependence on its code.
    def two(h):
        return np.minimum(2*h(S), ask(lambda p: 2*h(p)))
    old_lo, old_hi = two(c.interp(c.base))-2*EXTRA, two(c.upper(c.full))+2*EXTRA
    f = c.interp(c.all)
    lo = np.minimum(f(S), ask(f))-EXTRA
    hi = np.minimum(*[c.upper(t)(S) for t in c.pair])+EXTRA
    assert np.all(lo <= hi) and np.all(old_lo <= old_hi)
    # The lower bound is a relaxation. Only the feasible upper uses T+/-.
    return dict(common_optimum=[6.605+np.mean(old_lo+lo), 6.605+np.mean(old_hi+hi)],
                old_with_clue=[old_lo.mean()+4, old_hi.mean()+4],
                new_with_increment=[lo.mean()+2, hi.mean()+2])


def price(c, pair, data):
    # Independent readback of selected costs and posteriors.
    label, flag, grid, ask1, src, refine, orbit = data[:, :, :7].transpose(2, 0, 1)
    assert np.all(label == pair) and np.all(flag == c.buy)
    assert np.all(grid == np.arange(1, 100)[:, None]) and np.all(orbit == np.arange(12))
    assert np.all(ask1 == ask1[:, :1]) and np.all(refine == refine[:, :1])
    positive, negative, u, v, table = data[:, :, 9:].transpose(2, 0, 1)
    w = positive+negative
    assert np.max(abs(positive.sum(axis=1)-S)) < 1.e-12
    assert np.max(abs(w.sum(axis=1)-1)) < 1.e-12
    assert np.min(w) > 1e-6
    if not pair:
        assert np.all(table == table[:, :1])
    b, f = CODE.T
    old = (.5*(b*b+f*f)*w-(b+f)*u-(b-f)*v).sum(axis=1)
    s = positive/w
    r = np.where(table == 1, s, 1-s)
    # Reflect to T+. At p=.5 both orientations have the same cost.
    lo = (w*c.interp(c.base+4*c.sides[:, 8])(r)).sum(axis=1)-EXTRA
    hi = (w*c.upper(c.pair[1])(r)).sum(axis=1)+EXTRA
    assert np.all(lo <= hi) and set(np.unique(table)) == {0., 1.}
    fixed = 6.605+2*old+ask1[:, 0]*.02
    lower, upper = fixed+lo-EXTRA, fixed+hi+EXTRA
    q = np.flatnonzero(ask1[:, 0])+1
    assert list(q) == list(range(q[0], q[-1]+1))
    return (dict(old_visit=2+old.mean(), clue_window=[int(q[0]), int(q[-1])],
                 refinements=int(refine[:, 0].sum()), tables=2,
                 mixed_scores=int((np.ptp(table, axis=1) > 0).sum()),
                 new_with_increment=[2+lo.mean(), 2+hi.mean()],
                 program=[lower.mean(), upper.mean()]), upper, r.ravel(), w.ravel()/99)


def purchase(fn, tab, prior, weight):
    rows = np.zeros((len(prior), 4))
    for r, row in zip(prior, rows):
        fn(len(tab)-1, tab, r, row)
    box = (weight @ rows).reshape(2, 2)+np.array([-1., 1.])*2e-9
    assert abs(1-weight.sum()) < 1e-12
    est = quadrature(prior, weight, 10)
    assert np.all(box[:, 0] <= est) and np.all(est <= box[:, 1])
    return dict(mass=box[0].tolist(), fixed_saving=box[1].tolist(),
                check_mass_saving=est.tolist())


def main(folder):
    folder = Path(folder)
    lib = folder/'cells.so'
    fn = ct.CDLL(str(lib.resolve())).purchase
    fn.argtypes = [ct.c_int, P, ct.c_double, P]
    fn.restype = None
    tab = axes(8192)
    data = np.loadtxt(folder/'new.csv', delimiter=',', skiprows=1).reshape(2, 2, 99, 12, 14)
    curves = [Curves(PREV/'knots.txt', b) for b in (0, 1)]
    result = dict(combined=combined(*curves))
    print('combined', result['combined'], flush=True)
    with (folder/'scores.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('buy score force_positive force_negative score_upper pair_upper index_lower'.split())
        for c in curves:
            buy = c.buy
            d = dict(polygon=certificate(c), independent=control(c))
            if buy:
                d['independent']['purchase'] = purchase(fn, tab, np.maximum(S, 1-S), np.ones(99)/99)
            _, shared = lower(lib, c)
            bottom = 6.605+shared-4*EXTRA
            d['shared_relaxation'] = bottom
            high = []
            for pair, name in enumerate(('score', 'pair')):
                item, hi, r, w = price(c, pair, data[buy, pair])
                if buy:
                    item['purchase'] = purchase(fn, tab, r, w)
                high.append(hi)
                d[name] = item
            # In each score stratum the common table is weak in one
            # direction. Take the smaller of the two possible guarantees.
            pforce, nforce = (6.605+forces(c, p) for p in (S, 1-S))
            v = np.minimum(pforce, nforce)
            assert v[49] > 6.605+simple(c)+.0045
            gain = np.maximum(0., (v-high[1])/(1+MULT))
            d['score']['optimum'] = [bottom+gain.mean(), high[0].mean()]
            d['pair']['optimum'] = [bottom, min(h.mean() for h in high)]
            d['shared_gain_lower'] = gain.mean()
            d['support'] = (np.flatnonzero(gain)+1).tolist()
            d['central_lower'] = gain[49]
            result['buyer' if buy else 'no_purchase'] = d
            for i in range(99):
                writer.writerow([buy, i+1, *[format(row[i], '.16g')
                                             for row in (pforce, nforce, *high, gain)]])
            print('shared', buy, gain.mean(), d['support'], flush=True)
    (folder/'prices.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
