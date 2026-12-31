"""Explore whether finer continuation bounds can resolve the overlap."""
import csv
from linked import Path, sys, C, COST, np, ct, P, axes
from floor import dual
from certify import ask
from sweep import read

PAD = 1.e-7
GRID = np.arange(1001)/1000


def pure(root, n=8192):
    f = ct.CDLL(str((root/'envelope.so').resolve())).pure
    f.argtypes = [ct.c_int, P, ct.c_double, P]
    f.restype = ct.c_long
    result = np.zeros((999, 4))
    for j, t in enumerate(GRID[1:-1]):
        row = result[j]
        row[0] = t
        row[3] = f(n, axes(n), t, row[1:3])
        if j % 200 == 0:
            print('signed knot', j+1, flush=True)
    np.savetxt(root/'signed.csv', result, fmt='%.17g', delimiter=',',
               header='prior,lower,upper,splits', comments='')


def curves(root):
    y = np.loadtxt(root/'signed.csv', delimiter=',', skiprows=1)
    assert np.array_equal(GRID[1:-1], y[:, 0])
    assert (y[:, 1] <= y[:, 2]).all()
    print('largest pure width', np.ptp(y[:, 1:3], axis=1).max())
    out = np.stack([C.interp(row)(GRID) for row in COST])
    clue = ask(C.interp(C.all), GRID[1:-1])
    for i, low in enumerate([y[:, 1], y[::-1, 1]]):
        out[i, 1:-1] = np.maximum(out[i, 1:-1], np.minimum(clue, low-PAD))
    # Missing cores and the pure menu mixture cover every table.
    out[4] = np.maximum(out[4], out[:4].min(axis=0))
    return out


def dense(t, family):
    j = round(1000*t)
    span = np.array([0, 1, 2, 4, 7, 11, 17, 25, 36, 55, 90, 150, 240, 370, 550, 1000])
    use = np.unique(np.r_[j-span, j+span].clip(0, 1000))
    g = GRID[use]
    v = family[use]
    slope = np.diff(v)/np.diff(g)
    intercept = v[:-1]-slope*g[:-1]
    return np.c_[intercept+slope, intercept], g


def refine(root):
    cost = curves(root)
    with (root/'lower.csv').open() as old, (root/'fine.csv').open('w') as f:
        rows = csv.reader(old)
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(next(rows))
        for row in rows:
            i, a, k, n = map(int, row[:4])
            if (i <= 82) != a and not 79 <= i <= 86:
                wr.writerow(row)
                continue
            n, k = 4096, 512
            m, z, pay = dual(root, i/100, a, n, k, cost, dense)
            wr.writerow([i, a, k, n, m, z, *pay])
            if i % 10 == 0:
                print('refined', i, flush=True)
                f.flush()


if __name__ == '__main__':
    root = Path(sys.argv[1])
    pure(root)
    refine(root)
    d = read(root/'fine.csv')
    print(d['sign'], d['score'], d['pair'], d['leaves'])
