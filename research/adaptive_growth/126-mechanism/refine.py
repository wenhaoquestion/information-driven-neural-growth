"""Certify the winner without requiring sign preservation or shared first choices."""
from ctypes import CDLL, c_int, c_double
from pathlib import Path
import sys
import json
import numpy as np
from inputs import HERE, KEYS, ranges
from search import LEAD, HIGH, LOW, RATE, POINTER, axes, first


class Engine:
    def __init__(self, lib):
        self.run = lib.refine
        self.run.argtypes = [c_int, c_int, c_double]+[POINTER]*5+[c_double]*4
        self.run.restype = c_int
        self.grids = {}

    def evaluate(self, mode, n, line=LEAD):
        if n not in self.grids:
            x, e, w, z = axes(n)
            self.grids[n] = x, e, w.T.copy(), z.T.copy()
        result = np.zeros((len(KEYS), (2, 1, 201*115+1)[mode]))
        coeff = [(LOW[LEAD]+HIGH[LEAD])/2 if mode == 0 else HIGH[LEAD],
                 RATE[LEAD], LOW[line], RATE[line]]
        size = max(self.run(mode, n, float(r), *self.grids[n], out, *coeff)
                   for r, out in zip(KEYS, result))
        return result, size


def compare(eng):
    lo, hi, weights = first()
    base, nbase = eng.evaluate(0, 16384)
    assert nbase < 1000000
    # Reference intercept uncertainty applies only to the two mixed groups.
    assert HIGH[LEAD]-LOW[LEAD] < 5e-7
    low = lo+weights@(base[:, 0]-3e-7)
    high = hi+weights@(base[:, 1]+3e-7)
    ix = np.arange(99), high.argmin(axis=1)
    margin = low-high[ix][:, None]
    margin[ix] = 0.
    assert (margin >= 0).all()
    print('reference', ranges(ix[1]), low[ix].mean(), high[ix].mean(), file=sys.stderr)
    result = dict(reference=ranges(ix[1]), base_tiles=nbase,
                  reference_before_common=[round(x, 11) for x in (low[ix].mean(), high[ix].mean())],
                  stages=[])
    hist, nhist = eng.evaluate(2, 8192)
    result['cross_tiles'] = nhist
    assert nhist < 1500000
    # Over the LOWER-LEFT lattice anchor use two bins of d and s >= y.
    d, y = np.indices((201, 115)).reshape(2, -1)
    u, v, y = d/64, (d+2)/64, y/256
    worst = hist[:, -1]
    assert worst.max() < 1e-7
    hist = hist[:, :-1].T.copy()
    keep = json.loads((HERE/'screen.json').read_text())['retained']
    assert keep == list(range(24, 76))
    for n in (1024, 4096, 16384, 32768):
        signed = []
        size = 0
        for line in keep:
            if line != LEAD:
                raw, count = eng.evaluate(1, n, line)
                signed.append(raw[:, 0]-1e-8)
                size = max(size, count)
            else:
                signed.append(np.zeros(len(KEYS)))
        assert size < 1000000
        # One fixed opposite menu for all histories reaching that code.
        # The gain of flipping signs is at most the positive part of the
        # difference between the two mixed lines less the unavoidable loss.
        cross = []
        for i in keep:
            slope = RATE[i]-RATE[keep, None]
            diff = HIGH[i]-LOW[keep, None]
            gain = np.maximum(0., diff+np.maximum(slope*u, slope*v)-(2-RATE[keep, None])*y)
            cross.append(gain@hist+worst+1e-8)
        cross = np.array(cross)
        idx = np.arange(len(keep))
        cross[idx, idx] = 0  # identical lines cannot exploit a sign reversal
        delta = np.array(signed)[:, None, :]-cross
        change = delta+delta.transpose(1, 0, 2)[:, :, ::-1]
        # Against the reference, changes of first actions pay at least margin.
        total = change@weights.reshape(-1,len(KEYS)).T
        gaps = (total.reshape(len(keep),len(keep),99,6)+margin).min(axis=3).mean(axis=2)
        assert np.max(abs(gaps-gaps.T)) < 1e-10
        best = gaps.min(axis=1)
        other = np.where(np.arange(len(keep)) != keep.index(LEAD))[0]
        print('other min', gaps[other].min(), file=sys.stderr)
        nxt = [i for i, z in zip(keep, best) if z <= 1e-9]
        result['stages'].append(dict(n=n, tiles=size, gaps=dict(zip(keep, best.round(12).tolist()))))
        print(n, size, len(keep), min(best), 'remain', nxt, file=sys.stderr)
        keep = nxt
        if keep == [LEAD]:
            break
    return result


if __name__ == '__main__':
    print(json.dumps(compare(Engine(CDLL(str(Path(sys.argv[1]).resolve())))), indent=2))
