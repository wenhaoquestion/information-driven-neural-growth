"""All deterministic messages and binding flags. Bills use exact rational units."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

OLD = Path('prior')
MAPS = json.loads((OLD/'248-discovery/maps.json').read_text())
ROWS = MAPS['cells']
BOUNDS = json.loads((OLD/'257-discovery/envelope.json').read_text())['bounds']
F = tuple(map(Q, BOUNDS['fixed_full']))
G = tuple(map(Q, BOUNDS['full_gain']))
L = Q(BOUNDS['low_threshold'])/2
A = Q(243, 8960)
C = Q(5199, 784)
ASK = Q(1, 40)
PI = [Q(x, 28) for x in (1, 7, 21, 27)]
LOGS = range(8)
CNT = [z.bit_count() for z in LOGS]
WT = [Q(7 if z in (0, 7) else 3, 32) for z in LOGS]
LOW = sum(1 << z for z in LOGS if CNT[z] <= 1)
HIGH = 255 ^ LOW
OTHER = Q(607077, 114688)


def elements(mask):
    return [z for z in LOGS if mask >> z & 1]


def mass(mask):
    return sum((WT[z] for z in elements(mask)), Q(0))


def leaf(mask):
    k = elements(mask)
    amount = mass(mask)
    p = sum(WT[z]*PI[CNT[z]] for z in k)/amount
    r = ROWS[str(p)]
    witnesses = sum(WT[z]*Q(ROWS[str(PI[CNT[z]])]['witness']) for z in k)
    deficit = amount*min(Q(r['stay']), Q(r['change']))-witnesses
    switching = amount*(Q(r['change'])-Q(r['witness']))
    return dict(mask=mask, p=p, weight=amount, cross=bool(mask & LOW and mask & HIGH),
                deficit=deficit, switching=switching)


TABLE = {m: leaf(m) for m in range(1, 256)}


def bounds():
    cross = min((v['deficit'], m) for m, v in TABLE.items() if v['cross'])
    edits = min((v['switching'], m) for m, v in TABLE.items()
                if not v['cross'] and m != 128)
    assert edits[0] > G[1]
    assert cross[0]-G[1] > L+ASK
    assert OTHER > F[1]+L+ASK
    for m in range(1, 256):
        if not (m & HIGH):
            r = ROWS[str(TABLE[m]['p'])]
            assert r['stay'] == r['witness']
    assert TABLE[128]['p'] == Q(27, 28)
    assert Q(ROWS['27/28']['change']) == C
    assert 9*Q(3, 14)**2*Q(7*3, 10*32) == A
    # Restrict the released one-bit check to maps constant on each prefix.
    rules = {k: MAPS['rules'][expand(k)] for k in range(16)}
    lower = min(Q(x['editable']) for x in rules.values())
    upper = min(Q(u) for x in rules.values() for u in x['upper'])
    assert min(Q(x['other']) for x in rules.values()) > upper
    assert all(Q(ROWS[str(TABLE[expand(k)]['p'])]['change']) >
               Q(ROWS[str(TABLE[expand(k)]['p'])]['witness']) for k in range(1, 16))
    return dict(cross=cross, crossing_gap=cross[0]-G[1]-L-ASK, edits=edits,
                other_margin=OTHER-F[1]-L-ASK, skip=[lower, upper],
                skip_gap=lower-F[1]-L-ASK)


def expand(root):
    return sum(3 << (2*i) for i in range(4) if root >> i & 1)


def actions(mask):
    # S binds before the last reading, P binds and pays for a reply,
    # H buys and holds. Unreached decisions are included in counts.
    yield 'S', (mask,), Q(0), Q(0)
    v = mask
    while True:
        for label in ('P', 'H'):
            yield label, (v, mask ^ v), mass(mask), mass(mask) if label == 'H' else Q(0)
        if not v:
            break
        v = (v-1) & mask


def comparison():
    roots = Counter()
    hist = Counter()
    records = defaultdict(Counter)
    for root in range(16):
        top = expand(root)
        for pair in product(actions(top), actions(255 ^ top)):
            roots[''.join(x[0] for x in pair)] += 1
            leaves = [m for x in pair for m in x[1] if m]
            if any(TABLE[m]['cross'] for m in leaves):
                hist['cross'] += 1
                continue
            # The low and high pooling penalties are indexed by the
            # number of nonunanimous logs paired with 000 or 111.
            lo, hi = [next(m for m in leaves if m & z).bit_count()-1 for z in (1, 128)]
            purchase = sum(x[2] for x in pair)
            hold = sum(x[3] for x in pair)
            can_switch = any(x[0] == 'H' and 128 in x[1] for x in pair)
            if can_switch:
                assert root in (7, 8) and (lo, hi) == (3, 0)
                assert hold >= Q(5, 16) and purchase == 1
            hist['can_isolate' if can_switch else 'stay'] += 1
            records[lo, hi, purchase, hold, can_switch][min(root, 15-root)] += 1
    result = []
    for (lo, hi, buy, delay, change), counts in sorted(records.items()):
        result.append(dict(low=lo, high=hi, buy=buy, hold=delay,
                           can_isolate=change, roots=dict(sorted(counts.items()))))
    assert sum(roots.values()) == 16+4*5**4+4*2**12
    assert hist == dict(cross=18572, stay=312, can_isolate=16)
    assert {(r["low"], r["high"]) for r in result} == {
        (0, 3), (1, 1), (1, 3), (2, 2), (3, 0), (3, 1), (3, 3)}
    return dict(flags=dict(roots), total=sum(roots.values()), cases=dict(hist), rows=result)


if __name__ == '__main__':
    checks = bounds()
    rec = comparison()
    print('bounds', {k: float(x) if isinstance(x, Q) else list(map(float, x))
                     for k, x in checks.items()})
    print(rec['total'], rec['cases'], rec['flags'])
    for r in rec['rows']:
        if not r['hold'] or r['can_isolate']:
            print(r)
    Path('prefix.json').write_text(json.dumps(dict(checks=checks, **rec),
                                            default=str, indent=2)+'\n')
