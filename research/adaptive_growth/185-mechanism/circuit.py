"""Executable 6 x 4 messages and shared-sign feasible policies."""
import csv
import sys
from pathlib import Path
from itertools import product
import numpy as np
from bound import C, CODE, Planner, bins
from certify import PAD
from policies import PLUS

LEVEL = (-5, -3, -1, 1, 3, 5)  # integer fifths
TABLE = {s: tuple((a, b) for a, b in product(LEVEL, repeat=2)
                  if max(abs(a), abs(b)) < 5 or min(abs(a), abs(b)) == 5 or
                  (min(abs(a), abs(b)) == 3 and s*a*b > 0)) for s in (-1, 1)}


def decode(first, second, third, bits):
    """All three slot inputs and both outputs in integer fifths."""
    assert first in LEVEL and second in LEVEL and third in LEVEL and bits in range(4)
    return TABLE[1 if first*second > 0 else -1][4*LEVEL.index(third)+bits]


def message(first, second, m, n):
    """Posterior means m,n in real units. Works also on rational inputs."""
    a = min(LEVEL, key=lambda x: (abs(x-5*m), abs(x), -x))
    b = min(LEVEL, key=lambda x: (abs(x-5*n), abs(x), -x))
    def key(k):
        u, v = decode(first, second, LEVEL[k//4], k % 4)
        return u*u+v*v-10*(m*u+n*v), (a, b) != (u, v), u, v, k
    j = min(range(24), key=key)
    return LEVEL[j//4], j % 4


class Both(Planner):
    def best(self, priors):
        positive, query = super().best(priors)
        negative, other = super().best(1-priors)
        negative = negative[:, ::-1]
        diff = positive-negative
        change = (diff[:, 0]*priors+diff[:, 1]*(1-priors)) > 0
        return np.where(change[:, None], negative, positive), np.where(change, other, query)


def upper(root, size=2048):
    fixed = Planner(root/'cells.so', C.pair[1])
    either = Both(root/'cells.so', C.pair[1])
    with (root/'program.csv').open('w') as stream:
        wr = csv.writer(stream, lineterminator='\n')
        wr.writerow('class p clue orbit ref_pos ref_neg P Q U V table'.split())
        for label in ('Score', 'Sign', 'Pair'):
            planner = either if label == 'Pair' else fixed
            for i in range(50, 100):
                def step(n, ask, runs, rule=None):
                    return planner.evaluate(bins(n), i/100, ask, True, label == 'Sign', runs, rule)
                start = min([step(256, a, 12) for a in (0, 1)], key=lambda x: x[0])
                t = step(size, start[3], 1, start[6])
                assert not t[9].any()
                # Reflect the T+ policy itself, including its central partition.
                pos, neg = (C.upper(C.pair[1])(r) for r in (t[8], 1-t[8]))
                table = {'Score': np.ones(12, bool), 'Sign': PLUS,
                         'Pair': pos <= neg}[label]
                w = t[7][:, :2].sum(axis=1)
                assert abs(w @ np.where(table, pos, neg)-PAD-t[2]) < 1.e-12
                for k in range(12):
                    wr.writerow([label, i, t[3], k, *t[6][k, 2:], *t[7][k], 2*int(table[k])-1])
            print(label, 'complete', flush=True)


if __name__ == '__main__':
    upper(Path(sys.argv[1]))
