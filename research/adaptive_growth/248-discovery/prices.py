"""Paid path floors at pooled posteriors. Grant depth three everywhere."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json
import sys

from maps import A, UNIT, forward

sys.path.insert(0, 'prior/200-discovery')
from paths import parts, rate, weights, S

DEN = 6400
POST = [Q(37, 100), Q(63, 100), Q(1, 2), Q(27, 32), Q(3, 4)]
STORAGE = list(forward(A))
B = (0, 1)


def bit(m, j):
    return bool((m >> (j % 6)) & 1)


def kind(m, j):
    if j % 2 == 0 and not bit(m, j):
        return 'empty'
    if bit(m, j+1):
        return 'pair'
    return 'odd' if j % 2 else 'even'


@cache
def shapes(short):
    rows = []
    for word in parts(4 if short else 8):
        groups = tuple(tuple(i for i, k in enumerate(word) if k == symbol)
                       for symbol in set(word))
        split = [tuple(i for i in cell if i % 2 == v) for cell in groups for v in B]
        lost = [i for i in range(len(word)) if word[i] == word[i ^ 2]]
        blind = [j for j in range(0, len(word), 4) if word[j:j+4:2] == word[j+1:j+4:2]]
        rows.append((groups, list(filter(bool, split)), lost, blind))
    assert len(rows) == (15 if short else 4140)
    return rows


@cache
def menu(p, mode, future, side, lag):
    a, b = int(DEN*(1-p)/2), int(DEN*3*p/8)
    assert Q(a, DEN) == (1-p)/2 and Q(b, DEN) == 3*p/8
    short = mode == 'pair'
    wt = [u*x*v for u in ((1,) if short else weights(side))
          for x in (7, 1) for v in weights(lag)]
    signs = list(product((0,) if short else (-1, 1), (-1, 1), (-1, 1)))
    now = [a*x+b*(v+(u if mode == 'even' else 0)) for u, x, v in signs]
    later = [b*(4*x+3*u) for u, x, v in signs]

    @cache
    def cell(ids):
        n = sum(wt[i] for i in ids)
        def risk(values):
            first = sum(wt[i]*values[i] for i in ids)
            second = sum(wt[i]*values[i]**2 for i in ids)
            return (n*second-first*first)*S//(n*DEN**2)
        return n, risk(now), risk(later)

    choices = {}
    for groups, split, lost, blind in shapes(short):
        size = tuple(sorted((cell(c)[0] for c in groups), reverse=True))
        cost = 2*(S//40)*rate(size, 3)+sum(cell(c)[1] for c in groups)
        if mode == 'odd' and future:
            cost += sum(cell(c)[2] for c in split)//16
        key = sum(wt[i] for i in lost), sum(sum(wt[i:i+4]) for i in blind)
        choices[key] = min(choices.get(key, cost), cost)
    return sum(wt), choices


@cache
def local(p, t, mode, empty, outgoing):
    if mode == 'empty':
        value = (3*p/8)**2*(1 if t == 1 else Q(7, 16))
        return int(value*S), 0
    old = (None,) if t == 1 else B
    minima, credits = [], []
    for side, lag in product((None,) if mode == 'pair' else old, old):
        n, choices = menu(p, mode, t < 3, side, lag)
        best = min(v+outgoing*d for (d, e), v in choices.items() if not empty or e == n)
        minima.append(best//n)
        if not empty:
            credits.extend((v+outgoing*d-best)//e for (d, e), v in choices.items() if e)
    return sum(minima)//len(minima), min(credits, default=0)


def bound(p, m, carry):
    # The outgoing collision price is the next origin's incoming credit.
    total = 0
    nxt = [0]*6
    record = []
    for t in (3, 2, 1):
        row = [local(p, t, kind(m, j), not bit(m, j), nxt[(j+2) % 6]) for j in range(6)]
        total += sum(v for v, _ in row)
        if carry:
            nxt = [q for v, q in row]
            assert min(nxt) >= 0
        record.append(nxt)
    return Q(total, S), record[:2]


def compute(p):
    b = 3*p/8
    base = 9-9*(1-p)**2-27*b*b
    # An alternative reference: best reachable signs under the actual mask.
    # Price just the mandatory two-hop pair per paid origin on top of it.
    pair = sum(local(p, t, 'pair', False, 0)[0] for t in (1, 2, 3))
    cases = []
    for m, (c, x, y) in enumerate(STORAGE):
        free = (c-x*(1-p)**2-y*p*p)/UNIT
        direct = free+m.bit_count()*Q(pair, S)
        reset, _ = bound(p, m, False)
        chain, credits = bound(p, m, True)
        bill = base+Q(m.bit_count(), 8)
        cases.append(dict(free=free, direct=direct, reset=bill+reset, chain=bill+chain,
                          floor=max(direct, bill+reset, bill+chain), credits=credits))
    minima = {k: min(c[k] for c in cases) for k in ('free', 'direct', 'reset', 'chain', 'floor')}
    ties = [m for m, c in enumerate(cases) if c['floor'] == minima['floor']]
    print(p, {k: float(v) for k, v in minima.items()}, ties)
    return dict(minima=minima, ties=ties, cases=cases)


if __name__ == '__main__':
    data = {str(p): compute(p) for p in POST}
    Path('prices.json').write_text(json.dumps(data, indent=2, default=str)+'\n')
