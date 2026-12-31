"""Read the certificates, reconstruct the old bill and price each component."""
import csv
import json
from menu import OLD, HERE, S, E, T, FIRST, F, risks, menus, certify, ranges, check


def bounds(pair):
    return [float(f'{float(x):.12f}') for x in pair]


def outward(pair):
    return bounds([pair[0]-F('1e-11'), pair[1]+F('1e-11')])


def verify_search():
    screen = json.loads((HERE/'screen.json').read_text())
    assert screen['tested'] == 161*162//2 and screen['first_margin'] > .00008
    assert screen['limit'] == .0011
    assert all(x > .00013 for key, x in screen['minimum_gap'].items() if key != 'DA')
    data = json.loads((HERE/'pool.json').read_text(), parse_float=F)
    candidates = screen['retained']
    for row in data['log']:
        assert row['examined'] == len(candidates)
        assert all(t in candidates for t in row['kept'])
        candidates = row['kept']
    assert data['log'][-1]['strips'] == 65536
    assert [36, 20] in candidates
    certified = [[36, 20]]
    for line in (HERE/'gaps.txt').read_text().splitlines():
        n, i, j, size, gap = line.split()
        assert int(size) < 400000
        if F(gap) > F('1e-9'):
            certified.append([int(i), int(j)])
    assert sorted(certified) == candidates
    index = data['log'][-2]['kept'].index([36, 20])
    return data['cells'][index], data['cells'][-1]


def inputs():
    # The first plan exposed in both the bit and no-bit calculations.
    prior = {}
    for i, row in enumerate(FIRST, 1):
        for w, r, b in row[2 if 19 <= i <= 81 else 0]:
            assert b
            prior[r] = prior.get(r, F(0))+w/99
    raw = {}
    with (OLD/'cells.csv').open() as f:
        for row in csv.DictReader(f):
            if row['levels'] == '4':
                raw[F(row['prior'])] = row
    vals = risks()
    initial = [sum(w*vals[r][s][1] for r, w in prior.items()) for s in (0, 1)]

    # Recover the original two sign masses together.
    totals = []
    for direction in ('lo', 'hi'):
        def term(r, col):
            row = raw[min(r, 1-r)]
            a, b = [F(row[f'{sign}_{col}_{direction}']) for sign in ('pos', 'neg')]
            if r == F(1, 2):
                return 2*(max if direction == 'lo' else min)(a, b)
            return a+b
        totals.append([sum(w*term(r, col) for r, w in prior.items()) for col in 'pd'])
    mass, damage = zip(*totals)
    return initial, list(mass), [F(2, 3)*d for d in damage]


def evaluate():
    check()
    star, diagnostic = verify_search()
    initial, mass, damage = inputs()
    lines, plans, breaks, base = certify()
    rows = menus()
    ask = F(63, 99)
    common = [F('.604')+T*ask+2*x+y for x, y in zip(initial, base)]
    old = json.loads((OLD/'bills.json').read_text())['4']
    for h, name in enumerate(('lo', 'hi')):
        x = damage[h]/mass[h]
        r = old[name]['Reuse']
        assert r['first'].split() == ['PP' if 19 <= i <= 81 else 'P' for i in range(1, 100)]
        price = sum(min(l[h]+l[2]*x for l in row) for row in rows)/99
        bill = common[h]+mass[h]*(price-base[h])
        assert f'{float(bill+(-1 if h == 0 else 1)*F("1e-11")):.12f}' == r['bill']

    def rule(cells, ids):
        if cells is None:
            groups = [(mass, damage)]
        else:
            groups = [([2*x for x in g[0]], [2*x for x in g[4+i]])
                      for i, g in enumerate(cells)]
        costs = dict(initial=initial, returning=initial.copy(), new=[x-E for x in base],
                     second_clue=[F(0)]*2, conversions=[F(1)]*2)
        bill = common.copy()
        details = []
        for i, ((p, m), idx) in enumerate(zip(groups, ids)):
            ratio = [m[h]/p[1-h] for h in (0, 1)]
            if cells is not None:
                assert m[1] < 2*cells[i][5-i][0]
            assert breaks[idx][1] < ratio[0] <= ratio[1] < breaks[idx+1][0]
            rate = lines[idx][2]
            clue = F(sum(j >= 2 for j in plans[idx]), 99)
            details.append(dict(mass=outward(p), damage=outward(ratio), line=idx,
                                new_pair=str(rate), second=ranges(plans[idx])))
            for h in (0, 1):
                bill[h] += p[h]*lines[idx][h]+rate*m[h]
                costs['returning'][h] += rate*m[h]
                costs['second_clue'][h] += T*clue*p[h]
                costs['conversions'][h] -= (1-rate)*p[1-h]
                risk_change = lines[idx][h]-clue*T+(E-S)*(1-rate)
                costs['new'][h] += min(risk_change*p[0], risk_change*p[1]) if not h else max(
                    risk_change*p[0], risk_change*p[1])
        rates = costs.pop('conversions')
        costs.update(reservation=[F('.6')]*2, fits=[F('.004')]*2, first_clue=[ask*T]*2,
                     first_route=[0]*2, second_route=[(1-x)*S for x in rates[::-1]],
                     conversion_route=[x*S for x in rates], conversion_write=[x*(E-S) for x in rates])
        assert sum(x[0] for x in costs.values()) <= bill[0] <= bill[1] <= sum(x[1] for x in costs.values())
        return dict(bill=outward(bill), conversions=outward(rates), purchases=0,
                    charged_bits=int(cells is not None), cells=details,
                    cost={k: (outward(v) if v[0] != v[1] else bounds(v)) for k, v in costs.items()})

    result = dict(first='1-18 P, 19-81 PP, 82-99 P', no_bit=rule(None, [42]),
                  optimal=rule(star, [36, 20]), local_same_first=rule(diagnostic, [32, 28]))
    gross = [result['no_bit']['bill'][i]-result['optimal']['bill'][1-i] for i in (0, 1)]
    assert .00090 < gross[0] < gross[1] < .0011
    # Compare both policies on the same histories. No-bit always uses D.
    # The original service bill and common second costs cancel.
    fee = []
    for side in (0, 1):
        total = 0
        for i, (g, idx) in enumerate(zip(star, (36, 20))):
            const = lines[42][side]-lines[idx][1-side]
            rate = lines[42][2]-lines[idx][2]
            part = const*g[0][side]
            if i == 0:
                assert rate < 0
                part += rate*g[4][1-side]
            else:
                part += lines[42][2]*g[4][side]-lines[idx][2]*g[5][1-side]
            assert const > 0
            total += 2*part
        fee.append(total)
    assert gross[0] < fee[0] < fee[1] < gross[1]
    result['fee_threshold'] = outward(fee)
    return result


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
