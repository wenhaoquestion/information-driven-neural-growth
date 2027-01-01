"""Compare the full fixed and edited trees. Reuse prior bounds only at the same allocation."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name+'.json').read_text())


old = read('prior/282-discovery/bills')
stages = read('allocation')
scores = read('prior/282-discovery/score')
x, q, y, z = Q(3, 4), Q(27, 32), Q(9, 10), Q(27, 28)
a, b = Q(9, 16), Q(7, 16)
C, L = Q(5199, 784), Q(729, 14336)
fee = Q(1, 40)
t0, t1 = map(Q, old['bounds']['t'])
h0, h1 = map(Q, old['bounds']['h'])
scale = (q-x)*(z-q)
above = a*t1+b*C+2*L


def transfer():
    assert a*x+b*z == q and 9*scale/2 == L
    for row in scores.values():
        e = row['costs']
        rates = {}
        for p in (x, q, z):
            u, v = map(Q, e[str(p)]['orders'])
            rates[p] = (1-p)*u+p*v
            assert rates[p] == Q(e[str(p)]['bill'])
        assert rates[q] == a*rates[x]+b*rates[z]+scale*Q(row['curvature'])
    # The previous upper witness at the pooled posterior still loses
    # even against the highest possible optimum on the edit row.
    tested = min(Q(row['costs'][str(q)]['bill']) for row in scores.values())
    assert tested == Q(old['bounds']['u'][1]) > above
    return tested


def floors(m, k):
    table = stages[str(m)]
    return ([Q(table['decline'])] if k < 0 else list(map(Q, table['stationary'])) if not k
            else [Q(table['moving'])+(k-1)*fee])


def decision():
    tested = transfer()
    assert set(stages) == set(old['survivors'])
    assert sum(old['orbits'].values(), []) and sorted(sum(old['orbits'].values(), [])) == list(range(64))
    previous, cases, possible = {}, {}, {}
    rotation = {}
    for key, orbit in old['orbits'].items():
        m = int(key)
        for i in orbit:
            assert m == min(((i << j) | (i >> (6-j))) & 63 for j in (0, 2, 4))
        for k in range(-1, 8):
            _, v, _, prev = map(Q, old['cases'][str((m, k))])
            if k not in old['survivors'].get(key, []):
                assert prev > 0
                previous[m, k] = prev
                continue
            menu = floors(m, k)
            if len(menu) == 6 and m == 63:
                # All three rotations are valid for the same physical instance.
                menu = [max(menu[(i+j) % 6] for j in (0, 2, 4)) for i in range(6)]
            signed = [max(prev, (bill-above)/2) for bill in menu]
            threshold = (16*min(menu)-7*C-32*L)/9
            # Interpolation from x to y for precisely this allocation.
            cap = min(9-b*(h0-C)/scale,
                      (above-Q(3, 8)*t1-Q(5, 8)*v)/((q-x)*(y-q)))
            cases[m, k] = dict(service=menu, signed=signed, needed_t=threshold, K_cap=cap)
            if min(signed) <= 0:
                possible.setdefault(m, []).append(k)
                assert all(f <= 0 for f in signed)
                assert cap >= Q(9, 4) and threshold <= t1
                rotation[m] = orbit
    assert possible == {31: [-1, 0], 63: [-1, 0]}
    low = min(min(r['signed']) for r in cases.values())
    high = (16*tested-9*t0-7*C)/32-L
    assert low < 0 < high
    assert Q(old['differences']['prefix00'][0]) < low
    assert high == Q(old['differences']['prefix00'][1])
    needed = min(r['needed_t'] for r in cases.values())
    assert needed > Q(old['needed_t'])
    # Control for dropping both excesses and using just the normalized opening.
    bare = b*(h0-C)/2+scale*(Q(9, 4)-9)/2
    assert bare < low
    print('Decision', float(low), float(high), 'necessary t', float(needed))
    print('Opening alone', float(bare), 'threshold', float(above), 'witness gap', float((tested-above)/2))
    for (m, k), r in cases.items():
        if k <= 0:
            print(m, k, *[round(float(v), 9) for v in (min(r['service']), min(r['signed']),
                                                         r['needed_t'], r['K_cap'])])
    # Full bill check, two orientations. On B complement all bits before grouping.
    for start, c, t in product((0, 1), (Q(0), fee), (t0, t1)):
        for u in (min(floors(63, -1)), tested):
            delta = (16*u-9*t-7*C)/32-L
            fixed, edit = Q(3, 16)+c, Q(3, 16)+c
            for log in product((0, 1), repeat=3):
                bits = [j ^ start for j in log]
                n = sum(bits)
                weight = Q(3**n+3**(3-n), 128)
                fixed += weight*([C-6, Q(63, 16), u, u][n])
                switch = bits[:2] == [1, 1] and bits[2]
                edit += weight*(C if switch else t if n == 2 else 9*(1-Q(27, 32)**2))
            assert fixed-edit == delta
    result = dict(signed=[low, high], threshold=above, opening=bare, tested=tested,
                  needed_t=needed, survivors=possible, rotations=rotation,
                  cases={str(k): r for k, r in cases.items()})
    Path('decision.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    decision()
