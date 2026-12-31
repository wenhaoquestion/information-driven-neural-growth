"""Independent witness mixtures, layout interpolation and decision comparisons."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, 'prior/236-discovery')
import layouts as old

REPORT = json.loads(Path('maps.json').read_text())
CONTROL = json.loads(Path('decision.json').read_text())
PRICES = json.loads(Path('prices.json').read_text())
RUN = json.loads(Path('prior/212-discovery/replay.json').read_text())
CAL = Q(3, 16)
A, B = map(old.WIRES.index, [old.A, old.B])


def masses():
    # Begin with the hidden state and actual errors, including all orderings.
    answer = [[0, 0] for _ in range(8)]
    for state in (0, 1):
        for errors in product(range(2), repeat=3):
            z = sum((state ^ flip) << j for j, flip in enumerate(errors))
            answer[z][state] += 3**errors.count(0)
    assert np.sum(answer, axis=0).tolist() == [64, 64]
    return answer


@cache
def price(p):
    bills = {'plain': 12-4*(3*Q(1, 4)+9*((1-p)/2)**2)}
    for count, rows in RUN.items():
        for loc, case in rows.items():
            value = Q(6, 8)
            value += sum(Q(v)/40 for row in case['fees'] for v in row)
            if loc != '------':
                moves = sum(a != b for a, b in zip(loc, loc[1:]))
                value += Q(1+moves, 40)
            for request in case['losses']:
                for x, y in request:
                    value += Q(x)+p*(Q(y)-Q(x))
            bills[count+'/'+loc] = value
    low = min(bills.values())
    row = REPORT['cells'][str(p)]
    assert Q(row['witness']) == low
    assert sorted(row['program']) == sorted(k for k in bills if bills[k] == low)
    return low


def audit_maps():
    weights = masses()
    # Use three published interpolation nodes per layout/mask. Interpolate
    # before taking minima, since the optimizing register set can change.
    u, v, w = np.array([old.reverse(g) for g in old.WIRES])[:, :, 2:5].transpose(2, 0, 1)
    scale = 2*old.DEN
    array = np.array(old.WIRES)
    edit = 2*(array[:, None, :] != array[None, :, :]).sum(axis=2)
    np.fill_diagonal(edit, 90)
    other = np.array([i for i in range(720) if i not in (A, B)])

    @cache
    def actions(x, y):
        n = x+y
        shift = 4*y-2*n
        risks = 2*n*n*v+shift*n*(w-u)+shift**2*(u+w-2*v)
        fixed = risks.min(axis=1)
        actual = (fixed[:, None]+scale*n*n*edit).min(axis=0)
        item = REPORT['cells'][str(Q(y, n))]
        assert Q(int(fixed[A]), scale*n*n) == Q(item['stay'])
        assert Q(int(actual[A]), scale*n*n) == Q(item['change'])
        return fixed, actual

    def score(pair, flipped=False):
        result = CAL
        for x, y in pair:
            result += Q(x+y, 128)*price(Q(x if flipped else y, x+y))
        return result

    # Keep a flag saying whether some edit has occurred. Charge it only
    # in cells of positive mass. Do not allow edits of an unused message.
    win, ties = None, []
    profitable = []
    for idx, row in enumerate(REPORT['rules']):
        pairs = []
        for b in (0, 1):
            logs = [z for z in range(8) if ((idx >> z) & 1) == b]
            if logs:
                pairs.append(tuple(sum(weights[z][state] for z in logs) for state in range(2)))
        upper = [score(pairs), score(pairs, True)]
        assert upper == list(map(Q, row['upper']))
        f = e = None
        den = 1
        for pair in pairs:
            pay, switch = actions(*pair)
            mass = sum(pair)
            if f is None:
                f, e = pay, switch
            else:
                e = np.minimum(e*mass+den*np.minimum(pay, switch), f*mass+den*switch)
                f = f*mass+den*pay
            den *= mass
        cost = lambda x: CAL+Q(int(x), scale*128*den)
        flexible = np.minimum(f, e)
        assert cost(f.min()) == Q(row['fixed'])
        assert cost(flexible.min()) == Q(row['editable'])
        assert cost(flexible[other].min()) == Q(row['other'])
        assert cost(e[other].min()) == Q(row['other_edit']) > min(upper)
        assert [cost(flexible[k]) for k in (A, B)] == list(map(Q, row['named']))
        if win is None or min(upper) < win:
            win, ties = min(upper), []
        if min(upper) == win:
            ties.append(idx)
        if any(pair in ((1, 27), (27, 1)) for pair in pairs):
            profitable.append(idx)
    assert ties == CONTROL['shared_optimal_maps'] == [23, 232]
    assert profitable == CONTROL['positive_maps_both_experiments']
    assert min(Q(r['editable']) for k, r in enumerate(REPORT['rules']) if k not in ties) > win
    print('Independent check passed for', len(REPORT['rules']), 'ordered maps.')


def totals():
    # Direct summation over the logs, evaluating the priced range endpoints
    # separately. The two low counts attain their free lower bounds.
    def service(p, end, edit):
        if p == Q(27, 28) and edit:
            return 6+price(1-p)
        if end:
            return price(p)
        if p == Q(27, 28):
            return Q('6.631456550625')
        if str(p) in PRICES:
            return min(Q(row['floor']) for row in PRICES[str(p)]['cases'])
        return Q(REPORT['cells'][str(p)]['stay'])

    def total(rule, end, edit, reverse=False):
        data = masses()
        result = CAL
        for log, weights in enumerate(data):
            group = [w for k, w in enumerate(data) if rule(log) == rule(k)]
            p = Q(sum(w[int(not reverse)] for w in group), sum(map(sum, group)))
            result += Q(sum(weights), 128)*service(p, end, edit)
        return result

    lo, hi = (0, 1)
    for end in (lo, hi):
        shared = CONTROL['both_see_bit']
        full = CONTROL['full']
        tail = lambda k: k == 7
        majority = lambda k: k.bit_count() >= 2
        fixed = total(int, end, False)
        edit = total(int, end, True)
        assert Q(full['fixed'][end]) == fixed and Q(full['editable'][end]) == edit
        assert Q(shared['singleton_reversed'][end]) == total(tail, end, True, True)
        assert Q(shared['singleton_fixed'][end]) == total(tail, end, False)
        assert Q(shared['singleton_editable'][end]) == total(tail, end, True)
        assert fixed-edit == total(tail, end, False)-total(tail, end, True)
        assert fixed-edit == Q(CONTROL['full_saving'][end]) > 0
        for do in (False, True):
            assert Q(shared['majority'][end]) == total(majority, end, do)
            assert Q(shared['zero'][end]) == total(lambda k: 0, end, do)
    # The full-service control may select a different layout on each bit.
    # Excess versus retention, granting the best edit for each log.
    excess = {}
    for k, (x, y) in enumerate(masses()):
        p = Q(y, x+y)
        excess[k] = Q(x+y, 128)*(Q(REPORT['cells'][str(p)]['change'])-price(p))
    possible = [mask for mask in range(1, 256)
                if sum(excess[z] for z in range(8) if mask >> z & 1) <= 0]
    assert possible == [128]
    print('Log-by-log totals and all topology-only edit sets verified.')


if __name__ == '__main__':
    audit_maps()
    totals()
