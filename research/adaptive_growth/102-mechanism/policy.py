"""Enclose active schedules and their physical charges independently of the sweep."""
from fractions import Fraction as F
from typing import NamedTuple
from optimize import (E, C, SIGN, CLUE, UNIT, load, menus, segments,
                      classes, h, NAMES)
from inputs import HERE


class I(NamedTuple):
    lo: F
    hi: F

    def __add__(self, b):
        b = interval(b)
        return I(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, b):
        return self + (-interval(b))

    def __rsub__(self, b):
        return interval(b)-self

    def __mul__(self, b):
        return span(x*y for x in self for y in interval(b))

    __rmul__ = __mul__

    def __truediv__(self, b):
        b = interval(b)
        assert b.lo > 0
        return self*I(1/b.hi, 1/b.lo)

    def display(self):
        if self.lo == self.hi == 0:
            return [0, 0]
        return [f'{float(v):.9f}' for v in (self.lo-F('1e-9'), self.hi+F('1e-9'))]


def interval(x):
    return x if isinstance(x, I) else I(F(x), F(x))


def span(xs):
    xs = list(xs)
    return I(min(xs), max(xs))


def both(lo, hi):
    return [I(F(x, UNIT), F(y, UNIT)) for x, y in zip(lo, hi)]


def active(m, price):
    """Second plans that can win somewhere in an interval of prices."""
    fee = I(max(0, price.lo), max(0, price.hi))
    result = []
    for a, b in zip(*m):
        feasible = []
        for j, (u, v, *_) in enumerate(a):
            if all(u-w+min((v-z)*x for x in fee) <= 0 for w, z, *_ in b):
                feasible.append(j)
        assert feasible
        result.append(feasible)
    return result


def select(m, possible):
    """Coordinate bounds on the aggregate menu columns after selection."""
    return [sum((I(F(min(a[j][col] for j in p), UNIT),
                   F(max(b[j][col] for j in p), UNIT))
                 for a, b, p in zip(*m, possible)), interval(0))
            for col in range(len(m[0][0][0]))]


def price(m, x):
    return I(*(h(items, max(x, F(0)))+min(x, F(0)) for items in m))


def slope(m, x):
    if x < 0:
        return interval(1)
    opt = active(m, interval(x))
    choices = m[0]
    s = sum((span(F(row[j][1], UNIT) for j in p) for row, p in zip(choices, opt)), interval(0))
    return I(s.lo, F(1)) if x == 0 else s


def reduce_first(m, basis):
    # Freeze the positive direction for LL. Reflection covers the other choice.
    anchor = E if basis == 'O' else F(0)
    ref = price(m, anchor)
    no = price(m, F(0))
    fixed = [interval(1), ref-no if anchor else interval(0), price(m, C)-no]
    rows = [[[v[0]+v[2]+v[3], v[1], *v[4:]]
             for v in (both(x, y) for x, y in zip(a, b))] for a, b in zip(*m)]
    possible = [list(range(6)) for row in rows]
    trace = []
    while True:
        total = select(m, possible)
        coef = list(fixed)
        for mass, impact in zip(total[5::2], total[6::2]):
            if mass.lo > 0:
                a, b = impact/mass
            else:
                a, b = (F(0), F('.145')) if anchor else (F(-1), C)
            x = slope(m, anchor+a).hi
            y = slope(m, anchor+b).lo
            al = (price(m, anchor+a)-ref-x*a).lo
            ah = (price(m, anchor+b)-ref-y*b).hi
            coef += [I(max(F(0), al), ah), I(y, x)]
        assert all(z.lo <= z.hi for z in coef)

        def excess(left, right):
            return sum(((u-v)*z).lo for u, v, z in zip(left, right, coef))
        updated = [[j for j in p if all(excess(row[j], row[k]) <= 0 for k in p)]
                   for row, p in zip(rows, possible)]
        assert all(updated)
        trace.append(sum(map(len, updated)))
        if possible == updated:
            return possible, trace
        possible = updated



def unique(sets):
    assert all(len(p) == 1 for p in sets)
    return [p[0] for p in sets]


def clue_rate(plan):
    return F(sum(j >= 2 for j in plan), 99)


