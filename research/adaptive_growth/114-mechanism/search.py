"""All two-message menus. Bound each first score before pooling."""
from ctypes import c_int, c_double, CDLL
import json
from itertools import combinations_with_replacement
from pathlib import Path
import sys
import numpy as np
from menu import OLD, FIRST, check, certify, risks, T, S, E

check()
sys.path.insert(0, str(OLD))
from cells import axes

N, M = 32768, 128
WIDTH = M//2+1
PRICE = .0011
# One sign. D lowers the larger magnitude, A raises the smaller one.
BOOK = [('D', i) for i in range(80)]+[('A', i) for i in range(80)]+[('B', 80)]
CONFIG = list(combinations_with_replacement(range(len(BOOK)), 2))
REF = (36, 80+20)
KEYS = sorted(risks())
P = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')


def grid(lib):
    func = lib.grid
    func.argtypes = [c_int, c_int, c_double]+[P]*6
    func.restype = c_int
    x, e, w, z = axes(N)
    tbl = (x, e, w.T.copy(), z.T.copy())
    low = np.zeros((len(KEYS), WIDTH**2))
    high = np.zeros((len(KEYS), WIDTH**2, 3))
    size = max(func(N, M, float(r), *tbl, lo, hi) for r, lo, hi in zip(KEYS, low, high))
    return low, high, size


def values(low, high):
    lines = np.array(certify()[0], dtype=float)
    d, a = np.indices((WIDTH, WIDTH)).reshape(2, -1)/M
    j, k = np.array(CONFIG).T
    n = len(KEYS)
    lower, upper = np.empty((2, len(j), n))
    coeff = np.array([[lo, beta*(g == 'D'), beta*(g == 'A')]
                      for g, t in BOOK for lo, hi, beta in (lines[t],)])
    hi = np.array([lines[t, 1] for g, t in BOOK])
    node = np.array([d*0+1, d, a])
    left = coeff@node
    coeff[:, 0] = hi
    right = coeff@node
    for b in range(0, len(j), 128):
        idx = slice(b, b+128)
        x, y = j[idx], k[idx]
        lower[idx] = np.minimum(left[x], left[y])@low.T
        which = np.where(right[x] <= right[y], x[:, None], y[:, None])
        upper[idx] = coeff[which].reshape(len(x), -1)@high.reshape(n, -1).T
    return lower, upper


def first():
    # Return excess over common free continuation h(0), excluding mixed cells.
    vals = risks()
    lo, hi, count = np.zeros((3, 99, 6))
    weights = np.zeros((99, 6, len(KEYS)))
    for i, row in enumerate(FIRST):
        for j, arms in enumerate(row):
            for w, r, pair in arms:
                if pair:
                    weights[i, j, KEYS.index(r)] += float(w)
                    count[i, j] += float(w)
                for side, out in enumerate((lo, hi)):
                    out[i, j] += float(w*(2*vals[r][side][pair]+(E if pair else S)))
            if len(arms) == 2:
                lo[i, j] += float(T)
                hi[i, j] += float(T)
    return lo, hi, count, weights


def screen(lower, upper):
    lo, hi, count, W = first()
    # A zero-sum transfer between reflected problems, independent of the menu.
    v = (lower[CONFIG.index(REF)]+upper[CONFIG.index(REF)])/2
    shift = W@(v[::-1]-v)/2
    delta = (count-1)*PRICE
    ref = np.where((np.arange(1, 100)>=19) & (np.arange(1, 100)<=81), 2, 0)
    ix = (np.arange(99), ref)
    thresh = ((hi/2+shift)[ix]+(W@upper[CONFIG.index(REF)])[ix]).mean()
    lower, upper = lower@W.reshape(-1, len(v)).T, upper@W.reshape(-1, len(v)).T
    l = lower.reshape(-1, 99, 6)+(lo+delta)/2+shift
    u = upper.reshape(-1, 99, 6)+(hi+delta)/2+shift
    best = l.min(axis=2).mean(axis=1)-thresh
    keep = np.where(best<=0)[0]
    result = dict(reference_upper=round(thresh, 12), minimum_gap={}, retained=[])
    for a, b in ('DD', 'DA', 'AA', 'DB', 'AB', 'BB'):
        selected = [t for t, (i, j) in enumerate(CONFIG) if BOOK[i][0]+BOOK[j][0] == a+b]
        result['minimum_gap'][a+b] = round(float(best[selected].min()), 12)
    # Test both ends of [0, PRICE]. Same count adjustment cancels for first pairs.
    dif = l[keep]-u[keep][:, ix[0], ix[1], None]
    dif[:, ix[0], ix[1]] = 1
    assert dif.min() > .00006
    result['first_margin'] = round(float(dif.min()), 12)
    for t in keep:
        i, j = CONFIG[t]
        assert 0 <= i < 80 <= j < 160
        result['retained'].append([i, j-80])
    assert CONFIG.index(REF) in keep
    return result


if __name__ == '__main__':
    lib = CDLL(str(Path(sys.argv[1]).resolve()))
    lo, hi, size = grid(lib)
    assert size < 3000000
    lower, upper = values(lo, hi)
    assert np.all(lower <= upper+1e-10)
    result = screen(lower-2e-7, upper+2e-7)
    result.update(max_tiles=size, tested=len(CONFIG), limit=PRICE)
    print(json.dumps(result, indent=2).replace('[\n      ', '[').replace(',\n      ', ', ').replace('\n    ]', ']'))
