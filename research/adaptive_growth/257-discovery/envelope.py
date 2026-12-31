"""Tree reduction and rational bounds for every nonnegative refinement price."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

N = range(4)
PRIOR = Path('prior/248-discovery')
CELL = json.loads((PRIOR/'maps.json').read_text())['cells']
PAID = json.loads((PRIOR/'prices.json').read_text())
PREV = json.loads((PRIOR/'decision.json').read_text())
W = [Q(n, 32) for n in (7, 9, 9, 7)]
P = [Q(n, 28) for n in (1, 7, 21, 27)]
CAL, ASK = Q(3, 16), Q(1, 40)
L, H = (0, 1), (2, 3)
C = Q(5199, 784)


def mass(s):
    return sum((W[k] for k in s), Q(0))


def mean(s):
    return sum(W[k]*P[k] for k in s)/mass(s)


def service(s, key):
    return Q(CELL[str(mean(s))][key])


def mixed(s):
    return any(k < 2 for k in s) and any(k >= 2 for k in s)


def opening(s):
    p = mean(s)
    return Q(9, 4)*sum(W[k]*(P[k]-p)**2 for k in s)/mass(s)


def prices():
    h_min = Q('6.631456550625')
    t_min = Q(PAID['3/4']['minima']['floor'])
    u_min = Q(PAID['27/32']['minima']['floor'])
    a, b, t, h = [service([k], 'witness') for k in N]
    low, u = [service(s, 'witness') for s in (L, H)]
    assert (a, b, low) == tuple(service(s, 'stay') for s in ((0,), (1,), L))
    assert h_min > C == a+6 == service([3], 'change')
    gain = [W[3]*(x-C) for x in (h_min, h)]
    assert gain == list(map(Q, PREV['full_saving']))
    full = [CAL+W[0]*a+W[1]*b+W[2]*x+W[3]*y for x, y in ((t_min, h_min), (t, h))]
    assert full == list(map(Q, PREV['full']['fixed']))
    single = [CAL+(low+x)/2 for x in (u_min, u)]
    assert single == list(map(Q, PREV['both_see_bit']['best']))
    assert Q(607077, 114688) > single[1]
    conditional_low = low-2*(W[0]*a+W[1]*b)
    naive = u_min-2*(W[2]*t+W[3]*h)
    conditional_high = [max(naive, opening(H)), u-2*(W[2]*t_min+W[3]*h_min)]
    assert naive < 0
    assert conditional_low == 4*opening(L) == Q(729, 7168)
    assert conditional_high[0]-ASK == Q(61, 143360)
    assert ASK < conditional_high[0] < conditional_low < conditional_high[1]
    # Each pair contains the whole count classes, even when embedded
    # in a larger mixed leaf. Grant them a separate optimal action.
    cross = {}
    for i, j in product(L, H):
        floor = min(service([i, j], key) for key in ('stay', 'change'))
        cross[str(i)+str(j)] = mass([i, j])*floor-sum(W[k]*service([k], 'witness')
                                                       for k in (i, j))
    excess = min(cross.values())-gain[1]-(single[1]-full[0])
    assert excess > 0
    # An edited branch containing a nonexceptional count loses to a
    # legal replacement for each leaf, including any mixed 23 leaf.
    margins = {}
    for s in ((0,), (1,), (2,), L, H):
        margins[''.join(map(str, s))] = mass(s)*(service(s, 'change')-service(s, 'witness'))
    assert min(margins.values()) > gain[1]
    # If 111 alone gets the edit, service must pool 0 and 1.
    # Compare F+low/2-G+25c/32 with min(F+c,F+low/2+c/2).
    at_crossing = Q(9, 32)*conditional_low-gain[1]
    assert at_crossing > 0
    return dict(fixed_full=full, full_gain=gain, one_bit=single,
                low_threshold=conditional_low, high_threshold=conditional_high,
                high_naive_lower=naive, cross_regrets=cross,
                cross_margin=excess, replacement_margins=margins,
                edit_isolation_margin=at_crossing,
                other_start_margin=Q(607077, 114688)-single[1])


def scan():
    # For each first-bit value choose a public purchase decision.
    # Assign each of the four counts to one available transcript.
    # For each reached first branch allow edit or retention.
    reasons = Counter()
    selective = defaultdict(set)
    hist = Counter()
    examples = {}
    for buy in product(range(2), repeat=2):
        symbols = [(r, z) for r in (0, 1) for z in range(1+buy[r])]
        for assignment in product(symbols, repeat=4):
            cells = defaultdict(list)
            for k, leaf in enumerate(assignment):
                cells[leaf].append(k)
            used = sorted({r for r, z in cells})
            prob = mass(k for k, (r, z) in enumerate(assignment) if buy[r])
            hist[str(prob)] += 1
            for change in product(range(2), repeat=len(used)):
                edit = {r for r, bit in zip(used, change) if bit}
                if any(mixed(s) for s in cells.values()):
                    reason = 'mixed'
                elif edit:
                    edited = [k for k, (r, z) in enumerate(assignment) if r in edit]
                    if edited != [3]:
                        reason = 'costly_change'
                    else:
                        assert len(cells) == 3 and assignment[0] == assignment[1]
                        assert prob >= Q(25, 32)
                        reason = 'isolated_edit'
                else:
                    split = [int(assignment[i] != assignment[j]) for i, j in (L, H)]
                    best = Q(sum(split), 2)
                    assert prob >= best
                    code = ''.join(map(str, split))
                    selective[code].add(prob)
                    reason = code if prob == best else 'wasted_purchase'
                    if prob == best:
                        examples.setdefault(code, dict(buy=buy, assignment=assignment))
                reasons[reason] += 1
    assert sum(hist.values()) == 2**4+2*3**4+4**4
    assert {k: reasons[k] for k in ('00', '01', '10', '11')} == {
        '00': 2, '01': 4, '10': 4, '11': 24}
    return dict(count_maps=sum(hist.values()), by_probability=dict(hist),
                with_actions=sum(reasons.values()), cases=dict(reasons),
                retention_rates={k: sorted(v) for k, v in selective.items()}, examples=examples)


def tests(bounds):
    ell = bounds['low_threshold']
    lo, hi = bounds['high_threshold']
    full = bounds['fixed_full']
    gain = bounds['full_gain']
    result = []
    for fee in (Q(0), ASK):
        assert fee < min(lo, ell)
        result.append(dict(fee=fee, purchase=1, edit_gain=0,
                           fixed_and_editable=[x+fee for x in full],
                           saving_vs_none=[(ell+x)/2-fee for x in (lo, hi)],
                           one_purchased_branch_loss_floor=(min(ell, lo)-fee)/2,
                           full_log_control_fixed=full,
                           full_log_control_editable=[f-g for f, g in zip(full, gain)],
                           gap_to_full_log_editable=[fee+g for g in gain]))
    return result


if __name__ == '__main__':
    bounds = prices()
    ledger = dict(bounds=bounds, counts=scan(), tests=tests(bounds))
    for name, entry in bounds.items():
        if isinstance(entry, list):
            print(name, [float(v) for v in entry])
        elif not isinstance(entry, dict):
            print(name, entry, float(entry))
    print(ledger['counts']['cases'])
    Path('envelope.json').write_text(json.dumps(ledger, indent=2, default=str)+'\n')
