"""Enumerate and enclose all exposed second-task plans on the four-level grid."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import product, groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'90-mechanism'
E, T, C, S = map(F, ('.002', '.020', '.201', '.001'))
LABEL = ('P', 'S', 'PP', 'PS', 'SP', 'SS')


def check():
    text = (HERE/'PROTOCOL.md').read_text()
    for parent, names in ((OLD, ('paper.pdf', 'cells.csv', 'cells.py', 'bills.json')),
                          (HERE.parent/'102-mechanism', ('paper.pdf', 'PROTOCOL.md'))):
        for name in names:
            digest = sha256((parent/name).read_bytes()).hexdigest()
            assert f'../{parent.name}/{name}) | {digest} |' in text
    count = 0
    for i, j in product(range(17, 65), range(1, 16)):
        x, y = F(i, 24), F(j, 24)

        def ell(a, b):
            return ((x-a)**2+(y-b)**2)/2

        grid = (-1, -F(1, 3), F(1, 3), 1)
        costs = {(z, s*z): ell(z, s*z)-ell(1, F(1, 3)) for z, s in product(grid, [1, -1])}
        assert costs[1, 1] == F(4, 9)-2*y/3
        assert costs[F(1, 3), F(1, 3)] == 2*x/3-F(4, 9)
        assert {k for k, d in costs.items() if d == min(costs.values())} == {
            (a, a) for a in grid if a > 0 and (x+y-F(4, 3))*(a-F(2, 3)) >= 0}
        count += 1
    assert count == 720


def options(i):
    for code in LABEL:
        replies = [(100, 100)] if len(code) == 1 else [(72, 28), (28, 72)]
        arms = []
        for count, (a, b) in zip(code, replies):
            den = i*a+(100-i)*b
            arms.append((F(den, 10000), F(i*a, den), int(count == 'P')))
        yield arms


FIRST = [list(options(i)) for i in range(1, 100)]


def ranges(plan):
    out = []
    i = 1
    for j, group in groupby(plan):
        k = i+len(list(group))
        out.append(f'{i}-{k-1} {LABEL[j]}')
        i = k
    return ', '.join(out)


def risks():
    both = {}
    with (OLD/'cells.csv').open() as f:
        for row in csv.DictReader(f):
            if row['levels'] != '4':
                continue
            r = F(row['prior'])
            if r < F(1, 2):
                assert F(row['minus_hi']) < F(row['plus_lo'])
            both[r] = both[1-r] = tuple(tuple(F(row[k+'_'+s]) for k in ('minus', 'pair'))
                                        for s in ('lo', 'hi'))
    assert len(both) == 293
    return both


def menus():
    # Cost of a second plan excluding the old fit, with edit cost already included.
    values = risks()
    out = []
    for row in FIRST:
        plans = []
        for arms in row:
            rate = sum(w*b for w, r, b in arms)
            fixed = S*(1-rate)+E*rate+T*(len(arms)-1)
            plans.append(tuple(fixed+sum(w*values[r][d][b] for w, r, b in arms)
                               for d in (0, 1))+(rate,))
        out.append(plans)
    return out


def crossing(a, b):
    gap = a[2]-b[2]
    assert gap > 0
    return (b[0]-a[1])/gap, (b[1]-a[0])/gap


def certify():
    """First find the midpoint hull. Then certify it for all admissible risks."""
    rows = menus()
    changes = {}
    for i, row in enumerate(rows):
        def price(j, x):
            l, h, rate = row[j]
            return (l+h)/2+x*rate
        cuts = {F(0), C-E}
        for a, b in product(row, repeat=2):
            if a[2] > b[2]:
                x = sum(crossing(a, b))/2
                if 0 < x < C-E:
                    cuts.add(x)
        active = []
        for a, b in zip(sorted(cuts), sorted(cuts)[1:]):
            j = min(range(6), key=lambda j: price(j, (a+b)/2))
            if not active or active[-1] != j:
                active.append(j)
        assert active[0] == 0
        for x, j in ((-E, 0), (F(0), 0), (C-E, active[-1])):
            assert all(row[j][1]+x*row[j][2] < l+x*m
                       for k, (l, h, m) in enumerate(row) if k != j)
        for j, k in zip(active, active[1:]):
            a, b = crossing(row[j], row[k])
            assert 0 < a <= b < C-E
            for x in (a, b):
                assert all(row[j][1]+x*row[j][2] < l+x*m
                           for t, (l, h, m) in enumerate(row) if t not in (j, k))
            changes.setdefault((a, b), []).append((i, j, k))
    schedule = [0]*99
    bounds = [(F(0), F(0))]
    plans = [schedule.copy()]
    for (a, b), edits in sorted(changes.items()):
        assert a > bounds[-1][1]
        # Coincident changes must follow from exact reflected risks.
        assert len(edits) == 1 or (len(edits) == 2 and edits[0][0]+edits[1][0] == 98)
        for i, j, k in edits:
            assert schedule[i] == j
            schedule[i] = k
        bounds.append((a, b))
        plans.append(schedule.copy())
    bounds.append((C-E, C-E))
    plans.append(schedule.copy())  # Late can always pay instead of converting.
    lines = []
    for n, (interval, plan) in enumerate(zip(bounds, plans)):
        l, h, beta = [sum(row[j][d] for row, j in zip(rows, plan))/99 for d in range(3)]
        if n == 0:
            base = l, h
        if n == len(plans)-1:
            l, h = l+beta*(C-E), h+beta*(C-E)
            beta = F(0)
        lines.append((l-base[1], h-base[0], beta))
    assert len(lines) == 81 and lines[0][2] == 1 and lines[-1][2] == 0
    assert all(hi-lo < F('0.000001') for lo, hi, b in lines)
    return lines, plans, bounds, base


if __name__ == '__main__':
    check()
    lines, plans, bounds, base = certify()
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('index enter_lo enter_hi intercept_lo intercept_hi slope second'.split())
    for i, ((a, b), (l, h, rate), plan) in enumerate(zip(bounds, lines, plans)):
        writer.writerow([i, *(f'{float(x):.11f}' for x in (a, b, l, h)), rate, ranges(plan)])
