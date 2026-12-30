"""Exhaustive design and prediction seal for issue 52. No trajectory scoring."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITES = range(6)
LAYOUTS = list(permutations(SITES))  # successor tuples
MASKS = sorted(range(64), key=lambda m: (m.bit_count(), m))
SIZES = np.array([m.bit_count() for m in MASKS], dtype=np.int64)
ORDERS = ((0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3))
POST = (1, 7, 21, 27)  # over 28
WEIGHTS = np.array([7, 9, 9, 7], dtype=np.int64)  # count probabilities over 32
SINGLE = np.array([7, 3, 3, 7], dtype=np.int64)  # individual log probabilities
D = 4 * 28**2
PRICES = (Q(1, 8), Q(0), Q(1, 2), Q(12))
DEPTH = 12


def ages(graph, mask):
    """Rows are receivers. 4 means unavailable within this horizon."""
    pred = [graph.index(i) for i in SITES]
    cone = [sorted({i, pred[i], pred[pred[i]]}) for i in SITES]
    reachable = [sum(1 << v for v in row) for row in cone]
    keep = [[v for v in row if mask >> v & 1] for row in cone]
    age = [[4] * 6 for _ in SITES]
    for d in range(4):
        later = reachable.copy()
        for i in SITES:
            bits = reachable[i]
            while bits:
                j = bits.bit_length() - 1
                age[i][j] = min(age[i][j], d)
                bits ^= 1 << j
            for v in keep[i]:
                later[i] |= reachable[v]
        reachable = later
    return age


def prepare():
    """Return conditional loss coefficients for every design and edit distances."""
    weights = np.zeros((4, 6, 6), dtype=np.int64)
    for k, p in enumerate(POST):
        for order, prob in zip(ORDERS, (28 - p, p)):
            for pos, i in enumerate(order):
                for h in (1, 2):
                    weights[k, i, order[pos-h]] += prob
    age = np.array([[ages(g, m) for m in MASKS] for g in LAYOUTS], dtype=np.int8)
    coef = np.empty((4, len(LAYOUTS), 64, 4), dtype=np.int64)
    for d in range(4):
        rewards = (weights.reshape(4, 36)**2) @ (age == d).reshape(-1, 36).T
        coef[..., d] = (d - 4) * rewards.reshape(4, len(LAYOUTS), 64)
    coef[..., 0] += 12 * D
    succ = np.array(LAYOUTS)
    changes = (succ[:, None, :] != succ[None, :, :]).sum(axis=2)
    assert changes.max() == 6 and np.count_nonzero(changes == 0) == 720
    return coef, changes


def solve(coef, changes, price, x, witness=False):
    """At x=r^2 minimize F (fixed), E (optional), M (at least one log edits)."""
    n, d = x.as_integer_ratio()
    assert 0 <= n <= d <= 2**DEPTH and price in PRICES
    unit = D * d**3
    assert (price * D).denominator == 1
    assert 96 * 32 * unit < 2**63  # max total, including storage and edits
    service = coef @ [d**3, n*d*d, n*n*d, n**3]
    assert service.min() >= 0 and service.max() <= 12 * unit
    charged = service + int(price * unit) * SIZES
    choice = charged.argmin(axis=2)
    retain = charged.min(axis=2)  # per count and final layout
    optional = np.empty_like(retain)
    must_change = np.empty_like(retain)
    distance_cost = 2 * unit * changes
    for k in range(4):
        bills = retain[k] + distance_cost
        optional[k] = bills.min(axis=1)
        np.fill_diagonal(bills, np.iinfo(np.int64).max)
        must_change[k] = bills.min(axis=1)

    fixed = WEIGHTS @ retain
    edit = WEIGHTS @ optional
    # Force a change on just one individual log. Other logs remain unconstrained.
    forced = edit + (SINGLE[:, None] * (must_change - optional)).min(axis=0)
    assert np.array_equal(edit, np.minimum(fixed, forced))

    def total(bill):
        return Q(int(bill.min()), 32 * unit) + Q(3, 16)

    values = tuple(map(total, (fixed, edit, forced)))
    if not witness:
        return values

    def rule(initial, k, allow_edit):
        costs = retain[k] + distance_cost[initial]
        options = np.flatnonzero(costs == optional[k, initial]) if allow_edit else [initial]
        q = int(min(options, key=lambda j: (changes[initial, j], SIZES[choice[k, j]], j)))
        mask = MASKS[choice[k, q]]
        return dict(successor=LAYOUTS[q], mask=mask, age=ages(LAYOUTS[q], mask))

    rules = {}
    for key, totals in [('fixed', fixed), ('editable', edit)]:
        initial = int(totals.argmin())
        rules[key] = dict(initial=LAYOUTS[initial], total=str(total(totals)),
                          by_count=[rule(initial, k, key == 'editable') for k in range(4)])
    rules['requires_change'] = str(values[2])
    return rules


def brackets(solver):
    """Certify full intervals using monotonicity, without differencing derivatives."""
    parts = []

    def certify(left, right, depth):
        fl, _, ml = solver(left)
        fr, _, mr = solver(right)
        assert fl >= fr and ml >= mr
        if ml < fr:
            verdict = 'edit'
        elif fl < mr:
            verdict = 'stay'
        elif depth == DEPTH:
            verdict = 'unresolved'
        else:
            mid = (left + right) / 2
            certify(left, mid, depth + 1)
            certify(mid, right, depth + 1)
            return
        parts.append(list(map(str, (left, right, fl, ml, fr, mr, verdict))))

    certify(Q(0), Q(1), 0)
    return dict(columns=['left_x', 'right_x', 'F_left', 'M_left', 'F_right', 'M_right',
                         'verdict'], intervals=parts)


def digest(filename):
    return sha256((HERE / filename).read_bytes()).hexdigest()


def save(name, data):
    with (HERE / name).open('w', encoding='utf-8') as f:
        json.dump(data, f, separators=(',', ':'))
        f.write('\n')


def main():
    coefficients, changes = prepare()
    rules = []
    for c in PRICES:
        for j in range(5):
            r = Q(j, 4)
            row = solve(coefficients, changes, c, r*r, witness=True)
            if r == 0 or c == 12:
                assert (row['fixed']['total'], row['editable']['total']) == ('1293/224', '2355/448')
            print(c, r, row['fixed']['total'], row['editable']['total'], row['requires_change'])
            rules.append(dict(c=str(c), r=str(r), **row))
    save('rules.json', rules)

    @cache
    def primary(x):
        return solve(coefficients, changes, Q(1, 8), x)

    result = brackets(primary)
    save('bounds.json', result)
    spans = []
    for left, right, *_, label in result['intervals']:
        if spans and spans[-1][2] == label:
            spans[-1][1] = right
        else:
            spans.append([left, right, label])
    print('Primary intervals in r^2', spans, primary.cache_info())
    files = ['PROTOCOL.md', 'optimize.py', 'rules.json', 'bounds.json']
    (HERE / 'seal.json').write_text(json.dumps({f: digest(f) for f in files}, indent=2) + '\n')


if __name__ == '__main__':
    main()
