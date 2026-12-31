"""Reprice group transfers by subset enumeration, then audit the final threshold."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import json
import subsets as v


def read(name):
    return json.loads(Path(name+'.json').read_text())


def phase(m, rows, t, loc, dest):
    missing = [not m >> j & 1 for j in range(6)]*2
    value = 0
    for i in (0, 2, 4):
        j, k = (i+2) % 6, (i+4) % 6
        value += v.evaluate(t, 2+(loc == i+1), 2+(dest == j), 2+(loc == j),
                            2+(dest == (j+1) % 6), rows[t, i], rows[t, j],
                            rows.get((t+1, j), v.ZERO), rows.get((t+1, k), v.ZERO),
                            missing[i], missing[i+2], missing[i+1], False)
    return value


def check(m, item):
    rows = {(t, i): tuple(values) for t, i, *values in item['transfer']}
    assert len(rows) == 9 and v.S*7*27**2//(16*80**2) >= 20_000_000
    for (t, i), r in rows.items():
        assert len(r) == 5 and min(r) >= 0 and r[3] <= v.S
        if t == 1 or not m >> i & 1:
            assert r[1] == r[3] == r[4] == 0
        if t == 1 or not m >> ((i-1) % 6) & 1:
            assert r[2] == 0
    ref = 12-12*Q(1, 4)-36*Q(4, 80)**2-27*Q(27, 80)**2+Q(m.bit_count(), 8)
    # Reoptimize all moves via a six-state shortest path.
    costs = [ref+Q(1, 40)]*6
    stay = ref
    for r in range(3):
        stay += phase(m, rows, r+1, -1, -1)
        assert phase(m, rows, r+1, -1, -1) == Q(item['narrow'][r])
        after = []
        for b in range(6):
            trials = []
            for a in range(6):
                local = phase(m, rows, r+1, a, b)
                assert local == Q(item['wide'][r][6*a+b])
                trials.extend(x+local+Q((a != b)+(a != j), 40)
                              for j, x in enumerate(costs))
            after.append(min(trials))
        costs = after
    assert stay == Q(item['decline'])
    assert min(costs) >= min(Q(item['stable']), Q(item['lease'])+Q(1, 40))
    assert min(stay, *costs) >= Q(item['floor']) or Q(item['scalar']) >= Q(item['floor'])
    return stay, min(costs)


def main():
    ledger = read('service')
    scalar = read('prices')['9/10']['cases']
    candidates = {i: check(int(i), item) for i, item in ledger['grouped'].items()}
    assert len(scalar) == 64
    floor = Q(ledger['floor'])
    assert floor == Q('6.965818015375')
    exceptions = []
    for m, s in enumerate(scalar):
        rotations = [sum(1 << ((j+k) % 6) for j in range(6) if m >> j & 1)
                     for k in (0, 2, 4)]
        label = str(min(rotations))
        bound = Q(s['floor'])
        if bound >= Q('6.971154'):
            continue
        assert bound == Q(ledger['grouped'][label]['scalar'])
        no, yes = candidates[label]
        assert yes >= Q('6.971154')
        assert no >= floor
        if no < Q('6.971154'):
            exceptions.append(m)
    assert set(exceptions) == {63 ^ (1 << j) for j in (0, 2, 4)}
    print('444 phase comparisons passed. Only unleased, missing one even register survives.')
    print('Remaining mask possibilities', exceptions)


if __name__ == '__main__':
    main()
