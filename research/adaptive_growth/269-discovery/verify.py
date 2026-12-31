"""Directly price replies per ordered prefix, using no count reduction or tree code."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

ROWS = json.loads(Path('prior/248-discovery/maps.json').read_text())['cells']
D = json.loads(Path('decision.json').read_text())
CASES = json.loads(Path('prefix.json').read_text())
BITS = (0, 1)
PREFIXES = list(product(BITS, repeat=2))
LOGS = list(product(BITS, repeat=3))
FREQ = {s: [0, 0] for s in LOGS}
for h in BITS:
    for noise in LOGS:
        s = tuple(h ^ e for e in noise)
        FREQ[s][h] += 3**noise.count(0)
assert sum(map(sum, FREQ.values())) == 128


def weight(logs):
    n = sum(sum(FREQ[s]) for s in logs)
    return Q(n, 128), Q(sum(FREQ[s][1] for s in logs), n) if n else None


def all_cells():
    # Compare every possible pooled leaf against its separate witnesses.
    cross, switch = [], []
    for selection in product(BITS, repeat=len(LOGS)):
        s = [a for a, yes in zip(LOGS, selection) if yes]
        if not s:
            continue
        p, q = weight(s)
        r = ROWS[str(q)]
        change = p*Q(r['change'])
        if len({sum(a) >= 2 for a in s}) == 2:
            full = sum(weight([a])[0]*Q(ROWS[str(weight([a])[1])]['witness']) for a in s)
            cross.append(min(p*Q(r['stay']), change)-full)
        elif q != Q(27, 28):
            switch.append(change-p*Q(r['witness']))
    assert min(cross) == Q(CASES['checks']['cross'][0])
    assert min(switch) == Q(CASES['checks']['edits'][0])


@cache
def bills(k):
    # Numerical stress tests, not an assumption of attainability.
    trial = D['interval_stress_only'][k]
    values = {}
    for n in range(1, 256):
        s = [a for j, a in enumerate(LOGS) if n >> j & 1]
        p, q = weight(s)
        r = ROWS[str(q)]
        if all(sum(a) >= 2 for a in s):
            service = Q(trial['values'][str(q)])
        elif all(sum(a) < 2 for a in s):
            service = 9*(1-(1-q)**2)
        else:
            service = Q(r['stay'])  # relaxation on excluded cells
        values[tuple(s)] = p*service, p*Q(r['change'])
    values[()] = Q(0), Q(0)
    return values


@cache
def alternatives(k, selected):
    vals = bills(k)
    p, _ = weight(selected)
    # Tuple of fees, fixed cost, best cost for one early layout and
    # best cost with late layouts. Separately relax all actual changes.
    rows = [(0, 0, vals[selected][0], min(vals[selected]))]
    for answer in product(BITS, repeat=len(selected)):
        a, b = (vals[tuple(x for i, x in enumerate(selected) if answer[i] == z)] for z in BITS)
        stay = a[0]+b[0]
        rows.extend([(p, 0, stay, min(stay, a[1]+b[1])), (p, p, stay, min(a)+min(b))])
    return rows


def check(k, c, d):
    # Optimize two independent child programs at each of the 16 maps.
    choices = []
    count = 0
    for root in product(BITS, repeat=4):
        f = dict(zip(PREFIXES, root))
        fixed, early, late = [], [], []
        ways = 1
        for b in BITS:
            subset = tuple(x for x in LOGS if f[x[:2]] == b)
            menus = alternatives(k, subset)
            ways *= len(menus)
            fixed.append(min(u+c*p+d*h for p, h, u, e in menus))
            early.append(min(e+c*p for p, h, u, e in menus if not h))
            late.append(min(e+c*p+d*h for p, h, u, e in menus))
        count += ways
        choices.append([Q(3, 16)+sum(r) for r in (fixed, early, late)])
    assert count == CASES['total']
    result = list(map(min, zip(*choices)))
    trial = D['interval_stress_only'][k]
    full = Q(3, 16)+sum(bills(k)[s,][0] for s in LOGS)
    fixed = full+c+min(map(Q, trial['fixed_excesses']))
    gain = max(0, Q(trial['J'])-Q(5, 16)*d)
    assert result == [fixed, fixed, fixed-gain]
    assert [r[2] == result[2] for r in choices].count(True) in (2, 4)


if __name__ == '__main__':
    all_cells()
    for k, trial in enumerate(D['interval_stress_only']):
        cutoff = max(Q(0), Q(16, 5)*Q(trial['J']))
        for c, d in product((0, Q(1, 40)), (0, Q(1, 100), cutoff, cutoff/2)):
            check(k, c, d)
    print('Independent subset floors, both stress curves, both fees and cutoff ties passed.')
