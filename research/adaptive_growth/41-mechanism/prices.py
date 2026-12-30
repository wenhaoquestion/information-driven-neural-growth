"""Certified price comparisons using only rational arithmetic and variance.csv."""
import csv
from dataclasses import dataclass
from fractions import Fraction as F
import json
from pathlib import Path

SCALE = 10**20
E = F(1, SCALE)       # absolute error of any plan's intercept
B = 8*E               # absolute error of each finite crossing
HALF = F(1, 2)
Q = F(18, 25)
FEE = F(1, 50)
ROUTE = F(1, 1000)
COMMON = 2*ROUTE
GRID = tuple(F(i, 100) for i in range(1, 100))
# Codes name counts. Double digits mean buy and specify D=+, D=- in order.
MENUS = dict(Two=('2', '22'), One=('1', '11'), Skip=('2', '1'),
             Early=('2', '1', '22', '11'), Late=('2', '1', '22', '11', '21', '12'))


def load_variance():
    rows = Path('variance.csv').read_text().splitlines()
    values = {F(int(a), int(b)): F(2*int(k)+1, 2*SCALE)
              for a, b, k in csv.reader(rows[1:])}
    assert len(values) == len(rows)-1 == 293
    return values


@dataclass(frozen=True)
class Bill:
    code: str
    mse: F
    slots: F

    @property
    def buy(self):
        return int(len(self.code) == 2)

    @property
    def intercept(self):
        return self.mse + self.buy*FEE + (2-self.slots)*ROUTE + COMMON

    def at(self, c):
        return self.intercept + c*self.slots


def plans(p, variance, q=Q):
    plus = p*q + (1-p)*(1-q)
    answers = [(plus, p*q/plus), (1-plus, p*(1-q)/(1-plus))]
    out = {}
    for code in MENUS['Late']:
        mse = slots = F(0)
        events = answers if len(code) == 2 else [(F(1), p)]
        for count, (w, r) in zip(code, events, strict=True):
            # Choose + for a sign tie. Noise contributes one to every MSE.
            v, u = variance[r], variance[1-r]
            retained = v+u if count == '2' else (v if r >= HALF else u)
            mse += w*(2-retained)
            slots += w*int(count)
        out[code] = Bill(code, mse, slots)
    return out


def unique_best(row, menu, c):
    a, b, *_ = sorted((row[k] for k in MENUS[menu]), key=lambda x: x.at(c))
    # Used only for the fixed-count optima and the displayed interior prices.
    assert b.at(c)-a.at(c) > 2*E, (menu, c, a.code, b.code)
    return a


def cross(faster, slower):
    """First argument has larger slope. Return the center of the crossing."""
    gap = faster.slots-slower.slots
    assert gap >= F(7, 25) and 2*E/gap < B
    return (slower.intercept-faster.intercept)/gap


def add_mixed(parts, two, one, row, i):
    for code in ('21', '12'):
        m = row[code]
        left, right = cross(two, m), cross(m, one)
        assert abs(left-right) > 2*B
        if left < right:
            parts.append((left, right, i, code))


def merged(parts, shift):
    # Infinity sentinels are outside every possible finite crossing.
    result = []
    for l, r, i, code in sorted(parts):
        l, r = l+shift, r-shift
        assert l < r
        if not result or l >= result[-1][1]:
            result.append([l, r])
        else:
            result[-1][1] = max(result[-1][1], r)
    return result


def union(parts):
    # Require a single component even after moving every endpoint inward.
    # Outward motions then cannot add any components.
    intervals = merged(parts, F(0))
    assert len(merged(parts, B)) == len(intervals) == 1
    return intervals


def fmt(x, places=14):
    """Round rational center to nearest, ties to even. No binary floats."""
    k = round(abs(x)*10**places)
    return ('-' if x < 0 else '') + f'{k//10**places}.{k%10**places:0{places}d}'


def bounds(intervals):
    return [[fmt(l) if l > -20 else '-inf', fmt(r) if r < 20 else 'inf']
            for l, r in intervals]


