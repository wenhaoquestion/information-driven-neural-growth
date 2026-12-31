"""Rational certificate of the adaptive reduction. Python standard library."""
import csv
from fractions import Fraction as F
from math import sqrt
from inputs import CONTROL, HERE, verify

E, SIGN, C = F('.002'), F('.001'), F('.201')
CODES = ('ll', 'lh', 'hl', 'hh')


def load():
    verify()
    with (CONTROL/'cells.csv').open() as f:
        o = {F(row['prior']): row for row in csv.DictReader(f) if row['levels'] == '4'}
    with (HERE/'rotated.csv').open() as f:
        h = {F(row['r']): row for row in csv.DictReader(f)}
    assert set(o) == set(h) and len(o) == 147
    return {r: ({k: F(v) for k, v in o[r].items()},
                {k: F(v) for k, v in h[r].items()}) for r in h}


def evidence(o, h):
    # Original axes. Uniform lowering certificate for both mixed cells.
    mix = F(0)
    for s in ('pos_', 'neg_'):
        assert min(o[s+'i_lo'], o[s+'j_lo']) > 0
        assert F(2, 3)*o[s+'d_hi'] < F('.145')*o[s+'p_lo']
        mix += o[s+'p_hi']
    assert mix < 1
    single = min(o['minus_hi'], o['plus_hi'])
    second = h['risk_lo']-o['pair_hi']
    # Under fixed H the best single is cheaper than a pair costing c,
    # even after a clue and regardless of any old state.
    demand = single+SIGN-h['risk_lo']
    floor = F(0)
    for g in CODES:
        p = g+'_'
        assert h[p+'p_lo'] > 0
        for j in range(2):
            if g != 'hh' and g[j] == 'h':
                assert h[p+f'm{j}_lo'] > 0
                assert h[p+f'e{j}_hi'] < 0
            else:
                assert h[p+f'm{j}_hi'] < 0
        if g == 'hh':
            assert min(h[p+'e0_lo'], h[p+'e1_lo']) > C*h[p+'p_hi']
        if g == 'll':
            assert max(h[p+'e0_hi'], h[p+'e1_hi']) < C*h[p+'p_lo']
        # Even allowing each history to select its own best edit or skip.
        if g == 'hl':
            floor += h[p+'e0_lo']
        elif g == 'lh':
            floor += h[p+'e1_lo']
        elif g == 'll':
            floor += min(0, h[p+'e0_lo'], h[p+'e1_lo'])
    first = 2*second + floor - E - F('.145')*mix
    return second, first, demand


def shortcut():
    # Conditional direction magnitudes (M,N), folded to the positive quadrant.
    h, l = 1/sqrt(2), 1/(3*sqrt(2))
    def cost(m, n, u, v):
        return (m-u)**2+(n-v)**2
    vals = {(z, 0) for z in (1., -1., 1/3, -1/3)}
    vals |= {(b, a) for a, b in vals}
    pick = min(vals, key=lambda t: cost(h, l, *t))
    assert pick == (1., 0)
    err = cost(h, l, *pick)
    assert abs(err-(14/9-sqrt(2))) < 1e-14
    print('decoded high/low geometric penalty before edit', f'{err:.9f}')


def check():
    cells = load()
    for r, (o, _) in cells.items():
        if r < F(1, 2):
            assert o['minus_hi'] < o['plus_lo']
    rows = {r: evidence(o, h) for r, (o, h) in cells.items()}
    for i, (label, op) in enumerate([('second margin', min), ('first margin', min),
                                     ('max fixed H demand', max)]):
        val, r = op((values[i], r) for r, values in rows.items())
        print(label, f'{float(val):.10f}', 'at', r)
    assert min(x[0] for x in rows.values()) > F('.066')
    assert min(x[1] for x in rows.values()) > F('.076')
    assert max(x[2] for x in rows.values()) < C
    shortcut()


if __name__ == '__main__':
    check()
