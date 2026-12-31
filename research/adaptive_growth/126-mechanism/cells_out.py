"""Enclose five serving regions, before and after the redesign, by strips."""
from inputs import FIRST, LINES, CUTS, F
from cells import axes
from collections import defaultdict
import json
import numpy as np

K = 2/3
LABEL = ['low', 'lowered', 'mixed', 'raised', 'high']
FIELDS = ['p', 'u', 'v', 'q', 'd', 'a']
N = 65536


def mixture():
    prob = defaultdict(F)
    for i, row in enumerate(FIRST, 1):
        for w, r, pair in row[2 if 19 <= i <= 81 else 0]:
            assert pair
            prob[r] += w/99
    assert sum(prob.values()) == 1 and all(prob[1-r] == w for r, w in prob.items())
    return prob


def solve(r, axes_table):
    x, exp, wide, narrow = axes_table
    ax, by = float(r)*exp, float(1-r)*exp
    dy = np.diff(wide)
    thin = np.diff(narrow[0])

    def cut(c, lo, hi):
        # U+cV > 2L/3. Inner and outer x-grid cuts for L in [lo,hi].
        a, b = float(lo)-5e-13, float(hi)+5e-13
        assert 0 <= float(lo) <= float(hi) < 1.5
        low = a-np.maximum(c*x[:-1], c*x[1:])
        high = b-np.minimum(c*x[:-1], c*x[1:])
        small = low*np.where(low < 0, by[1:], by[:-1])
        large = high*np.where(high < 0, by[:-1], by[1:])
        return np.array([np.maximum(0, np.searchsorted(ax*(x-a), small)-1),
                         np.minimum(N, np.searchsorted(ax*(x-b), large))])

    def rectangle(l, h):
        p, mu, m2 = float(r)*(wide[:, h]-wide[:, l])*thin
        pn, mv, n2 = float(1-r)*(narrow[0, h]-narrow[0, l])*dy
        p += pn
        return np.array([p, K*mu, K*mv, p/3+K*K*(m2+n2)])

    def integrate(left, right):
        l, h = left[0], np.maximum(left[0], right[1])
        a = np.minimum(h, left[1])
        b = np.maximum(a, right[0])
        core = np.sum(rectangle(a, b), axis=1)
        outer = np.sum(rectangle(l, h), axis=1)
        p, u, v, q = core
        # Signed damage terms are used only on regions of the original
        # mixed cell. Include zero as a possibility over uncertain strips.
        extra = np.repeat([[K*(u+v-K*p)], [K*(K*p-u+v)]], 2, axis=1)
        for ll, hh in ((l, a), (b, h)):
            mass = rectangle(ll, hh)[0]
            u0 = K*x[ll]*ax[ll]/(ax[ll]+by[1:])
            u1 = K*x[hh]*ax[hh]/(ax[hh]+by[:-1])
            v0 = K*x[:-1]*by[:-1]/(ax[hh]+by[:-1])
            v1 = K*x[1:]*by[1:]/(ax[ll]+by[1:])
            extra[:, 0] += np.minimum(0, [u0+v0-K, K-u1+v0])@(K*mass)
            extra[:, 1] += np.maximum(0, [u1+v1-K, K-u0+v1])@(K*mass)
        return np.vstack((np.column_stack((core, outer)), extra))

    low, high, beta = LINES[48]
    sign, old_low, old_high = cut(-1., 0, 0), cut(1., 1, 1), cut(-1., 1, 1)
    side = cut(0., 1, 1)
    new_low = cut(1., 1+F(9, 4)*low/(2-beta), 1+F(9, 4)*high/(2-beta))
    new_high = cut(float((beta-2)/(beta+2)), 1-F(9, 4)*high/(2+beta), 1-F(9, 4)*low/(2+beta))
    left = np.maximum(sign, old_low)
    return np.array([integrate(sign, old_low),
                     integrate(left, np.minimum(side, new_low)),
                     integrate(np.maximum(sign, new_low), new_high),
                     integrate(np.maximum(sign, np.maximum(side, new_high)), old_high),
                     integrate(old_high, sign*0+N)])


def run():
    table = axes(N)
    # Both relative signs together under the reflected mixture.
    vals = sum(2*float(w)*solve(r, table) for r, w in mixture().items())
    vals += np.array([-5e-8, 5e-8])
    assert np.all(vals[:, :, 0] < vals[:, :, 1])
    ml, mh = vals[:, 0].sum(axis=0)
    assert ml <= 1 <= mh
    mixed = vals[2]
    d, a = (mixed[i]/mixed[0, ::-1] for i in (4, 5))
    assert float(CUTS[48][1]) < d[0] < d[1] < min(a[0], float(CUTS[49][0]))
    return {key: dict(zip(FIELDS, row.round(12).tolist())) for key, row in zip(LABEL, vals)}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
