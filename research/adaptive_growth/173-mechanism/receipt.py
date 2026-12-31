"""Reconcile the per-score bounds, selectors and the two policy ledgers."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from certificate import PREV, Curves, MULT, certificate, simple, forces
from fit import LEDGER

NEW = 'c6eb73afb16f985c3198855caf53f600f6d39df70ffb72bbe3749a5788797946'


def check(folder=None):
    assert __debug__, 'Use assertions'
    scores = np.loadtxt('scores.csv', delimiter=',', skiprows=1).reshape(2, 99, 7)
    prices = json.loads(Path('prices.json').read_text())
    independent = json.loads(Path('independent.json').read_text())
    for flag, key in enumerate(('no_purchase', 'buyer')):
        c = Curves(PREV/'knots.txt', flag)
        certificate(c)
        d = prices[key]
        buy, p, a, b, score, pair, delta = scores[flag].T
        assert np.array_equal(p, np.arange(1, 100)) and np.all(buy == flag)
        recompute = np.maximum(0, (np.minimum(a, b)-pair)/(1+MULT))
        assert max(abs(recompute-delta)) < 1e-14
        assert abs(d['shared_gain_lower']-delta.mean()) < 1e-14
        assert d['support'] == p[delta > 0].tolist() == list(range(38, 63))
        assert delta.mean() > .00000148
        assert min(a[49], b[49])-6.605-simple(c) > .0045
        assert abs(a[49]-6.605-forces(c, np.array(.5))) < 1e-12
        for kind, val in [('score', score), ('pair', pair)]:
            assert abs(d[kind]['program'][1]-val.mean()) < 1e-12
            lo, hi = d[kind]['optimum']
            assert 0 < hi-lo < .00426
        assert d['score']['optimum'][0] < d['pair']['optimum'][1]
    assert prices['combined']['maximum'] < .000082
    assert independent['guaranteed'] > .00000220 and independent['maximum'] < .00000269
    print('198 score rows pass. Shared gain above 1.48 millionths in each regime.')
    if folder:
        path = Path(folder)
        for name, expected in [('ledger.csv', LEDGER), ('new.csv', NEW)]:
            assert sha256((path/name).read_bytes()).hexdigest() == expected
        data = np.loadtxt(path/'new.csv', delimiter=',', skiprows=1)
        for case in np.split(data, 4):
            p, pos, neg, table = case[:, [2, 9, 10, 13]].T
            assert set(table) == {0, 1}
            if case[0, 0]:
                assert np.all(table == (pos > neg))
                assert np.all(np.ptp(table.reshape(99, 12), axis=1) == 1)
            else:
                assert np.all(table[p != 50] == (p[p != 50] > 50))
                assert np.all(np.ptp(table.reshape(99, 12), axis=1) == 0)
        print('Both policy digests and all 4,752 new selector rows pass.')


if __name__ == '__main__':
    check(*sys.argv[1:])
