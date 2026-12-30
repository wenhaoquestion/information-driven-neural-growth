"""Folded Gaussian strip bounds for orthonormal sum and difference rounding."""
import csv
import importlib.util
from math import sqrt
import sys
import numpy as np
from inputs import verify, CONTROL

verify()
spec = importlib.util.spec_from_file_location('control_cells', CONTROL/'cells.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

HIGH = 1/sqrt(2)
LOW = HIGH/3
CUT = (HIGH+LOW)/2
GROUPS = ['ll', 'lh', 'hl', 'hh']
PAD = 1e-8


def change(name, axis):
    """Coefficients of the edit cost plus return MSE change in (1, U, V)."""
    pair = np.array([HIGH if s == 'h' else LOW for s in name])
    a = 1 if name[0] != name[1] else 1/3
    cost = a*a + .002 - pair @ pair
    pair[axis] -= a
    return np.r_[cost, 2*pair]


def region(st, lower, upper, code):
    """Inner and outer y-ranges at each x, plus tight bounds on signed changes."""
    l = lower[0]
    h = np.maximum(l, upper[1])
    a = np.minimum(h, lower[1])
    b = np.maximum(a, upper[0])
    inner = st.moments(a, b).sum(axis=1)
    outer = st.moments(l, h).sum(axis=1)
    # e0/e1 are impacts of choosing sum/difference. Also track the
    # signed margins of each conditional mean over the single threshold.
    coef = np.array([change(code, 0), change(code, 1),
                     [-2/3, 1, 0], [-2/3, 0, 1]])
    impact = np.repeat((coef @ inner[:3])[:, None], 2, axis=1)
    for lo, hi in ((l, a), (b, h)):
        mass = st.moments(lo, hi)[0]
        ul, uh, vl, vh = st.corners(lo, hi)
        for j, (t, z, w) in enumerate(coef):
            min_val = t+z*(ul if z >= 0 else uh)+w*(vl if w >= 0 else vh)
            max_val = t+z*(uh if z >= 0 else ul)+w*(vh if w >= 0 else vl)
            impact[j, 0] += np.minimum(min_val, 0) @ mass
            impact[j, 1] += np.maximum(max_val, 0) @ mass
    return np.vstack((np.column_stack((inner, outer)), impact))


def compute(grid, r):
    st = base.Strips(grid, r)
    x, a, b = st.x, st.a, st.b
    # High sum iff y is below ucut. High difference iff y is above vcut.
    t = HIGH  # 3 CUT / 2
    ucut = st.below(a*(x-t), b*t)
    vcut = st.below(a*t, b*(x-t))
    start, end = (st.start,)*2, (st.end,)*2
    boundaries = [(ucut, vcut), (np.maximum(ucut, vcut), end),
                  (start, np.minimum(ucut, vcut)), (vcut, ucut)]
    cells = [region(st, l, h, g) for (l, h), g in zip(boundaries, GROUPS)]
    # Expected |u|+|v| is independent of r. Each high magnitude adds a hinge.
    extra = st.hinge(ucut, 1, 0, CUT) + st.hinge(vcut, 0, 1, CUT, True)
    risk = (2+2*LOW**2-2*LOW*(2/3)*st.wide[1, -1]
            - 2*(HIGH-LOW)*extra[::-1])
    return np.vstack([risk, *cells])


def run():
    grid = base.axes(16384)
    fields = ['risk'] + [g+'_'+k for g in GROUPS for k in
                         ['p', 'u', 'v', 'q', 'e0', 'e1', 'm0', 'm1']]
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['r']+[f+'_'+d for f in fields for d in ('lo', 'hi')])
    for r in base.priors():
        bounds = compute(grid, r) + np.array([-PAD, PAD])
        assert np.all(bounds[:, 0] < bounds[:, 1])
        out.writerow([r, *(f'{z:.12f}' for z in bounds.ravel())])


if __name__ == '__main__':
    run()
