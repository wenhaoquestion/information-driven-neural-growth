"""Scalar prices for paths with the intermediate receiver empty."""
from functools import cache
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
import json

from paths import B, R, S, weights, stats, cells, parts, price, improve, bit

# Row index 4*side + 2*fresh + lag. The side is constant for a short table.
@cache
def options(kind):
    result = []
    for g in parts(4 if kind == 'plain' else 8):
        groups = cells(g)
        if len(groups) > 4:
            continue
        slices = range(0, len(g), 4)
        ignored = [i for i in slices if g[i:i+4:2] == g[i+1:i+4:2]]
        lost = [k for k in range(len(g)) if g[k] == g[k ^ 2]]
        result.append((groups, lost, ignored))
    return result


@cache
def frontier(kind, t, pair, lag, side):
    detour = kind == 'odd'
    w = [i*j*k for i in ((1,) if kind == 'plain' else weights(side))
         for j in (7, 1) for k in weights(lag)]
    s = list(product((0,) if kind == 'plain' else (-1, 1), (-1, 1), (-1, 1)))
    mass, loss = stats(w, [28*x+63*(l+(u if kind == 'even' else 0)) for u, x, l in s])
    _, later = stats(w, [63*(4*x+3*u) for u, x, l in s])
    choices = {}
    for groups, lost, ignored in options(kind):
        fee = sum(price(groups, mass, c) for c in pair)
        cost = fee+sum(loss[k] for k in groups)
        if detour and t < 3:
            cost += sum(later[k & m] for k in groups for m in (85, 170))//16
        drop = sum(sum(w[j:j+4]) for j in ignored)
        improve(choices, (sum(w[k] for k in lost), drop), cost)
    return choices, sum(w)


@cache
def local(kind, t, pair, empty, outgoing):
    if kind == 'innovation':
        return 63**2*S*(16 if t == 1 else 7)//(16*224**2), 0
    refs = (None,) if t == 1 else B
    rows, prices = [], []
    for lag, side in product(refs, (None,) if kind == 'plain' else refs):
        choices, total = frontier(kind, t, pair, lag, side)
        best = min(c+outgoing*d for (d, l), c in choices.items() if not empty or l == total)
        rows.append(best//total)
        if not empty:
            prices.extend((c+outgoing*d-best)//l for (d, l), c in choices.items() if l)
    return sum(rows)//len(rows), min(prices, default=0)


def separate(mask, ports):
    total = 0
    for j in R:
        outgoing = 0
        for t in (3, 2, 1):
            origin = j+2*(t-1)
            empty = not bit(mask, origin)
            kind = 'plain'
            if not bit(mask, origin+1):
                kind = 'odd' if j % 2 else 'even'
            if empty and j % 2 == 0:
                kind = 'innovation'
            caps = tuple(sorted(2+bit(ports, origin+i) for i in (1, 2)))
            base, outgoing = local(kind, t, caps, empty, outgoing)
            total += base
    return total


def main():
    from paths import bound
    from detour import via
    released = json.loads(Path('prior/88-discovery/layouts.json').read_text())['storage']
    records = []
    for p in range(64):
        row = []
        for m in range(64):
            scores = [bound(2, m, p, True), via(m, p), separate(m, p)]
            baseline = Q(6453, 1024)+Q(m.bit_count(), 8)
            row.append(max(Q(released[m][0]), baseline+Q(max(scores), S)))
        records.append(dict(floor=min(row), masks=[m for m in range(64) if row[m] == min(row)]))
        if p in (0, 1, 2, 15, 63):
            print('ports', p, 'minimum', float(min(row)), records[-1]['masks'])
            print([(m, round(float(row[m]), 6)) for m in (21, 42, 43, 47, 54, 63)])
    Path('side.json').write_text(json.dumps(records, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
