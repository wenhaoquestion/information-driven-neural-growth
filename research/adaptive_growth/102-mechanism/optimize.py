"""Solve the reduced classes at both endpoints using integer affine bills."""
from fractions import Fraction as F
from itertools import product
import json
from verify import C, E, SIGN, CONTROL, load

CLUE = F('.020')
PRICES = [F(x) for x in ('0', '.001', '.010', '.100')]
# A common integer scale covers 12-decimal cells, 2/3, integer scores and clue masses.
UNIT = 3*10**12*990000
NAMES = ('P', 'S', 'PP', 'PS', 'SP', 'SS')


def scaled(x):
    z = x*UNIT
    assert z.denominator == 1
    return z.numerator


def options(i):
    p = F(i, 100)
    q = F('.28')+F('.44')*p
    for name in NAMES:
        replies = ([(1, p)] if len(name) == 1 else
                   [(q, F('.72')*p/q), (1-q, F('.28')*p/(1-q))])
        yield [(F(w), r, int(a == 'P')) for (w, r), a in zip(replies, name)]


def branch(rows, basis, side, r, axis):
    """Return single and pair risks, and unnormalized contributions per first pair."""
    o, h = rows[min(r, 1-r)]
    def take(table, key):
        return table[key+'_'+side]
    # Symmetry at 1/2 is imposed by intersection where convenient.
    join = min if side == 'hi' else max
    single = take(o, 'minus')
    if r == F(1, 2):
        single = join(single, take(o, 'plus'))
    if basis == 'O':
        groups = [(take(o, s+'_p'), F(2, 3)*take(o, s+'_d')) for s in ('pos', 'neg')]
        if r == F(1, 2):
            groups = [tuple(map(join, zip(*groups)))]*2
        if r > F(1, 2):
            groups.reverse()
        assert sum(p for p, t in groups) < 1
        return single, take(o, 'pair'), (0, 0, *groups[0], *groups[1])
    # HL/LH always convert. HH always keeps, giving the new task a single.
    mixed = take(h, 'hl_e0')+take(h, 'lh_e1')
    hh = take(h, 'hh_p')
    ll = take(h, 'll_p')
    which = axis if r <= F(1, 2) else 1-axis
    t = take(h, 'll_e'+str(which))
    if r == F(1, 2):
        t = join(t, take(h, 'll_e'+str(1-which)))
    assert hh+ll < 1 and ll > 0 and t < C*ll
    return single, take(h, 'risk'), (mixed, hh, ll, t)


def menus(rows, basis, side, price, axis):
    cache = {}
    menus = []
    for i in range(1, 100):
        choices = []
        for j, acts in enumerate(options(i)):
            mse = count = F(0)
            old = [F(0)]*(6 if basis == 'O' else 4)
            for w, r, pair in acts:
                if r not in cache:
                    cache[r] = branch(rows, basis, side, r, axis)
                s, p, effects = cache[r]
                mse += w*(p if pair else s)
                if pair:
                    count += w
                    old = [t+w*y for t, y in zip(old, effects)]
            pre = mse+CLUE*(j >= 2)+SIGN*(1-count)+price*count
            # Sum over scores directly gives an aggregate in units of UNIT.
            choices.append(tuple(scaled(x/99) for x in (pre, count, mse, *old)))
        menus.append(choices)
    return menus


def line(m, price):
    """Optimal second line at price. Prefer no conversion when needed."""
    a = b = 0
    for choices in m:
        j = min(range(6), key=lambda j: (choices[j][0]+price*choices[j][1],
                                        j >= 2, choices[j][1] if price > 0 else -choices[j][1]))
        a += choices[j][0]
        b += choices[j][1]
    return a, b


def h(m, price):
    a, b = line(m, price)
    return F(a+price*b, UNIT)


def pieces(m, start):
    """Sum active lines on successive open intervals by sweeping their crossings."""
    events = {}
    for choices in m:
        lines = [z[:2] for z in choices]
        cuts = {start, C}
        for (a, b), (c, d) in product(lines, repeat=2):
            if b > d:
                x = F(c-a, b-d)
                if start < x < C:
                    cuts.add(x)
        u = v = 0
        for x, y in zip(sorted(cuts), sorted(cuts)[1:]):
            a, b = min(lines, key=lambda z: z[0]+z[1]*(x+y)/2)
            if (a, b) != (u, v):
                da, db = events.get(x, (0, 0))
                events[x] = da+a-u, db+b-v
                u, v = a, b
    anchor = scaled(h(m, start))
    out = []
    a = b = 0
    for cut, (da, db) in sorted(events.items()):
        if out:
            assert da+db*cut == 0 and db < 0
        a += da
        b += db
        alpha = a+start*b-anchor
        assert alpha.denominator == 1 and alpha >= 0
        out.append((int(alpha), b))
    if start == 0 and out[0][1] < UNIT:
        out.insert(0, (0, UNIT))  # converting even when no slot is needed
    return out


def optimize(m, basis):
    anchor = E if basis == 'O' else F(0)
    curves = pieces(m, anchor)
    h0 = scaled(h(m, F(0)))
    premium = scaled(h(m, anchor))-h0
    forced = scaled(h(m, C))-h0
    table = [[((pre+loss+t)*UNIT+n*premium+ph*forced, *cells)
              for pre, n, loss, t, ph, *cells in choices] for choices in m]
    best = None
    for a, b in curves:
        blocks = [[(row[0]+row[1]*a+row[2]*b, *row[3:]) for row in choices]
                  for choices in table]
        for c, d in (curves if basis == 'O' else [(0, 0)]):
            if basis == 'O':
                selected = [min((z+p*c+t*d, j) for j, (z, p, t) in enumerate(block))
                            for block in blocks]
            else:
                selected = [min((z, j) for j, (z,) in enumerate(block)) for block in blocks]
            value = sum(x for x, j in selected)
            if best is None or value < best[0]:
                best = (value, [j for x, j in selected])
    return F('.604')+F(h0, UNIT)+F(best[0], UNIT**2), best[1], len(curves)


def segments(plan):
    parts = []
    a = 0
    for i, j in enumerate(plan, 1):
        if i == 99 or plan[i] != j:
            parts.append(f'{a+1}-{i} {NAMES[j]}')
            a = i
    return ', '.join(parts)


def classes():
    yield 'fixed O', 'O', F(0)
    yield 'fixed H', 'H', F(0)
    for f in PRICES:
        yield f'adaptive {float(f):.3f}', 'O', f


def run():
    rows = load()
    released = json.loads((CONTROL/'bills.json').read_text())['4']
    out = {}
    for name, basis, price in classes():
        out[name] = {}
        for side in ('lo', 'hi'):
            results = [optimize(menus(rows, basis, side, price, axis), basis)
                       for axis in range(2 if basis == 'H' else 1)]
            assert results[0][0] == results[-1][0]  # reflected LL choices
            bill, plan, size = results[0]
            if basis == 'O' and price == 0:
                control = released[side]['Reuse']
                assert abs(bill-F(control['bill'])) < F('1.1e-11')
                assert ' '.join(NAMES[j] for j in plan) == control['first']
            value = bill+(-1 if side == 'lo' else 1)*F('1e-11')
            out[name][side] = dict(bill=f'{float(value):.12f}', pieces=size, first=segments(plan))
    assert out['fixed O'] == out['adaptive 0.000']
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    run()
