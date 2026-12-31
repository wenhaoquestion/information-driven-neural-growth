"""Tighten the two first-policy mixed O prices for the close second decisions."""
import csv
from fractions import Fraction as F
import json
import sys
import numpy as np
from rotate import base
from optimize import options, NAMES, load
from inputs import HERE

# Conditional masses from the certified first schedules. Keep the complementary
# priors separate until assigning scores and clue branches.
def weights():
    result = {}
    receipts = json.loads((HERE/'optima.json').read_text())
    for fee in ('0.001', '0.010'):
        schedule = receipts['adaptive '+fee]['hi']['first']
        for segment in schedule.split(', '):
            start_end, code = segment.split()
            first, last = map(int, start_end.split('-'))
            for i in range(first, last+1):
                for w, r, pair in list(options(i))[NAMES.index(code)]:
                    if pair:
                        group = result.setdefault(min(r, 1-r), {})
                        key = (fee, r > F(1, 2))
                        group[key] = group.get(key, F(0))+w/99
    return result


def run():
    prior = load()
    grid = base.axes(32768)
    totals = {fee: np.zeros((2, 2, 2)) for fee in ('0.001', '0.010')}
    for r, uses in weights().items():
        # Same dyadic algorithm as the original study with doubled resolution.
        observations = base.Strips(grid, r).solve(4)[3:].reshape(2, 7, 2)[:, [0, 4], :]
        observations = observations+np.array([-2e-8, 2e-8])
        o, _ = prior[r]
        for cell, key in zip(observations, ('pos_', 'neg_')):
            for row, name in zip(cell, ('p', 'd')):
                assert row[0] < float(o[key+name+'_hi']) and row[1] > float(o[key+name+'_lo'])
        for (fee, swap), prob in uses.items():
            totals[fee] += float(prob)*(observations[::-1] if swap else observations)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('fee sign mass_low mass_high net_low net_high'.split())
    for fee, data in totals.items():
        for sign, (mass, dmg) in zip('+-', data):
            net = .002+(2/3)*dmg/mass[::-1]
            writer.writerow([fee, sign, *(f'{v:.10f}' for v in
                             np.r_[mass, net]+np.array([-1, 1, -1, 1])*1e-9)])


if __name__ == '__main__':
    run()
