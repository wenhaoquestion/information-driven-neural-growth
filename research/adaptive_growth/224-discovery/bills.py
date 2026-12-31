"""Assemble the option values, compare to ordered-log choices and audit the extrema."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

import numpy as np

FEE, CHANGE = Q(1, 40), Q(1, 40)
C = Q(5199, 784)
Z = Q(0)
LOG = list(product(range(2), repeat=3))
EASY = (Q(495, 784), Q(63, 16))


def read(name):
    return json.loads(Path(name+'.json').read_text())


def L(a, b):
    return Q(3, 16)+(7*(EASY[0]+b)+9*(EASY[1]+a))/32


def check_routes():
    data = read('proof')
    end = read('routes')
    g = np.indices((6,)*6).reshape(6, -1)
    count = np.sum(np.diff(g, axis=0) != 0, axis=0)
    scale = data['scale']
    # Start at each price template and push all three rotations to
    # the physical masks and schedules. The template rotates as a unit.
    costs = np.zeros((64, 6**6), dtype=np.int64)
    for name, val in data['phases'].items():
        m = int(name)
        pre = (Q(5589, 1024)+Q(m.bit_count(), 8))*scale
        assert pre.denominator == 1
        tab = np.array(val)
        score = int(pre)+tab[0, g[0], g[1]]+tab[1, g[2], g[3]]+tab[2, g[4], g[5]]
        assert Q(int(score.min()), scale) > 6
        for d in (0, 2, 4):
            mask = ((m << d) | (m >> (6-d))) & 63
            ix = np.ravel_multi_index(tuple((g+d) % 6), (6,)*6)
            costs[mask, ix] = np.maximum(costs[mask, ix], score)
    assert costs.min() > 0
    for source in (data, end):
        for seq, item in source.get('tests', {}).items():
            lower = Q(6357, 1024)+sum(map(Q, item['phases']))
            assert lower == Q(item['low']) and (lower*scale).denominator == 1
            for d in (0, 2, 4):
                k = np.ravel_multi_index(tuple((int(i)+d) % 6 for i in seq), (6,)*6)
                costs[63, k] = max(costs[63, k], int(lower*scale))
        for name, row in source['rows'].items():
            num = int(name) if name.isdigit() else 0
            ix = np.flatnonzero((count == num) & (True if name.isdigit() else
                                                g[0] % 2 == int(name == 'odd')))
            a = costs[:, ix]
            b = a.min()
            assert Q(int(b), scale) == Q(row['low']) == Q(row['with_moves'])-num*CHANGE
            assert len(ix) == row['count']
            ties = {}
            for i, j in zip(*np.where(a == b)):
                label = ''.join(map(str, g[:, ix[j]]))
                ties.setdefault(label, []).append(int(i))
            assert ties == row['ties']
    return end['rows']


def prior():
    law = read('prior/88-discovery/layouts')
    assert tuple(map(Q, law['retain'][:2])) == EASY
    assert list(map(Q, law['require_edit'])) == [Q(943, 112), Q(169, 16), Q(159, 16), C]
    assert C == 3*2+EASY[0]
    assert all(a < Q(b) for a, b in zip(EASY+(Q(135, 16),), law['require_edit']))
    run = read('prior/212-discovery/replay')
    costs = {}
    for n in (2, 3):
        w = read('prior/212-discovery/search')[str(n)]['winners']
        d = {}
        for label, row in w.items():
            rec = run[str(n)][row['six']]
            odds = 3 if n == 2 else 27
            loss = sum((Q(x)+odds*Q(y))/(1+odds) for step in rec['losses'] for x, y in step)
            paid = sum(Q(v) for fees in rec['fees'] for v in fees)
            v = loss+paid/40+Q(6, 8)
            assert v == Q(row['bill']) == Q(rec['bill'])
            d[label] = v+CHANGE*rec['moves']
        assert d['even'] == d['0'] == min(d.values())
        costs[n] = d
    vals = (costs[2]['none'], costs[3]['none'], costs[2]['0'], costs[3]['0'])
    assert L(*vals[:2]) < Q(law['other_editable']) == Q(607077, 114688)
    return vals


def direct(vals, x, editable):
    t, h, T, H = vals
    decline, buy, lease = [Q(3, 16)]*3
    choices = []
    for log in LOG:
        k = sum(log)
        prob = Q(3**k+3**(3-k), 128)
        no, yes = (EASY+(t, h))[k], (EASY+(T, H))[k]
        if editable and k == 3:
            no, yes = min(C, no), min(C, yes)
        decline += prob*no
        buy += prob*yes
        lease += prob*min(no, yes+x)
        choices.append('both' if no == yes+x else 'lease' if no > yes+x else 'decline')
    return dict(decline=decline, purchase=min(decline, buy+x), lease=lease,
                per_log=choices, upfront='both' if decline == buy+x else
                'buy' if decline > buy+x else 'decline')


def test(vals, x):
    t, h, T, H = vals
    b, d, s = C-H, h-C, t-T
    p = (9*s+7*b)/32
    f, e = [direct(vals, x, flag) for flag in (False, True)]
    assert f['lease'] == L(min(t, x+T), min(h, x+H))
    assert e['lease'] == L(min(t, x+T), min(C, x+H))
    assert all(r['lease'] <= r['purchase'] <= r['decline'] for r in (f, e))
    gain = {k: f[k]-e[k] for k in ('decline', 'lease', 'purchase')}
    assert gain['lease'] == Q(7, 32)*min(d, max(Z, x-b))
    assert gain['purchase'] == min(7*d/32, max(Z, x-p))
    return dict(price=x, fixed=f, edit=e, gain=gain)


def main():
    profiles = check_routes()
    t, h, T, H = vals = prior()
    h_min = C+Q(6193569, 78400000000)
    H_min = Q(profiles['0']['low'])
    T_min = Q(read('prior/200-discovery/side')[63]['floor'])
    assert T_min == Q('7.283440646072') <= T <= t
    assert H_min <= H < C < h_min < H_min+FEE <= H+FEE
    assert min(Q(profiles[str(i)]['with_moves']) for i in range(1, 6)) > H
    b, d, s = C-H, h-C, t-T
    p, q = (9*s+7*b)/32, 9*s/25
    assert 0 < b < p < q < b+d < FEE and p+7*d/32 < FEE
    # Check both comparative directions at exact rational prices.
    points = sorted({Z, b, p, q, s, p+7*d/32, b+d, FEE})
    grid = sorted(points+[(i+j)/2 for i, j in zip(points, points[1:])])
    family = [test(vals, x) for x in grid]
    assert test(vals, p)['gain']['lease'] > test(vals, p)['gain']['purchase'] == 0
    assert test(vals, s)['gain']['lease'] < test(vals, s)['gain']['purchase']
    ranges = dict(lease_cutoff=[b, C-H_min],
                  purchase_cutoff=[7*b/32, (9*(t-T_min)+7*(C-H_min))/32],
                  lease_margin=H_min+FEE-C,
                  fixed=[L(T_min, h_min), L(t, h)], edit=[L(T_min, C), L(t, C)],
                  lease_gain=[7*(h_min-C)/32, 7*d/32], upfront_gain=[Z, 7*d/32])
    for key, v in ranges.items():
        print(key, list(map(float, v)) if isinstance(v, list) else float(v))
    for x in (p, q, s, FEE):
        print('restricted', float(x), {k: float(v) for k, v in test(vals, x)['gain'].items()})
    result = dict(bounds=ranges, released=dict(t=t, h=h, T=T, H=H,
                  lease=b, upfront=p, cross=q, second=s, points=points, tests=family))
    Path('bills.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
