"""Hold the actual capacity and charge one lease even with free relocation."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import sys

sys.path.insert(0, 'prior/248-discovery')
import prices
import grouped as g

P = Q(9, 10)
BASE = 9-9*(1-P)**2-27*(3*P/8)**2
SHIFT = (20000000, 20000000)
ALL = list(product(range(6), repeat=2))
THRESHOLD = Q('6.971154')


def transfers(m):
    rows = {}
    for t, i in product(range(1, 4), g.EVEN):
        # Per-thousand parameters in M,A,B,c,D order.
        numbers = [(18, 0, 0, 0, 0), (11, 28, 39, 410, 3), (7, 41, 42, 710, 2)][t-1]
        if m == 31 and (t, i) == (1, 0):
            numbers = (10, 0, 0, 0, 0)
        if m == 47:
            numbers = [
                [(18, 0, 0, 0, 0), (22, 0, 0, 0, 0), (0, 0, 0, 0, 0)],
                [(14, 26, 40, 250, '1.4'), (12, 28, 43, 450, '.5'), (0, 0, 35, 0, 0)],
                [(7, 41, 42, 710, '1.9'), (7, 41, 42, 710, '1.9'), (0, 0, 48, 0, 0)]
            ][t-1][i//2]
        r = g.a.Price(*(int(Q(x)*10**6) for x in numbers), 0, 0, 0, 0, 0)
        if not m >> i & 1:
            r = r._replace(A=0, c=0, D=0)
        if not m >> ((i-1) % 6) & 1:
            r = r._replace(B=0)
        assert min(r) >= 0 and r.c <= g.S
        assert t != 1 or r[1:5] == (0, 0, 0, 0)
        rows[t, i] = r
    assert max(SHIFT) <= g.VAR
    return rows


def analyze(m, basic):
    rows = transfers(m)

    def phase(t, loc, dest):
        return sum(g.local(m, t, i, loc, dest, rows, SHIFT) for i in g.EVEN)

    start = BASE+Q(m.bit_count(), 8)
    narrow = [phase(t, -1, -1) for t in (1, 2, 3)]
    wide = [[phase(t, l, d) for l, d in ALL] for t in (1, 2, 3)]
    decline = start+sum(narrow)
    lease = start+sum(min(w) for w in wide)+Q(1, 40)
    stable = start+min(sum(w[k*7] for w in wide) for k in range(6))+Q(1, 40)
    floor = max(basic, min(decline, stable, lease+Q(1, 40)))
    print(m, *[round(float(t), 9) for t in (basic, decline, lease, stable, floor)], flush=True)
    return dict(transfer=[[t, i, *r[:5]] for (t, i), r in rows.items()],
                narrow=narrow, wide=wide, decline=decline, lease=lease,
                stable=stable, floor=floor, scalar=basic)


if __name__ == '__main__':
    table = prices.compute(P)
    prices.DEN = 6400*11  # Also represent the no-reply posterior 15/22 exactly.
    skip = prices.compute(Q(15, 22))
    Path('prices.json').write_text(json.dumps({str(P): table, '15/22': skip}, indent=2, default=str)+'\n')
    grouped = {}
    for m, row in enumerate(table['cases']):
        if g.a.orbit(m) == m and row['floor'] < THRESHOLD:
            grouped[m] = analyze(m, row['floor'])
    floor = min([THRESHOLD]+[r['floor'] for r in grouped.values()])
    Path('service.json').write_text(json.dumps(dict(floor=floor, grouped=grouped),
                                               indent=2, default=str)+'\n')
