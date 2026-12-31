"""Rebuild every phase by set partitions, then check every actual route."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import numpy as np

from cross import S, B, v, ZERO, ID, FOUR, BLIND, shapes, refine, even, odd, var, fee, lost

OLD = Path('prior/112-discovery/prices.txt').read_text().splitlines()[1:]
NEW = json.loads(Path('prices.json').read_text())


@cache
def terms(mask):
    if str(mask) in NEW:
        shift, data = NEW[str(mask)]
    else:
        shift = [S//50]*2
        rows = [list(map(int, line.split())) for line in OLD]
        data = [[t, i, 0 if (mask, i) in ((27, 2), (47, 4)) and t < 3 else m*87//100,
                 a*87//100, b*87//100, c, d*87//100]
                for z, t, i, m, a, b, c, d, *_ in rows if z == mask]
    return [0]+shift+[0], {(t, i): tuple(r) for t, i, *r in data}


@cache
def paired(cf, cj, ch, cg, current, future):
    # Fix r positive separately within each H slice, by reflection.
    # Average over both preceding Y signs instead of fixing one.
    totals = []
    for y in B:
        weights = [v.law(z, y) for r, z, w in product(B, repeat=3)]
        loss = v.loss_fn(weights, [4*z+27*w for r, z, w in product(B, repeat=3)])
        residual = v.loss_fn(weights[::2], [81*r+108*z for r, z in FOUR])
        left = even(1, (0, -y, 0), cf, cj, current, ZERO, False, True, False)
        right = even(1, (0, y, 0), cf, cj, current, ZERO, False, True, False)
        def cost(side, sign):
            return [int(val)+fee(h, weights[:4] if sign == y else weights[3::-1], ch)
                    //sum(weights[:4]) for val, (h, _) in zip(side, shapes(4))]
        h0, h1 = cost(left, -y), cost(right, y)

        @cache
        def support(labels, reverse):
            prices = h0 if reverse else h1
            return min(prices[k] for k in refine(labels))

        candidates = []
        for word, labels in shapes(8):
            if len(word) > 2**ch or len(word) > 2**cg:
                continue
            charge = fee(word, weights, cg)+var(word, loss)+future*lost(word, weights)
            delay = 0
            for w in range(2):
                groups = [tuple(i//2 for i in cell if i % 2 == w) for cell in word]
                delay += var(list(filter(bool, groups)), residual)
            charge += delay//16
            charge += sum(weights[:4])*(support(labels[3::-1], True)+support(labels[4:], False))
            candidates.append(Q(charge, sum(weights)*S))
        totals.append(min(candidates))
    return sum(totals)/2


@cache
def regular(t, cf, cj, ch, cg, here, adj, nxt, other, empty, down, gap, advance, past, show):
    old = (0,) if t == 1 else B
    totals = []
    for u, y, w, xi in product(old, B, old, B):
        # In the second part of the pair use only the ordinary treatment.
        first = even(1 if show else t, (u, y, w), cf, cj, here, nxt, empty, down,
                     False, advance, past, show)
        second = odd(y, w, xi, ch, cg, adj[0], adj[2], other[2])
        totals.append(min(int(first[k])+second[k] for k in ID if not gap or BLIND[k]))
    return Q(sum(totals), S*len(totals))


def phase(mask, t, loc, dest):
    shift, rows = terms(mask)
    empty = [not (mask & (1 << j)) for j in range(6)]*2
    result = Q(0)
    for i in (0, 2, 4):
        j, k = (i+2) % 6, (i+4) % 6
        caps = (2+(loc == i+1), 2+(dest == j), 2+(loc == j), 2+(dest == j+1))
        if t == 1 and (mask, i) in ((27, 0), (47, 2)):
            result += paired(*caps, rows[t, i], rows[2, k][2])
        else:
            result += regular(t, *caps, rows[t, i], rows[t, j], rows.get((t+1, j), ZERO),
                              rows.get((t+1, k), ZERO), empty[i], empty[j], empty[i+1],
                              shift[t], shift[t-1], t == 2 and (mask, i) in ((27, 2), (47, 4)))
    return result


def main():
    ledger = json.loads(Path('relay.json').read_text())
    unit = 32*S
    sites = np.indices((6,)*6).reshape(6, -1)
    moves = (sites[1:] != sites[:-1]).sum(axis=0)
    seen = set()
    cheapest = {}
    for label, case in ledger['cases'].items():
        m = int(label)
        for d in (0, 2, 4):
            seen.add(((m << d) | (m >> (6-d))) & 63)
        base = 12-3-36*Q(1, 20)**2-27*Q(27, 80)**2+Q(m.bit_count(), 8)
        no = [phase(m, t, -1, -1) for t in (1, 2, 3)]
        assert no == list(map(Q, case['narrow']))
        votes = {'decline': base+sum(no)}
        assert votes['decline'] == Q(case['decline'])
        paid = np.full(moves.shape, int(base*unit), dtype=np.int64)+(moves+1)*(unit//40)
        relaxed = base+Q(2, 40)
        for j in range(3):
            vals = [phase(m, j+1, x, y) for x, y in product(range(6), repeat=2)]
            assert vals == list(map(Q, case['locations'][j])), (m, j)
            assert all((x*unit).denominator == 1 for x in vals)
            paid += np.array([int(x*unit) for x in vals])[sites[2*j]*6+sites[2*j+1]]
            relaxed += min(vals)
        assert Q(case['moving_floor']) == relaxed <= Q(int(paid[moves > 0].min()), unit)
        assert [Q(int(x), unit) for x in paid[moves == 0]] == list(map(Q, case['constant']))
        votes.update(moving_floor=relaxed, constant=Q(int(paid[moves == 0].min()), unit))
        for key, value in votes.items():
            cheapest[key] = min(value, cheapest.get(key, value))
    assert seen == set(range(64))
    for key, value in cheapest.items():
        assert value == Q(ledger['summary'][key]['low'])
    print('Checked 24 orbits, all 2664 phase costs and all six-slot schedules.')


if __name__ == '__main__':
    main()
