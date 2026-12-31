"""Check the disclosure used in bounds.json directly on the two prefix states."""
from itertools import product
from pathlib import Path
from fractions import Fraction as Q
import json


def bit(row, i):
    return row[i % 6]


def registers(start, prev, early):
    cells = []
    for j in range(6):
        flags = [int(early and not k % 2 and bit(prev, k) != bit(start, k))
                 for k in (j, j-1, j-2)]
        fresh = tuple(bit(prev, j-d) for d in range(3))
        old = tuple(0 if flags[d] else bit(start, j-d-2) for d in range(3))
        cells.append(fresh+old)
    return cells


def verify(early):
    # Fix i = 0 by rotation. Only U and W vary here. Also vary U's
    # initial value with U under the erased reference disclosure.
    groups = {}
    removed = 0
    for row in product((0, 1), repeat=12):
        start, prev = row[:6], row[6:]
        reg = registers(start, prev, early)
        erase = early and start[0] != prev[0]
        selector = start[4] ^ prev[4] if erase else start[4]
        context = start[:4]+(selector, start[5])+prev[:4]
        u, w = prev[4:]
        weight = 7**sum(a == b for a, b in zip(start, prev))
        if erase:
            removed += weight
        groups.setdefault(context, {})[u, w] = (weight, reg, erase)
    assert Q(removed, 64*8**6) == Q(int(early), 8)
    for ctx, cells in groups.items():
        assert len(cells) == 4
        assert len({r[2] for _, r, _ in cells.values()}) == 1
        for w in range(2):
            # The middle sender sees neither U nor an erased initial sign.
            assert cells[0, w][1][1] == cells[1, w][1][1]
        for (u, w), (mass, r, erased) in cells.items():
            assert r[0][2] == u and r[1][2] == w
            assert r[0][3] == r[1][4] == r[2][5] == (0 if erased else ctx[4])
            assert mass == cells[0 if erased else ctx[4] ^ 1, ctx[5] ^ 1][0] * (
                (7 if w == ctx[5] else 1)*(7 if not erased and u == ctx[4] else 1))
    return len(groups)


if __name__ == '__main__':
    for early in (False, True):
        assert verify(early) == 1024
    d = json.loads(Path('bounds.json').read_text())
    for name, spent in [('Early', Q(75, 320)+Q(19683, 401408)), ('Late', Q(3, 10))]:
        # Replace the ordinary even average only on the 1/8 lost branch.
        e = d['even2']
        block = (Q(sum(e[:2]), 2) if name == 'Late'
                 else Q(7*(e[0]+e[1])+2*e[2], 16))
        block += sum(Q(sum(d[k]), len(d[k])) for k in ('odd2', 'even3', 'odd3'))
        bill = Q(6357, 1024)+spent+3*block/d['scale']
        assert bill == Q(d[name]['lower']) and bill > Q(5199, 784)
    print('All 4096 histories for each prefix, register laws and totals passed.')
