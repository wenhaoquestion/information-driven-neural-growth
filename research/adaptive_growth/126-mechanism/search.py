"""Screen all ordered menus, relaxing the opposite sign's response."""
from ctypes import c_int, c_double, CDLL
from pathlib import Path
import sys
import json
import numpy as np

from inputs import KEYS, LINES, FIRST, risks, E, S, T, ranges
from cells import axes

M, N = 128, 16384
LEAD = 48
POINTER = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
BOOK = [s+str(i) for s in ('D', 'A') for i in range(80)]+['B']
LOW, HIGH, RATE = np.array(LINES, dtype=float).T


def grid(lib):
    run = lib.cover
    run.argtypes = [c_int, c_int]+3*[c_double]+5*[POINTER]
    run.restype = c_int
    x, e, w, z = axes(N)
    tables = x, e, w.T.copy(), z.T.copy()
    weights = np.zeros((len(KEYS), 1+(M//2+8)**2))
    size = max(run(N, M, float(r), HIGH[LEAD], RATE[LEAD], *tables, out)
               for r, out in zip(KEYS, weights))
    assert size < 3000000
    return weights[:, 0]+3e-7, weights[:, 1:].T, size


def first():
    values = risks()
    lo, hi = np.zeros((2, 99, 6))
    W = np.zeros((99, 6, len(KEYS)))
    for i, row in enumerate(FIRST):
        for j, arms in enumerate(row):
            for w, r, pair in arms:
                if pair:
                    W[i, j, KEYS.index(r)] += float(w)
                for side, out in enumerate((lo, hi)):
                    out[i, j] += float(w*(2*values[r][side][pair]+(E if pair else S)))
            if len(arms) == 2:
                lo[i, j] += float(T)
                hi[i, j] += float(T)
    return lo, hi, W


def screen(weights, upper, keep):
    d, a = np.indices((M//2+8,)*2).reshape(2, -1)/M
    # Evaluating the affine extensions even outside the mixed region
    # is essential to concavity of the lower bound.
    native = np.vstack([LOW[:80, None]+RATE[:80, None]*z for z in (d, a)]
                       +[np.full_like(d, LOW[-1])])
    beta = np.r_[RATE[:80], RATE[:80], 0]
    cross = native+(2-beta[:, None])*(4/9-a)
    relaxed = np.minimum.reduce([2*d, 2*a, np.min(cross[keep], axis=0)])
    lower = np.minimum(native[keep], relaxed)@weights-3e-7
    lo, hi, W = first()
    target = hi+W@(upper+upper[::-1])
    choice = target.argmin(axis=1)
    threshold = target.min(axis=1).mean()
    print(ranges(choice), threshold, file=sys.stderr)
    x = (lower@W.reshape(-1, len(KEYS)).T).reshape(len(keep), 99, 6)
    y = (lower[:, ::-1]@W.reshape(-1, len(KEYS)).T).reshape(len(keep), 99, 6)
    gaps = np.zeros((len(keep), len(keep)))
    for i, cost in enumerate(x):
        gaps[i] = (cost+y+lo).min(axis=2).mean(axis=1)-threshold
    assert np.max(abs(gaps-gaps.T)) < 1e-11
    best = gaps.min(axis=1)
    possible = [k for k, gap in zip(keep, best) if gap <= 1e-9]
    return possible, dict(upper=round(float(threshold), 12), first=ranges(choice),
                          lower_gaps={BOOK[k]: round(float(g), 12) for k, g in zip(keep, best)})


def run(lib):
    upper, weights, size = grid(lib)
    keep = list(range(len(BOOK)))
    log = []
    while True:
        nxt, step = screen(weights, upper, keep)
        log.append(step)
        print('retained', len(nxt), [BOOK[k] for k in nxt], file=sys.stderr)
        assert LEAD in nxt
        if nxt == keep:
            break
        keep = nxt
    return dict(size=size, rounds=log, retained=keep)


if __name__ == '__main__':
    print(json.dumps(run(CDLL(str(Path(sys.argv[1]).resolve()))), indent=2))