def refine(price, index, mass, z):
    import csv
    with (HERE/'refinement.csv').open() as f:
        row, = [r for r in csv.DictReader(f) if F(r['fee']) == price and r['sign'] == '+-'[index]]
    def tighter(x, label):
        bounded = I(max(x.lo, F(row[label+'_low'])), min(x.hi, F(row[label+'_high'])))
        assert bounded.lo <= bounded.hi
        return bounded
    return tighter(mass, 'mass'), tighter(z, 'net')


def report(table, name, basis, f):
    import json
    m = [menus(table, basis, side, f, 0) for side in ('lo', 'hi')]
    possible, trace = reduce_first(m, basis)
    first = unique(possible)
    endpoints = json.loads((HERE/'optima.json').read_text())[name]
    assert all(segments(first) == r['first'] for r in endpoints.values())
    result = {'survivors': trace, 'first': segments(first), 'second': {}}
    pre, count, old, forced, hh, *groups = select(m, possible)
    assert count.lo == count.hi
    # Branch masses after averaging first histories compatible with each code.
    # Each continuation is (mass, second pair frequency, converted mass,
    # conditional second risk, inspection rate, integrated damage).
    choices = []

    def add(label, mass, z, mode):
        if mass.hi == 0:
            return
        selection = active(m, z)
        plan = unique(selection)
        _, freq, loss, *_ = select(m, selection)
        assert freq.lo == freq.hi
        if mode == 'always':
            converted, damage = mass, forced-E*mass
        elif mode == 'pair':
            converted = mass*freq
            damage = converted*(z-E)
        else:
            converted = damage = interval(0)
        result['second'][label] = dict(mass=mass.display(), price=z.display(),
                                       schedule=segments(plan))
        choices.append((mass, freq, converted, loss, clue_rate(plan), damage))

    add('first single', 1-count, interval(0), 'none')
    remaining = count-hh
    if basis == 'H':
        add('HH', hh, interval(C), 'none')
    for j, (mass, impact) in enumerate(zip(groups[::2], groups[1::2])):
        z = impact/mass+(E if basis == 'O' else 0)
        tag = 'LL' if basis == 'H' else ('same', 'opposite')[j]
        if f in (F('.001'), F('.010')):
            initial = active(m, z)
            result['initially_unresolved_'+tag] = [i+1 for i, a in enumerate(initial) if len(a)>1]
            mass, z = refine(f, j, mass, z)
        assert z.lo > 0 and z.hi < C
        add(tag, mass, z, 'pair')
        remaining -= mass
    if basis == 'H':
        add('one high', remaining, interval(0), 'always')
    else:
        add('equal', remaining, interval(E), 'pair')
    assert remaining.lo > 0
    new = sum(p*l for p, _, _, l, _, _ in choices)
    ret = old + sum(d for *_, d in choices)
    conv = sum(c for _, _, c, *_ in choices)
    # Use total mass one to tighten the rates by centering on the largest group.
    ref = choices[-1][1].lo
    second_pairs = ref + sum(p*(a-ref) for p, a, *_ in choices)
    asks = clue_rate(first) + sum(p*ask for p, _, _, _, ask, _ in choices)
    flags = count+second_pairs if name.startswith('adaptive') else interval(0)
    costs = dict(initial=old, returning=ret, new=new, visits=old+ret+new,
                 clues=CLUE*asks, single_routes=SIGN*(2-count-second_pairs),
                 conversions=E*conv, flag_charge=f*flags)
    fees = F('.604')+costs['clues']+costs['single_routes']+costs['conversions']+f*flags
    assert (fees+costs['visits']).lo <= F(endpoints['hi']['bill'])
    assert (fees+costs['visits']).hi >= F(endpoints['lo']['bill'])
    # Sum-to-total identity sharpens the intervals on visit loss.
    implied = I(*(F(endpoints[t]['bill']) for t in ('lo', 'hi')))-fees
    costs['visits'] = I(max(costs['visits'].lo, implied.lo), min(costs['visits'].hi, implied.hi))
    assert costs['visits'].lo <= costs['visits'].hi
    for k, value in dict(**costs, conversions_count=conv, flags=flags,
                         fees_including_capacity=fees).items():
        result[k] = value.display() if value.hi else [0, 0]
    return result


if __name__ == '__main__':
    import json
    table = load()
    print(json.dumps({n: report(table, n, b, f) for n, b, f in classes()}, indent=2))
