"""Exact local replay of the sealed prefix programs. No input data."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

SITES = range(6)
G, H = (1, 2, 3, 4, 5, 0), (1, 4, 3, 0, 5, 2)  # successor vectors
PRICE = Q(1, 40)
BOOK = {(0,): '0', (1,): '1'}
PAIR = {(0, 0): '0', (0, 1): '10', (1, 0): '110', (1, 1): '111'}


def histories():
    for bits in product((0, 1), repeat=4):
        stays = sum(x == y for x, y in zip(bits, bits[1:]))
        yield bits, Q(7**stays, 2*8**3)


LAW = tuple(histories())
assert sum(p for _, p in LAW) == 1
for code in (BOOK, PAIR):
    for x, a in code.items():
        assert a and set(a) <= set('01')
        assert all(not a.startswith(b) for y, b in code.items() if x != y)


@cache
def send(payload, refs):
    """Enumerate the joint histories of all sources used on this send."""
    code = PAIR if len(payload) == 2 else BOOK
    inverse = {w: x for x, w in code.items()}
    sources = tuple(i for i, _ in payload)
    assert len(set(sources)) == len(sources) == len(refs)
    extras = 0
    seen = set()
    for draw in product(LAW, repeat=len(sources)):
        histories_here = {}
        mass = 1
        for i, (bits, prob) in zip(sources, draw):
            histories_here[i] = bits
            mass *= prob
        values = tuple(histories_here[i][s] for i, s in payload)
        base = tuple(histories_here[r[0]][r[1]] if r else 0 for r in refs)
        wire = code[tuple(x ^ y for x, y in zip(values, base))]
        seen.add(wire)
        decoded = tuple(x ^ y for x, y in zip(inverse[wire], base))
        assert decoded == values
        extras += mass * (len(wire)-1)
    assert seen == set(inverse)
    return extras


def trace(rule):
    """A token (i,t) stands for a single sign, never for its history."""
    graph = H if rule == 'switch' else G
    paid = rule in ('full', 'tail')
    mem = [()] * 6
    for t in range(4):
        tail = rule == 'tail' and t == 3
        local = [set(mem[i]) | {(i, t)} for i in SITES]
        wave = [(i,) if not t or not paid else (i, (i-2) % 6) for i in SITES]
        wave = [tuple((j, t-d) for d, j in enumerate(src)) for src in wave]
        if tail:
            wave = [z[-1:] if i % 2 else z for i, z in enumerate(wave)]
        cost = []
        for hop in (1, 2):
            arrived = [None]*6
            total = 0
            for i, tokens in enumerate(wave):
                if tail and hop == 2:
                    tokens = tokens[-1:]
                dest = graph[i]
                assert set(tokens) <= local[i] and arrived[dest] is None
                refs = (None,)
                if len(tokens) == 2:
                    origin = (i+1-hop) % 6
                    a = (origin, t-1) if hop == 1 else ((dest-2) % 6, t-1)
                    b = ((origin-2) % 6, t-2) if t >= 2 else None
                    refs = (a, b)
                    for d, ref in enumerate(refs):
                        assert tokens[d] == ((dest-hop-2*d) % 6, t-d)
                        if ref:
                            assert ref == (tokens[d][0], tokens[d][1]-1)
                            assert ref in mem[i] and ref in mem[dest]
                total += send(tokens, refs)
                arrived[dest] = tokens
            cost.append(total)
            for i in SITES:  # barrier before using any arrivals
                local[i].update(arrived[i])
            wave = arrived
        yield local, cost
        if paid and t < 3:
            for i in SITES:
                first = tuple(((i-d) % 6, t) for d in range(3))
                older = tuple(((i-d) % 6, t-1) for d in range(2, 5)) if t else ()
                mem[i] = first + older
                assert len(mem[i]) <= 6 and set(mem[i]) <= local[i]


@cache
def risk(p, i, j, t, latest):
    """Source j's residual has mean zero even conditional on the order."""
    coeff = tuple(Q(i in (g[j], g[g[j]]), 2) for g in (G, H))
    mean_coeff = (1-p)*coeff[0] + p*coeff[1]
    loss = 0
    for c, w in zip(coeff, (1-p, p)):
        mean = 0
        for bits, mass in LAW:
            pred = 0
            if latest >= 0:
                pred = mean_coeff * Q(3, 4)**(t-latest) * (2*bits[latest]-1)
            err = c*(2*bits[t]-1) - pred
            mean += mass*err
            loss += w*mass*err**2
        assert mean == 0
    return loss


def score(rule, k):
    p = Q((1, 7, 21, 27)[k], 28)
    rates, losses = [], []
    for t, (local, rates_t) in enumerate(trace(rule)):
        rates.append(rates_t)
        losses.append(sum(risk(p, i, j, t, max((s for h, s in local[i] if j == h),
                                                default=-1))
                          for i in SITES for j in SITES))
    extras = sum(map(sum, rates))
    store = Q(6, 8) if rule in ('full', 'tail') else 0
    edit = 2*sum(a != b for a, b in zip(G, H)) if rule == 'switch' else 0
    return dict(losses=losses, bits_by_round=rates, loss=sum(losses),
                store=store, edit=edit, extras=extras, fee=PRICE*extras,
                bill=sum(losses)+store+edit+PRICE*extras)


def main():
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    result = {'plain': [score('plain', k)['bill'] for k in range(4)],
              'switch_111': score('switch', 3)}
    c = result['switch_111']['bill']
    calibration = Q(3, 16)
    for rule in ('full', 'tail'):
        two, three = [score(rule, k) for k in (2, 3)]
        bits = two['extras']
        assert three['extras'] == bits and three['bill'] < c
        avg = sum(w*b for w, b in zip((7, 9, 9, 7), result['plain'][:2] +
                                      [two['bill'], three['bill']]))/32
        result[rule] = dict(k2=two, k3=three, margin=c-three['bill'],
                            ceiling=(c-three['loss']-three['store'])/bits,
                            mean_bits=bits/2, mean_fee=PRICE*bits/2,
                            mean_bill=calibration+avg)
    assert all(result['tail'][k]['bill'] < result['full'][k]['bill']
               for k in ('k2', 'k3'))
    Path('bills.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    print('Full and Tail each beat the best edit on 111. Tail costs less at both counts.')


if __name__ == '__main__':
    main()
