"""Reconstruct actual tree costs directly from observations and both target orders."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json


def read(file):
    return json.loads(Path(file+'.json').read_text())


ledger = read('bills')
A, B = '012345', '014523'
controls = read('prior/212-discovery/replay')
refits = read('score')
logs = list(product((0, 1), repeat=3))


def book(seq):
    # Each start binds the same named cycle unless a reached edit changes it.
    return {u: seq[(seq.index(u)+1) % 6] for u in seq}


def joint(start, bits):
    priors = [Q(1, 2)]*2
    for r in bits:
        for j in range(2):
            priors[j] *= Q(3 if r == j else 1, 4)
    return priors if start == A else priors[::-1]


def total(start, tree, c, high):
    groups = {}
    first = {}
    for log in logs:
        a, b, d = list(log) if start == A else [1-i for i in log]
        isolate = (a == b if tree == 'agreement' else
                   a+b == (0 if tree == 'prefix00' else 2))
        # On the isolated branch of agreement use 000/001 versus 110/111.
        reply = (a if tree == 'agreement' else d) if isolate else a+b+d >= 2
        bind = not (tree == 'edit' and isolate)
        assert first.setdefault(log[:2], (isolate, bind)) == (isolate, bind)
        mass = groups.setdefault((isolate, reply), [Q(0), Q(0)])
        for j, amount in enumerate(joint(start, log)):
            mass[j] += amount
    assert len(groups) == 4 and sum(map(sum, groups.values())) == 1
    paid = Q(3, 16)
    for (branch, answer), (left, right) in groups.items():
        p = right/(left+right)
        switched = tree == 'edit' and branch and answer
        changes = 0
        if switched:
            choices = [book(seq) for seq in (A, B)]
            changes = sum(choices[0][k] != choices[1][k] for k in start)
            assert p == Q(27, 28) and changes == 3
            p = 1-p
        cost = high[p] if p > Q(1, 2) else 9*(1-(1-p)**2)
        paid += (left+right)*(cost+2*changes+c)
    return paid


def check():
    for n, row in refits.items():
        data = controls[n]['------']
        a, b = map(Q, data['errors'])
        base = Q(3, 4)+Q(data['extras'])/40
        old = Q(3, 4) if n == '2' else Q(27, 28)
        for p, record in row['costs'].items():
            u = Q(p)
            w = (1-u)*a+u*b+base-(u-old)**2*Q(row['curvature'])
            x, y = map(Q, record['orders'])
            assert w == Q(record['bill']) == (1-u)*x+u*y
    base = [Q(3, 4), Q(27, 32), Q(9, 10), Q(27, 28)]
    tests = 0
    for start, c in product((A, B), (Q(0), Q(1, 40))):
        costs = ledger['bills'][str(c)]
        for i in range(2):
            profile = dict(zip(base, (Q(ledger['bounds'][k][i]) for k in 'tuvh')))
            for tree in costs:
                assert total(start, tree, c, profile) == Q(costs[tree][i])
                tests += 1
        # The lower endpoint of prefix00 uses the stronger linked floor.
        for i in range(2):
            profile = dict(zip(base, (Q(ledger['bounds'][k][1-i if k == 't' else i])
                                      for k in 'tuvh')))
            if i == 0:
                t, _, v, _ = profile.values()
                profile[base[1]] = (6*t+10*v)/16+Q(9, 4)*(
                    6*(base[1]-base[0])**2+10*(base[2]-base[1])**2)/16
            for tree, diffs in ledger['differences'].items():
                signed = total(start, tree, c, profile)-total(start, 'edit', c, profile)
                assert signed == Q(diffs[i])
                tests += 1
    print(tests, 'bill and gap endpoints across both starts and both prices')


if __name__ == '__main__':
    check()
