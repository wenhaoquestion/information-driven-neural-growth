"""Check selected old assignments and new conditional risks by enumeration."""
import runpy
from linked import Path, sys, np, BASE, ct
from totals import load
from itertools import product

helper = runpy.run_path(str(BASE/'audit.py'))
LEVEL = (-5, -3, -1, 1, 3, 5)
TABLE = {s: [(x, y) for x, y in product(LEVEL, repeat=2)
             if max(abs(x), abs(y)) < 5 or abs(x*y) == 25 or x*y == s*15]
         for s in (-1, 1)}


def old(r):
    # Separate library CDFs, all 36 ordered codes, no orbit restriction.
    p = r['score'][0]/100
    ref = np.c_[r['ref_pos'], r['ref_neg']]
    tally = np.zeros((12, 4))
    for P, Q, U, V, _, _ in helper['moments'](2048, p, r['ask'][0], True):
        val = np.full(len(P), np.inf)
        code = np.zeros(len(P), int)
        for k, _, w in helper['prices'](P, Q, U, V, ref):
            pick = w < val
            code[pick] = k
            val = np.minimum(val, w)
        for j, row in enumerate([P, Q, U, V]):
            tally[:, j] += np.bincount(code, row, minlength=12)
    assert abs(tally-np.stack([r[t] for t in 'PQUV'], axis=1)).max() < 1.e-11


def direct(t, s):
    # Fresh midpoint quadrature. Pick the message once at design prior t.
    # Keep the conditional densities separate through integration.
    n = 1536
    y = (np.arange(n)+.5)*8/n
    value = np.zeros(2)
    for x in np.array_split(y, 24):
        x = x[:, None]
        pos = np.exp(-x*x/3-y*y)
        neg = np.exp(-x*x-y*y/3)
        price = np.full_like(pos, np.inf)
        selected = np.zeros((2, *pos.shape))
        for i, j in TABLE[s]:
            d = (i*i+j*j)/50
            u = (d-(i+j)*x*(2/15))*pos
            v = (d-(i-j)*y*(2/15))*neg
            w = t*u+(1-t)*v
            better = w < price
            price = np.minimum(w, price)
            selected[0][better] = u[better]
            selected[1][better] = v[better]
        value += selected.sum(axis=(1, 2))
    return value*(8/n)**2*4/(np.sqrt(3)*np.pi)


def cells(root):
    # Independent integer-grid costs also check corners outside the
    # folded sector. They occur in the new-task regret calculation.
    lib = ct.CDLL(str((root/'check.so').resolve()))
    lib.inspect.argtypes = [ct.c_double, ct.c_double, ct.c_int]
    lib.inspect.restype = ct.c_double
    count = 0
    for i, j, sign in product(range(61), range(-60, 61), (-1, 1)):
        expected = min(2*(x*x+y*y)-(i*x+j*y) for x, y in TABLE[sign])/100
        actual = lib.inspect(i/20, j/20, sign)
        assert abs(actual-expected) < 1.e-12
        count += 1
    print('signed corner comparisons', count)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    helper['output']()
    cells(root)
    data = load('fixed.csv')
    for kind, i in [('Pair', 50), ('Sign', 70), ('Score', 83)]:
        r = data[(data['kind'] == kind) & (data['score'] == i)]
        old(r)
        print(kind, i, 'old moments agree within 1e-11')
        for k in (0, 6, 11):
            q = r[k]
            t = q['design']
            y = direct(t, q['table'])
            d = y-[q['new_pos'], q['new_neg']]
            err = abs(d @ [t, 1-t])
            print('  orbit', k, 'design and max conditional errors', '%.3g %.3g' % (err, abs(d).max()))
            assert err < 2.e-6 and abs(d).max() < .001
