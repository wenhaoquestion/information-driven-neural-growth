"""All placements on 111. No policy search and no simulated outcomes."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

import numpy as np

from groups import S, VAR, EVEN, a, local, prices, bound

SHIFT = (20_000_000, 20_000_000)
UNIT = 16*S
C = Q(5199, 784)
MOVE = Q(1, 40)
SEQS = np.array(list(product(range(6), repeat=6)), dtype=np.int16)
STEPS = (SEQS[:, 1:] != SEQS[:, :-1]).sum(axis=1)
STORAGE = [Q(r[1]) for r in json.loads(Path('prior/88-discovery/layouts.json').read_text())['storage']]


def verify(m, rows):
    assert all(0 <= x <= VAR for x in SHIFT)
    for (t, i), v in rows.items():
        assert min(v) >= 0 and v.c <= S
        if t == 1 or not (m >> i) & 1:
            assert not (v.A or v.c or v.D)
        if t == 1 or not (m >> ((i-1) % 6)) & 1:
            assert v.B == 0
    assert len(rows) == 9


def code(x):
    return ''.join(str(int(i)) for i in x)


def units(value):
    r = value*UNIT
    assert r.denominator == 1 and 0 <= r < 20*UNIT
    return r.numerator


def profiles():
    # For each mask orbit keep the public cap at its true site.
    # Both coordinates use the same rotation for the whole schedule.
    tables = {}
    for m in sorted(set(a.orbit(i) for i in range(64))):
        row = prices(m)
        verify(m, row)
        table = np.zeros((3, 6, 6), dtype=np.int64)
        for t, l, d in product((1, 2, 3), range(6), range(6)):
            value = sum(local(m, t, i, l, d, row, SHIFT) for i in EVEN)
            table[t-1, l, d] = units(value)
        tables[m] = table
    return tables


def scores(tables):
    result = np.zeros((len(SEQS), 64), dtype=np.int64)
    for mask in range(64):
        m = a.orbit(mask)
        for k in EVEN:
            rot = sum(((mask >> ((i+k) % 6)) & 1) << i for i in range(6))
            if rot != m:
                continue
            seq = (SEQS-k) % 6
            bound = units(Q(5589, 1024)+Q(m.bit_count(), 8))
            bound += sum(tables[m][j, seq[:, 2*j], seq[:, 2*j+1]] for j in range(3))
            result[:, mask] = np.maximum(result[:, mask], bound)
        assert result[:, mask].min() > 6*UNIT
    return result


def summarize(costs):
    rows = {}
    for key in ('even', 'odd', *map(str, range(6))):
        sel = ((STEPS == 0) & (SEQS[:, 0] % 2 == int(key == 'odd')) if key.isalpha()
               else STEPS == int(key))
        bill = int(costs[sel].min())
        indices = np.flatnonzero(sel & (costs.min(axis=1) == bill))
        low = Q(bill, UNIT)
        moves = int(STEPS[indices[0]])
        ties = {code(SEQS[j]): np.flatnonzero(costs[j] == bill).tolist() for j in indices}
        print(key, float(low), 'plus moves', float(low+MOVE*moves), 'ties', len(ties))
        rows[key] = dict(low=low, with_moves=low+MOVE*moves, count=int(sel.sum()), ties=ties)
    return rows


def main():
    tables = profiles()
    costs = scores(tables)
    rows = summarize(costs)
    # Record both failed controls. A single orientation of the prices
    # can miss the test even though all rotations are valid.
    raw = [bound(47, (1,)*6, prices(47), shift)[0]
           for shift in [(0, 0), (SHIFT[0], 0), SHIFT]]
    single = [bound(63, (site,)*6, prices(63), SHIFT)[0] for site in range(6)]
    assert min(single) < C-MOVE < min(max(single[i::2]) for i in range(2))
    assert raw[0] < C-MOVE < raw[-1]
    for key, item in rows.items():
        assert item['with_moves']+MOVE > C
    by_mask = {m: [Q(int(costs[STEPS == k, m].min()), UNIT) for k in range(6)]
               for m in tables}
    # Verify the storage-only profile respects the mask rotations.
    assert all(STORAGE[a.orbit(m)] == STORAGE[m] for m in range(64))
    obj = dict(scale=UNIT, shift=SHIFT, empty=raw, full=single, by_mask=by_mask, rows=rows,
               phases={m: table.tolist() for m, table in tables.items()})
    Path('proof.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
