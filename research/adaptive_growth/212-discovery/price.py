"""Price the public schedules, restore decline and account for all eight logs."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name+'.json').read_text())


X = Q(1, 40)
C = Q(5199, 784)
K = Q(3, 16)+(7*Q(495, 784)+9*Q(63, 16))/32
ZERO = Q(0)
MOVES = range(6)
GROUPS = ('even', 'odd')+tuple(map(str, MOVES))


def L(t, h):
    return K+(9*t+7*h)/32


def value(line, y):
    return line[0]+line[1]*y


def hull(lines):
    # Include intersections with ties that occur at a single price.
    prices = {ZERO}
    for (a, b), (c, d) in product(lines.values(), repeat=2):
        if d != b and (a-c)/(d-b) > 0:
            y = (a-c)/(d-b)
            if min(value(row, y) for row in lines.values()) == a+b*y:
                prices.add(y)
    events = []
    for y in sorted(prices):
        score = min(value(line, y) for line in lines.values())
        ties = sorted(k for k, line in lines.items() if value(line, y) == score)
        win = min(ties, key=lambda k: (lines[k][1], k))
        events.append(dict(price=y, cost=score, ties=ties, right=win))
    return events


def verify():
    run = read('replay')
    grid = read('search')
    rules = read('policies')
    answer = {}
    for n in ('2', '3'):
        vals = {}
        for name, row in grid[n]['winners'].items():
            key = row['six']
            seq = rules[n][key]['eight']
            actual = run[n][key]
            assert seq[2:] == key
            moves = sum(i != j for i, j in zip(seq, seq[1:]))
            assert moves == actual['moves'] == (int(name) if name.isdigit() else 0)
            if name in ('even', 'odd'):
                assert int(key[0]) % 2 == int(name == 'odd')
            bits = sum(Q(rate) for i, fees in enumerate(actual['fees'])
                       for j, rate in enumerate(fees))
            for i, fees in enumerate(actual['fees']):
                assert all(0 <= Q(r) <= 1+(str(j) == seq[i]) for j, r in enumerate(fees))
            losses = [sum(Q(cell[k]) for step in actual['losses'] for cell in step) for k in range(2)]
            odds = 3 if n == '2' else 27
            v = (losses[0]+odds*losses[1])/(1+odds)+Q(6, 8)+bits/40
            assert bits == Q(row['extras']) == Q(actual['extras'])
            assert v == Q(row['bill']) == Q(actual['bill'])
            vals[name] = v
        assert vals['0'] == min(vals['even'], vals['odd'])
        answer[n] = vals
    return answer['2'], answer['3']


def price():
    t, h = verify()
    old = read('prior/188-discovery/replay')
    assert all(h[k] == Q(old[j]['bill']) for k, j in [('even', '2'), ('odd', '1'), ('none', 'none')])
    assert h['even'] < C < h['odd'] < h['none']
    assert t['none'] < Q(read('prior/200-discovery/execution')['PC']['bill'])
    weak = read('context')
    floor = {k: Q(r['floor']) for k, r in read('last')['rows'].items()}
    T = Q(read('prior/200-discovery/side')[63]['floor'])
    assert T == Q(weak['2']['rows']['0']['floor'])
    for key in GROUPS:
        assert T <= t[key] and Q(weak['3']['rows'][key]['floor']) <= floor[key] <= h[key]
    d0 = list(map(Q, read('prior/188-discovery/bounds')['rows'][0]['saving']))
    assert d0[0] > 0 and d0[1] == (h['none']-C)*7/32
    menu = {key: (L(t[key], h[key])+X, ZERO) for key in ('even', 'odd', '0')}
    moves = {str(i)+str(j): (X+L(t[str(i)], h[str(j)]), Q(9*i+7*j, 32))
             for i, j in product(MOVES, repeat=2)}
    result = dict(gap=d0)
    result['conditional'] = {k: hull({str(j): (row[str(j)], Q(j)) for j in MOVES})
                             for k, row in [('T', t), ('H', h), ('H_lower', floor)]}
    result['bought'] = hull(moves)
    print('Paid-device restricted events')
    for event in result['bought']:
        print(float(event['price']), event['ties'], 'right', event['right'], float(event['cost']))
    print('Last intersection', result['bought'][-1]['price'])
    classes = {}
    h0lo = C+32*d0[0]/7
    for label, end in [('fixed', h['none']), ('edit', C)]:
        zero = L(t['none'], end)
        base = L(T, h0lo if label == 'fixed' else C)
        pre = dict(menu)
        pre.pop('0')
        if label == 'edit':
            pre['odd'] = (X+L(t['odd'], C), ZERO)
        constant = menu['0'][0]
        stationary = min(v for v, _ in pre.values())
        mobile = result['bought'][0]['cost']
        assert zero < mobile < constant == stationary
        # Pre, post and moving lower bills all exceed the no-purchase floor.
        lo_pre = X+L(T, min(floor['even'], floor['odd']))
        lo_post = X+L(T, floor['0'])
        lo_move = X+L(T, min(floor.values()))
        assert base < lo_move <= lo_post == lo_pre
        assert all(v > zero for v, slope in moves.values())
        limits = {}
        for i, j in product(MOVES, repeat=2):
            if not i+j:
                continue
            price = (32*(zero-X-L(T, floor[str(j)])))/(9*i+7*j)
            if i:
                price = min(price, (t['0']-T)/i)
            if j:
                price = min(price, (h['0']-floor[str(j)])/j)
            limits[str(i)+str(j)] = max(ZERO, price)
        cutoff = max(limits.values())
        assert limits['10'] == cutoff
        classes[label] = dict(
            decline=[base, zero], pre=[lo_pre, stationary], post=[lo_post, constant],
            mobile_free=[lo_move, mobile], optional=[base, zero],
            restricted_pre={k: v for k, (v, _) in pre.items()},
            moves_only_upper=cutoff, move_limits=limits,
            max_improvement=zero-lo_move, idle_margin=mobile-zero)
        print(label, 'decline', float(base), float(zero), 'pre', float(lo_pre), float(stationary),
              'free', float(lo_move), float(mobile), 'movement cutoff <=', float(cutoff),
              'gain <=', float(zero-lo_move))
    result['classes'] = classes
    # The threshold purchase fee is the maximum gain over editable decline.
    probes = {}
    for y in (ZERO, X, Q(1, 4)):
        Hlo, Hhi = [min(row[str(j)]+j*y for j in MOVES) for row in (floor, h)]
        low = 7*(C-Hhi)/32
        high = (9*(t['none']-T)+7*(C-Hlo))/32
        need = (32*X-7*(C-Hlo))/9
        enough = (32*X-7*(C-Hhi))/9
        assert ZERO < low < X < high and ZERO < need < enough
        probes[str(y)] = dict(H=[Hlo, Hhi], purchase_cutoff=[low, high],
                              T_saving_needed=need, sufficient=enough)
        print('y', y, 'fee bracket', float(low), float(high), 'T needed', float(need), float(enough))
    result['tests'] = probes
    result['constant_residual'] = Q(7, 32)*max(h['odd']-floor['even'], h['even']-floor['odd'])
    result['move_on_111'] = [(h['0']-floor[str(j)])/j for j in range(1, 6)]
    result['restricted_saving_if_bought'] = menu['0'][0]-result['bought'][0]['cost']
    assert all(r < X for r in result['move_on_111'][1:])
    assert max(result['move_on_111']) == result['move_on_111'][0]
    assert floor['2']+2*X-h['0'] > Q(397, 10**6)
    assert Q(weak['3']['rows']['2']['floor'])+2*X < h['0']
    print('111 and residual', float(result['move_on_111'][0]), float(result['constant_residual']))
    print('strict margin', float(floor['2']+2*X-h['0']))
    print('bought improvement', float(result['restricted_saving_if_bought']))
    Path('price.json').write_text(json.dumps(result, indent=2, default=str)+'\n')


if __name__ == '__main__':
    price()
