"""Finite design on projected means. No target-order scoring."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement, product
from pathlib import Path
import json

B = (0, 1)
PAIRS = tuple(product(B, repeat=2))
UNIT = 224**2
BIT = Q(1, 40)
SITES = range(6)
ABC = ('0', '10', '11')


def string(*seq):
    return ''.join(map(str, seq))


def sign(x):
    return 2*x-1


def prob(change):
    return Q(1 if change else 7, 8)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def times(p, cost):
    return tuple(p*v for v in cost)


@cache
def parts(n, cap):
    if n == 1:
        return [(0,)]
    return [p+(a,) for p in parts(n-1, cap) for a in range(min(2**cap, 2+max(p)))]


@cache
def lengths(n, cap):
    if n == 1:
        return [(1,)]
    return [v for v in combinations_with_replacement(range(1, cap+1), n)
            if sum(1 << (cap-b) for b in v) == 1 << cap]


def encoders(rows, keep, cap):
    # row = probability, sender input, extra decoder input, scaled target
    keys = sorted({k for _, k, _, _ in rows})
    mass = [sum(p for p, a, _, _ in rows if a == k) for k in keys]
    for part in parts(len(keys), cap):
        n = 1+max(part)
        if keep and len({(cell, keep[k]) for k, cell in zip(keys, part)}) != n:
            continue
        sizes = [sum(p for p, t in zip(mass, part) if t == j) for j in range(n)]
        order = sorted(range(n), key=lambda j: -sizes[j])
        extra, lens = min((sum(sizes[k]*(l-1) for k, l in zip(order, v)), v)
                          for v in lengths(n, cap))
        code = {}
        order = [j for _, j in sorted(zip(lens, order))]
        start = 0
        for j, l in zip(order, lens):
            code[j] = format(start >> (cap-l), f'0{l}b')
            start += 1 << (cap-l)
        yield extra, {k: code[c] for k, c in zip(keys, part)}


def fit(rows, cap, keep=None):
    best = None
    for n, words in encoders(rows, keep, cap):
        cells = defaultdict(list)
        for p, k, ell, v in rows:
            cells[ell+words[k]].append((p, v))
        err, mean = Q(0), {}
        for key, group in cells.items():
            m = sum(p*v for p, v in group)/sum(p for p, _ in group)
            mean[key] = str(m)
            err += sum(p*(v-m)**2 for p, v in group)/UNIT
        cost = err+BIT*n, n
        if best is None or cost < best[0]:
            best = cost, dict(encode=words, mean=mean)
    return best


def reference(mode, change, old, other):
    if mode == 'L' or not change:
        return old
    return 0 if mode == 'E' else 1-other


def first(d, u, r):
    return 2 if d else u ^ r


def report(a, r):
    return '?' if a == 2 else str(a ^ r)


@cache
def history(left, right):
    # (X0, x=X1, P=U0, U, w=W0, y0, y=Y1, change at i+2).
    mass = defaultdict(Q)
    for x0, x, p, u, w, y0, y, d in product(B, repeat=8):
        r = reference(left, x0 ^ x, p, w)
        ell = reference(right, d, x0, y0)
        mass[x, y, w, r, u, ell] += prob(x ^ x0)*prob(p ^ u)*prob(y0 ^ y)*prob(d)/16
    assert sum(mass.values()) == 1
    return mass


@cache
def relay(left, right, cap):
    rows, keep = defaultdict(list), defaultdict(dict)
    n = Q(0)
    for (x, y, w, r, u, ell), weight in history(left, right).items():
        for W, X, d in product(B, repeat=3):
            p = weight*prob(w ^ W)*prob(x ^ X)*prob(d)
            f, h = first(x ^ X, u, r), first(d, W, w)
            n += p*((f > 0)+2*(h > 0))
            k = string(x, r, y, w, h)
            a = string(f, W)
            keep[k][a] = X
            rows[k].append((p, a, str(ell), 81*(sign(u)+sign(W))))
    # W omitted for the odd output two steps from the odd origin.
    cost, tables = (Q(7*81**2, 128*UNIT)+BIT*n, n), {}
    for k, group in rows.items():
        price, table = fit(group, cap, keep[k])
        table['fresh'] = {word: keep[k][a] for a, word in table['encode'].items()}
        tables[k] = table
        cost = add(cost, price)
    return cost, tables


@cache
def posterior(mode):
    # Fresh-change event at two is independent of all these samples.
    mass = defaultdict(Q)
    for p, u, w, d, t in product(B, repeat=5):
        r = reference(mode, d, p, w)
        mass[r, t] += prob(d)*prob(p ^ u)*prob(u ^ t)/4
    return {str(r): mass[r, 1]/(mass[r, 1]+mass[r, 0]) for r in B}


def belief(mode, key):
    return posterior(mode)[key[1]] if key[0] == '?' else prob(int(key[0]) ^ 1)


@cache
def last(x, p, q, cap):
    rows = [(prob(a ^ x)*(p if u else 1-p)*(q if v else 1-q), a, u, v)
            for a, u, v in product(B, repeat=3)]
    data = [(m, string(a, u), '', 0) for m, a, u, _ in rows]
    keep = {string(a, u): u for a, u in PAIRS}
    best = None
    for n, enc in encoders(data, keep, cap):
        cells = defaultdict(list)
        for m, a, u, v in rows:
            cells[enc[string(a, u)]].append((m, string(a, v), '', 112*sign(a)+81*sign(v)))
        cost = BIT*n, n
        second, means = {}, {}
        for j, group in cells.items():
            price, tab = fit(group, cap)
            cost = add(cost, price)
            second[j] = tab['encode']
            means[j] = tab['mean']
        if best is None or cost < best[0]:
            best = cost, dict(first=enc, second=second), means
    return best


@cache
def terminal(mode, cap):
    total = Q(3*7, 224**2), Q(0)  # three weak terms, each 4^2 * 7/16
    tables = {}
    for X in B:
        books, means, labels = [], [], {}
        for a, r, b, v in product(('0', '1', '?'), B, ('0', '1', '?'), B):
            p = belief(mode, string(a, r))
            q = belief('L', string(b, v))
            _, enc, dec = last(X, p, q, cap)
            for k, book in enumerate(books):
                if book == enc and (dec in means[k] or len(means[k]) == 1):
                    break
            else:
                k = len(books)
                books.append(enc)
                means.append([])
            if dec not in means[k]:
                means[k].append(dec)
            labels[string(a, r, b, v)] = [k, means[k].index(dec)]
        tables[str(X)] = dict(books=books, means=means, label=labels)
    # X is fair independent of U and V reports. Sum the charged conditional prices.
    for (x, y, w, r, u, ell), m in history(mode, 'L').items():
        for X, v, V, dz in product(B, repeat=4):
            mass = m*prob(x ^ X)*prob(v ^ V)*prob(dz)/2
            p = belief(mode, string(report(first(x ^ X, u, r), r), r))
            q = belief('L', string(report(first(dz, V, v), v), v))
            total = add(total, times(mass, last(X, p, q, cap)[0]))
    return total, tables


def slots(mode, cap):
    return [len(t['books']) for t in terminal(mode, cap)[1].values()]


def choice(ports, modes, store=None):
    cap = [2+(str(i) in ports) for i in SITES]
    bits = sum(Q(9, 16) if j % 2 == 0 and modes[j//2] != 'L'
               else Q(11, 16) if cap[(j+d) % 6] == 3 else Q(1)
               for j in SITES for d in (1, 2))
    total = Q(6357, 1024)+(3-modes.count('L'))*Q(81**2, 8*UNIT)+BIT*bits, bits
    for j, mode in enumerate(modes):
        i = 2*j
        c = cap[i+1]
        if max(slots(mode, c)) > 8:
            c = 2
        assert max(slots(mode, c)) <= 8
        m, jtab = relay(mode, modes[(j+1) % 3], cap[(i+2) % 6])
        t, ttab = terminal(mode, c)
        if store is not None:
            store[str(i)] = dict(relay=jtab, terminal=ttab, terminal_cap=c)
        total = add(total, add(m, t))
    return total


def main():
    plans, scores = {}, {}
    for mask in ('1', '2', '13', ''):
        rows = {string(*m): choice(mask, m) for m in product('ELR', repeat=3)}
        name = mask or 'none'
        low = min(s[0] for s in rows.values())
        ties = [k for k, s in rows.items() if s[0] == low]
        modes = min(ties, key=lambda k: (rows[k][1], k))
        print(name, modes, float(low), 'minus edit', float(low-Q(5199, 784)), ties)
        scores[name] = dict(rows=rows, ties=ties, selected=modes)
        plans[name] = dict(ports=mask, modes=modes, maps={})
        choice(mask, modes, plans[name]['maps'])
    info = {f'{m}{c}': slots(m, c) for m, c in product('ELR', (2, 3))}
    print(info)
    for file, obj in [('plans', plans), ('search', dict(slots=info, cases=scores))]:
        Path(file+'.json').write_text(json.dumps(obj, default=str, sort_keys=True, indent=2)+'\n')


if __name__ == '__main__':
    main()
