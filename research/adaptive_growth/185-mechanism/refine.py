"""Repeat the active Sign lower comparison with a finer boundary mesh."""
import csv
import sys
from pathlib import Path
import numpy as np
from bound import dual, CODE, Planner, bins, C
from sweep import MARGIN


def run(root):
    plan = Planner(root/'cells.so', C.pair[1])
    with (root/'refine.csv').open('w') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(['p', 'ask', 'coarse', 'fine', 'leaves', 'price']+list(range(12)))
        for i in range(50, 100):
            for a in (0, 1):
                if a != (i <= 85) and not 83 <= i <= 87:
                    continue
                t = plan.evaluate(bins(256), i/100, a, True, True, 12)
                ref = np.ascontiguousarray(t[6][:, 2:])
                v, pay, m = dual(root/'price.so', i/100, a, ref, t[8], 8192, 512,
                                 lambda k: [int(CODE[k, 1] < 0)])
                price = v[0]-6.605-.02*a+pay.sum()
                wr.writerow([i, a, 512, 8192, m, price, *pay[:, 0]])
            if i % 10 == 0:
                print(i, flush=True)


def tighten(root):
    x = np.loadtxt(root/'dual.csv', delimiter=',', skiprows=1).reshape(50, 2, 66)
    y = np.loadtxt(root/'refine.csv', delimiter=',', skiprows=1)
    assert y.shape == (55, 18)
    orig = 6.605+.02*x[:, :, 1]+x[:, :, 5]-MARGIN
    orig -= np.where(CODE[:, 1] > 0, x[:, :, 6:18], x[:, :, 18:30]).sum(axis=2)
    cost = orig.copy()
    for r in y:
        i, j = int(r[0])-50, int(r[1])
        assert (r[:2] == x[i, j, :2]).all() and tuple(r[2:4]) == (512, 8192)
        cost[i, j] = max(orig[i, j], 6.605+.02*j+r[5]-MARGIN-r[6:].sum())
    return np.r_[1, 2*np.ones(49)]@cost.min(axis=1)/99, int(y[:, 4].max())


if __name__ == '__main__':
    root = Path(sys.argv[1])
    run(root)
    print(tighten(root))
