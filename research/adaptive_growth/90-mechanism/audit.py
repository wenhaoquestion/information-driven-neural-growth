"""Exact certificate from the enclosed moments. No external dependencies."""
import csv
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify():
    raw = list(csv.DictReader((HERE/'cells.csv').open()))
    required = set()
    for i in range(1, 100):
        for odds in [F(1), F(18, 7), F(7, 18)]:
            ratio = F(i, 100-i)*odds
            required.add(min(ratio, 1)/(1+ratio))
    for levels, ceiling in [(3, F('.160')), (4, F('.145'))]:
        rows = [r for r in raw if int(r['levels']) == levels]
        assert {F(row['prior']) for row in rows} == required and len(rows) == 147
        out = []
        for row in rows:
            for group in ([('pos', 'neg')] if levels == 3 else [('pos',), ('neg',)]):
                def value(name):
                    return sum(F(row[s+'_'+name]) for s in group)
                assert value('p_lo') > 0
                # Inner is the optimal magnitude. For three levels the two signs
                # of the *unrounded* smaller component cannot be told apart.
                margin = min(value('i_lo'), value('j_lo'))/value('p_hi')
                assert margin > F('.005')
                step = F(2, levels-1)
                cost = step*value('d_hi')/value('p_lo')
                assert cost < ceiling
                out.append((cost, row['prior'], group, margin))
        cost, r, group, _ = max(out)
        assert ceiling+F('.002') < F('.2') < F('.201')
        print(levels, 'levels, largest upper damage', f'{float(cost):.9f}', r, group,
              'minimum direction margin', f'{float(min(x[3] for x in out)):.9f}')


def ternary_check():
    # Enumerate losses in output coordinates on both sides of each price cut.
    for b in map(F, ['.6', '.699', '.7', '.8']):
        for f in map(F, ['-.35', '-.301', '0', '.30', '.301', '.35']):
            def loss(x, y):
                return ((x-b)**2+(y-f)**2)/2
            delta = min(loss(a, a*s) for a in (-1, 0, 1) for s in (-1, 1))-loss(1, 0)
            assert delta == min(b-F('.5'), F('.5')-abs(f))
            assert (delta+F('.002') > F('.201')) == (b > F('.699') and abs(f) < F('.301'))
    assert (F('.5')**2+F('.5')**2)/2 == F('.25')
    print('ternary conversion and boundary checks passed')


if __name__ == '__main__':
    verify()
    ternary_check()
