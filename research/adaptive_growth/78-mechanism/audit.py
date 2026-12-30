"""Independent signed enumeration and projected service check, standard library."""
from fractions import Fraction as Q
from itertools import product
from math import factorial
import csv
from pathlib import Path

raw = Path(__file__).resolve().parent / '../41-mechanism/variance.csv'
V = {Q(int(n), int(d)): Q(k)/10**20
     for n, d, k in list(csv.reader(raw.read_text().splitlines()))[1:]}
route, clue, edit, late = (Q(v, 1000) for v in (1, 20, 2, 201))


def menu(i, price):
    """Use lower endpoints of V and raw likelihood masses. Keep both signs."""
    def visit(pos, neg, action):
        r = Q(pos, pos+neg)
        if action == 0:
            return (pos+neg)*(2 - V[r] - V[1-r] + price)
        return (pos+neg)*(2 - V[r if action > 0 else 1-r] + route)

    j = 100-i
    rows = [(visit(i, j, a)/100, False, Q(a == 0)) for a in (0, 1, -1)]
    for a, b in product((0, 1, -1), repeat=2):
        fee = (visit(72*i, 28*j, a)+visit(28*i, 72*j, b))/10000 + clue
        mass = Q((72*i+28*j)*(a == 0)+(28*i+72*j)*(b == 0), 10000)
        rows.append((fee, True, mass))
    return sorted(rows, key=lambda x: x[0])


def check_prices():
    h = {}
    for price in (Q(0), edit, late, Q(1)):
        opts = [menu(i, price) for i in range(1, 100)]
        margin = min(rows[1][0]-rows[0][0] for rows in opts)
        assert margin > Q(1, 10**15)
        cost, ask, pair = (sum(col)/Q(99) for col in zip(*(r[0] for r in opts)))
        h[price] = cost
        print(f'{float(price):.3f}', f'{float(cost):.14f}', ask, pair,
              f'minimum margin {float(margin):.10g}')
        if price in (0, edit):
            assert ask == 0 and pair == 1
        if price == late:
            assert pair == Q(4511, 41250)
        if price == 1:
            assert pair == 0
    cap = h[1]-h[late]
    assert Q('.00329190') < cap < Q('.003292')
    assert h[1]-h[0] < Q('.094')
    # At score 1/2 even an inspected first task must prefer two for any rho.
    assert min(V[r] for r in (Q('.28'), Q('.5'), Q('.72'))) > Q('.131')
    assert h[edit]-h[0] == edit
    x = Q(15, 2)*Q(".199")
    assert Q(".003292") / sum(x**k/factorial(k) for k in range(10)) < Q(".000741")


def project():
    # Calibration (3,0), prior 1/2. Conditional precision 1+1+1.
    # Enumerate H and input sign and integrate the conditional amplitude exactly.
    precision = 3
    mean, variance = Q(3, precision), Q(1, precision)
    def score(b, c):
        loss = 0
        for h, x in product((-1, 1), repeat=2):
            for truth, gain in ((1, b), (h, c)):
                loss += (x*(truth*mean-gain))**2 + variance + 1
        return loss/8

    b, c = mean, Q(0)
    for s in (1, -1):
        a = (b+s*c)/2
        keep, converted = score(b, c), score(a, s*a)
        assert keep == Q(11, 6) and converted == Q(25, 12)
        assert edit + (converted-keep)/2 == Q('.127') < late
    print('return', keep, converted, 'uplift with half return and edit', Q('.127'))


if __name__ == '__main__':
    check_prices()
    project()
