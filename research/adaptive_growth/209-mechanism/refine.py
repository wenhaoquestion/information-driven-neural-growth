"""Keep the public reference prices and tighten pure-table surplus integrals."""
import csv
import sys
from pathlib import Path
from gate import OLD
sys.path.insert(0, str(OLD))
from floor import integral
from linked import Plan, axes, compose, np
from sharpen import dense, curves


def price(root, p, q, functions, n, m):
    pilot = Plan(root, p, 'Score').fit(q)
    reference = np.ascontiguousarray(pilot[6][:, 2:])
    cuts, groups, lines = [0], [0], []
    for s in pilot[8]:
        for costs in functions[:2]:
            raw, nodes = dense((p+s)/2, costs)
            use = (nodes[1:] >= p/2) & (nodes[:-1] <= (1+p)/2)
            assert nodes[:-1][use].min() <= p/2 and nodes[1:][use].max() >= (1+p)/2
            lines.append(compose(p, raw[use]))
            cuts.append(cuts[-1]+use.sum())
        groups.append(cuts[-1])
    a = np.ascontiguousarray(np.vstack(lines))
    assert a.min() > -.61 and n >= m and not m & (m-1)
    out = np.zeros(len(a)+1)
    calls = integral(root)(n, m, axes(n), p, q, reference,
                           np.array(groups, dtype=np.int32), a, out)
    penalties = np.maximum.reduceat(out[1:], cuts[:-1]).reshape(12, 2)
    return calls, out[0], penalties.T.ravel()


def sweep(root):
    functions = curves(OLD)
    with (OLD/'fine.csv').open() as prior, (root/'tight.csv').open('w') as f:
        reader = csv.reader(prior)
        w = csv.writer(f, lineterminator='\n')
        w.writerow(next(reader)[:30])
        for row in reader:
            i, q, coarse, old = map(int, row[:4])
            if (i <= 82) != q and not 81 <= i <= 84:
                continue
            assert coarse == 512 and old == 4096
            size = 16384
            calls, z, pen = price(root, i/100, q, functions, size, coarse)
            assert abs(z-float(row[5])) < 1.e-13
            w.writerow([i, q, coarse, size, calls, z, *pen])
            if i % 10 == 0:
                f.flush()
                print('refined', i, flush=True)


if __name__ == '__main__':
    sweep(Path(sys.argv[1]))
