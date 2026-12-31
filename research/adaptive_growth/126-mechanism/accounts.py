"""Check the released controls and split the present bill by visit and charge."""
from inputs import HERE, LAST, F, LINES, PLANS, CUTS, BASE, FIRST, E, S, T, risks, ranges
import json


def read(name):
    return json.loads((HERE/name).read_text(), parse_float=F)


def interval(xs):
    return [round(float(x)+offset, 11) for x, offset in zip(xs, (-1e-10, 1e-10))]


def plus(*args):
    return [sum(z) for z in zip(*args)]


def scale(c, pair):
    return [c*x for x in (pair if c >= 0 else pair[::-1])]


def service(plan):
    data = risks()
    return [sum(w*data[r][side][pair] for row, j in zip(FIRST, plan)
                for w, r, pair in row[j])/99 for side in (0, 1)]


def check_search():
    g = read('screen.json')
    assert len(g['rounds'][0]['lower_gaps']) == 161
    for step in g['rounds']:
        assert step['lower_gaps']['D48'] <= 0
    assert g['rounds'][0]['lower_gaps']['B'] > F('.00016')
    assert g['retained'] == list(range(24, 76))
    r = read('refine.json')
    keep = g['retained']
    for stage in r['stages']:
        assert list(map(int, stage['gaps'])) == keep
        keep = [int(k) for k, v in stage['gaps'].items() if v <= F('1e-9')]
    assert keep == list(range(46, 52))
    close = read('boundary.json')
    assert close['reference_margin'] > F('.00017')
    assert [(i, j) for i, j, gap in close['lower_gaps']] == [(i, j) for i in keep for j in keep if i <= j]
    assert [(i, j) for i, j, gap in close['lower_gaps'] if gap <= F('2e-7')] == [(48, 48)]
    return r


def evaluate():
    ref = check_search()
    old = json.loads((LAST/'bills.json').read_text(), parse_float=F)
    cells = read('cells.json')
    plan = [2 if 19 <= i <= 81 else 0 for i in range(1, 100)]
    assert ranges(plan) == ref['reference'] == old['first']
    nearest = service(plan)
    for tag in ('no_bit', 'optimal'):
        assert all(old[tag]['cost']['initial'][0] <= z <= old[tag]['cost']['initial'][1] for z in nearest)
    al, ah, rate = LINES[48]
    g = cells['mixed']
    mass = g['p']
    d = [x/y for x, y in zip(g['d'], mass[::-1])]
    a = [x/y for x, y in zip(g['a'], mass[::-1])]
    assert CUTS[48][1] < d[0] < d[1] < CUTS[49][0] < a[0]
    edits = plus([1, 1], scale(rate-1, mass))
    changed = plus(cells['lowered']['p'], cells['raised']['p'])
    distortion = plus(cells['lowered']['d'], cells['raised']['a'])
    first = plus(nearest, distortion)
    returning = plus(first, scale(rate, g['d']))
    extra = plus(service(PLANS[48]), scale(-1, service(PLANS[0])))
    assert extra[0] > 0
    new = plus(service(PLANS[0]), [x*y for x, y in zip(extra, mass)])
    ask2 = F(sum(j >= 2 for j in PLANS[48]), 99)
    fees = dict(reservation=[F('.600')]*2, installations=[F('.004')]*2, clue_one=[F(63,99)*T]*2,
                clue_two=scale(ask2*T, mass), new_signed_route=scale(S, edits[::-1]))
    fees['new_signed_route'] = [S-x for x in fees['new_signed_route']]
    fees['conversion_route'] = scale(S, edits)
    fees['conversion_write'] = scale(E-S, edits)
    total = plus(first, returning, new, *fees.values())
    # Independent direct reference integral includes twice the mandatory
    # nearest fit plus the minimum excess. Remove e from h(e) for the base.
    bill = plus(ref['reference_before_common'], BASE, [F('.604')-E]*2)
    assert total[0] <= bill[0] < bill[1] <= total[1]
    # A certificate from the first screen only, independent of ranking close lines.
    early = read('screen.json')['rounds'][0]
    early_bill = plus([early['upper']+min(early['lower_gaps'].values()), early['upper']],
                      BASE, [F('.604')-E]*2)
    assert old['optimal']['bill'][1] < early_bill[0] <= bill[0] <= bill[1] <= early_bill[1] < old['no_bit']['bill'][0]
    out = dict(first=ranges(plan), second_mixed=ranges(PLANS[48]), second_equal=ranges(PLANS[0]),
               changed=interval(changed), lower_large=interval(d), raise_small=interval(a),
               conversions=interval(edits), purchases=0, initial_increase=interval(distortion),
               service={k: interval(v) for k, v in zip(('initial','returning','new'), (first, returning, new))},
               charges={k: interval(v) for k, v in fees.items()},
               component_sum=interval(total), screen_only=interval(early_bill), bill=interval(bill))
    for name in ('no_bit', 'optimal'):
        out['saving_vs_'+name] = interval(plus(old[name]['bill'], scale(-1, bill)))
    return out


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
