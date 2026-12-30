"""Optimize the two stages jointly by enumerating second-stage affine pieces."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASK, SIGN, EDIT = map(F, ('.020', '.001', '.002'))
Q = 10**11
W = 99*10000


def replies(i, inspect):
    if not inspect:
        return ((F(1), F(i, 100)),)
    return tuple((F(d, 10000), F(i*k, d)) for k in (72, 28)
                 for d in [i*k+(100-i)*(100-k)])


def options(i):
    for inspect in (False, True):
        rows = replies(i, inspect)
        for pair in product((1, 0), repeat=len(rows)):
            yield inspect, [(m, r, b) for (m, r), b in zip(rows, pair)]


def data(levels, side):
    values = {}
    with (HERE/'cells.csv').open() as f:
        for row in csv.DictReader(f):
            if int(row['levels']) != levels:
                continue
            r = F(row['prior'])
            def get(field):
                return F(row[field+'_'+side])
            single = min(get('plus'), get('minus'))
            if r == F(1, 2) and side == 'lo':
                single = max(get('plus'), get('minus'))  # symmetry
            groups = [(get(s+'_p'), F(2, levels-1)*get(s+'_d')) for s in ('pos', 'neg')]
            if r == F(1, 2):
                choose = max if side == 'lo' else min
                groups = [tuple(map(choose, zip(*groups)))]*2
            if levels == 3:
                groups = [tuple(map(sum, zip(*groups)))]
            for key, g in ((r, groups), (1-r, groups[::-1])):
                assert all(p > 0 and 0 <= d < F('.19')*p for p, d in g)
                values[key] = ((single, get('pair')), g)
    return values


def line(ask, acts, values):
    loss = sum(w*values[r][0][b] for w, r, b in acts)
    pairs = sum(w*b for w, r, b in acts)
    return loss, F(ask), pairs


def cost(l, x):
    mse, ask, pairs = l
    return mse+ask*ASK+(1-pairs)*SIGN+pairs*x


def menu(values):
    return [[line(*a, values) for a in options(i)] for i in range(1, 100)]


def at(menus, price):
    # At positive prices the second pair needs conversion. Prefer no edit on ties.
    actions = [min(m, key=lambda l: (cost(l, price), l[1], l[2] if price else -l[2]))
               for m in menus]
    return tuple(sum(c)/99 for c in zip(*actions))


def pieces(menus):
    """Collect the distinct aggregate lines active on [e, .2]."""
    delta = defaultdict(lambda: [F(0)]*3)
    for m in menus:
        cuts = {EDIT, F('.2')}
        for l, v in product(m, repeat=2):
            if l[2] > v[2]:
                z = (cost(v, 0)-cost(l, 0))/(l[2]-v[2])
                if EDIT < z < F('.2'):
                    cuts.add(z)
        prev = (0, 0, 0)
        for a, b in zip(sorted(cuts), sorted(cuts)[1:]):
            best = min(m, key=lambda l: cost(l, (a+b)/2))
            if best != prev:
                for j in range(3):
                    delta[a][j] += (best[j]-prev[j])/99
                prev = best
    active, out = (0, 0, 0), []
    for cut, step in sorted(delta.items()):
        new = tuple(v+t for v, t in zip(active, step))
        if out:
            assert cost(new, cut) == cost(active, cut) and new[2] < active[2]
        out.append(new)
        active = new
    return out


def integer(x):
    assert x.denominator == 1
    return x.numerator


def optimize(levels, values):
    """Condition on a line per mixed cell type. Minimize each first score separately."""
    m = menu(values)
    h0 = cost(at(m, 0), 0)
    he = cost(at(m, EDIT), EDIT)
    lines = pieces(m)
    assert cost(lines[0], EDIT) == he
    # Scale an aggregate by W (score and clue masses). All comparisons are integer.
    rates = [(integer((cost(l, EDIT)-he)*Q*W), integer(l[2]*Q*W)) for l in lines]
    assert all(i >= 0 and j >= 0 for i, j in rates)
    count = levels-2
    four, first = [], []
    for i in range(1, 100):
        full, states = [], []
        for ask, acts in options(i):
            risk, _, pair = line(ask, acts, values)
            base = 2*risk + ASK*ask + SIGN*(1-pair) + h0
            full.append(base)
            held = [integer((base+pair*(he-h0))*3*Q**2*W**2/99)]
            for group in range(count):
                mass, damage = (sum(w*b*values[r][1][group][j] for w, r, b in acts)
                                for j in (0, 1))
                held.extend([integer(x*3*Q*W/99) for x in (mass, damage)])
            states.append(held)
        k = min(range(6), key=full.__getitem__)
        four.append((full[k], k))
        first.append(states)

    best = None
    for a, b in rates:
        # Precompute costs after the first mixed group's continuation.
        local = [[(z[0]+a*z[1]+b*z[2], *z[3:]) for z in states] for states in first]
        if count == 1:
            choice = [min((v, j) for j, (v,) in enumerate(row)) for row in local]
            candidate = (sum(x for x, _ in choice), [j for _, j in choice])
            if best is None or candidate < best:
                best = candidate
        else:
            for c, d in rates:
                choice = [min((v+c*p+d*q, j) for j, (v, p, q) in enumerate(row))
                          for row in local]
                candidate = (sum(x for x, _ in choice), [j for _, j in choice])
                if best is None or candidate < best:
                    best = candidate
    return {'Reuse': (F('.604')+F(best[0], 3*Q**2*W**2), best[1]),
            'Four': (F('.804')+sum(x for x, _ in four)/99, [j for _, j in four]),
            'pieces': len(lines)}


def schedule(plan):
    # Indices 0,1 skip and 2 through 5 ask, with pairs preferred on ties.
    encode = ('P', 'S', 'PP', 'PS', 'SP', 'SS')
    return ' '.join(encode[j] for j in plan)


def evaluate(levels, values, plan, free):
    """Reprice the optimizing schedule with the actual pooled branch masses."""
    m = menu(values)
    p0 = at(m, 0)
    pe = at(m, EDIT)
    old = ask1 = pair = F(0)
    groups = [[F(0), F(0)] for _ in range(levels-2)]
    for i, j in enumerate(plan, 1):
        ask, acts = list(options(i))[j]
        risk, _, count = line(ask, acts, values)
        old += risk/99
        ask1 += F(ask, 99)
        pair += count/99
        if not free:
            for w, r, b in acts:
                for row, (mass, damage) in zip(groups, values[r][1]):
                    row[0] += w*b*mass/99
                    row[1] += w*b*damage/99
    unedited = F(1) if free else 1-pair
    equal = 1-unedited-sum(p for p, d in groups)
    assert equal >= 0
    components = [(unedited, p0), (equal, pe)]
    extra = F(0)
    for p, d in groups:
        if p:
            action = at(m, EDIT+d/p)
            extra += action[2]*d
            components.append((p, action))
    new, ask2, pairs2 = (sum(w*l[j] for w, l in components) for j in range(3))
    convert = pairs2-unedited*p0[2]
    bill = dict(reservation=F('.8') if free else F('.6'), fits=F('.004'),
                initial=old, returning=old+extra, new=new,
                first_clue=ASK*ask1, second_clue=ASK*ask2,
                first_route=SIGN*(1-pair), second_route=SIGN*(1-pairs2),
                conversions=EDIT*convert)
    return sum(bill.values()), bill, groups


def fmt(x):
    return f'{float(x):.12f}'


def run():
    result = {}
    for levels in (3, 4):
        book = result[levels] = {}
        for side in ('lo', 'hi'):
            values = data(levels, side)
            opt = optimize(levels, values)
            book[side] = {'pieces': opt['pieces']}
            for name in ('Reuse', 'Four'):
                cost_value, plan = opt[name]
                total, bill, groups = evaluate(levels, values, plan, name == 'Four')
                assert total == cost_value
                book[side][name] = dict(
                    bill=fmt(total+(F(1, 10**11) if side == 'hi' else -F(1, 10**11))),
                    first=schedule(plan), accounting={k: fmt(v) for k, v in bill.items()},
                    mixed=[[fmt(p), fmt(d/p)] for p, d in groups if p])
        assert F(book['lo']['Four']['bill']) > F(book['hi']['Reuse']['bill'])+F('.001')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
