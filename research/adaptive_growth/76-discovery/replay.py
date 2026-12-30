"""Replay the sealed slots and score them independently of the converse."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = range(6)
CYCLES = ((1, 2, 3, 4, 5, 0), (1, 4, 3, 0, 5, 2))  # successors


def trace(name, rule):
    graph = CYCLES[name == 'switch']
    slots = {tuple(slot) for slot in rule['extra']}
    assert len(slots) == len(rule['extra'])
    stored = [[] for _ in SITES]
    for t in range(4):
        # Tokens name a source and sampling time. Only that sign travels.
        fresh = [(i, t) for i in SITES]
        short = t == 3 and name.startswith('late')
        known = [[fresh[i]]+stored[i] for i in SITES]
        new = [[] for _ in SITES]
        for h in (1, 2):
            incoming = [[] for _ in SITES]
            for i, dest in enumerate(graph):
                if h == 1:
                    msg = [fresh[i]] if not short else []
                    if stored[i]:
                        msg.append(stored[i][1])
                else:
                    msg = first[i][:1] if short else first[i].copy()
                if short and i % 2 == 0 and int(name[4+i//2]) == h:
                    msg.append(fresh[i])
                key = t, h, i
                assert len(msg) == 1 + int(key in slots)
                slots.discard(key)
                incoming[dest] = msg
            if h == 1:
                first = incoming
            for i, msg in enumerate(incoming):
                known[i].extend(msg)
                if rule['mask'] >> i & 1 and t < 3:
                    assert msg[0][1] == t
                    new[i].append(msg[0])
        assert max(map(len, new)) <= 6
        stored = new
        for i in SITES:
            yield t, i, tuple(max((s for j, s in known[i] if j == a), default=-1)
                              for a in SITES)
    assert not slots


@cache
def error(t, seen, p, used):
    loss = 0
    for path in product((-1, 1), repeat=4):
        weight = Q(1, 2)
        for a, b in zip(path, path[1:]):
            weight *= Q(7 if a == b else 1, 8)
        prediction = 0 if seen < 0 else p * Q(3, 4)**(t-seen) * path[seen]/2
        loss += weight * (prediction - Q(used*path[t], 2))**2
    return loss


def bill(name, rule):
    traces = list(trace(name, rule))
    losses = []
    for k in range(4):
        p = Q(3**k, 3**k+3**(3-k))
        loss = Q(0)
        for t, i, latest in traces:
            for j, when in enumerate(latest):
                u, v = [i in (g[j], g[g[j]]) for g in CYCLES]
                prob = (1-p)*u + p*v
                # Independent centered source errors have vanishing cross terms.
                loss += (1-p)*error(t, when, prob, u) + p*error(t, when, prob, v)
        losses.append(loss)
    storage = Q(rule['mask'].bit_count(), 8)
    edit = 2*sum(x != y for x, y in zip(CYCLES[0], CYCLES[name == 'switch']))
    return dict(service=losses, storage=storage, edit=edit, reserved=len(rule['extra']),
                before_reservations=[v+storage+edit for v in losses])


def main():
    for line in (HERE/'seal.sha256').read_text().splitlines():
        digest, file = line.split()
        assert sha256((HERE/file).read_bytes()).hexdigest() == digest
    rules = json.loads((HERE/'rules.json').read_text())
    results = {key: bill(key, rule) for key, rule in rules.items()}
    assert len(results) == 11
    assert all(row == results['late111'] for key, row in results.items() if key.startswith('late'))
    assert results['late111']['reserved'] == 27 and results['full']['reserved'] == 36
    full = results['full']['before_reservations']
    late = results['late111']['before_reservations']
    plain = results['plain']['before_reservations']
    switch = results['switch']['before_reservations'][3]
    assert switch == Q(5199, 784)
    assert full[2:] == [Q(7221, 1024), Q(6357, 1024)]
    assert late[3]-full[3] == 9*Q(1, 7168)
    base, slope = Q(3, 16), 0
    for log in product((0, 1), repeat=3):
        k = sum(log)
        mass = Q(3**k+3**(3-k), 128)
        base += mass*(plain[k] if k <= 1 else full[k])
        slope += mass*(0 if k <= 1 else 36)
    assert (base, slope) == (Q(68445, 14336), 18)
    summary = dict(free=base, full_slope=slope, full_limit=(switch-full[3])/36,
                   late_limit=(switch-late[3])/27)
    print(json.dumps(summary, default=str))
    (HERE/'bills.json').write_text(json.dumps(dict(summary=summary, rules=results),
                                                default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
