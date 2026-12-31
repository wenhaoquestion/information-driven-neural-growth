"""Train at the guaranteed copy rate once. Retain costs for both new signs."""
import csv
from linked import Path, sys, np, Plan, CODE, C, axes, ct, P


def build(root, size=2048, new=2048):
    f = ct.CDLL(str((root/'fit.so').resolve())).fit
    f.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P]
    f.restype = ct.c_long
    with (root/'fixed.csv').open('w') as out:
        wr = csv.writer(out, lineterminator='\n')
        wr.writerow('kind score ask code ref_pos ref_neg P Q U V table design new_pos new_neg leaves'.split())
        for kind in ('Score', 'Pair', 'Sign'):
            total = np.zeros(3)
            for i in range(50, 100):
                p = i/100
                fit = Plan(root, p, kind)
                early = min([fit.fit(a) for a in (0, 1)], key=lambda r: r[0])
                r = fit.fit(early[3], size, 1, early[6])
                assert not r[9].any()
                bill = np.full(3, 6.605+.02*r[3]+2*r[1])
                for k, row in enumerate(r[7]):
                    w = row[:2].sum()
                    assert w > 0
                    t = (p+r[8][k])/2
                    s = int(fit.table[k])
                    cost = np.zeros(2)
                    m = f(new, axes(new), t, s, cost)
                    wr.writerow([kind, i, r[3], k, *r[6][k, 2:], *row, s, t, *cost, m])
                    prior = np.array([p, t, r[8][k]])
                    bill += w*(prior*cost[0]+(1-prior)*cost[1])
                total += bill*(1 if i == 50 else 2)
                if i % 10 == 0:
                    out.flush()
            print(kind, total/99, flush=True)


if __name__ == '__main__':
    build(Path(sys.argv[1]))
