"""Check the two test prices directly, allowing distinct actions for all eight logs."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

PRIOR = Path('prior/248-discovery')
ROWS = json.loads((PRIOR/'maps.json').read_text())['cells']
CASES = json.loads(Path('envelope.json').read_text())
ORDERS = [(0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3)]
SIGNS = list(product((-1, 1), repeat=6))
LOGS = range(8)
LABELS = (0, 1)


def distribution():
    # Start from the order and the three flips, then form the log.
    freq = [[0, 0] for _ in LOGS]
    for b in LABELS:
        for noise in product(LABELS, repeat=3):
            index = 0
            for x in noise:
                index = 2*index+(b ^ x)
            freq[index][b] += 3**noise.count(0)
    assert sum(map(sum, freq)) == 128
    return freq


FREQ = distribution()


def weights(mask):
    return [sum(FREQ[z][b] for z in LOGS if mask >> z & 1) for b in LABELS]


def target(s, j, order):
    k = order.index(j)
    return Q(s[order[k-1]]+s[order[k-2]], 2)


def view(s, j, wiring):
    i = wiring.index(j)
    return s[j], s[wiring[i-1]], s[wiring[i-2]]


def estimates(wiring):
    result = {}
    differences = []
    for site in range(6):
        groups = defaultdict(list)
        for s in SIGNS:
            groups[view(s, site, wiring)].append(s)
        assert len(groups) == 8
        variation = 0
        for key, states in groups.items():
            means = [sum(target(s, site, order) for s in states)/len(states) for order in ORDERS]
            result[site, key] = means
            variation += Q(len(states), 64)*(means[0]-means[1])**2
        differences.append(variation)
    assert sum(differences) == Q(9, 4)
    return result, differences


@cache
def opening(p, order_index=0):
    # The order is used for scoring only. Predictions see just p and the triple.
    wiring = ORDERS[order_index]
    tables = MEANS[order_index][0]
    losses = [0, 0]
    for s in SIGNS:
        for j in range(6):
            x, y = tables[j, view(s, j, wiring)]
            estimate = x+p*(y-x)
            for b in LABELS:
                losses[b] += (estimate-target(s, j, ORDERS[b]))**2
    return ((1-p)*losses[0]+p*losses[1])/64


MEANS = [estimates(g) for g in ORDERS]


def refit(mask, order_index=0):
    x, y = weights(mask)
    amount = Q(x+y, 128)
    score = amount*opening(Q(y, x+y), order_index)
    for z, (a, b) in enumerate(FREQ):
        if mask >> z & 1:
            score -= Q(a+b, 128)*opening(Q(b, a+b), order_index)
    return score


def leaf(mask):
    if not mask:
        return Q(0), Q(0), Q(0)
    x, y = weights(mask)
    size = Q(x+y, 128)
    # Separate per-log retention witnesses upper bound the subtracted full cost.
    base = sum(Q(a+b, 128)*Q(ROWS[str(Q(b, a+b))]['witness'])
               for z, (a, b) in enumerate(FREQ) if mask >> z & 1)
    rule = ROWS[str(Q(y, x+y))]
    extra = refit(mask)
    assert extra >= 0
    return size, max(extra, size*Q(rule['stay'])-base), size*Q(rule['change'])-base


def branches(first, buy, costs):
    # The second bit partitions only this branch. On purchase its mass is
    # charged even for a constant second bit. Both leaves share the edit flag.
    subset = first
    while True:
        a, b = costs[subset], costs[first ^ subset]
        yield (subset, first ^ subset), buy*(a[0]+b[0]), a[1]+b[1], a[2]+b[2]
        if not buy or not subset:
            break
        subset = (subset-1) & first


def exhaustive():
    costs = [leaf(mask) for mask in range(256)]
    fees = [Q(0), Q(1, 40)]
    tally = defaultdict(int)
    best = {}
    winners = defaultdict(list)
    for mask in range(256):
        for left, right in product(LABELS, repeat=2):
            for a, b in product(branches(255-mask, left, costs), branches(mask, right, costs)):
                rate = a[1]+b[1]
                keep = a[2]+b[2]
                # Independent choices at each nonempty first branch.
                edit = []
                if mask != 255:
                    edit.append(a[3]+b[2])
                if mask:
                    edit.append(a[2]+b[3])
                if 0 < mask < 255:
                    edit.append(a[3]+b[3])
                switch = min(edit)
                tally[left, right] += 1
                for fee in fees:
                    # Compare to optimal fixed full service plus a compulsory purchase.
                    offset = (rate-1)*fee
                    gap = min(keep, switch)+offset
                    assert switch+offset > 0 and gap >= 0
                    if not gap:
                        assert rate == 1 and left and right
                        winners[str(fee)].append(list(a[0]+b[0]))
                    for key, value in (('edit', switch+offset), ('any', gap),
                                       ('positive', gap if gap else None),
                                       ('one_branch', gap if left+right == 1 else None)):
                        if value is not None:
                            index = str(fee)+' '+key
                            best[index] = min(best.get(index, value), value)
    assert dict(tally) == {(i, j): (2+i+j)**8 for i, j in product(LABELS, repeat=2)}
    for case in CASES['tests']:
        fee = case['fee']
        assert len(winners[fee]) == 24
        assert all(sorted(v) == [1, 22, 104, 128] for v in winners[fee])
        assert best[fee+' one_branch'] >= Q(case['one_purchased_branch_loss_floor'])
    return dict(shapes={str(a)+str(b): v for (a, b), v in tally.items()},
                total=sum(tally.values()), margins=best, winners=winners)


def main():
    record = {}
    for index, wiring in enumerate(ORDERS):
        for group in (23, 232):
            value = refit(group, index)
            assert value*2 == Q(729, 28672)
            record[''.join(map(str, wiring))+' '+str(group)] = dict(
                per_site=MEANS[index][1], conditional_refit=value*2)
    assert 8*refit(23) == Q(CASES['bounds']['low_threshold'])
    assert all(refit(k, 0) == refit(255-sum(1 << (7-z) for z in LOGS if not k >> z & 1), 1)
               for k in range(1, 256))
    result = exhaustive()
    print('Opening verified on 64 vectors for both layouts.')
    print(result['total'], 'trees. Strict comparison with edits and 24 ties at each test price.')
    print(result['margins'])
    Path('ordered.json').write_text(json.dumps(dict(opening=record, **result),
                                              indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
