"""Integer lower bounds for a single committed selector at all 99 scores."""
import csv
import json
import sys
from pathlib import Path

PREV = Path(__file__).resolve().parent.parent / '209-mechanism'
sys.path.insert(0, str(PREV))
import bounds209 as prior
from gate import CODES, F, programs

# One unit covers the printed decimal costs, orbit division and side quarters.
SCALE = 10**44
SIZE = tuple(2 if a == abs(b) else 4 for a, b in CODES)
GATE = tuple(n if b < 0 else 0 for n, (a, b) in zip(SIZE, CODES))
FLIP = [CODES.index((a, -b)) for a, b in CODES]


def units(x):
    y = x*SCALE
    assert y.denominator == 1
    return int(y)


def mean(total, factor=1):
    return float(F(total*factor, SCALE*99))


def micro(total):
    return mean(total, 10**6)


def vertices():
    # Keep the last coordinate zero to identify complements at box corners.
    for mask in range(1 << 11):
        yield tuple(n*((mask >> k) & 1) for k, n in enumerate(SIZE))
    # Cutting away Gate and its complement adds points one code from Gate.
    for k, n in enumerate(GATE):
        x = list(GATE)
        x[k] += -1 if n else 1
        yield tuple(x)


def floor(z, prices, counts):
    # Four types per address. The missing core acts as a whole type.
    left = [sum(t*n for t, n in zip(col, counts)) for col in prices]
    right = [sum(t*n for t, n in zip(col, SIZE))-v for col, v in zip(prices, left)]
    x, y = max(left), max(right)
    base = z-x-y
    k = left.index(x)
    if k >= 2 or right[k] != y:
        return base, base

    def loss(a):
        side = a[k]-max(a[1-k], a[2])
        assert side % 4 == 0
        return min(side//4, a[k]-a[3])

    return base, base+min(loss(left), loss(right))


def read():
    d = prior.data(PREV)[0]
    results, l, u, gaps = prior.evaluate(d, programs())
    assert results == json.loads((PREV/'results.json').read_text())['refined']
    prices = {}
    for key, (z, pay) in d.items():
        prices[key] = units(z), [[units(x/n) for x, n in zip(row, SIZE)]
                                 for row in pay[:4]]
    return prices, l, u, gaps


def scan(improved=None):
    prices, l, u, gaps = read()
    if improved is not None:
        for name, entries in improved.items():
            for i, price in entries.items():
                assert l[i][name] <= price <= u[i][name]
                u[i][name] = price
    all_x = list(vertices())
    summary = {x: [0, 0, 0] for x in all_x}
    details = []
    for p in range(1, 100):
        i = max(p, 100-p)
        score = units(l[i]['Score'])
        ug = units(u[i]['Gate'])
        uf = units(u[i]['Flag'])
        best = None
        for x in all_x:
            a = x if p >= 50 else tuple(x[k] for k in FLIP)
            branches = [floor(*prices[i, q], a) for q in (0, 1)]
            low, different = map(min, zip(*branches))
            assert low == min(score, different)
            if x == GATE:
                assert (low, different) == (units(l[i]['Gate']), units(l[i]['distinct']))
            g = min(max(0, score-ug), different-ug)
            f = min(max(0, score-uf), different-uf)
            summary[x][0] += low
            summary[x][1] += g
            summary[x][2] += f
            if best is None or low < best[0]:
                best = low, x
        details.append((p, *best))
    return summary, details, l, u, gaps


def report():
    summary, details, l, u, gaps = scan()
    def total(values):
        return sum(units(values[max(i, 100-i)]) for i in range(1, 100))
    def bill(table, name):
        return total({i: r[name] for i, r in table.items()})
    def gap(pair, k):
        return total({i: r[pair][k] for i, r in gaps.items()})
    def winners(pool, j):
        value = min(summary[x][j] for x in pool)
        return [(micro if j else mean)(value),
                [''.join(map(str,x)) for x in pool if summary[x][j] == value]]
    other = [x for x in summary if x != GATE]
    low = min(v[0] for v in summary.values())
    gu = bill(u, 'Gate')
    fu = bill(u, 'Flag')
    return dict(
        Gate=''.join(map(str, GATE)),
        scorewise_relaxation=mean(sum(row[1] for row in details)),
        Bit=[mean(low), mean(gu)],
        direct_micro={'Bit-Gate': micro(low-gu), 'Bit-Flag': micro(low-fu)},
        common_floor=winners(summary, 0),
        non_gate_floor=winners(other, 0),
        non_gate_minus_Gate_micro=winners(other, 1),
        non_gate_minus_Flag_micro=winners(other, 2),
        Gate_minus_Flag_micro=[micro(gap('Gate-Flag', j)) for j in (0, 1)]
    )


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
