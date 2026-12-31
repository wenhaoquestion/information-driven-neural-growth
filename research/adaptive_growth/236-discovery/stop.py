"""Finite-horizon recursion, direct log comparison and a check over action tables."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json

COST = Q(1, 16)
C = Q(5199, 784)
H0 = C+Q(6193569, 78400000000)
UPSTREAM = 'prior/224-discovery/'


def read(name):
    return json.loads(Path(name+'.json').read_text())


def mass(s):
    return Q(3**s.count('0')+3**s.count('1'), 2*4**len(s))


def index(s):
    return 3+s.count('1')-s.count('0')


def services():
    old = read(UPSTREAM+'bills')
    layout = read('layouts')
    d = read('relay')['summary']
    lower = min(Q(v['low']) for k, v in d.items() if k != 'scaled')
    ref = read('prior/212-discovery/replay')
    h, t = [Q(old['released'][v]) for v in ('h', 't')]
    t0 = Q(read('prior/200-discovery/side')[63]['floor'])
    lease = Q(read(UPSTREAM+'routes')['rows']['0']['low'])
    assert lease == Q('6.60849895725') and lease+Q(1, 40) > H0 > C
    assert lease+Q(1, 40)-C == Q(415795621, 196000000000)
    assert t0 == Q('7.283440646072')
    # Price the sealed no-lease program for 111 unchanged at 11.
    code = ref['3']['------']
    a, b = map(Q, code['errors'])
    fixed = Q(3, 4)+Q(code['extras'])/40
    assert (a+27*b)/28+fixed == h
    upper = (a+9*b)/10+fixed
    assert upper > lower and code['moves'] == 0
    assert upper == 7*h/10+3*((a+3*b)/4+fixed)/10
    lo, edit, plain = (list(map(Q, layout[k])) for k in ('keep', 'change', 'plain'))
    assert lo[:3] == plain[:3] and edit[6] == C == 6+lo[0]
    # The second best layout must also pay for the edit.
    from layouts import A, B, DEN, WIRES, forward, gains
    gain = gains()
    matches = [g for g in WIRES if g != A and min(r[6] for r in forward(g, gain))
               +2*DEN*sum(x != y for x, y in zip(A, g)) <= C*DEN]
    assert matches == [B]
    minimum = lo[:4]+[t0, lower, H0]
    maximum = plain[:4]+[t, upper, h]
    assert all(l <= r < e for l, r, e in zip(minimum[:-1], maximum[:-1], edit[:-1]))
    assert H0 <= h
    assert Q(d['scaled']['low']) < COST+(7*C+3*t)/10 < COST+(7*h+3*t)/10 < lower
    return dict(fixed=(minimum, maximum),
                editable=(minimum[:6]+[C], maximum[:6]+[C]))


def decide(bounds):
    nodes = {}
    posterior = list(map(Q, read('layouts')['post']))

    def visit(s):
        k = index(s)
        stop = [r[k] for r in bounds]
        if len(s) == 3:
            return stop
        left, right = visit(s+'0'), visit(s+'1')
        q = mass(s+'1')/mass(s)
        assert q == (1+2*posterior[k])/4
        take = [COST+(1-q)*u+q*v for u, v in zip(left, right)]
        # Only one feasible continuation and a stop floor are required.
        margin = stop[0]-take[1]
        assert margin > 0
        nodes[s] = dict(stop=stop, buy=take, margin=margin, next_one=q)
        return take

    result = visit('')
    return result, nodes


def tables():
    # Independent enumeration of binary instructions, including unreachable ones.
    logs = [''.join(s) for s in product('01', repeat=3)]
    nodes = ['', '0', '1', '00', '01', '10', '11']
    rules = {}
    for bits in product(range(2), repeat=7):
        stops = {n for n, b in zip(nodes, bits) if not b}
        paths = {}
        for log in logs:
            s = next((log[:k] for k in range(3) if log[:k] in stops), log)
            p = sum(Q(3**sum(b == c for b in log), 128) for c in '01')
            paths[s] = paths.get(s, 0)+p
        assert all(p == mass(s) for s, p in paths.items()) and sum(paths.values()) == 1
        rules[','.join(sorted(paths))] = paths
    assert len(rules) == 26
    return rules


def replay(s, paths, row, sign):
    if s in paths:
        return row[3+sign*(index(s)-3)]
    q = (1+2*Q(3**s.count('1'), 3**s.count('1')+3**s.count('0')))/4
    return COST+(1-q)*replay(s+'0', paths, row, sign)+q*replay(s+'1', paths, row, sign)


def counts(paths, sign):
    return [sum(p for s, p in paths.items() if 3+sign*(index(s)-3) == k) for k in range(7)]


def extremes(coeffs, bounds):
    return [sum(x*bounds[j ^ (x < 0)][k] for k, x in enumerate(coeffs)) for j in (0, 1)]


def common(bounds):
    layout = read('layouts')
    result = {}
    assert set(layout['editable']['trees']) == set(tables())
    for name, paths in tables().items():
        readings = sum(len(s)*p for s, p in paths.items())
        aa, bb = [counts(paths, sign) for sign in (1, -1)]
        item = dict(readings=readings, reach111=paths.get('111', 0), reach000=paths.get('000', 0))
        for label, service in bounds.items():
            other = Q(layout[label]['trees'][name])
            cost = [[v+readings*COST for v in extremes(x, service)] for x in (aa, bb)]
            assert cost == [[replay('', paths, row, sign) for row in service] for sign in (1, -1)]
            if name:
                assert max(v[1] for v in cost) < other
            else:
                # Starting at the final layout dominates any actual edit.
                assert Q(layout['plain_only']['absolute'][3]) == service[1][3]
            diff = extremes([x-y for x, y in zip(aa, bb)], service)
            item[label] = dict(A=cost[0], B=cost[1], other_floor=other, A_minus_B=diff,
                               optimum=[min(other, cost[0][0], cost[1][0]), min(r[1] for r in cost)])
        # A single exposed tail gives a clipped difference. Compare optimized
        # starts using common costs, never subtract independent envelopes.
        gap = [Q(7, 32)*(r[-1]-C) for r in bounds['fixed']]
        if not (aa[6] or bb[6]):
            saving = [0, 0]
        elif aa[6] == bb[6]:
            saving = gap
        else:
            d = item['editable']['A_minus_B']
            shielded_minus_exposed = [-d[1], -d[0]] if aa[6] else d
            saving = [min(g, max(0, x)) for g, x in zip(gap, shielded_minus_exposed)]
        item['saving'] = saving
        result[name] = item
    return result


def main():
    bounds = services()
    rules = common(bounds)
    control = read(UPSTREAM+'bills')['bounds']
    full = next(item for name, item in rules.items() if item['readings'] == 3)
    data = {}
    for label, b in bounds.items():
        price, nodes = decide(b)
        assert price == list(map(Q, control['edit' if label == 'editable' else 'fixed']))
        assert full[label]['optimum'] == price
        assert Q(read('layouts')[label]['other_free_three']) > price[1]
        assert full['reach111'] == full['reach000'] == Q(7, 32)
        data[label] = dict(service=b, price=price, nodes=nodes)
        print(label, list(map(float, price)))
        for s, node in nodes.items():
            print(s or 'empty', *(float(node[k][j]) for k, j in [('stop', 0), ('buy', 1)]),
                  float(node['margin']))
    data['saving'] = full['saving']
    assert data['saving'] == list(map(Q, control['lease_gain']))
    # Refitting a fixed service code at the two children only.
    variance = Q(7, 10)*(Q(27, 28)-Q(9, 10))**2+Q(3, 10)*(Q(3, 4)-Q(9, 10))**2
    data['refit_threshold'] = COST/variance
    print('refit threshold', COST/variance)
    classes = {}
    for name, item in rules.items():
        low, high = item['saving']
        key = 'strict' if low else 'open' if high else 'tie'
        classes.setdefault(key, []).append(name)
    assert {k: len(v) for k, v in classes.items()} == {'tie': 10, 'strict': 8, 'open': 8}
    for name in classes['open']:
        vals = rules[name]
        exposed = vals['reach111'] > 0
        assert ('00' if exposed else '11') in name.split(',')
        assert vals['reach111']+vals['reach000'] == Q(7, 32)
    print('Common rules', {k: len(v) for k, v in classes.items()})
    data.update(classes=classes, common=rules)
    Path('stop.json').write_text(json.dumps(data, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
