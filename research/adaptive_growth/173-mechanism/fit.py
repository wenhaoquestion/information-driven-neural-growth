"""Build score-dependent competitors. Inputs include the recreated #169 ledger."""
import csv
import sys
from hashlib import sha256
from pathlib import Path
import numpy as np
from certificate import Curves, PREV, S, PAD, EXTRA
from policies import Planner, bins, CODE

LEDGER = '984d6210bd17f7bfa0b969d5d1aad5473869f25edf7eb5ace51ec2fc8ef4b616'
MIRROR = [CODE.tolist().index([z, -t]) for z, t in CODE]


def candidates(ledger, i):
    """All old programs for shared signs and their score reflections."""
    for source in range(4, 8):
        for mirror in (0, 1):
            a = ledger[source, 98-i if mirror else i]
            fee = int(a[0, 4])
            lines, moments = a[:, 6:8], a[:, 8:12]
            if mirror:
                lines = lines[MIRROR, ::-1]
                moments = moments[MIRROR][:, [1, 0, 3, 2]]
            yield fee, lines, moments


def choose(planners, moments, ask, pair):
    """Fit each reference and allow the second encoder to optimize its clue."""
    pos, neg, u, v = moments.T
    w = pos+neg
    assert abs(w.sum()-1) < 1e-11 and w.min() > 0
    s = pos/w
    lines, queries = map(np.array, zip(*(plan.best(s) for plan in planners)))
    values = s*lines[:, :, 0]+(1-s)*lines[:, :, 1]
    if pair:
        which = values.argmin(axis=0)
    else:
        which = np.full(12, np.argmin(values @ w))
    k = (which, np.arange(12))
    value = w @ values[k]
    z, t = CODE.T
    old = w @ (.5*(z*z+t*t))-u @ (z+t)-v @ (z-t)
    return 2*old+.02*ask+value, lines[k], which, queries[k], old


def optimize(lib, folder):
    folder = Path(folder)
    original = folder/'ledger.csv'
    assert sha256(original.read_bytes()).hexdigest() == LEDGER
    # Old release orders cases by purchase, sign law, decoder class.
    raw = np.loadtxt(original, delimiter=',', skiprows=1).reshape(8, 99, 12, 13)
    ledger = raw[[0, 1, 4, 5, 2, 3, 6, 7]]
    assert np.all(ledger[4:, :, :, 0] == 1)
    fine = bins(1024)
    with (folder/'new.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('pair buy score clue source refined orbit dplus dminus P Q U V table'.split())
        for buy in (0, 1):
            c = Curves(PREV/'knots.txt', buy)
            plans = [Planner(lib, t) for t in c.pair]
            for pair in (0, 1):
                refined = 0
                for i, p in enumerate(S):
                    options = []
                    for j, (ask, lines, moments) in enumerate(candidates(ledger, i)):
                        assert abs(moments[:, 0].sum()-p) < 1e-12
                        fit = choose(plans, moments, ask, pair)
                        options.append((fit, j, ask, 0, lines, moments))
                    best = min(options, key=lambda v: v[0][0])
                    fit, source, ask, _, _, _ = best
                    # One additional assignment on the same observation grid.
                    price = fit[1]
                    new = np.zeros((12, 4))
                    plans[0].f(len(fine), fine, p, ask, np.c_[CODE, price], new)
                    fit = choose(plans, new, ask, pair)
                    if fit[0] < best[0][0]:
                        best = (fit, source, ask, 1, price, new)
                        refined += 1
                    fit, source, ask, flag, lines, moments = best
                    assert not fit[3].any()
                    for t in range(12):
                        writer.writerow([pair, buy, i+1, ask, source, flag, t,
                                         *[format(q, '.17g') for q in (*lines[t], *moments[t])],
                                         fit[2][t]])
                print('pair, buy, refined', pair, buy, refined, flush=True)


if __name__ == '__main__':
    optimize(*sys.argv[1:])
