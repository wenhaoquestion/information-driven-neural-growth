"""All 256 ordered bit maps, exact layout relaxations and legal upper bills."""
from fractions import Fraction as Q
from functools import cache
from itertools import permutations, product
from pathlib import Path
import json

import numpy as np

I = range(6)
A = (1, 2, 3, 4, 5, 0)
B = (1, 4, 3, 0, 5, 2)
PERMS = list(permutations(I))
IA, IB = (PERMS.index(order) for order in (A, B))
OTHER = [i for i, g in enumerate(PERMS) if g not in (A, B)]
UNIT = 4*16**3
CAL = Q(3, 16)
MAJ = sum(1 << n for n in range(8) if n.bit_count() >= 2)
ONES = 128
WITNESSES = json.loads(Path('prior/212-discovery/replay.json').read_text())


def forward(g):
    """Numerators multiplying 1, minus (1-p)^2 and minus p^2."""
    reach = [{i, g[i], g[g[i]]} for i in I]
    for m in range(64):
        paid = {i for i in I if m >> i & 1}
        row = [(96+len(paid))*(UNIT//8), 0, 0]
        for j in I:
            left = {A[j], A[A[j]]}
            right = {B[j], B[B[j]]}
            layer = reach[j]
            for d in range(4):
                amount = (4-d)*9**d*16**(3-d)
                row[0] -= len(layer & left & right)*amount
                row[1] += len((layer & left)-right)*amount
                row[2] += len((layer & right)-left)*amount
                left -= layer
                right -= layer
                if not left and not right:
                    break
                layer = set().union(*(reach[k] for k in layer & paid))
        yield row


def backward(g):
    pred = [g.index(j) for j in I]
    reach = [sum(1 << i for i in {j, pred[j], pred[pred[j]]}) for j in I]
    step = [0]
    for r in reach:
        step += [c | r for c in step]
    # Compute the first age for each target by starting at its output.
    for m in range(64):
        row = [12*UNIT+m.bit_count()*(UNIT//8), 0, 0]
        for j in I:
            x, y = A.index(j), B.index(j)
            orders = ({x, A.index(x)}, {y, B.index(y)})
            targets = orders[0] | orders[1]
            layer = reach[j]
            for saving in (16384, 6912, 2592, 729):
                for site in tuple(targets):
                    if layer >> site & 1:
                        k = (site in orders[0])+2*(site in orders[1])
                        row[k % 3] += -saving if k == 3 else saving
                        targets.remove(site)
                if not targets:
                    break
                layer = step[layer & m]
        yield row


def layout_table():
    rows = []
    for g in PERMS:
        table = list(forward(g))
        assert table == list(backward(g))
        rows.append(table)
    fees = np.array([[2*sum(i != j for i, j in zip(g, h)) if g != h else 99
                      for h in PERMS] for g in PERMS], dtype=np.int64)
    assert fees.shape == (720, 720)
    return np.array(rows).transpose(2, 0, 1), fees


def cell(mask):
    hits = [n.bit_count() for n in range(8) if mask >> n & 1]
    return sum(3**(3-k) for k in hits), sum(3**k for k in hits)


@cache
def feasible(p):
    options = {'plain': 9*(1-(1-p)**2)}
    for n, programs in WITNESSES.items():
        for label, rec in programs.items():
            a, b = map(Q, rec['errors'])
            assert (a, b) == tuple(sum(Q(site[k]) for t in rec['losses'] for site in t)
                                   for k in range(2))
            paid = Q(rec['extras'])
            assert paid == sum(Q(v) for t in rec['fees'] for v in t)
            moves = sum(i != j for i, j in zip(label, label[1:]))
            assert moves == rec['moves']
            options[n+'/'+label] = ((1-p)*a+p*b+Q(3, 4)
                                    +(paid+moves+(label != '------'))/40)
    low = min(options.values())
    return low, [k for k, v in options.items() if v == low]


def main():
    (constant, left, right), fees = layout_table()
    service = {}
    cells = {}
    for x, y in sorted(set(map(cell, range(1, 256)))):
        n = x+y
        p = Q(y, n)
        den = UNIT*n*n
        vals = constant*n*n-left*x*x-right*y*y
        assert vals.min() >= 0
        keep = vals.min(axis=1)
        changed = (keep+fees*den).min(axis=1)
        assert np.max(changed) < 30*den
        cells[x, y] = np.stack((keep, np.minimum(keep, changed), changed))
        key = str(p)
        upper, policy = feasible(p)
        assert Q(int(vals[IA, 0]), den) == 9*(1-(1-p)**2)
        stay, edit = [Q(int(row[IA]), den) for row in (keep, changed)]
        assert stay <= upper
        if p == Q(27, 28):
            assert (x, y) == (1, 27) and edit == Q(5199, 784)
            assert np.flatnonzero(keep+fees[IA]*den == changed[IA]).tolist() == [IB]
        else:
            assert upper < edit
        summary = dict(stay=stay, change=edit, witness=upper, program=policy)
        if key in service:
            assert service[key] == summary
        service[key] = summary
    assert all(np.array_equal(cost[:, IA], cells[y, x][:, IB]) for (x, y), cost in cells.items())
    # Each cell has probability n/128. For two nonempty cells take a common
    # denominator 128*UNIT*n*(128-n), including in forced-edit comparisons.
    rules = []
    for mask in range(256):
        x, y = cell(mask)
        assert cell(255-mask) == (64-x, 64-y)
        n, k = x+y, 128-x-y
        if n*k:
            first, last = k*cells[x, y], n*cells[64-x, 64-y]
            every = first+last
            any_edit = np.minimum(first[2]+last[1], first[1]+last[2])
            den = 128*UNIT*n*k
        else:
            every = cells[64, 64]
            any_edit = every[2]
            den = UNIT*128**2

        def cost(v):
            return CAL+Q(int(v), den)

        def witness(a, b):
            terms = [(a, b), (64-a, 64-b)]
            return CAL+sum(Q(u+v, 128)*feasible(Q(v, u+v))[0] for u, v in terms if u+v)

        upper = [witness(x, y), witness(y, x)]
        assert cost(any_edit[OTHER].min()) > min(upper)
        rules.append(dict(weights=[x, y], upper=upper, fixed=cost(every[0].min()),
                          editable=cost(every[1].min()), named=list(map(cost, every[1, [IA, IB]])),
                          other=cost(every[1, OTHER].min()), other_edit=cost(any_edit[OTHER].min())))
    valid = (MAJ, MAJ ^ 255)
    best = min(rules[MAJ]['upper'])
    rival = min(r['editable'] for i, r in enumerate(rules) if i not in valid)
    assert best < rival and best < rules[MAJ]['other']
    assert all(rules[i]['upper'] == [best]*2 for i in valid)
    margins = [r['other_edit']-min(r['upper']) for r in rules]
    assert min(margins) > 0
    results = dict(cells=service, rules=rules, majority=best, rival=rival,
                   closest=[i for i, r in enumerate(rules) if r['editable'] == rival],
                   other_edit_margin=min(margins),
                   named_edit_margin=min(v['change']-v['witness'] for p, v in service.items()
                                         if p != '27/28'))
    print(len(cells), 'nonempty likelihood pairs,', len(service), 'posteriors')
    for name in ('majority', 'rival', 'other_edit_margin', 'named_edit_margin'):
        print(name, results[name], float(results[name]))
    print('Closest nonmajority floors', results['closest'])
    Path('maps.json').write_text(json.dumps(results, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
