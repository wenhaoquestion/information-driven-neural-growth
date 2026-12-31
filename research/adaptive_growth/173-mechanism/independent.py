"""Additional cancellation when new and old signs are independent at fixed p."""
from itertools import combinations_with_replacement
from pathlib import Path
import sys
import json
import numpy as np
from certificate import PREV, Curves, S, EXTRA, ask
from bounds import ct, P, axes


def certify(c):
    # Sorted masks suffice by exchange and joint negation. First replace
    # (0,9) by (1,8), which cannot hurt even with the purchase cap.
    mixed = [t for t in combinations_with_replacement(range(16), 4)
             if sum(x.bit_count() for x in t) == 4 and not (0 in t and 9 in t)
             and not set(t) <= {1, 8}]
    assert len(mixed) == 112
    p = np.arange(50, 100)/100
    i = np.searchsorted(c.r, p-1e-10)
    assert max(abs(c.r[i]-p)) < 1e-14
    u = c.upper(c.pair[1])(p)+EXTRA
    a = ask(c.interp(c.all), p)
    d = c.base[i]+c.sides[i][:, mixed].sum(axis=2).min(axis=1)
    # Within the two remaining singleton masks, compare pure tables
    # and use linearity over the four sides. At .5 they tie exactly.
    floor = np.minimum.reduce([c.missing[i], a, d])
    floor[1:] = np.minimum(floor[1:], (c.base[i]+4*c.sides[i, 1])[1:])
    delta = floor-EXTRA-u
    assert np.array_equal(p[delta > 0], np.arange(50, 94)/100)
    return delta[:44].min(), delta[44:].max()


def savings(lib):
    no, buy = [Curves(PREV/'knots.txt', j) for j in [0, 1]]
    gaps = [certify(v) for v in (no, buy)]
    f = ct.CDLL(str(Path(lib).resolve())).purchase
    f.argtypes = [ct.c_int, P, ct.c_double, P]
    f.restype = None
    n = 16384
    grid = axes(n)
    p = np.maximum(S, 1-S)
    keep = p < .935
    rows = np.zeros((keep.sum(), 4))
    for r, row in zip(p[keep], rows):
        f(n, grid, r, row)
    lo, hi = (rows[:, 2:]+np.array([-1., 1.])*2e-9).sum(axis=0)
    # Scores where the optimal mask is open contribute at least zero.
    tail = p[~keep]
    b = buy.interp(buy.all)
    other = no.upper(no.pair[1])(tail)-np.minimum(b(tail), ask(b, tail))+2*EXTRA
    assert np.min(other) > 0 and len(tail) == 12
    return dict(core_scores=int(keep.sum()), exclusion_margins=gaps,
                guaranteed=lo/99, maximum=(hi+other.sum())/99)


if __name__ == '__main__':
    print(json.dumps(savings(sys.argv[1]), indent=2))
