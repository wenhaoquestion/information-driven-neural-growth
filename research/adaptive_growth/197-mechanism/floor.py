"""At half linkage, integrate old-code surpluses for all five relaxations."""
import csv
from functools import lru_cache
from linked import Path, sys, np, C, CODE, COST, chords, axes, Plan, P, ct, compose
from sweep import read


@lru_cache(None)
def integral(root):
    f = ct.CDLL(str((root/'price.so').resolve())).dual
    idx = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    f.argtypes = [ct.c_int, ct.c_int, P, ct.c_double, ct.c_int, P, idx, P, P]
    f.restype = ct.c_longlong
    return f


def dual(root, p, ask, n, coarse, curves=COST, segments=chords):
    assert n >= coarse > 0 and not coarse & (coarse-1)
    pilot = Plan(root, p, 'Score').fit(ask)
    ref = np.ascontiguousarray(pilot[6][:, 2:])
    cuts, blocks, lines = [0], [0], []
    for s in pilot[8]:
        for family in curves:
            raw, nodes = segments((p+s)/2, family)
            # Restrict the chord list to this score's possible new priors.
            use = (nodes[1:] >= p/2) & (nodes[:-1] <= (1+p)/2)
            assert nodes[:-1][use].min() <= p/2 and nodes[1:][use].max() >= (1+p)/2
            lines.append(compose(p, raw[use]))
            cuts.append(cuts[-1]+use.sum())
        blocks.append(cuts[-1])
    coeff = np.ascontiguousarray(np.vstack(lines))
    assert coeff.min() > -.61
    out = np.zeros(len(coeff)+1)
    m = integral(root)(n, coarse, axes(n), p, ask, ref,
                       np.array(blocks, dtype=np.int32), coeff, out)
    pay = np.maximum.reduceat(out[1:], cuts[:-1]).reshape(12, 5)
    return m, out[0], pay.T.ravel()


def run(root):
    with (root/'lower.csv').open('w') as f:
        wr = csv.writer(f, lineterminator='\n')
        names = ['plus', 'minus', 'small', 'missing', 'any']
        wr.writerow(['p', 'ask', 'price_mesh', 'final_mesh', 'leaves', 'price']+
                    [f'{j}_{i}' for j in names for i in range(12)])
        for i in range(50, 100):
            for a in (0, 1):
                # Both paid decisions are always compared.
                n, k = (4096, 512) if (i <= 85) == a or 80 <= i <= 91 else (1024, 128)
                m, z, pay = dual(root, i/100, a, n, k)
                wr.writerow([i, a, k, n, m, z, *pay])
            if i % 10 == 0:
                print('priced', i, flush=True)
                f.flush()


if __name__ == '__main__':
    root = Path(sys.argv[1])
    run(root)
    result = read(root/'lower.csv')
    for k in ('score', 'pair', 'sign', 'best_clue', 'leaves'):
        print(k, result[k])
