"""Frozen policies and orbit charges in decimal rational arithmetic."""
import csv
from fractions import Fraction as F
from pathlib import Path

OLD = Path(__file__).resolve().parent.parent/'197-mechanism'
CODES = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]
LOWER = F('0.000001')
UPPER = F('0.0000002')
HALF = F(1, 2)
MILLION = 10**6


def average(d):
    assert set(d) == set(range(50, 100))
    return (2*sum(d.values())-d[50])/99


def frame(kind, i):
    """At a canonical score i>=50, select an entire released program."""
    if kind == 'Gate':
        return 'Sign' if i <= 63 else 'Score'
    if kind == 'Flag':
        return 'Pair' if 60 <= i <= 69 else frame('Gate', i)
    return kind


def programs():
    # Probability-weighted new costs given copying, or a fresh draw.
    bills = {}
    used = set()
    with (OLD/'fixed.csv').open() as f:
        for row in csv.DictReader(f):
            name, i, k = row['kind'], int(row['score']), int(row['code'])
            assert (name, i, k) not in used
            used.add((name, i, k))
            p = F(i, 100)
            a, b = (F(x, 5) for x in CODES[k])
            P, Q, U, V = (F(row[x]) for x in 'PQUV')
            x, y = F(row['new_pos']), F(row['new_neg'])
            assert int(row['ask']) == (i <= 82)
            const = F('6.605')+F(row['ask'])/50
            z = bills.setdefault((name, i), [const, const])
            old = (P+Q)*(a*a+b*b)-2*((a+b)*U+(a-b)*V)
            z[0] += old+(P+Q)*(p*x+(1-p)*y)
            z[1] += old+P*x+Q*y
    assert len(used) == 1800
    return {kind: {i: (x, (x+y)/2, y) for i in range(50, 100)
                   for x, y in (bills[frame(kind, i), i],)}
            for kind in ('Score', 'Pair', 'Sign', 'Gate', 'Flag')}


def rows(path):
    result = {}
    with path.open() as f:
        reader = csv.reader(f)
        head = next(reader)
        assert head[6:] == [f'{t}_{k}' for t in ('plus','minus','small','missing','any')
                            for k in range(12)]
        for row in reader:
            key = i, q = tuple(map(int, row[:2]))
            assert key not in result and len(row) == 66
            price = F('6.605')+F(q, 50)+F(row[5])-LOWER
            result[key] = price, [list(map(F, row[j:j+12])) for j in range(6, 66, 12)]
    assert set(result) == {(i, q) for i in range(50, 100) for q in (0, 1)}
    return result


def compare(z, pay):
    # Two quadrants per group, with half the orbit charge in each.
    top = [sum(p) for p in pay[:4]]
    neg = [sum(v for v, (_, b) in zip(p, CODES) if b < 0) for p in pay[:4]]
    pos = [x-y for x, y in zip(top, neg)]
    gate = z-max(pos)-max(neg)
    return dict(Score=z-max(top), Gate=gate, Signs=gate, Pair=z-sum(pay[4]))


def panel(data):
    out = {}
    for i in range(50, 100):
        options = [compare(*data[i, q]) for q in (0, 1)]
        out[i] = {name: min(o[name] for o in options) for name in options[0]}
    return out


def savings(low, bills, a, b):
    # Compare a to b with b containing a at each common-law score.
    gap = {i: max(0, d[a]-bills[b][i][1]-UPPER) for i, d in low.items()}
    scores = [i for i in range(1, 100) if gap[max(i, 100-i)] > 0]
    return float(average(gap)*MILLION), scores


if __name__ == '__main__':
    bills = programs()
    for name in ('lower.csv', 'fine.csv'):
        d = panel(rows(OLD/name))
        print(name, 'Gate lower', float(average({i: v['Gate'] for i, v in d.items()})))
        for a, b in [('Score', 'Gate'), ('Signs', 'Pair')]:
            x, win = savings(d, bills, a, b)
            print(a, 'minus', b, 'at least', round(x, 7), 'millionths at', len(win), 'scores')
    for k in ('Score', 'Gate', 'Pair'):
        print(k, 'fixed 0, half, 1', *(round(float(average({i: z[j] for i, z in bills[k].items()})), 12)
                                     for j in range(3)))
