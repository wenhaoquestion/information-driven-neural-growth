"""Validate the committed prediction panel, then score raw signed errors exactly."""
import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CYCLES = ((0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3))
PANEL_SHA = 'b621cb7f5b88158e97cc0d991ea259edcfacd87ed7abc7b64a55ae816960ffa4'


def check(test, why):
    if not test:
        raise ValueError(why)


def read_panel():
    seal = json.loads((ROOT / 'seal.json').read_text())
    for filename, expected in seal['inputs'].items():
        check(hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == expected,
              filename)
    packet = (ROOT / 'predictions.i8').read_bytes()
    check(hashlib.sha256(packet).hexdigest() == seal['sha256'] == PANEL_SHA, 'panel')
    census = json.loads((ROOT / 'layouts.json').read_text())
    labels = [f's{i}-{j}' for i, group in enumerate(census['winners'])
              for j in range(len(group))] + ['editable']
    check(seal['layouts'] == [dict(name=k, offset=i*3072) for i, k in enumerate(labels)],
          'layout order')
    check(len(packet) == seal['bytes'] == len(labels)*3072, 'size')
    return census, labels, memoryview(packet).cast('b')


def join(labels, panel):
    squared = dict.fromkeys(labels, 0)
    replacements = mass = 0
    # Integral weights: denominator 2 * 4^3 * 64 for state, log and signs.
    for state, order in enumerate(CYCLES):
        for l, log in enumerate(product(range(2), repeat=3)):
            likelihood = 3**log.count(state)
            for j, signs in enumerate(product((-1, 1), repeat=6)):
                mass += likelihood
                if all(log):
                    replacements += likelihood * 3 * 2
                target = [0]*6
                for k, i in enumerate(order):
                    target[i] = 28*(signs[order[k-1]] + signs[order[k-2]])
                offset = 6*(64*l+j)
                for name in labels:
                    squared[name] += likelihood * sum(
                        (panel[offset+i]-target[i])**2 for i in range(6))
                    offset += 3072
    check(mass == 8192, 'probability denominator')
    bills = {}
    for name, err in squared.items():
        service = F(4*err, mass*56**2)
        edits = F(replacements, mass) if name == 'editable' else F(0)
        bills[name] = dict(service=service, edits=edits, calibration=F(3, 16),
                           total=service+edits+F(3, 16))
    return bills


def report():
    census, labels, panel = read_panel()
    bills = join(labels, panel)
    editable = bills['editable']['total']
    check(editable == F(2355, 448), 'released editable price')
    fixed = []
    for s, row in enumerate(census['rows']):
        tied = [bill['total'] for name, bill in bills.items() if name.startswith(f's{s}-')]
        check(len(tied) == row['optimal_count'] and set(tied) == {F(row['optimum'])},
              (s, tied))
        check(F(row['union_subset']) == tied[0] == F(row['at_most']), 'subset claim')
        fixed.append(tied[0])
    reductions = [a-b for a, b in zip(fixed, fixed[1:])]
    check(len(set(reductions)) == 1, reductions)
    u = reductions[0]
    check(all(v + s*u == fixed[0] for s, v in enumerate(fixed)), 'price tie')
    thresholds = {s: (editable - fixed[s])/s for s in (1, 2, 3)}
    return dict(panel_sha256=PANEL_SHA, configurations=len(labels),
                weighted_cases_per_configuration=2*8*64, predictions=len(panel),
                labeled_designs=sum(r['labeled'] for r in census['rows']),
                per_design=bills, fixed=fixed, editable=editable,
                price_all_fixed_tie=u, price_tie_with_edit=thresholds)


if __name__ == '__main__':
    print(json.dumps(report(), indent=2, default=str))
