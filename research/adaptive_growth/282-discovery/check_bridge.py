"""Independent verification by subset partitions, explicit two-hop labels and pair costs."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

import distances as d

B = (0, 1)
PAIRS = tuple(product(B, repeat=2))
TRIPLES = tuple(product(B, repeat=3))
PART = d.split(tuple(range(4)))
WEIGHTS = 10**12


def read(name):
    return json.loads(Path(name+'.json').read_text())


def fee(groups, w):
    return Q(d.rate(groups, w, 2), sum(w)*WEIGHTS)


def variance(groups, w, scores):
    return sum(Q(w[i]*w[j], sum(w[k] for k in group))*(scores[i]-scores[j])**2
               for group in groups for i in group for j in group if i < j)/sum(w)


def coarsen(groups):
    for p in d.split(tuple(range(len(groups)))):
        yield tuple(tuple(i for r in c for i in groups[r]) for c in p)


def erasure(cells, w):
    return Q(sum(w[i] for cell in cells for i in cell if i ^ 2 in cell), sum(w))


def first():
    w = [7 if not x else 1 for x, u in PAIRS]
    scores = [Q(4*x+27*u, 40) for x, u in PAIRS]
    return min(fee(f, w)+fee(j, w)+variance(j, w, scores)+Q(11, 500)*erasure(f, w)
               for f in PART for j in coarsen(f))


def relay():
    # Use bit differences (twice the signed coefficient). Allow finer first words.
    w = [7 if not y else 1 for x, y, u in TRIPLES]
    scores = [Q(4*y+27*u, 40) for x, y, u in TRIPLES]
    future = [Q(27*(3*x+4*y), 160) for x, y, u in TRIPLES]
    best, ties, count = 100, 0, 0
    tables = {}
    for h in d.split(tuple(range(8))):
        if len(h) > 4:
            continue
        first_fee = fee(h, w)
        for g in coarsen(h):
            count += 1
            key = tuple(tuple(sorted(c)) for c in g)
            if key not in tables:
                tables[key] = fee(g, w)+variance(g, w, scores)+variance(g, w, future)
            x = first_fee+tables[key]
            if x < best:
                best, ties = x, 1
            elif x == best:
                ties += 1
    assert len(tables) == 2795 and count == 30600
    print('Relay pairs', count, 'minimum', best, 'ties', ties)
    return best


def odd():
    # Grant X to both endpoints when separated. Otherwise one book for g.
    best = 100
    for x0, z0, v0 in TRIPLES:
        for merged in B:
            rows = TRIPLES if merged else TRIPLES[:4]
            w = [7**((x == x0)+(z == z0)+(v == v0)) for x, z, v in rows]
            scores = [Q(40*x+4*z+27*v, 40) for x, z, v in rows]
            for h in PART:
                f = fee(h, w[:4])-Q(14*merged, 1000)
                inputs = tuple(tuple(i+r for i in cell) for r in range(0, len(rows), 4)
                               for cell in h)
                for g in coarsen(inputs):
                    if len(g) <= 4:
                        x = f+fee(g, w)+variance(g, w, scores)+Q(21, 500)*erasure(g, w)
                        best = min(x, best)
    return best


def main():
    record = read('bridge')
    even, common, last = first(), relay(), odd()
    assert (even, common, last) == (Q(record['first_even']['minimum']),
                                   Q(record['joint']['minimum']), Q(record['tail']))
    noise = Q(1, 8)*Q(7, 8)*Q(54, 80)**2
    current = even+common+last+noise-Q(19, 10000)
    assert current == Q(record['replacement'])
    old = read('prior/269-discovery/service')['grouped']
    scalar = read('prior/269-discovery/prices')['9/10']['cases']
    adjusted = Q(old['47']['decline'])-Q(record['earlier'])+current
    assert adjusted == Q(record['mask47'])
    values = []
    for m, row in enumerate(scalar):
        rotations = [int((format(m, '06b')*2)[j:j+6], 2) for j in (0, 2, 4)]
        rep = min(rotations)
        v = Q(row['floor'])
        if str(rep) in old:
            r = old[str(rep)]
            fixed = adjusted if rep == 47 else Q(r['decline'])
            v = max(v, min(fixed, Q(r['lease'])))
        values.append(v)
    print('Worst bound over masks', min(values), float(min(values)))
    assert min(values) == Q('6.974432615')
    assert [i for i, v in enumerate(values) if v == min(values)] == [31, 55, 61]


if __name__ == '__main__':
    main()
