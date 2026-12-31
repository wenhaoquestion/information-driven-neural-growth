"""Extra two-request loss forced by an empty even site."""
from functools import cache
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
import json

from paths import B, R, S, AB, ZERO, bit, parts, weights, cells, price, stats, stage, improve, symmetric


@cache
def shapes():
    for_each = []
    for g in parts(8):
        gs = cells(g)
        if len(gs) > 4:
            continue
        ignores = sum(1 << u for u in B if g[4*u:4*u+4:2] == g[4*u+1:4*u+4:2])
        lost = [k for k in (0, 1, 4, 5) if g[k] == g[k+2]]
        splits = [m & mask for m in gs for mask in (85, 170) if m & mask]
        for_each.append((gs, ignores, lost, splits))
    return for_each


@cache
def menu(z, u, v, h, g, more):
    a, b = AB[2]
    w = [i*j*k for i in weights(u) for j in weights(z) for k in weights(v)]
    signs = list(product((-1, 1), repeat=3))
    mass, now = stats(w, [a*Z+b*V for U, Z, V in signs])
    _, later = stats(w, [b*(4*Z+3*U) for U, Z, V in signs])
    choices = [{} for _ in range(4)]
    for gs, ignores, lost, splits in shapes():
        fee = price(gs, mass, h)+price(gs, mass, g)
        bill = fee+sum(now[m] for m in gs)
        if more:
            bill += sum(later[m] for m in splits)//16
        count = sum(w[k]+w[k+2] for k in lost)
        for r in range(4):
            if r & ignores == r:
                improve(choices[r], count, bill)
    return choices, sum(w)


@cache
def empty_stage(t, caps, empty, future):
    assert future == symmetric(future)
    h, g, _ = caps
    penalty = min(8*future[1]//7, 8*future[2], future[3])
    assert all(future[j] <= future[j | i] for i, j in product(range(8), repeat=2))
    refs = (None,) if t == 1 else B
    rows = []
    for z, u, v in product(B, refs, refs):
        choices, den = menu(z, u, v, h, g, t < 3)
        rows.append([min(c+penalty*k for k, c in choices[(s | empty) % 4].items())//den
                     for s in range(8)])
    innovation = 63**2*S*(16 if t == 1 else 7)//(16*224**2)
    base = sum(r[0] for r in rows)//len(rows)+innovation
    return base, symmetric(tuple(min(r[k]-r[0] for r in rows) for k in range(8)))


def via(mask, ports):
    total = 0
    for start in (1, 3, 5):
        future = ZERO
        for t in (3, 2, 1):
            j = start+2*(t-1)
            caps = tuple(2+bit(ports, j+d) for d in (1, 2, 3))
            empty = 3*(1-bit(mask, j))+4*(1-bit(mask, j+1))
            if empty & 4:
                cost, future = empty_stage(t, caps, empty, future)
            else:
                cost, future = stage(2, t == 1, caps, empty, future)
            total += cost
    return total


def main():
    from paths import bound
    released = json.loads(Path('prior/88-discovery/layouts.json').read_text())['storage']
    out = []
    for p in range(64):
        row = []
        for m in range(64):
            score = max(via(m, p), bound(2, m, p, True))
            row.append(max(Q(released[m][0]), Q(6453, 1024)+Q(m.bit_count(), 8)+Q(score, S)))
        out.append(dict(floor=min(row), masks=[m for m in range(64) if row[m] == min(row)]))
        if p in (0, 1, 2, 15, 63):
            print('ports', p, 'minimum', float(min(row)), out[-1]['masks'])
            print([(m, round(float(row[m]), 6)) for m in (21, 42, 43, 47, 54, 63)])
    Path('detour.json').write_text(json.dumps(out, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
