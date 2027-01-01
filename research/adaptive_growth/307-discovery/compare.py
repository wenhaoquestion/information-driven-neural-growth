"""Propagate the feasible cost to each position, including both public trees."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name+'.json').read_text())


def ceiling(t):
    return (9*t+7*C)/16+2*L


def full(start, reply, t, u):
    fixed = edit = Q(3, 16)+reply
    for log in product((0, 1), repeat=3):
        x, y, z = (a ^ start for a in log)
        n = x+y+z
        w = Q(3**n+3**(3-n), 128)
        fixed += w*(C-6 if not n else Q(63, 16) if n == 1 else u)
        edit += w*(C if x*y*z else t if n == 2 else 9*(1-Q(27, 32)**2))
    assert fixed-edit == (u-ceiling(t))/2
    return [fixed, edit]


C, L = Q(5199, 784), Q(729, 14336)
d = read('prior/295-discovery/decision')
bills = read('prior/282-discovery/bills')
old = read('prior/282-discovery/score')
last = read('verified')
controls = read('trials')
t0, t1 = map(Q, bills['bounds']['t'])
assert t1 == Q(old['2']['costs']['3/4']['bill']) == Q(controls['R-full']['bill'])
assert ceiling(t1) == Q(d['threshold'])
fees = Q(6, 8)+sum(sum(map(Q, row)) for row in last['second']['extras'])/40
ea, eb = map(Q, last['second']['totals'])
U = (ea+3*eb)/4+fees
first = Q(last['first']['bill'])
assert U == Q(last['second']['bill']) < first < t1
assert first-U == Q(last['improvement'])
cert = read('floor')
lower = Q(cert['credits']['8'][1])
plain = lower+3*(sum(map(Q, cert['early']['0']))-sum(map(Q, cert['early']['8'])))
no_transfer = Q(cert['credits']['0'][1])
critical = Q(d['needed_t'])
assert plain < critical and no_transfer < critical
assert Q('7.45316980') < critical < lower <= U
assert (16*Q(d['cases']['(63, -1)']['service'][0])-7*C-32*L)/9 == critical

slots, remaining, differences, endpoints = {}, {}, [], []
for m in (31, 63):
    for k in (-1, 0):
        row = d['cases'][str((m, k))]
        label = str(m)+('-decline' if k < 0 else '-stationary')
        service = list(map(Q, row['service']))
        gaps = [(r-ceiling(U))/2 for r in service]
        differences.extend(gaps)
        endpoints.extend(service)
        slots[label] = gaps
        remaining[label] = [i if not k else None for i, v in enumerate(gaps) if v <= 0]
assert remaining == {'31-decline': [None], '31-stationary': [3],
                     '63-decline': [None], '63-stationary': list(range(6))}
assert d['rotations'] == {'31': [31, 55, 61], '63': [63]}
# Rotating by r sends the missing site and receiver together.
locations = {str(63 ^ (1 << m)): (m-2) % 6 for m in (1, 3, 5)}
lo, hi = min(differences), (Q(d['tested'])-ceiling(t0))/2
assert Q(d['signed'][0]) < lo < 0 < hi == Q(d['signed'][1])
checks = {}
for start, reply in product((0, 1), (0, Q(1, 40))):
    checks[str(start)+'/'+str(reply)] = [full(start, reply, t, u)
                                         for t, u in [(U, min(endpoints)), (t0, Q(d['tested']))]]
result = dict(U=U, old=t1, gain=t1-U, readout=first-U, cutoff=critical,
              shortfall=U-critical, ceiling=ceiling(U), signed=[lo, hi],
              floor=lower, best_possible_gain=U-lower, without_pairing=plain,
              without_collision=no_transfer, slots=slots, remaining=remaining,
              missing_odd_placement=locations, trees=checks)
for k, v in result.items():
    if isinstance(v, Q):
        print(k, float(v))
print('signed', float(lo), float(hi))
for name, values in slots.items():
    print(name, [round(float(a), 9) for a in values])
Path('comparison.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
