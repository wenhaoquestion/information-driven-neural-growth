"""Replay the sealed rules without importing the optimizer. Standard library only."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = range(6)
# The two sources of each target, in receiver order, by hidden state.
PAIRS = (((5, 4), (0, 5), (1, 0), (2, 1), (3, 2), (4, 3)),
         ((3, 2), (0, 3), (5, 4), (2, 5), (1, 0), (4, 1)))


def route(rule):
    """Trace the sample time of each carried bit. Timestamps are compile-time data."""
    graph = rule['successor']
    assert sorted(graph) == list(SITES) and 0 <= rule['mask'] < 64
    keep = [{} for _ in SITES]
    trace = []
    for t in range(4):
        sites = [dict(register) for register in keep]
        for i in SITES:
            sites[i][i] = t
        for _ in range(2):
            after = [dict(msg) for msg in sites]
            for sender, receiver in enumerate(graph):
                for j, when in sites[sender].items():
                    after[receiver][j] = max(when, after[receiver].get(j, -1))
            sites = after
        for i in SITES:
            assert len(sites[i]) <= 6
            expected = {j: t-d for j, d in enumerate(rule['age'][i]) if d <= t}
            assert sites[i] == expected
            keep[i] = dict(sites[i]) if rule['mask'] & (1 << i) else {}
        trace.extend(tuple(site.get(j, -1) for j in SITES) for site in sites)
    return tuple(trace)


@cache
def histories(r):
    weighted = []
    for path in product((-1, 1), repeat=4):
        mass = Q(1, 2)
        for a, b in zip(path, path[1:]):
            mass *= (1 + a*b*r) / 2
        weighted.append((path, mass))
    assert sum(m for _, m in weighted) == 1
    return weighted


@cache
def loss(r, t, when, inclusion, used):
    total = Q(0)
    for path, mass in histories(r):
        prediction = Q(0)
        if when >= 0:
            prediction = inclusion * r**(t-when) * path[when] / 2
        truth = Q(used * path[t], 2)
        total += mass * (prediction - truth)**2
    return total


def evaluate(row, kind):
    policy = row[kind]
    initial = policy['initial']
    assert sorted(initial) == list(SITES)
    c, r = Q(row['c']), Q(row['r'])
    service = wiring = storage = mass = Q(0)
    for log in product((0, 1), repeat=3):
        rule = policy['by_count'][sum(log)]
        trace = route(rule)
        edits = sum(a != b for a, b in zip(initial, rule['successor']))
        assert kind == 'editable' or edits == 0
        joint = [Q(3**log.count(s), 128) for s in (0, 1)]
        for s, prob in enumerate(joint):
            mass += prob
            storage += prob * c * rule['mask'].bit_count()
            wiring += prob * 2 * edits
            for index, seen in enumerate(trace):
                t, i = divmod(index, 6)
                for j, when in enumerate(seen):
                    present = [int(j in pairs[i]) for pairs in PAIRS]
                    incl = sum(w*b for w, b in zip(joint, present)) / sum(joint)
                    service += prob * loss(r, t, when, incl, present[s])
    assert mass == 1
    measurement = Q(3, 16)
    total = service + wiring + storage + measurement
    assert total == Q(policy['total'])
    return dict(service=str(service), edit=str(wiring), storage=str(storage),
                measurement=str(measurement), total=str(total))


def main():
    for file, digest in json.loads((HERE / 'seal.json').read_text()).items():
        assert sha256((HERE / file).read_bytes()).hexdigest() == digest
    rows = json.loads((HERE / 'rules.json').read_text())
    assert [(Q(u['c']), Q(u['r'])) for u in rows] == list(product(
        [Q(1, 8), 0, Q(1, 2), 12], [Q(j, 4) for j in range(5)]))
    scores = []
    for row in rows:
        f = evaluate(row, 'fixed')
        e = evaluate(row, 'editable')
        m = Q(row['requires_change'])
        assert Q(e['total']) == min(Q(f['total']), m)
        delta = Q(f['total']) - Q(e['total'])
        print(row['c'], row['r'], f['total'], e['total'], delta)
        scores.append(dict(c=row['c'], r=row['r'], fixed=f, editable=e,
                           saving=str(delta), search_requires_change=str(m)))
    (HERE / 'scores.json').write_text(json.dumps(scores, indent=2) + '\n')
    print('Verified 40 policies on all eight logs and both states.')


if __name__ == '__main__':
    main()
