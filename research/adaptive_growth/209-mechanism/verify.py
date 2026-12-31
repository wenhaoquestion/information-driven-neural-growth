"""Expansion by labeled sign quadrants, independent of gate.py and bounds209.py."""
import csv
import json
from itertools import product
from pathlib import Path
import numpy as np
from decode209 import signals, gate, flag

BASE = Path('../197-mechanism')
D = range(-5, 6, 2)
CODES = list(product(D, D))
REP = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]
GROUP = [REP.index((max(abs(x), abs(y)), min(abs(x), abs(y))*(1 if x*y>0 else -1)))
         for x, y in CODES]
QUAD = [(a>0)*2+(b>0) for a, b in CODES]
BINARY = [(a*b>0)*2+(abs(a*b) in (9, 15, 25)) for a, b in CODES]
PROGRAM = np.genfromtxt(BASE/'fixed.csv', delimiter=',', names=True, dtype=None, encoding='utf8')
RESULT = json.loads(Path('results.json').read_text())
SCORES = np.loadtxt('scores.csv', delimiter=',', skiprows=1)


def close(a, b, tol=2.e-11):
    assert np.max(abs(np.asarray(a)-b)) < tol, (a, b)


def output():
    # Select the actual program row, including the sign change at low scores.
    saved = {(r['kind'], r['score'], r['code']): r['table'] for r in PROGRAM}
    assert sum(v == -1 for (n, _, _), v in saved.items() if n == 'Pair') == 102
    count = 0
    for i in range(1, 100):
        c = 1 if i >= 50 else -1
        gate_fit = 'Sign' if 37 <= i <= 63 else 'Score'
        flag_fit = 'Pair' if 60 <= i <= 69 or 31 <= i <= 40 else gate_fit
        for a, b in CODES:
            g, high = signals(a, b)
            k = GROUP[CODES.index((a, c*b))]
            for kind, name in enumerate((gate_fit, flag_fit)):
                sign = c*saved[name, max(i, 100-i), k]
                allowed = [(x, y) for x, y in CODES if abs(x*y)==25
                           or (abs(x)<5 and abs(y)<5) or x*y==sign*15]
                assert len(allowed) == 24
                for j, (t, bits) in enumerate(product(D, range(4))):
                    v = flag(i, g, high, t, bits) if kind else gate(i, g, t, bits)
                    assert v == allowed[j]
                    count += 1
    print('Negative Pair representatives 102, message checks', count)


def fits():
    # Direct 2x2 sign law, four copy rates, old losses paid twice.
    for name in ['Score','Gate','Flag','Pair','Sign']:
        means = []
        for i in range(1, 100):
            j = max(i, 100-i)
            kind = name
            if name in ['Gate', 'Flag']:
                kind = 'Pair' if name=='Flag' and 60<=j<=69 else ('Score' if j>=64 else 'Sign')
            r = PROGRAM[(PROGRAM['kind']==kind) & (PROGRAM['score']==j)]
            p = j/100
            totals = []
            for rate in (0, .5, .75, 1):
                bill = 6.605+.02*r[0]['ask']
                for z in r:
                    a, b = REP[z['code']]
                    P, Q = z['P'], z['Q']
                    bill += (P+Q)*(a*a+b*b)/25-.4*(a*(z['U']+z['V'])+b*(z['U']-z['V']))
                    joint = [[P*(rate+(1-rate)*p), P*(1-rate)*(1-p)],
                             [Q*(1-rate)*p, Q*(rate+(1-rate)*(1-p))]]
                    bill += sum(np.array(joint) @ [z['new_pos'],z['new_neg']])
                totals.append(bill)
            means.append(totals)
        values = np.mean(means, axis=0)
        close(values[[0, 1, 3]], RESULT['fixed_0_half_1'][name])
        close(values[2], (values[1]+values[3])/2)
        assert np.argmax(values[1:]) == 0
        print(name, 'fixed at 0, half, three quarters, 1', *(round(x, 10) for x in values))


def prices():
    # The four pure categories are +, -, small, missing. Enumerate the
    # 15 possible quarter mixtures of the first three plus the missing type.
    mixes = np.array([[x, y, 4-x-y, 0] for x in range(5) for y in range(5-x)]
                     +[[0, 0, 0, 4]])/4
    choices = np.array(list(product(range(16), repeat=4)))
    # Singleton pure +/- mixtures identify contents uniquely. Equal
    # relaxed labels elsewhere can still hide different contents.
    pure = np.where(np.max(mixes[:, :2], axis=1)==1, np.argmax(mixes, axis=1), -1)
    cat = pure[choices]
    identical = lambda a,b: (cat[:,a] == cat[:,b]) & (cat[:,a]>=0)
    different = ~(identical(0,3) & identical(1,2))
    flat = np.loadtxt(BASE/'fine.csv', delimiter=',', skiprows=1)
    tighter = np.loadtxt('tight.csv', delimiter=',', skiprows=1)
    for row in tighter:
        i = int(2*(row[0]-50)+row[1])
        assert np.array_equal(row[:2], flat[i,:2])
        assert row[5] == flat[i,5]
        flat[i, 6:30] = row[6:]
    frequency = np.bincount(GROUP)
    options = []
    for row in flat:
        z = 6.604999+.02*row[1]+row[5]
        costs = row[6:].reshape(5,12)[:,GROUP]/frequency[GROUP]
        # Directly assign one of 16 mixtures to each ordered sign pair.
        Q = np.array([costs[:4, np.equal(QUAD,k)].sum(axis=1) for k in range(4)])
        penalty = Q @ mixes.T
        all4 = z-sum(penalty[k,choices[:,k]] for k in range(4))
        gate_floor = z-max(penalty[0]+penalty[3])-max(penalty[1]+penalty[2])
        close(min(all4), gate_floor)
        flag_floor = z-sum(max(costs[:4, np.equal(BINARY,k)].sum(axis=1)) for k in range(4))
        pair_floor = z-min(costs[4].sum(), costs[:4].max(axis=0).sum())
        score_floor = z-penalty.sum(axis=0).max()
        distinct = z-max(penalty[0,j]+penalty[3,j]+penalty[1,k]+penalty[2,k]
                         for j,k in product(range(16), repeat=2)
                         if pure[j] < 0 or pure[j]!=pure[k])
        options.append([score_floor, gate_floor, min(all4), flag_floor, pair_floor,
                        all4[different].min(), distinct])
    rows = np.array(options).reshape(50, 2, 7).min(axis=1)
    err = np.vstack([rows[:0:-1], rows])-SCORES[:,1:8]
    close(err, 0)
    print('Quadrant mixtures', len(choices)*len(flat), 'across', len(flat), 'clue branches')
    # Separate differences with a charge for any lost access to orientation.
    L, U = SCORES[:,1:8], SCORES[:,8:13]
    extra = np.maximum(U[:,1]-L[:,5], 0)
    diff = np.maximum(L[:,2]-U[:,3], -extra)
    for name, v in [('Score-Gate', np.maximum(L[:,0]-U[:,1], 0)),
                    ('Signs-Pair', np.maximum(L[:,2]-U[:,4], 0)), ('Signs-Flag', diff)]:
        ref = RESULT['refined']['millionths'][name][0]
        close(v.mean()*1.e6, ref, 2.e-6)
        print(name, 'lower in millionths', round(ref, 6), 'positive scores', sum(v>1.e-11))


if __name__ == '__main__':
    output()
    fits()
    prices()
