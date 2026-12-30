"""Evaluate the sealed codes by local forwarding and exact history integration."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = range(6)
COPY = Q(3, 4)


def trace(graph, mask, code):
    # Each key identifies a source and each value identifies the time of its sign.
    # Only the sign bit actually travels. The schedule fixes all keys and times.
    stored = [{} for _ in SITES]
    for t in range(4):
        have = [dict(s) for s in stored]
        use_old = code == 'alternate' and t % 2 == 1
        for i in SITES:
            have[i][i] = t
        for hop in range(2):
            received = [None] * 6
            for i, dst in enumerate(graph):
                if code == 'wide':
                    msg = have[i].copy()
                elif hop:
                    msg = first[i]
                else:
                    msg = stored[i] if use_old and i % 2 else {i: t}
                assert len(msg) == 1 or code == 'wide'
                received[dst] = msg
            if not hop:
                first = received
            for i, msg in enumerate(received):
                for j, when in msg.items():
                    have[i][j] = max(when, have[i].get(j, -1))
        for i in SITES:
            yield t, i, have[i]
            if mask >> i & 1:
                stored[i] = have[i] if code == 'wide' else ({} if use_old else received[i])
            assert len(stored[i]) <= 6


@cache
def squared_error(t, when, probability, included):
    # Source contributions have zero cross terms conditional on log and hidden bit.
    loss = Q(0)
    for history in product((-1, 1), repeat=4):
        mass = Q(1, 2)
        for a, b in zip(history, history[1:]):
            mass *= Q(7 if a == b else 1, 8)
        predicted = 0 if when < 0 else probability * COPY**(t-when) * history[when] / 2
        truth = Q(included * history[t], 2)
        loss += mass * (predicted - truth)**2
    return loss


def evaluate(rules, name):
    cycles = rules['initial_successor'], rules['changed_successor']
    assert cycles == ([1, 2, 3, 4, 5, 0], [1, 4, 3, 0, 5, 2])
    rows = {}
    for k, code in enumerate(rules['by_ones'][name]):
        graph = cycles[code == 'switch']
        mask = rules['masks'][code]
        assert not name.startswith('fixed') or graph == cycles[0]
        assert code != 'wide' or name.endswith('unlimited')
        posterior = Q(3**k, 3**k + 3**(3-k))
        state = [1-posterior, posterior]
        storage = Q(mask.bit_count(), 8)
        edit = 2 * sum(a != b for a, b in zip(graph, cycles[0]))
        service = Q(0)
        for t, i, visible in trace(graph, mask, code):
            for j in SITES:
                included = [i in (g[j], g[g[j]]) for g in cycles]
                p = sum(a*w for a, w in zip(included, state))
                service += sum(w*squared_error(t, visible.get(j, -1), p, h)
                               for h, w in zip(included, state))
        rows[k] = dict(storage=storage, edit=edit, service=service,
                       conditional=storage+edit+service)
    bill = dict(calibration=Q(3, 16), storage=0, edit=0, service=0)
    for log in product((0, 1), repeat=3):
        prob = Q(3**log.count(0)+3**log.count(1), 128)
        for key in ('storage', 'edit', 'service'):
            bill[key] += prob*rows[sum(log)][key]
    bill['total'] = sum(bill.values())
    return dict(expected=bill, by_ones=list(rows.values()))


def main():
    for line in (HERE/'seal.sha256').read_text().splitlines():
        digest, file = line.split()
        assert sha256((HERE/file).read_bytes()).hexdigest() == digest
    rules = json.loads((HERE/'rules.json').read_text())
    bills = {name: evaluate(rules, name) for name in rules['by_ones']}
    for name, record in bills.items():
        print(name, record['expected']['total'], [str(x['conditional']) for x in record['by_ones']])
    assert bills['fixed_plain']['expected']['total'] == Q(1293, 224)
    assert bills['editable_plain']['expected']['total'] == Q(2355, 448)
    assert bills['fixed_unlimited'] == bills['editable_unlimited']
    assert bills['fixed_unlimited']['expected']['total'] == Q(68445, 14336)
    (HERE/'bills.json').write_text(json.dumps(bills, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
