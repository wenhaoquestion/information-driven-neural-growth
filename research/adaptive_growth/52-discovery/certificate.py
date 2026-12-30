"""Exact finite certificate for the formula at every persistence and site price."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
import json
from math import lcm
from pathlib import Path

import numpy as np

D = 4 * 28**2
POST = (1, 7, 21, 27)
WEIGHTS = (7, 9, 9, 7)
NET = D * 33 // 14  # saving if the 111 edit were made without any storage
HERE = Path(__file__).resolve().parent


def gains(a):
    """Coefficients on (x, y, c, 1), in units 1/D. Masks 0, 21 and 63."""
    return [(0, 0, 0, 0), (18*a*a, 6*a*a, -3*D, 0), (27*a*a, 0, -6*D, 0)]


def difference(u, v):
    return tuple(a-b for a, b in zip(u, v))


def det(rows):
    (a, b, c), (d, e, f), (g, h, i) = rows
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)


def vertices():
    # All supporting planes, including redundant comparisons. Cramer's rule.
    planes = {(1, 0, 0, -1), (0, 1, 0, 0), (1, -1, 0, 0),
              (0, 0, 1, 0), (0, 0, 1, -12)}
    for a in POST:
        planes.update(difference(u, v) for u, v in combinations(gains(a), 2))
    for u, v in product(gains(27), gains(1)):
        planes.add(difference(u, (*v[:3], NET)))
    result = set()
    for rows in combinations(sorted(planes), 3):
        columns = list(zip(*rows))
        den = det(columns[:3])
        if not den:
            continue
        xyz = []
        for i in range(3):
            mat = columns[:3]
            mat[i] = tuple(-a for a in columns[3])
            xyz.append(Q(det(mat), den))
        x, y, c = xyz
        if 0 <= y <= x <= 1 and 0 <= c <= 12:
            result.add((x, y, c))
    return sorted(result)


def proposal(x, y, c):
    def best(a):
        return max((b*x + d*y + e*c + f) / D for b, d, e, f in gains(a))
    fixed = Q(1293, 224) - sum(w*best(a) for w, a in zip(WEIGHTS, POST)) / 32
    advantage = Q(33, 14) - best(27) + best(1)
    return fixed, fixed - Q(7, 32)*max(0, advantage), advantage


def useful(g, source, dest):
    return g[source] == dest or g[g[source]] == dest


def profiles():
    """Reconstruct all ages by synchronous bitset broadcasts, one bit per source."""
    layouts = list(permutations(range(6)))
    count = len(layouts)
    pred = np.argsort(layouts, axis=1)
    take = np.arange(count)[:, None, None]
    masks = np.arange(64)[None, :, None]
    paid = (np.arange(64)[None, :, None] >> np.arange(6)) & 1
    reach = np.broadcast_to(1 << np.arange(6), (count, 64, 6))
    # Forward a pulse at time zero. Other requests inject no copies of that pulse.
    coeff = np.zeros((4, count, 64, 4), dtype=np.int64)
    coeff[..., 0] = 12*D
    seen = np.zeros_like(reach)
    g0 = (1, 2, 3, 4, 5, 0)
    g1 = (1, 4, 3, 0, 5, 2)
    for age in range(4):
        for _ in range(2):
            reach = reach | reach[take, masks, pred[:, None, :]]
        new = reach & ~seen
        seen |= reach
        for source in range(6):
            for dest in range(6):
                if not (useful(g0, source, dest) or useful(g1, source, dest)):
                    continue
                hits = (new[:, :, dest] >> source) & 1
                for k, a in enumerate(POST):
                    alpha = (28-a)*useful(g0, source, dest) + a*useful(g1, source, dest)
                    coeff[k, :, :, age] -= hits * (4-age) * alpha**2
        reach = reach * paid

    for g, posterior in ((g0, POST), (g1, POST[::-1])):
        idx = layouts.index(g)
        for k, a in enumerate(posterior):
            base = 9*D - 36*(28-a)**2
            for mask, (b, d, _, _) in zip((0, 21, 63), gains(a)):
                assert tuple(coeff[k, idx, mask]) == (base, -b, -d, 0)
    succ = np.array(layouts)
    edits = (succ[:, None] != succ[None, :]).sum(axis=-1)
    return coeff, edits


def verify(coeff, edits, x, y, c):
    scale = lcm(x.denominator, y.denominator, c.denominator)
    unit = D * scale
    assert 96*128*unit < 2**63
    # Extend x^2 to y, then relax x^3 up to y for the lower bound.
    cost = coeff @ [scale, int(x*scale), int(y*scale), int(y*scale)]
    cost += np.array([m.bit_count() for m in range(64)]) * int(c*unit)
    retain = cost.min(axis=2)
    fixed = np.array(WEIGHTS) @ retain
    # Enumerate each initial and each possible designated log for a mandatory edit.
    changes = edits * (2*unit)
    anytime = []
    changed = []
    for k in range(4):
        bill = changes + retain[k]
        anytime.append(bill.min(axis=1))
        np.fill_diagonal(bill, np.iinfo(np.int64).max)
        changed.append(bill.min(axis=1))
    forced = []
    for log in product((0, 1), repeat=3):
        k = sum(log)
        weight = 3**k + 3**(3-k)  # over 128
        forced.append(sum(4*w*v for w, v in zip(WEIGHTS, anytime))
                      + weight * (changed[k] - anytime[k]))
    f = Q(int(fixed.min()), 32*unit) + Q(3, 16)
    m = Q(int(np.min(forced)), 128*unit) + Q(3, 16)
    pf, pe, advantage = proposal(x, y, c)
    assert f == pf and min(f, m) == pe, (x, y, c, f, m, pf, pe)
    assert (m > f) == (advantage < 0) and (m == f) == (advantage == 0)
    return f, m, advantage


def main():
    coef, edits = profiles()
    points = vertices()
    rows = [list(map(str, (*p, *verify(coef, edits, *p)))) for p in points]
    print(len(rows), 'vertices checked')
    for c, x in [(Q(0), Q(44, 117)), (Q(1, 8), Q(3248, 6561)), (Q(421, 392), Q(1))]:
        assert proposal(x, x*x, c)[2] == 0
    for row in json.loads((HERE / 'scores.json').read_text()):
        x, c = Q(row['r'])**2, Q(row['c'])
        f, e, adv = proposal(x, x*x, c)
        assert (f, e) == (Q(row['fixed']['total']), Q(row['editable']['total']))
        assert (adv < 0) == (f < Q(row['search_requires_change']))
    result = dict(columns=['x', 'y', 'c', 'lower_F', 'lower_M', 'advantage_111'], vertices=rows)
    (HERE / 'vertices.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
