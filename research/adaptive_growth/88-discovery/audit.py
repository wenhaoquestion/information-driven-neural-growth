"""Second arithmetic check using word assignments, Kraft's inequality and released inputs."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

PRICE = Q(1, 40)
SIGNS = (-1, 1)
PAIRS = tuple(product(SIGNS, repeat=2))


def released(file, digest):
    raw = Path(file).read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def maps():
    # Allow all maps onto up to four symbols. Enumerate length vectors
    # satisfying Kraft, including incomplete trees. Contracting any unary
    # branch gives a feasible tree of depth <= 3 (singleton depth 1).
    for n in range(1, 5):
        for code in product(range(n), repeat=4):
            if len(set(code)) < n:
                continue
            vectors = []
            for lengths in product((1, 2, 3), repeat=n):
                if sum(2**(3-length) for length in lengths) <= 8:
                    vectors.append(tuple(lengths[i]-1 for i in code))
            yield code, vectors


TABLE = list(maps())
assert len(TABLE) == 75


def deviation(y, labels, weights):
    value = 0
    for label in set(labels):
        ix = [i for i, z in enumerate(labels) if z == label]
        mean = sum(weights[i]*y[i] for i in ix)/sum(weights[i] for i in ix)
        value += sum(weights[i]*(y[i]-mean)**2 for i in ix)
    return value


def one(p, first, a, b):
    now = [(1-p)*x/2 + Q(3, 8)*p*u for x, u in PAIRS]
    after = [Q(3, 8)*p*x for x, u in PAIRS]
    costs = []
    for prev_x, prev_u in product(SIGNS, (0,) if first else SIGNS):
        weights = [(1+Q(3, 4)*x*prev_x)*(1+Q(3, 4)*u*prev_u)/4 for x, u in PAIRS]
        points = []
        for code, vectors in TABLE:
            both = [(z, u) for z, (_, u) in zip(code, PAIRS)]
            fee = 2*PRICE*min(sum(w*v for w, v in zip(weights, vec)) for vec in vectors)
            points.append(a*deviation(now, code, weights)
                          + b*deviation(after, both, weights) + fee)
        costs.append(min(points))
    return sum(costs)/len(costs)


def main():
    old = released('prepaid.json',
                   '3c5f3eccdb4994aa27c0e582044680eae7095a00f0b20a1f22d13b92ad8f88bb')
    ref = released('comparison.json',
                   '19437544d4bd85ccf9f57f1f902c954c5d4681e26214f008def9d53887adf7b4')
    data = json.loads(Path('layouts.json').read_text())
    bills = json.loads(Path('bills.json').read_text())
    bounds = json.loads(Path('bounds.json').read_text())
    assert data['retain'] == ref['retain'] and data['require_edit'] == ref['forced']
    assert data['other_editable'] == ref['other']
    c = Q(old['switch'])
    assert c == Q(bills['switch_111']['bill'])
    rows, = [case['lower'] for case in old['cases'] if not case['forbid']]
    cost, count = min((Q(v)+int(n)*PRICE, int(n)) for n, v in rows.items())
    saving = min(Q(7, 32)*(cost-c), Q(ref['other'])-Q(2355, 448))
    assert saving == Q(ref['saving_lower']['1/40']) > Q(489, 100000)
    print('Prepaid lower bound on 111', cost, 'relaxed count', count, 'saving', saving)
    for k, p in [(2, Q(3, 4)), (3, Q(27, 28))]:
        record = bounds[f'k{k}']
        x, y, z = map(Q, record['weights'])
        assert 1 == x and 0 <= y <= 1 and 0 <= z <= 1
        for two, name in enumerate(('single', 'joint')):
            check = one(p, True, x, two*(1-y)) + one(p, False, y, two*(1-z))
            check += one(p, False, z, 0)
            assert check == Q(record[name])
        # Direct sum per site rather than counting pairs.
        options = []
        for m, costs in enumerate(data['storage']):
            value = Q(costs[k-2])
            for j in range(6):
                if (1 << j) & m:
                    value += Q(record['joint' if (1 << ((j+2) % 6)) & m else 'single'])
            options.append(value)
        assert min(options) == Q(record['lower'])
    for name, n, lost in [('full', 36, 0), ('tail', 27, Q(9, 7168))]:
        bits = 12*Q(11, 16) + (n-12)*Q(23, 64)
        base = Q(ref['retain'][3])+lost
        assert Q(bills[name]['k3']['bill']) == base+bits*PRICE < c < base+n*PRICE
        assert Q(bills[name]['ceiling']) == (c-base)/bits
    print('All 75 onto maps per context and both tariffs agree.')


if __name__ == '__main__':
    main()
