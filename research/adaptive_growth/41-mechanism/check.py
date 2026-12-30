"""Audit the saved bills and boundary witnesses without importing the optimizer."""
import csv
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

saved = json.loads(Path("results.json").read_text())
v = {F(int(a), int(b)): F(2*int(k)+1, 2*10**20)
     for a, b, k in list(csv.reader(Path("variance.csv").read_text().splitlines()))[1:]}
assert len(v) == 293
modes = ('2', '+', '-')
# Integer counts out of 2500 for H=+, H=- jointly with each possible answer.
menus = {'Two': {'2', '22'}, 'One': {'1', '11'}, 'Skip': {'1', '2'},
         'Early': {'1', '2', '11', '22'}, 'Late': {'1', '2', '11', '22', '21', '12'}}


def enumerate_plans(i):
    table = {}
    for buy in (0, 1):
        cases = ([(18*i, 7*(100-i)), (7*i, 18*(100-i))] if buy
                 else [(25*i, 25*(100-i))])
        for policy in product(modes, repeat=len(cases)):
            key = ''.join('2' if x == '2' else '1' for x in policy)
            loss, slots = F(2), F(1)
            for action, (a, b) in zip(policy, cases, strict=True):
                mass = F(a+b, 2500)
                slots += mass*(action == '2')
                for sign, n in [('+', a), ('-', b)]:
                    if action in ('2', sign):
                        loss -= mass*v[F(n, a+b)]
            fixed = loss + F(2+20*buy, 1000) + (2-slots)/1000
            if key not in table or fixed < table[key][0]:
                table[key] = fixed, slots, loss
    return table


rows = [enumerate_plans(i) for i in range(1, 100)]
assert set(saved['bills']) == {'0.021', '0.100', '0.200', '0.300'}
for price, bills in saved['bills'].items():
    c = F(price)
    for name, keys in menus.items():
        record = bills[name]
        codes = record['codes'].split()
        assert len(codes) == 99
        sums = {k: F(0) for k in ('mse', 'slots', 'capacity', 'diagnostic',
                                  'routing', 'compute', 'total')}
        for row, code in zip(rows, codes, strict=True):
            a, n, mse = row[code]
            total = a+c*n
            assert code in keys
            assert all(total+F(2, 10**20) < row[k][0]+c*row[k][1] for k in keys-{code})
            sums['mse'] += mse
            sums['slots'] += n
            sums['capacity'] += c*n
            sums['diagnostic'] += F(len(code)-1, 50)
            sums['routing'] += (2-n)/1000
            sums['compute'] += F(1, 500)
            sums['total'] += total
        for k, value in sums.items():
            assert abs(value/99-F(record[k])) < F(6, 10**15)
print("12 signed plans per score. Verified 20 policy schedules and charge breakdowns.")


def strict(c, candidate, reference):
    # A common minimizing plan proves equality. A separated minimum anywhere
    # proves strict gain since every comparison menu is nested.
    win = False
    for row in rows:
        cost = {k: a+c*n for k, (a, n, _) in row.items()}
        best, second = sorted(menus[candidate], key=cost.get)[:2]
        assert cost[second]-cost[best] > F(2, 10**20)
        win |= best not in menus[reference]
    return win


for key, name, rivals in [
        ('late_over_both', 'Late', ('One', 'Two')),
        ('early_over_both', 'Early', ('One', 'Two')),
        ('late_over_early', 'Late', ('Early',)),
        ('late_over_skip', 'Late', ('Skip',))]:
    ((l, r),) = saved[key]
    delta = F(1, 10**12)
    probes = [(F(l)-delta, False), (F(l)+delta, True)]
    if r != 'inf':
        probes.extend([(F(r)-delta, True), (F(r)+delta, False)])
    for c, expected in probes:
        assert all(strict(c, name, ref) for ref in rivals) == expected
    print(f"{key}: checked both sides of each finite boundary at +/-1e-12.")
