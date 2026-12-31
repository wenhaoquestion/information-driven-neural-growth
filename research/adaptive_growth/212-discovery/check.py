"""Check the design ledger without pruning and price each ordered log separately."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np
import search


def read(name):
    return json.loads(Path(name+'.json').read_text())


def census(n):
    ref = read('search')[str(n)]
    candidates = list(search.options(n))
    assert len({k for k, _ in candidates}) == 1728
    # Truncating each of the three summands leaves a gap of less than
    # three units. The entire shortlist is then priced exactly.
    grid = np.array([[[int(v*10**12) for v, _ in stage] for stage in table]
                     for key, table in candidates], dtype=np.int64)
    assert grid.min() >= 0 and grid.max() < 10**14
    best, ties = {}, {}
    digest = sha256()
    for a in range(36):
        cost = grid[:, 0, a, None, None]+grid[:, 1, :, None]+grid[:, 2, None, :]
        idx, bvals, cvals = np.nonzero(cost <= cost.min(axis=0)+2)
        short = [[] for _ in range(36*36)]
        for k, b, c in zip(idx.tolist(), bvals.tolist(), cvals.tolist()):
            key, table = candidates[k]
            x, y, z = table[0][a], table[1][b], table[2][c]
            short[b*36+c].append((x[0]+y[0]+z[0], x[1]+y[1]+z[1], key))
        for col, rows in enumerate(short):
            ids = (a, *divmod(col, 36))
            val, e, key = min(rows)
            num = sum(v == val for v, _, _ in rows)
            v = val*ref['scale']
            assert v.denominator == 1
            digest.update(f'{ids} {v} {e} {key} {num}\n'.encode())
            loc = ''.join(str(j) for x in ids for j in divmod(x, 6))
            moves = sum(loc[t] != loc[t-1] for t in range(1, 6))
            groups = [str(moves)]
            if not moves:
                groups.append(('even', 'odd')[int(loc[0]) % 2])
            for g in groups:
                entry = (val, e, loc, key, num)
                if g not in best or val < best[g][0]:
                    ties[g] = 0
                best[g] = min(best.get(g, entry), entry)
                if val == best[g][0]:
                    ties[g] += num
    assert digest.hexdigest() == ref['digest']
    for g, (val, e, loc, key, num) in best.items():
        row = ref['winners'][g]
        assert row == dict(six=loc, opening=key[0], complete=key[1], bill=str(val),
                           extras=str(e), tied_in_schedule=num, tied_in_group=ties[g])
    print('Unpruned schedules', n, digest.hexdigest())
    return {g: val for g, (val, *_) in best.items()}


def reprice(t, h):
    ref = read('price')['bought']
    masses = {}
    for log in product((0, 1), repeat=3):
        weights = [Q(3**log.count(bit), 128) for bit in (0, 1)]
        masses[log] = sum(weights)
    assert sum(masses.values()) == 1
    # Construct all positive candidate changes in either conditional optimum.
    points = {Q(0)}
    for bills in (t, h):
        for i in range(6):
            for j in range(i):
                p = (bills[str(j)]-bills[str(i)])/(i-j)
                if p > 0:
                    points.add(p)
    actual = []
    for y in sorted(points):
        cost = Q(3, 16)+Q(1, 40)
        for log, mass in masses.items():
            k = sum(log)
            if k <= 1:
                part = (Q(495, 784), Q(63, 16))[k]
            else:
                vals = [(t, h)[k-2][str(i)]+i*y for i in range(6)]
                part = min(vals)
                ties = [str(i) for i in range(6) if vals[i] == part]
                if k == 2:
                    ts = ties
                else:
                    hs = ties
            cost += mass*part
        if not y or len(ts)*len(hs) > 1:
            actual.append(dict(price=str(y), cost=str(cost), ties=[a+b for a in ts for b in hs],
                               right=ts[0]+hs[0]))
    assert actual == ref
    print('All ordered logs and', len(actual), 'purchase events verified.')


if __name__ == '__main__':
    reprice(census(2), census(3))
