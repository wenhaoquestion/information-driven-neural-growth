"""Exact checks of the placement argument. No import of design or replay code."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path
import json

I = range(6)
C = Q(5199, 784)
PRICE = Q(1, 40)


def read(path):
    return json.loads(Path(path).read_text())


def total(counts):
    # Each of eight ordered calibration histories.
    value = Q(3, 16)
    for log in product((0, 1), repeat=3):
        n = sum(log)
        p = Q(3**n+3**(3-n), 128)
        assert Q(3**n, 128)/p == Q((1, 7, 21, 27)[n], 28)
        value += p*counts[n]
    return value


def layouts():
    # Independent of the #88 forward calculation. Write w[i] for the sender
    # into i and propagate reachable source sets for each output backwards.
    A = (5, 0, 1, 2, 3, 4)
    B = (3, 0, 5, 2, 1, 4)
    scale = 4*28**2*16**3
    gain = {}
    for i, j in product(I, repeat=2):
        a, b = [int(j in {t[i], t[t[i]]}) for t in (A, B)]
        if a or b:
            gain[i, j] = [((28-p)*a+p*b)**2 for p in (1, 7, 21, 27)]
    data = {}
    forward = read('prior/88-discovery/layouts.json')
    for w in permutations(I):
        reach = [sum(1 << j for j in {i, w[i], w[w[i]]}) for i in I]
        step = [0]
        for m in reach:
            step += [v | m for v in step]
        best = [30*scale]*4
        for m in range(64):
            cost = [12*scale+m.bit_count()*(scale//8)]*4
            for i, r in enumerate(reach):
                seen = 0
                for d in range(4):
                    unseen = r & ~seen
                    if not unseen:
                        break
                    weight = (4-d)*9**d*16**(3-d)
                    for j in I:
                        if unseen >> j & 1 and (i, j) in gain:
                            for k, a in enumerate(gain[i, j]):
                                cost[k] -= a*weight
                    seen |= r
                    r = step[r & m]
            if w == A:
                assert [Q(a, scale) for a in cost[2:]] == list(map(Q, forward['storage'][m]))
                if m == 0:
                    plain = [Q(a, scale) for a in cost]
            best = list(map(min, best, cost))
        data[w] = best
    others = []
    for w, stay in data.items():
        edit = [30*scale]*4
        for g, other in data.items():
            if w != g:
                change = 2*scale*sum(a != b for a, b in zip(w, g))
                edit = [min(a, b+change) for a, b in zip(edit, other)]
        if w in (A, B):
            for name, row in [('retain', stay), ('require_edit', edit)]:
                expected = list(map(Q, forward[name]))
                assert [Q(a, scale) for a in row] == (expected if w == A else expected[::-1])
        else:
            others.append(total([Q(min(a, b), scale) for a, b in zip(stay, edit)]))
    assert len(others) == 718 and min(others) == Q(607077, 114688)
    stay, edit = [list(map(Q, forward[t])) for t in ('retain', 'require_edit')]
    assert stay[:2] == plain[:2] and edit[-1] == C == 6+plain[0]
    assert all(a < b for a, b in zip(plain[:3], edit))
    benchmark = total(plain[:3]+[C])
    assert benchmark == Q(2355, 448) < min(others)
    return stay, plain, benchmark, min(others)


def full_extras(n):
    # Four distinct words. Check every ordered length vector by Kraft.
    def minimum(cap, weights):
        return min(Q(sum((l-1)*a for l, a in zip(v, weights)), sum(weights))
                   for v in product(range(1, cap+1), repeat=4)
                   if sum(2**(cap-l) for l in v) <= 2**cap)
    extra = (7, 7, 1, 1), (49, 7, 7, 1)
    narrow, wide = [2*(minimum(cap, extra[0])+2*minimum(cap, extra[1])) for cap in (2, 3)]
    assert narrow == 6 and wide == Q(45, 16)
    return (6-n)*narrow+n*wide


def receipts():
    bills = {}
    cases = read('search.json')['cases']
    plans = read('plans.json')
    prior = read('prior/164-discovery/replay.json')
    for key, name in [('EEE', 'Early'), ('LLL', 'Late')]:
        old = prior[name]['variants']['3']
        assert tuple(map(Q, cases['none']['rows'][key])) == (
            Q(old['bill']), sum(map(Q, old['seconds'])))
    for key, report in read('replay.json').items():
        plan = plans[key]
        cases_here = cases[key]
        assert len(cases_here['rows']) == 27
        rows = {t: tuple(map(Q, v)) for t, v in cases_here['rows'].items()}
        best = min(v[0] for v in rows.values())
        ties = sorted(t for t, v in rows.items() if v[0] == best)
        assert ties == cases_here['ties'] == [plan['modes']]
        assert plan['ports'] == ('' if key == 'none' else key)
        for states in report['states']:
            assert len(states['reached']) == 6 and max(states['reached']) <= 64
        loss = []
        for order in (0, 1):
            value = sum(Q(b[order]) for t in report['panel'] for b in t)
            assert value == Q(report['errors'][order])
            loss.append(value)
        bits = sum(Q(n) for t in report['extras'] for r in t for n in r)
        for t in report['extras']:
            for r in t:
                assert all(Q(n) <= 1+(str(i) in key) for i, n in enumerate(r))
        bill = (loss[0]+27*loss[1])/28+Q(3, 4)+PRICE*bits
        assert (bill, bits) == rows[plan['modes']]
        assert bill == Q(report['bill']) == C+Q(report['minus_edit'])
        bills[key] = bill, bits
    assert bills['2'][0] < C < bills['1'][0] and bills['13'][0] < C
    assert bills['none'][0] < Q(prior['Early']['variants']['3']['bill'])
    return bills


def main():
    stay, plain, benchmark, other = layouts()
    bills = receipts()
    short = read('prior/176-discovery/floor.json')
    base = min(Q(short['results']['parity']['lower']),
               *map(Q, read('prior/112-discovery/lower.json')['storage'][:-1]))
    assert base-C == Q(6193569, 78400000000)
    full = [stay[3]+PRICE*full_extras(n) for n in range(7)]
    assert full[6] == Q(6789, 1024) < C < min(full[:6])
    assert stay[2] == Q(7221, 1024) and stay[3] == Q(6357, 1024)
    # A witnesses represented by ports 1, 2 and 13. Rotate by two.
    results = []
    control = read('prior/88-discovery/bills.json')['tail']
    for n in range(7):
        gaps, upper, ceilings = [], [], []
        for subset in combinations(I, n):
            candidates = ['none']
            for key in ('1', '2', '13'):
                if any({(int(z)+d) % 6 for z in key} <= set(subset) for d in (0, 2, 4)):
                    candidates.append(key)
            pool = [bills[k] for k in candidates]
            v, e = bills['none']
            pool.append((v-Q(n, 128), e-Q(5*n, 16)))
            second = stay[2]+PRICE*full_extras(n)
            if n == 6:
                second = min(second, Q(control['k2']['bill']))
                pool.append((Q(control['k3']['bill']), Q(control['k3']['extras'])))
            cost = min(pool)[0]
            gaps.append(max(0, cost-C))
            ceilings.append(max(PRICE+(C-v)/e for v, e in pool))
            upper.append(total(plain[:2]+[second, cost]))
        lo = Q(7, 32)*(base-C) if n == 0 else Q(0)
        hi = Q(7, 32)*max(gaps)
        assert lo <= hi and min(upper) < benchmark < other
        assert (hi == 0) == (n >= 2)
        assert min(ceilings) >= PRICE or n < 2
        results.append(dict(k=n, placements=len(gaps), covered=gaps.count(0),
                            saving=[lo, hi], fixed_upper=min(upper),
                            adequate_price=min(ceilings), full=full[n]))
        print(n, 'covered', gaps.count(0), '/', len(gaps), 'saving', lo, hi,
              'fixed <=', float(min(upper)), 'price', float(min(ceilings)))
    assert results[1]['saving'][1] < Q(1, 20000)
    assert results[0]['saving'][1] == (bills['none'][0]-C)*7/32
    need = 7*(C-bills['2'][0])/9
    assert Q(control['margin']) == Q(10173, 125440)
    assert results[6]['fixed_upper'] == Q(control['mean_bill'])
    assert results[6]['adequate_price'] == Q(1765, 57036)
    obj = dict(unlimited=total(stay), other=other, plain_edit=benchmark,
               count_two_needed=need, rows=results)
    Path('bounds.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
