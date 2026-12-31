"""Exact local design. Never evaluates a new program on either target order."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import lcm
from pathlib import Path
import json
import sys

sys.path.insert(0, 'prior/124-discovery')
from design import B, BIT, UNIT, fit, flip, labels, prior, sent, sign

CONTEXT = tuple(product(B, repeat=2))
MASKS = range(4)
RULES = tuple(product(MASKS, repeat=4))
WEAK = Q(3*4**2*7, 16*UNIT)


def add(*pairs):
    return tuple(map(sum, zip(*pairs)))


def times(p, pair):
    return tuple(p*v for v in pair)


@cache
def middle(early, x, r, w, a, b):
    # Joint probability for x,r, and conditional on y,w. H is recorded by
    # its decoded change and older report. Changing y only relabels H.
    groups, keep = defaultdict(list), defaultdict(dict)
    bits = extra = Q(0)
    for (s, u, t, ell), mass in prior(early).items():
        if (x, r) != (s, t):
            continue
        for W, X, d in product(B, repeat=3):
            p = mass*flip(w ^ W)*flip(x ^ X)*flip(d)
            f, _ = sent(a, x, r, X, u)
            h, report = sent(b, 0, w, d, W)
            bits += p*(len(f)+2*len(h)-3)
            if report == '?':
                # This odd pair contributes the loss at the next odd receiver.
                extra += p*Q(7*81**2, 16*UNIT)
            context = f'{x}{r}{w}{d}{report}'
            k = f+str(W)
            keep[context][k] = X
            groups[context].append((p, k, str(ell), 81*(sign(u)+sign(W))))
    books = {}
    for key, rows in groups.items():
        cost, rate, book = fit(rows, keep[key])
        extra += cost-BIT*rate
        bits += rate
        book['fresh'] = {word: keep[key][k] for k, word in book['encode'].items()}
        books[key] = book
    return (extra+BIT*bits, bits), books


@cache
def last(X, p, q):
    # U and V now denote the two older terminal signs.
    rows = {}
    for fresh, u, v in product(B, repeat=3):
        rows[fresh, u, v] = (flip(X ^ fresh)*(p if u else 32-p)*(q if v else 32-q)/1024)
    inp = [(m, f'{f}{u}', '', 0) for (f, u, _), m in rows.items()]
    keys = sorted({k for _, k, _, _ in inp})
    best = None
    for rate, first in labels(keys, inp, [k[1] for k in keys]):
        groups = defaultdict(list)
        for (f, u, v), m in rows.items():
            groups[first[f'{f}{u}']].append((m, f'{f}{v}', '', 112*sign(f)+81*sign(v)))
        score = BIT*rate
        encode, mean = {}, {}
        for word, group in sorted(groups.items()):
            value, n, data = fit(group)
            score += value
            rate += n
            encode[word] = data['encode']
            mean[word] = data['mean']
        if best is None or (score, rate) < best[0]:
            best = (score, rate), dict(first=first, second=encode), mean
    return best


def chance(early, report, reference, retain):
    if report != '?':
        return 28 if int(report) else 4
    if not retain:
        return 16
    return 25 if reference else (9 if early else 7)


@cache
def end(early, x, r, v, a, b, memory):
    # Joint mass for x,r and conditional on z,v. The actual z drops out.
    total = (Q(0), Q(0))
    for (s, u, t, ell), mass in prior(early).items():
        if (x, r) != (s, t):
            continue
        for X, dz, V in product(B, repeat=3):
            weight = mass*flip(x ^ X)*flip(dz)*flip(v ^ V)
            _, ra = sent(a, x, r, X, u)
            _, rb = sent(b, 0, v, dz, V)
            p = chance(early, ra, r, memory & 1)
            q = chance(False, rb, v, memory & 2)
            total = add(total, times(weight, last(X, p, q)[0]))
    return total


def pack(early, memory):
    result = {}
    for X in B:
        encoders, decoders, label = [], [], {}
        for a, r, b, v in product(('0', '1', '?'), B, ('0', '1', '?'), B):
            p = chance(early, a, r, memory & 1)
            q = chance(False, b, v, memory & 2)
            _, enc, dec = last(X, p, q)
            for k, book in enumerate(encoders):
                if book == enc and (dec in decoders[k] or len(decoders[k]) == 1):
                    break
            else:
                k = len(encoders)
                encoders.append(enc)
                decoders.append([])
            if dec not in decoders[k]:
                decoders[k].append(dec)
            label[f'{a}{r}{b}{v}'] = [k, decoders[k].index(dec)]
        assert len(encoders) <= 8 and max(map(len, decoders)) <= 2
        result[str(X)] = dict(label=label, books=encoders, means=decoders)
    return result


def edges(early):
    # Each directed cost is a 4 x 4 table of context pairs, each with
    # 4 x 4 possible masks. Include the probability of the odd context.
    left, right = {}, {}
    for i, j, a, b in product(MASKS, repeat=4):
        x, r = CONTEXT[i]
        _, ref = CONTEXT[j]
        left[i, j, a, b] = times(Q(1, 4), middle(early, x, r, ref, a, b)[0])
        right[i, j, a, b] = times(Q(1, 4), end(early, x, r, ref, a, b, 3))
    return left, right


def solve(left, right):
    # Lexicographic integer objective. Each complete edge has <= 6 extra bits.
    scale = lcm(*(v.denominator for table in (left, right) for pair in table.values()
                  for v in pair))
    unit = 32*scale
    def scaled(table):
        return {k: int(c*scale)*unit+int(n*scale) for k, (c, n) in table.items()}
    def unpack(value):
        return tuple(Q(n, scale) for n in divmod(value, unit))
    def combine(table):
        return [[tuple(sum(table[i, j, rule[i], b] for i in MASKS) for b in MASKS)
                 for j in MASKS] for rule in RULES]
    fwd, rev = map(combine, map(scaled, (left, right)))
    matrix, choice = [], {}
    for i in range(256):
        weights = []
        for j in range(256):
            values = [[u+v for u, v in zip(m, n)] for m, n in zip(fwd[i], rev[j])]
            mins = [min(row) for row in values]
            weights.append(sum(mins))
            choice[i, j] = tuple(tuple(b for b, val in enumerate(row) if val == m)
                                 for row, m in zip(values, mins))
        matrix.append(weights)
    # An edge alone can assign a costless full report at its last endpoint.
    # Optimize over closed triples. Retain rotations as distinct policies.
    least = min(min(row) for row in matrix)
    winner = runner = None
    ties = 0
    for i, column in enumerate(zip(*matrix)):
        for j, w in enumerate(matrix[i]):
            for k, (y, z) in enumerate(zip(matrix[j], column)):
                value = w+y+z
                if winner is None or value < winner:
                    runner, winner, ties = winner, value, 0
                    triple = i, j, k
                if value == winner:
                    ways = 1
                    for edge in ((i, j), (j, k), (k, i)):
                        for masks in choice[edge]:
                            ways *= len(masks)
                    ties += ways
                elif runner is None or value < runner:
                    runner = value
    # In these instances the unique winner has the same rules at each pair.
    assert ties == 1 and len(set(triple)) == 1 and winner % 3 == 0
    i = triple[0]
    return dict(even=RULES[i], odd=tuple(v[0] for v in choice[i, i]), ties=ties,
                optimum=unpack(winner//3), next_even_triple=unpack(runner),
                loose=unpack(least))


def fixed(early, a, b, memory):
    fee = (Q(0), Q(0))
    for x, r in CONTEXT:
        for ref in B:
            fee = add(fee, times(Q(1, 2), middle(early, x, r, ref, a, b)[0]),
                      times(Q(1, 2), end(early, x, r, ref, a, b, memory)))
    return fee


def report(early, pair):
    spend = Q(19683, 401408) if early else Q(0)
    before = Q(75, 8) if early else Q(12)
    cost, bits = pair
    loss = Q(5589, 1024)+spend+3*(WEAK+cost-BIT*bits)
    total = before+3*bits
    return dict(loss=loss, bits=total, bill=loss+BIT*total+Q(3, 4))


def main():
    results, tables = {}, {}
    for name in ('Early', 'Late'):
        early = name == 'Early'
        optimum = solve(*edges(early))
        a, b = optimum['even'], optimum['odd']
        print(name, optimum)
        assert set(a+b) == {1} and optimum['optimum'] == fixed(early, 1, 1, 3)
        relay = {}
        for x, r, w in product(B, repeat=3):
            relay.update(middle(early, x, r, w, 1, 1)[1])
        cases, variants = {}, {}
        for memory in range(4):
            terminal = pack(early, memory)
            variants[str(memory)] = terminal
            row = report(early, fixed(early, 1, 1, memory))
            row['books'] = [len(t['books']) for t in terminal.values()]
            row['means'] = [sum(map(len, t['means'])) for t in terminal.values()]
            cases[str(memory)] = row
            print(name, memory, row, float(row['bill']))
        results[name] = dict(search=optimum, memory=cases)
        tables[name] = dict(relay=relay, terminal=variants, a=1, b=1)
    for k, obj in [('programs', tables), ('search', results)]:
        Path(k+'.json').write_text(json.dumps(obj, sort_keys=True, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
