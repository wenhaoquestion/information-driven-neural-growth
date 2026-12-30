"""Conditional prefix bounds for a two-hop path, with a second prediction deadline."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

SIGNS = (-1, 1)
PAIRS = list(product(SIGNS, repeat=2))
SITES = range(6)
PRICE = Q(1, 40)


def paths():
    """Maximal information flow with all registers, deleting one send at a time."""
    def propagate(drop):
        state = [set() for i in SITES]
        before, out = {}, {}
        for t in range(4):
            for j in SITES:
                state[j].add((j, t))
            for hop in (1, 2):
                sent = []
                for i in SITES:
                    key = t, hop, i
                    before[key] = state[(i+1) % 6]
                    sent.append(set() if key == drop else state[i])
                state = [state[i] | sent[i-1] for i in SITES]
            for i in SITES:
                out[i, t] = state[i].copy()
        return before, out

    before, full = propagate(None)
    tested = set()
    for j, t in product(SITES, (1, 2, 3)):
        pair = {(j, t), ((j-2) % 6, t-1)}
        now = (j+2) % 6, t
        future = (j+4) % 6, t+1
        assert pair <= full[now]
        assert ((j-2) % 6, t) not in full[now]
        for h in (1, 2):
            key = t, h, (j+h-1) % 6
            assert key not in tested
            tested.add(key)
            assert not (before[key] & pair)
            assert ((j-2) % 6, t) not in before[key]
            _, removed = propagate(key)
            assert not (removed[now] & pair)
            if t < 3:
                assert (j, t) in full[future] - removed[future]
                assert (j, t+1) not in full[future]
    assert len(tested) == 36


def partitions(cells=()):
    if len(cells) == 4:
        yield cells
    else:
        for c in range(max(cells, default=-1)+2):
            yield from partitions(cells+(c,))


def extra(weights):
    """Compressed binary trees on at most four leaves, with a mandatory bit."""
    w = sorted(weights, reverse=True)
    options = {1: [(1,)], 2: [(1, 1)], 3: [(1, 2, 2)],
               4: [(2, 2, 2, 2), (1, 2, 3, 3)]}
    return min(sum(q*(d-1) for q, d in zip(w, depths)) for depths in options[len(w)])


def variance(rows, target, key):
    mass, first, second = {}, {}, 0
    for x, u, cell, q in rows:
        z = target(x, u)
        tag = key(cell, u)
        mass[tag] = mass.get(tag, 0)+q
        first[tag] = first.get(tag, 0)+q*z
        second += q*z*z
    return second-sum(first[c]**2/mass[c] for c in mass)


@cache
def options(p, first):
    # Prefixes reduced to last signs. Old sample at t=1 is initially fair.
    contexts = []
    for x0, u0 in product(SIGNS, (0,) if first else SIGNS):
        prob = [Q(7 if x == x0 else 1, 8)*Q(7 if u == u0 else 1, 2 if first else 8)
                for x, u in PAIRS]
        assert sum(prob) == 1
        lines = []
        for cells in partitions():
            rows = [(x, u, c, q) for (x, u), c, q in zip(PAIRS, cells, prob)]
            e = extra([sum(q for c, q in zip(cells, prob) if c == a) for a in set(cells)])
            now = variance(rows, lambda x, u: ((1-p)*x + Q(3, 4)*p*u)/2,
                           lambda c, u: c)
            later = variance(rows, lambda x, u: Q(3, 8)*p*x, lambda c, u: (c, u))
            assert (now == 0) == (len(set(cells)) == 4)
            if now == 0:
                assert e == (Q(11, 16) if first else Q(23, 64))
            lines.append((now, later, 2*e))
        assert len(lines) == 15
        contexts.append(lines)
    return contexts


@cache
def path_bound(p, first, a, b, price):
    contexts = options(p, first)
    return sum(min(a*r + b*s + price*n for r, s, n in lines)
               for lines in contexts)/len(contexts)


def bound(masks, k, price, a2, a3):
    """Split each squared residual across two consecutive paths."""
    p = (Q(3, 4), Q(27, 28))[k-2]
    single = joint = 0
    for t, (a, b) in enumerate([(1, 1-a2), (a2, 1-a3), (a3, 0)], 1):
        single += path_bound(p, t == 1, a, 0, price)
        joint += path_bound(p, t == 1, a, b, price)
    values = []
    for m, row in enumerate(masks):
        sites = {i for i in SITES if m >> i & 1}
        n = sum((i+2) % 6 in sites for i in sites)
        values.append(Q(row[k-2]) + (len(sites)-n)*single + n*joint)
    return min(values), values.index(min(values)), single, joint


def main():
    paths()
    bills = json.loads(Path('bills.json').read_text())
    layouts = json.loads(Path('layouts.json').read_text())
    # Convenient valid weights found by scanning sixteenths. Optimality unnecessary.
    result = {}
    row = list(map(Q, layouts['retain']))
    for k, a2, a3 in [(2, Q(5, 16), Q(12, 16)), (3, Q(6, 16), Q(10, 16))]:
        lower, mask, single, joint = bound(layouts['storage'], k, PRICE, a2, a3)
        wide = row[k]
        full, tail = [bills[name][f'k{k}'] for name in ('full', 'tail')]
        min_bits = 12*(Q(11, 16) + 2*Q(23, 64))
        assert Q(full['loss']) + Q(full['store']) == wide
        assert min_bits == Q(full['extras']) == Q(135, 8)
        assert Q(tail['extras']) == min_bits - 9*Q(23, 64) == Q(873, 64)
        p = Q((21, 27)[k-2], 28)
        assert Q(tail['loss']) - Q(full['loss']) == 9*(1-p)**2*Q(7, 64)
        assert wide < lower <= Q(tail['bill']) < wide + PRICE*min_bits == Q(full['bill'])
        result[f'k{k}'] = dict(weights=[1, a2, a3], single=single, joint=joint,
                               minimizing_mask=mask, lower=lower, upper=tail['bill'],
                               wide_min_bits=min_bits)
        row[k] = lower
    lower = Q(3, 16)+sum(a*b for a, b in zip((7, 9, 9, 7), row))/32
    upper = Q(bills['tail']['mean_bill'])
    assert lower < upper == Q(355707, 71680)
    assert upper < Q(layouts['other_editable'])
    result.update(lower=lower, upper=upper)
    Path('bounds.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    print('Both optima lie in', lower, 'through', upper)


if __name__ == '__main__':
    main()
