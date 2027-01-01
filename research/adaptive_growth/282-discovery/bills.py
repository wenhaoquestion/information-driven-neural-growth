"""Full costs. The signed differences compare optimized fixed rows with the actual edit."""
from fractions import Fraction as Q
from pathlib import Path
import json

x, q, y, z = Q(3, 4), Q(27, 32), Q(9, 10), Q(27, 28)
L, A = Q(729, 14336), Q(243, 8960)
C = Q(5199, 784)
fixed = Q(3, 16)+(7*(C-6)+9*Q(63, 16))/32


def read(file):
    return json.loads(Path(file+'.json').read_text())


prior = read('prior/269-discovery/decision')
old = read('prior/236-discovery/relay')['cases']
new = read('prior/269-discovery/service')['grouped']
scalar = read('prior/269-discovery/prices')['9/10']['cases']
prices = read('prior/248-discovery/prices')
scores = read('score')
stage = read('prior/248-discovery/maps')['cells']


def upper(p):
    return min(Q(row['costs'][str(p)]['bill']) for row in scores.values())


def floors(rep, k):
    r = str(rep)
    fee = Q(k+1, 40)
    # k=-1 declines. k>=0 counts all moves. Relax their locations for k>0.
    a = old[r]
    before = (Q(a['decline']) if k < 0 else min(map(Q, a['constant'])) if k == 0
              else Q(a['moving_floor'])+Q(k-1, 40))
    v = max(before, Q(scalar[rep]['floor'])+fee)
    if r in new:
        b = new[r]
        v = max(v, Q(b['decline']) if k < 0 else Q(b['stable']) if k == 0
                else Q(b['lease'])+Q(k, 40))
    old_v = v
    if rep == 47 and k < 0:
        v = max(v, Q(read('bridge')['mask47']))
    return old_v, v, Q(prices[str(q)]['cases'][rep]['floor'])+fee


def prefix(t, u):
    return (16*u-9*t-7*C)/32-L


def agreement(t, v):
    return (10*v-3*t-7*C)/32+A-L


def edit(t):
    return fixed+(9*t+7*C)/32+L


def pooled(t, v, k):
    r = (q-x)/(y-x)
    assert r == Q(5, 8)
    return (1-r)*t+r*v+k*(q-x)*(y-q)


def main():
    t0, t1 = Q(prices[str(x)]['minima']['floor']), upper(x)
    u1, v1 = upper(q), upper(y)
    G = list(map(Q, prior['gain_full']))
    h0, h1 = [C+32*g/7 for g in G]
    assert h1 == upper(z)
    win_u, win_v = map(Q, prior['sufficient_strict_floors'])
    assert prefix(t1, win_u) == agreement(t1, win_v) == 0
    # Orbit reduction and all movement classes, including redundant initial moves.
    orbits = {}
    for m in range(64):
        rep = min(((m << i) | (m >> (6-i))) & 63 for i in (0, 2, 4))
        assert Q(scalar[rep]['floor']) == Q(scalar[m]['floor'])
        for p in (x, q):
            cases = prices[str(p)]['cases']
            assert Q(cases[m]['floor']) == Q(cases[rep]['floor'])
        orbits.setdefault(rep, []).append(m)
    assert set(orbits) == set(map(int, old))
    table = {}
    remaining = {}
    for m in sorted(orbits):
        for k in range(-1, 8):
            previous, v, u = floors(m, k)
            # If the same policy serves q, it can also serve x and y.
            margin = max(prefix(t1, u), prefix(t1, pooled(t1, v, Q(9, 4))))
            table[m, k] = (previous, v, u, margin)
            if margin <= 0:
                remaining.setdefault(m, []).append(k)
    v0 = min(r[1] for r in table.values())
    assert win_v < min(r[0] for r in table.values()) < v0
    low = min(r[3] for r in table.values())
    assert low == prefix(t1, pooled(t1, v0, Q(9, 4)))
    assert low == agreement(t1, v0)-A+Q(9, 8)*(q-x)*(y-q)
    assert G[0] > 0 and (q-x)*(z-q)*9/2 == L
    guard = t1+low*32/3
    gaps = dict(agreement=[agreement(t1, v0), agreement(t0, v1)],
                prefix00=[low, prefix(t0, u1)], retain11=G)
    assert gaps['agreement'][0] > 0 and low < 0 < gaps['prefix00'][1]
    u0 = max(Q(prices[str(q)]['minima']['floor']), pooled(t0, v0, Q(9, 4)))
    bounds = dict(t=[t0, t1], u=[u0, u1], v=[v0, v1], h=[h0, h1])
    # Check the pooled inequalities against the old sign examples, as interpolation
    # tests only. They need not describe the same optimizer or any service policy.
    stress = []
    for example in prior['interval_stress_only']:
        vals = example['values']
        k = example['curvature']
        t, u, v, h = [Q(vals[str(p)]) for p in (x, q, y, z)]
        assert all(a <= val <= b for val, (a, b) in zip((t, u, v, h), bounds.values()))
        assert u == pooled(t, v, k)
        assert all(Q(value) <= upper(p) for p, value in vals.items())
        assert prefix(t, u) == 7*(h-C)/32+(k-9)*(q-x)*(z-q)/2
        assert agreement(t, v) > 0
        stress.append([k, prefix(t, u), agreement(t, v)])
    assert stress[0][1] < 0 < stress[1][1]
    bills = {}
    for c in (Q(0), Q(1, 40)):
        bills[str(c)] = dict(
            edit=[edit(t)+c for t in (t0, t1)],
            prefix00=[fixed+v/2+c for v in (u0, u1)],
            agreement=[fixed+(6*t+10*v)/32+A+c for t, v in ((t0, v0), (t1, v1))],
            retain11=[edit(t)+c+g for t, g in ((t0, G[0]), (t1, G[1]))])
    for t in (t0, t1):
        assert edit(t)+agreement(t, v0) == fixed+(6*t+10*v0)/32+A
        assert edit(t)+prefix(t, u1) == fixed+u1/2
    assert 7*(h0-C)/32 == G[0]
    data = dict(bounds=bounds, differences=gaps, bills=bills, needed_t=guard,
                weak_prefix_floor=prefix(t1, u0), stress=stress, survivors=remaining,
                orbits=orbits, minima=[key for key, r in table.items() if r[1] == v0],
                cases={str(k): row for k, row in table.items()})
    Path('bills.json').write_text(json.dumps(data, default=str, indent=2)+'\n')
    for k, row in {**bounds, **bills['0']}.items():
        print(k, list(map(float, row)))
    print('Intervals', {k: list(map(float, v)) for k, v in gaps.items()})
    print('Minima', data['minima'], 'necessary t', float(guard), 'survivors', remaining)
    print('Stress', [list(map(float, row)) for row in stress])


if __name__ == '__main__':
    main()
