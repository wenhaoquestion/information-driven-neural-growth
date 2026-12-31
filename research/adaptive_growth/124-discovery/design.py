"""Offline synthesis. Exact probabilities and posterior means, no sample scores."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product, combinations
from pathlib import Path
import json

BIT = Q(1, 40)
UNIT = 224**2
B = (0, 1)


def sign(a):
    return 2*int(a)-1


def flip(d):
    return Q(1 if d else 7, 8)


def sent(mask, old, ref, fresh, lag):
    change = fresh ^ old
    observed = str(lag) if mask >> change & 1 else '?'
    if mask == 0:
        word = str(fresh)
    elif mask == 1:
        word = '11' if change else ('10' if lag != ref else '0')
    elif mask == 2:
        word = '1'+str(lag) if change else '0'
    else:
        word = str(fresh)+str(lag)
    return word, observed


@cache
def partitions(n):
    if n == 1:
        return [(0,)]
    return [p+(a,) for p in partitions(n-1) for a in range(min(4, max(p)+2))]


def words(p, masses):
    n = 1+max(p)
    if n == 3:
        top = max(range(n), key=lambda j: sum(m for a, m in zip(p, masses) if a == j))
        names = ['0' if j == top else ('10', '11')[j-(j > top)] for j in range(3)]
    else:
        names = ['0', '1'] if n <= 2 else ['00', '01', '10', '11']
    return [names[j] for j in p]


def labels(keys, rows, keep=None):
    # row = mass, input key, side information, target in 1/224 units
    masses = [sum(p for p, x, _, _ in rows if x == k) for k in keys]
    for part in partitions(len(keys)):
        if keep and len(set(zip(part, keep))) != 1+max(part):
            continue
        letters = words(part, masses)
        table = dict(zip(keys, letters))
        fee = sum(p for p, a in zip(masses, letters) if len(a) == 2)
        yield fee, table


def fit(rows, keep=None, force=None):
    # Conditional averaging is after the private decoder state is known.
    keys = sorted({r[1] for r in rows})
    opts = labels(keys, rows, [keep[k] for k in keys] if keep else None)
    if force:
        opts = [(sum(m for m, k, _, _ in rows if len(force[k]) == 2), force)]
    best = None
    for bits, enc in opts:
        cells = defaultdict(list)
        for p, k, info, value in rows:
            cells[info+enc[k]].append((p, value))
        dec, loss = {}, Q(0)
        for cell, values in cells.items():
            center = sum(p*v for p, v in values)/sum(p for p, _ in values)
            loss += sum(p*(v-center)**2 for p, v in values)/UNIT
            dec[cell] = str(center)
        if best is None or (loss+BIT*bits, bits) < best[:2]:
            best = (loss+BIT*bits, bits, dict(encode=enc, mean=dec))
    return best


@cache
def prior(early):
    # x at time 1, U at time 1, r held by both endpoints, l held by site i+2.
    masses = defaultdict(Q)
    for x0, x, u0, u, e in product(B, repeat=5):
        r = 0 if early and x0 != x else u0
        l = 0 if early and e else x0
        masses[x, u, r, l] += flip(x0 ^ x)*flip(u0 ^ u)*flip(e)/4
    assert sum(masses.values()) == 1
    return masses


@cache
def middle(early, a, b, forward):
    by_context = defaultdict(list)
    single = defaultdict(dict)
    fixed = defaultdict(dict)
    bits = Q(0)
    for (x, u, r, l), prob in prior(early).items():
        for w, W, X, d in product(B, repeat=4):
            p = prob*flip(w ^ W)*flip(x ^ X)*flip(d)/2
            f, _ = sent(a, x, r, X, u)
            # Y itself is public to this pair after h. Its repeat status suffices.
            h, obs = sent(b, 0, w, d, W)
            bits += p*((len(f)-1)+2*(len(h)-1))
            shared = f'{x}{r}{w}{d}{obs}'
            k = f+str(W)
            single[shared][k] = X
            fixed[shared][k] = f
            by_context[shared].append((p, k, str(l), 81*(sign(u)+sign(W))))
    extra = Q(0)
    plan = {}
    for k, rows in sorted(by_context.items()):
        cost, n, book = fit(rows, single[k], fixed[k] if forward else None)
        extra += cost-BIT*n
        bits += n
        book['fresh'] = {word: single[k][j] for j, word in book['encode'].items()}
        plan[k] = book
    # The odd output has only an omitted older component to estimate.
    missing = sum(flip(d) for d in B if not b >> d & 1)
    extra += missing*Q(7*81**2, 16*UNIT)
    return extra, bits, plan


def oldlaw(mask):
    p = sum(flip(d) for d in B if mask >> d & 1)
    return {k: m for k, m in [('0', p/2), ('1', p/2), ('?', 1-p)] if m}


def law(bit, ref):
    return Q(1, 2) if ref == '?' else flip(bit ^ int(ref))


@cache
def final_cell(x, refs):
    # Unnormalized mass over last X, older even U, older odd V.
    masses = defaultdict(Q)
    for pair, p in refs:
        for X, U, V in product(B, repeat=3):
            masses[X, U, V] += p*flip(X ^ x)*law(U, pair[0])*law(V, pair[1])
    rows = [(p, f'{X}{U}', '', 0) for (X, U, V), p in masses.items()]
    keys = sorted({k for _, k, _, _ in rows})
    best = None
    for bits, first in labels(keys, rows, [k[1] for k in keys]):
        second = defaultdict(list)
        cost = BIT*bits
        book = dict(first=first, second={})
        for (X, U, V), p in masses.items():
            second[first[f'{X}{U}']].append((p, f'{X}{V}', '', 112*sign(X)+81*sign(V)))
        for word, group in sorted(second.items()):
            part, n, data = fit(group)
            cost += part
            bits += n
            book['second'][word] = data
        if best is None or (cost, bits) < best[:2]:
            best = cost, bits, book
    return best


@cache
def terminal(a, b):
    # For a fixed X, conditioning on the other fresh reference adds no information.
    refs = {u+v: p*q for u, p in oldlaw(a).items() for v, q in oldlaw(b).items()}
    assert sum(refs.values()) == 1
    total = rate = Q(0)
    result = {}
    for x in B:
        best = None
        for pair in (combinations(refs, 2) if len(refs) == 9 else [()]):
            blocks = [(r,) for r in refs if r not in pair]+([pair] if pair else [])
            enc, cells = {}, {}
            risk = bits = Q(0)
            for j, block in enumerate(blocks):
                enc.update({r: j for r in block})
                val, extra, policy = final_cell(x, tuple((r, refs[r]) for r in block))
                risk += val
                bits += extra
                cells[str(j)] = policy
            if best is None or (risk, bits) < best[:2]:
                best = risk, bits, dict(label=enc, cells=cells)
        total += best[0]/2
        rate += best[1]/2
        result[str(x)] = best[2]
    weak = 3*Q(7*4**2, 16*UNIT)
    return total-BIT*rate+weak, rate, result


def compile_program(early):
    spent = Q(19683, 401408) if early else Q(0)
    n = Q(75, 8) if early else Q(12)
    ledger = []
    chosen = {}
    for forward in (False, True):
        best = None
        for a, b in product(range(4), repeat=2):
            err2, bits2, relay = middle(early, a, b, forward)
            err3, bits3, last = terminal(a, b)
            loss = Q(5589, 1024)+spent+3*(err2+err3)
            bits = n+3*(bits2+bits3)
            bill = loss+Q(3, 4)+BIT*bits
            row = dict(relay='repeat' if forward else 'joint', a=a, b=b, loss=loss,
                       seconds=[0, n, 3*bits2, 3*bits3], bits=bits, bill=bill)
            ledger.append(row)
            if best is None or (bill, bits) < best[:2]:
                best = bill, bits, dict(a=a, b=b, relay=relay, terminal=last), row
        print(best[3]['relay'], best[3]['a'], best[3]['b'], best[0], float(best[0]))
        chosen[best[3]['relay']] = best[2]
    return chosen, ledger


if __name__ == '__main__':
    programs, search = {}, {}
    for prefix in ('Early', 'Late'):
        programs[prefix], search[prefix] = compile_program(prefix == 'Early')
    for data, name in [(programs, 'programs'), (search, 'search')]:
        Path(name+'.json').write_text(json.dumps(data, default=str, sort_keys=True, indent=2)+'\n')
