"""Check the price statement from all eight logs, without importing the solver."""
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path


def read(name):
    return json.loads(Path(name+'.json').read_text())


def total(t, h, k, x):
    s = k*x+Q(3, 16)
    for bits in product((0, 1), repeat=3):
        p, q = Q(1, 2), Q(1, 2)
        for y in bits:
            p *= Q(1 if y else 3, 4)
            q *= Q(3 if y else 1, 4)
        s += (p+q)*[Q(495, 784), Q(63, 16), t, h][sum(bits)]
    return s


p = Q(1, 40)
c = Q(6)+Q(495, 784)
old = read('prior/188-discovery/replay')
current = read('execution')
s = read('decision')
lo, hi = map(Q, s['threshold'])
assert lo > Q(3391, 1146880) and hi < Q(396519, 1146880)
assert Q(31943, 10000000) < lo < p < hi < Q(8369, 100000)
assert total(0, Q(current['wide']['bill']), 6, lo) == total(0, c, 0, lo)
t = Q(current['PC']['bill'])
fixed = total(t, Q(old['none']['bill']), 0, p)
edit = total(t, c, 0, p)
assert fixed == Q(s['priced'][0]['fixed'][1])
assert edit == Q(s['priced'][0]['edit'][1])
assert Q(s['saving'][1]) == fixed-edit < Q(3089, 1000000)
assert len(s['placements_before_price']) == 64
floor2 = read('side')
floor3 = read('paths')['3path']
hits = []
for d, row in enumerate(s['placements_before_price']):
    k = d.bit_count()
    assert row['d'] == d and k == row['k']
    lower = Q(floor2[d]['floor'])
    high = Q(floor3[d]['floor'])
    if not k:
        high = min(Q(read('prior/176-discovery/floor')['results']['parity']['lower']),
                   *map(Q, read('prior/112-discovery/lower')['storage'][:-1]))
        assert high > c
    assert (lower, high) == (Q(row['t']), Q(row['h']))
    if k:
        at_boundary = total(lower, high, k, hi)
        assert at_boundary >= edit
        if at_boundary == edit:
            hits.append(d)
        if k >= 4:
            assert total(lower, min(c, high), k, p) > fixed+Q(607, 100000)
    for label, v in [('fixed', high), ('edit', min(c, high))]:
        assert total(lower, v, k, 0) == Q(row[label][0])
assert hits == [1, 4, 16]
assert Q(s['odd_need']) == Q(4, 45)
assert Q(s['even_gap']) == 7*(c-Q(old['2']['bill']))/9
print('Eight-log checks passed. Upper endpoint attained in the bound at masks', hits)
