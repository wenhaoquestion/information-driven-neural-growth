"""Exact costs, strict margins, control comparisons and deterministic tie sets."""
from fractions import Fraction as Q
from pathlib import Path
import json

CAL = Q(3, 16)
RARE = Q(7, 32)
C = Q(5199, 784)


def read(name):
    return json.loads(Path(name+'.json').read_text())


def main():
    maps = read('maps')
    lower = read('prices')
    released = read('prior/236-discovery/stop')
    old = read('prior/224-discovery/bills')
    cells = maps['cells']
    rules = maps['rules']
    hi = {p: Q(r['witness']) for p, r in cells.items()}
    lo = {p: Q(r['stay']) for p, r in cells.items()}
    for p, data in lower.items():
        lo[p] = Q(data['minima']['floor'])
    lo['27/28'] = Q(10610330481, 1600000000)
    assert Q(old['bounds']['lease_margin'])+C > lo['27/28'] > C
    assert all(Q(cells[p]['stay']) <= lo[p] <= hi[p] for p in cells)
    for p in cells:
        if p != '27/28':
            assert hi[p] < Q(cells[p]['change'])
    assert all(lo[p] == hi[p] for p in ('1/28', '1/4', '37/100', '5/32'))

    # These bounds take the published narrow and leased exclusions at 27/28.
    # At 3/4 keep the fresh, slightly wider path bound for this calculation.
    ends = (lo, hi)
    gain = [RARE*(s['27/28']-C) for s in ends]
    assert gain == list(map(Q, released['saving']))
    assert 0 < gain[0] <= gain[1] < Q(9, 64)
    full = [CAL+RARE*(s['1/28']+s['27/28'])+Q(9, 32)*(s['1/4']+s['3/4'])
            for s in ends]
    edit = [f-g for f, g in zip(full, gain)]
    assert full[1] == Q(released['fixed']['price'][1])
    assert edit[1] == Q(released['editable']['price'][1])
    assert Q(607077, 114688) > full[1]

    zero = [CAL+min(lo['1/2'], Q(rules[0]['other'])-CAL), CAL+hi['1/2']]
    maj = [CAL+(s['5/32']+s['27/32'])/2 for s in ends]
    tail = [CAL+RARE*s['27/28']+(1-RARE)*s['37/100'] for s in ends]
    tail_edit = CAL+RARE*C+(1-RARE)*lo['37/100']
    reverse = [CAL+RARE*s['1/28']+(1-RARE)*s['63/100'] for s in ends]
    assert reverse[0] > tail[1] and Q(rules[128]['other']) > tail[1]
    assert [f-tail_edit for f in tail] == gain
    assert maj[1] == Q(maps['majority']) < Q(maps['rival'])
    assert all(Q(rules[i]['other']) > maj[1] for i in (232, 23))
    assert full[1] < maj[0] <= maj[1] < tail_edit < tail[0] <= tail[1] < zero[0]
    assert Q(maps['other_edit_margin']) > 0
    assert Q(maps['named_edit_margin']) > 0

    # A map isolates a given log iff one of its fibers is that singleton.
    # After orientation is optimized both observer models have the same
    # pointwise gain. Optimization over the maps need not preserve it.
    logs = set(range(8))
    profitable = []
    for mask in range(256):
        ones = {j for j in logs if mask >> j & 1}
        if any(s == {7} or s == {0} for s in [ones, logs-ones]):
            profitable.append(mask)
    assert profitable == [1, 127, 128, 254]
    shared = dict(zero=zero, majority=maj, best=maj, singleton_fixed=tail,
                  singleton_editable=[tail_edit]*2, singleton_reversed=reverse)
    control = dict(fixed=full, zero=full, majority=full, singleton=edit, best=edit)
    margins = dict(rival=Q(maps['rival'])-maj[1], literal_start=reverse[0]-tail[1],
                   majority_over_full_fixed=[maj[0]-full[1], maj[1]-full[0]],
                   majority_over_full_editable=[maj[0]-edit[1], maj[1]-edit[0]],
                   literal_over_majority=tail_edit-maj[1],
                   low_cell_refit=(hi['5/32']/2-RARE*hi['1/28']-Q(9, 32)*hi['1/4']))
    assert margins['low_cell_refit'] > 0
    margins['majority_over_full_fixed'][0] = max(margins['low_cell_refit'],
                                                 margins['majority_over_full_fixed'][0])
    margins['majority_over_full_editable'][0] = margins['majority_over_full_fixed'][0]+gain[0]
    margins['literal_over_full'] = [tail_edit-edit[1], tail_edit-edit[0]]
    answer = dict(both_see_bit=shared, topology_only=control,
                  full=dict(fixed=full, editable=edit), full_saving=gain,
                  shared_optimal_maps=[23, 232], shared_saving=0,
                  positive_maps_both_experiments=profitable, margins=margins)
    for book in (shared, control, margins, {'full_saving': gain}):
        for key, value in book.items():
            print(key, list(map(float, value)) if isinstance(value, list) else float(value))
    Path('decision.json').write_text(json.dumps(answer, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
