"""Compare both hardware choices. No use of lower or upper bound code."""
from fractions import Fraction as Q
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name).read_text())


C = Q(5199, 784)
P = Q(1, 40)
K = Q(3, 16)+(7*Q(495, 784)+9*Q(63, 16))/32


def cost(t, h):
    return K+(9*t+7*h)/32


def main():
    old = read('prior/188-discovery/bounds.json')
    old_programs = read('prior/188-discovery/replay.json')
    tail = read('prior/88-discovery/bills.json')['tail']
    layouts = read('prior/88-discovery/layouts.json')
    assert Q(layouts['other_editable']) == Q(607077, 114688) > Q(2355, 448)
    assert Q(old['rows'][0]['saving'][0]) == Q(6193569, 358400000000) > 0
    assert all(Q(row['saving'][1]) == 0 for row in old['rows'][2:])
    tables = read('execution.json')
    top = Q(tables['PC']['bill'])
    wide = Q(tables['wide']['bill'])
    none = Q(old_programs['none']['bill'])
    E = cost(top, C)
    F = cost(top, none)
    assert E < F < Q(2355, 448)
    paths = read('paths.json')
    detour = read('detour.json')
    side = read('side.json')
    entries = []
    for d in range(64):
        k = d.bit_count()
        t = Q(side[d]['floor'])
        h = Q(paths['3path'][d]['floor'])
        assert t >= Q(detour[d]['floor']) >= Q(paths['2path'][d]['floor'])
        assert t <= top and h <= C
        if not k:
            h = C+Q(old['rows'][0]['saving'][0])*32/7
        terms = [none-Q(k, 128)]
        for key in ('1', '2', '13'):
            if any(all(d >> ((int(i)+s) % 6) & 1 for i in key) for s in (0, 2, 4)):
                terms.append(Q(old_programs[key]['bill']))
        T = top
        if k == 6:
            terms += [wide, Q(tail['k3']['bill'])]
            T = min(top, Q(tail['k2']['bill']))
        H = min(terms)
        assert h <= H and t <= T and (H < C or k < 2)
        row = dict(d=d, k=k, t=t, h=h, T=T, H=H, fixed=[cost(t, h), cost(T, H)],
                   edit=[cost(t, min(h, C)), cost(T, min(H, C))])
        entries.append(row)
    by_size = []
    for k in range(7):
        group = [e for e in entries if e['k'] == k]
        row = dict(k=k)
        for name in ('fixed', 'edit'):
            row[name] = [min(e[name][i] for e in group)+k*P for i in range(2)]
        if k:
            row['tie_through'] = min((C-e['H'])*7/(32*k) for e in group)
            row['zero_beats_fixed_above'] = max((E-e['fixed'][0])/k for e in group)
        print(k, *(tuple(round(float(c), 9) for c in row[n]) for n in ('fixed', 'edit')),
              'zero cutoff', float(row.get('zero_beats_fixed_above', 0)))
        by_size.append(row)
    lower = max(r['tie_through'] for r in by_size[1:])
    upper = max(r['zero_beats_fixed_above'] for r in by_size[1:])
    assert lower == (C-wide)*7/192 and upper == by_size[1]['zero_beats_fixed_above']
    assert Q(3391, 1146880) < lower < P < upper < Q(396519, 1146880)
    assert all((r[name][0] > limit) == (r['k'] >= 4)
               for name, limit in [('fixed', F), ('edit', E)] for r in by_size)
    # Exact crossing test with one odd port. At a winning edited choice
    # at that placement the advantage over the edited zero count is >= 0.
    odd_need = Q(32, 9)*P
    even_gap = 7*(C-entries[1]['H'])/9
    assert even_gap == Q(old['count_two_needed']) > 0
    assert (entries[2]['H']-C)*7/32 == Q(old['rows'][1]['saving'][1])
    assert (F-E) == Q(old['rows'][0]['saving'][1])
    assert (F-E) > Q(old['rows'][1]['saving'][1])
    print('threshold', lower, upper, float(lower), float(upper))
    print('exclusion slack', by_size[4]['fixed'][0]-F)
    print('odd requirements', odd_need, even_gap)
    report = dict(threshold=[lower, upper], odd_need=odd_need, even_gap=even_gap,
                  saving=[0, F-E], priced=by_size, placements_before_price=entries)
    Path('decision.json').write_text(json.dumps(report, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
