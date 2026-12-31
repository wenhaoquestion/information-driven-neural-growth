"""Diagnostic. Use the earlier full-copy Pair fit with our terminal bin rule."""
import csv
from linked import sys, np, Path, BASE, P, ct, axes


def diagnostic(root):
    f = ct.CDLL(str((root/'fit.so').resolve())).fit
    f.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P]
    f.restype = ct.c_long
    with (root/'full.csv').open('w') as out, (BASE/'program.csv').open() as original:
        wr = csv.writer(out, lineterminator='\n')
        wr.writerow('score code new_pos new_neg'.split())
        for r in csv.DictReader(original):
            if r['class'] == 'Pair':
                t = float(r['P'])/(float(r['P'])+float(r['Q']))
                vals = np.zeros(2)
                f(2048, axes(2048), t, int(r['table']), vals)
                wr.writerow([r['p'], r['orbit'], *vals])


if __name__ == '__main__':
    diagnostic(Path(sys.argv[1]))