def regions(rows):
    # Each p is independently optimized. A strict improvement anywhere suffices.
    ends, capacity, purchase, prior = [], [], [], []
    fixed = {'Two': [], 'One': []}
    for i, row in enumerate(rows, 1):
        two, one = (unique_best(row, m, 0) for m in fixed)
        for name, bill in zip(fixed, (two, one)):
            if bill.buy:
                fixed[name].append(i)
        pivot = cross(two, one)
        prior.append(pivot)
        ends.append((pivot, pivot, i, 'fixed'))
        add_mixed(capacity, two, one, row, i)
        s, t = row['2'], row['1']
        add_mixed(purchase, s, t, row, i)
        if two.buy:
            purchase.append((F(-20), cross(two, t), i, '22'))
        if one.buy:
            purchase.append((cross(s, one), F(20), i, '11'))
    # An empty mixed interval cannot improve on Early at any price.
    ends += capacity
    lower = min(x[0] for x in ends)
    upper = max(x[1] for x in ends)
    assert upper-lower > 2*B and lower > B
    strict = union(capacity)
    evidence = union(purchase)
    assert all(l > B or l == -20 for l, r in strict+evidence)
    assert all(r > B for l, r in strict+evidence)
    return dict(late_over_both=bounds([(lower, upper)]),
                early_over_both=bounds([(min(prior), max(prior))]),
                late_over_early=bounds(strict), late_over_skip=bounds(evidence),
                fixed_buy_indices=fixed,
                count_intervals=[[i, code, *bounds([(l, r)])[0]]
                                 for l, r, i, code in capacity],
                fixed_switches=[fmt(x) for x in prior])


def breakdown(rows, c):
    record = {}
    for menu in MENUS:
        chosen = [unique_best(row, menu, c) for row in rows]
        buy = F(sum(b.buy for b in chosen), len(rows))
        slots = sum(b.slots for b in chosen)/len(rows)
        mse = sum(b.mse for b in chosen)/len(rows)
        total = sum(b.at(c) for b in chosen)/len(rows)
        assert total == mse + FEE*buy + c*slots + ROUTE*(2-slots) + COMMON
        record[menu] = dict(mse=fmt(mse), diagnostic=fmt(FEE*buy),
                            routing=fmt(ROUTE*(2-slots)), compute=fmt(COMMON),
                            capacity=fmt(c*slots), total=fmt(total), slots=fmt(slots),
                            codes=' '.join(b.code for b in chosen))
    return record


def local_checks(rows):
    # Upper bound on willingness to pay at the inherited unit price.
    c = F(21, 1000)
    gross = []
    for row in rows:
        skip = unique_best(row, 'Skip', c)
        gross.extend((skip.at(c)-b.at(c)+FEE, b.code) for b in row.values() if b.buy)
    gross.sort(reverse=True)
    assert gross[0][0] - gross[1][0] > 4*E
    fair = rows[49]
    assert gross[0] == (fair['2'].mse-fair['22'].mse, '22')
    case = rows[27]
    assert unique_best(case, 'Late', F(1, 5)).code == '21'
    return dict(max_gross_at_release=fmt(gross[0][0]),
                p28_at_0200={k: dict(mse=fmt(b.mse), slots=fmt(b.slots),
                                     bill=fmt(b.at(F(1, 5)))) for k, b in case.items()})


def solve():
    v = load_variance()
    rows = [plans(p, v) for p in GRID]
    for p, row, flip in zip(GRID, rows, reversed(rows)):
        for k, b in row.items():
            mirror = flip[k[::-1]]
            assert (b.mse, b.slots) == (mirror.mse, mirror.slots)
        # A useless paid observation gives either fixed bill plus its fee,
        # or the same fee on a convex combination of the two skip options.
        null = plans(p, v, HALF)
        for k in ('22', '11', '12', '21'):
            assert null[k].intercept == FEE + sum(null[j].intercept for j in k)/2
            assert null[k].slots == sum(null[j].slots for j in k)/2
    result = regions(rows)
    result.update(local_checks(rows))
    result['bills'] = {fmt(c, 3): breakdown(rows, c)
                       for c in (F(21, 1000), F(1, 10), F(1, 5), F(3, 10))}
    return result


if __name__ == '__main__':
    print(json.dumps(solve(), indent=2))
