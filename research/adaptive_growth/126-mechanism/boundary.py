"""Close the sign-switching bound using the six remaining lines."""
from ctypes import c_int, c_double, CDLL
from pathlib import Path
import json
import sys
import numpy as np

from inputs import HERE, KEYS, ranges, LINES, F
from search import first, LEAD, POINTER
from refine import Engine


def solve(lib, n):
    raw = json.loads((HERE/'refine.json').read_text())
    cand = [int(i) for i, g in raw['stages'][-1]['gaps'].items() if g <= 1e-9]
    assert cand == list(range(46, 52))
    low, high, W = first()
    eng = Engine(lib)
    base, _ = eng.evaluate(0, 16384)
    lo = low+W@(base[:, 0]-3e-7)
    hi = high+W@(base[:, 1]+3e-7)
    ix = np.arange(99), hi.argmin(axis=1)
    assert ranges(ix[1]) == raw['reference']
    margin = lo-hi[ix][:, None]
    margin[ix] = 10
    first_margin = float(margin.min())
    assert first_margin > 0
    margin[ix] = 0
    diffs = {}
    size = 0
    for i in cand:
        if i == LEAD:
            diffs[i] = np.zeros(len(KEYS))
        else:
            x, num = eng.evaluate(1, n, i)
            diffs[i] = x[:, 0]-1e-8
            size = max(size, num)
    print('native', [(i, float((W[ix]@x).mean())) for i, x in diffs.items()], file=sys.stderr)
    lib.wedge.argtypes = [c_int, c_double]+[POINTER]*5+[c_double]*3
    lib.wedge.restype = c_int
    upper = {}
    hist = {}
    for rate in (24, 64, 128):
        for sign in (1, -1):
            data = np.zeros((len(KEYS), 1))
            cut = -.090 if sign > 0 else .102
            num = max(lib.wedge(n, float(r), *eng.grids[n], out, cut, sign, rate)
                      for out, r in zip(data, KEYS))
            size = max(size, num)
            upper[sign, rate] = data[:, 0]+1e-7
            hist[f'{sign},{rate}'] = round(float((W[ix]@upper[sign, rate]).mean()), 12)
    print('upper',hist,file=sys.stderr)
    gaps = []
    for i in cand:
        for j in cand:
            if j < i:
                continue
            change = diffs[i]+diffs[j][::-1]
            if i != j:
                li, hi, bi = LINES[i]
                lj, hj, bj = LINES[j]
                slope = bi-bj
                assert slope > 0
                assert (lj-hi)/slope >= F('.09') and (hj-li)/slope <= F('.102')
                rate = max(z for z in (24, 64, 128) if z*slope <= 2-bi)
                change -= float(slope)*(upper[1, rate]+upper[-1, rate][::-1])
            gap = float(np.min(margin+W@change, axis=1).mean())
            gaps.append([i, j, round(gap, 12)])
    assert size < 1200000
    assert min(x for i, j, x in gaps if (i, j) != (LEAD, LEAD)) > 1e-7
    return dict(n=n, max_tiles=size, reference_margin=round(first_margin, 12),
                bounds=hist, lower_gaps=gaps)


if __name__ == '__main__':
    print(json.dumps(solve(CDLL(str(Path(sys.argv[1]).resolve())), 32768), indent=2))
