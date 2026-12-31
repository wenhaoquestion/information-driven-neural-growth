"""Absolute costs before calibration fees, with every register placement."""
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
import json

import numpy as np

I = range(6)
A = (1, 2, 3, 4, 5, 0)
B = (1, 4, 3, 0, 5, 2)
DEN = 4 * 140**2 * 16**3
POST = [Q(3**max(0, k), 3**abs(k)+1) for k in range(-3, 4)]
WIRES = list(permutations(I))


def gains():
    gain = {}
    for j, i, d in product(I, I, range(4)):
        a, b = (int(i in {g[j], g[g[j]]}) for g in (A, B))
        gain[j, i, d] = [((140-int(140*p))*a+int(140*p)*b)**2*(4-d)*9**d*16**(3-d)
                         for p in POST]
    return gain


def forward(g, gain):
    # As in #88. Drop each target after its first reachable age.
    reach = [{j, g[j], g[g[j]]} for j in I]
    for m in range(64):
        paid = {j for j in I if m >> j & 1}
        v = [DEN*12 + len(paid)*(DEN//8)]*7
        for j in I:
            layer = reach[j]
            seen = set()
            for d in range(4):
                for i in layer:
                    for k, x in enumerate(gain[j, i, d]):
                        v[k] -= x
                seen.update(layer)
                layer = set().union(*(reach[i] for i in layer & paid)) - seen
                if not layer:
                    break
        yield v


def reverse(g):
    # Separate calculation. Work backwards from each prediction,
    # pricing the polynomial in p by its three Bernoulli coefficients.
    pred = [g.index(i) for i in I]
    reach = [sum(1 << j for j in {i, pred[i], pred[pred[i]]}) for i in I]
    paths = [0]
    for r in reach:
        paths += [c | r for c in paths]
    total = []
    for m in range(64):
        both = left = right = 0
        for i in I:
            x, y = A.index(i), B.index(i)
            a = (1 << x) | (1 << A.index(x))
            b = (1 << y) | (1 << B.index(y))
            fresh = reach[i]
            for d, factor in enumerate((16384, 6912, 2592, 729)):
                both += (fresh & a & b).bit_count()*factor
                left += (fresh & a & ~b).bit_count()*factor
                right += (fresh & b & ~a).bit_count()*factor
                a &= ~fresh
                b &= ~fresh
                if not (a or b):
                    break
                fresh = paths[fresh & m]
        total.append([(96+m.bit_count())*(DEN//8)-both*140**2-left*(140-n)**2-right*n*n
                      for n in (5, 14, 35, 70, 105, 126, 135)])
    return total


def arrays():
    gain = gains()
    stay, plain = [], []
    for g in WIRES:
        scores = list(forward(g, gain))
        assert scores == reverse(g)
        stay.append(list(map(min, zip(*scores))))
        plain.append(scores[0])
    stay, plain = np.array(stay), np.array(plain)
    edit = []
    for g in WIRES:
        cost = [2*DEN*sum(x != y for x, y in zip(g, h)) if h != g else 99*DEN for h in WIRES]
        edit.append((stay+np.array(cost)[:, None]).min(axis=0))
    return stay, np.array(edit), plain


def row(values):
    return [Q(int(x), DEN) for x in values]


def trees(s=''):
    yield [s]
    if len(s) < 3:
        for l, r in product(trees(s+'0'), trees(s+'1')):
            yield l+r


def weight(s):
    return (3**s.count('0')+3**s.count('1'))*4**(3-len(s))


def other_tree(values, tree):
    total = 0
    for s in tree:
        col = 3+s.count('1')-s.count('0')
        total += weight(s)*(values[:, col]+len(s)*(DEN//16))
    return Q(int(total.min()), DEN*128)


def main():
    stay, edit, plain = arrays()
    a, b = map(WIRES.index, (A, B))
    keep, change, send = (row(x[a]) for x in (stay, edit, plain))
    assert all(np.array_equal(x[a], x[b, ::-1]) for x in (stay, edit, plain))
    data = dict(post=POST, keep=keep, change=change, plain=send)
    for k, v in data.items():
        print(k, list(map(float, v)))
    for name, mat in [('fixed', stay), ('editable', np.minimum(stay, edit)), ('plain_only', plain)]:
        other = np.delete(mat, [a, b], axis=0)
        mandatory = other[:, ::2] @ np.array([7, 9, 9, 7])
        floor = Q(int(mandatory.min()), 32*DEN)
        data[name] = dict(other=row(other.min(axis=0)), absolute=row(mat.min(axis=0)),
                          zero_ties=int((mat[:, 3] == mat[:, 3].min()).sum()),
                          other_free_three=floor, compulsory=floor+Q(3, 16),
                          trees={','.join(t): other_tree(other, t) for t in trees()})
        print(name, list(map(float, data[name]['other'])), data[name]['zero_ties'], float(floor))
    assert data['editable']['compulsory'] == Q(607077, 114688)
    Path('layouts.json').write_text(json.dumps(data, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
