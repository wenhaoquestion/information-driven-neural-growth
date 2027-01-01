"""Price local projections and fit compatible books without target-order scores."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path
import json

B = (0, 1)
P = ('0', '10', '11')
L = ('00', '01', '10', '11')
BASE = F(6453, 1024) + F(3, 4)


def s(bit):
    return 2*bit-1


def key(*args):
    return ''.join(map(str, args))


def weight(*flags):
    return 7**flags.count(0)


def ref(mode, flip, u, w):
    return u if mode == 'L' or not flip else (1-w if mode == 'R' else 0)


def first(mode, method, d, e, u, w):
    # Even relay forwards the odd word. A sum is only used when e changes.
    partial = method != 'full'
    f = P[2 if d else u]
    h = P[2 if e else w] if partial else L[2*e+w]
    empty = partial and e
    r = ref(mode, d, u, w)
    v = 0 if empty else w
    a = ref(mode, d, u, v)
    j, pred = f, (0 if d else s(u)) + (0 if empty else s(w))
    if empty and method.startswith('sum'):
        j = L[3 if d else u+w]
        pred = 0 if d else s(u)+s(w)
        if not d and u != w:
            a = int(method[-1])
    if empty and method.startswith('split'):
        c = int(method[-1])
        j = L[3 if d else w if u == c else 2]
        if not d and u == c:
            pred += s(w)
    return f, h, j, r, v, a, pred


def profile(masses):
    n = len(masses)
    if n < 3:
        return ("0", "1")[:n], 0
    if n == 4:
        return L, sum(masses)
    heavy = masses.index(max(masses))
    return tuple(P[0 if i == heavy else 1+i-(i > heavy)] for i in range(3)), sum(masses)-max(masses)


def cell(rows):
    sums = defaultdict(lambda: [0, 0, 0])
    for p, a, v in rows:
        m = sums[a]
        m[0] += p
        m[1] += p*v
        m[2] += p*v*v
    means = {a: F(n, w) for a, (w, n, ss) in sums.items()}
    err = sum(ss-n*means[a] for a, (w, n, ss) in sums.items())
    return sum(m[0] for m in sums.values()), err/1024, means


@cache
def parts(n):
    if not n:
        return [()]
    return [t+(k,) for t in parts(n-1) for k in range(min(4, max(t, default=-1)+2))]


def fit(rows, keep=None):
    # rows = mass, encoder input, private decoder input, projected signal in 32nds.
    entries = defaultdict(list)
    for p, a, b, v in rows:
        entries[a].append((p, b, v))
    keys = sorted(entries)
    memo = {}

    def one(block):
        if block not in memo:
            memo[block] = cell([t for x in block for t in entries[x]])
        return memo[block]

    def solutions():
        if keep is None:
            for part in parts(len(keys)):
                yield tuple(tuple(a for a, b in zip(keys, part) if b == i) for i in range(1+max(part)))
        else:
            # Split independently by the fresh bit. Four leaves all cost two bits.
            groups = [tuple(a for a in keys if keep[a] == i) for i in B]
            assert all(groups)
            yield tuple(groups)
            frontier = []
            for side in B:
                group = groups[side]
                best = {}
                for mask in range(1, 2**len(group)):
                    if not (mask & 1):
                        continue
                    left = tuple(a for i, a in enumerate(group) if (mask >> i) & 1)
                    right = tuple(a for a in group if a not in left)
                    pair = (left, right) if right else (left,)
                    loss = sum(one(g)[1] for g in pair)
                    if len(pair) == 2:
                        yield pair+(groups[1-side],)
                    n = 2
                    if (n not in best or (loss, pair) < best[n]):
                        best[n] = loss, pair
                # Three classes on one side are useful only with the other side unsplit.
                if len(group) >= 3:
                    # Subset dynamic program. Assign the first element to the first block.
                    @cache
                    def divide(t, n):
                        if n == 1:
                            return one(t)[1], (t,)
                        def choices():
                            for m in range(1, 1 << len(t), 2):
                                if len(t)-m.bit_count() < n-1:
                                    continue
                                l = tuple(x for i, x in enumerate(t) if (m >> i) & 1)
                                r = tuple(x for x in t if x not in l)
                                err, result = divide(r, n-1)
                                yield one(l)[1]+err, (l,)+result
                        return min(choices())
                    yield divide(group, 3)[1]+(groups[1-side],)
                    divide.cache_clear()
                frontier.append(best[2][1])
            yield sum(frontier, ())

    best = None
    for blocks in solutions():
        costs = [one(g) for g in blocks]
        rate, bits = profile([q[0] for q in costs])
        assert len(set(rate)) == len(blocks)
        price = sum(q[1] for q in costs)+F(bits, 40), bits
        if best is None or price < best:
            best = price
            word = {x: str(c) for g, c in zip(blocks, rate) for x in g}
            mean = {a+str(c): m for c, t in zip(rate, costs) for a, m in t[2].items()}
    return best, word, mean


@cache
def terminal(x, pu, pv):
    # First preserve U, then optimize on X,V given the first word.
    inputs = [(a, u, v, F(weight(x ^ a), 8)*(pu if u else 1-pu)*(pv if v else 1-pv))
              for a, u, v in product(B, repeat=3)]
    keys = list(product(B, repeat=2))
    best = None
    for part in parts(4):
        n = 1+max(part)
        if len(set(zip(part, (u for a, u in keys)))) != n:
            continue
        cells = dict(zip(keys, part))
        labels, bits = profile([sum(p for a, u, v, p in inputs if cells[a, u] == j) for j in range(n)])
        assert len(set(labels)) == n
        cost = F(bits, 40)
        enc = {key(a, u): str(labels[cells[a, u]]) for a, u in keys}
        second, means = {}, {}
        for j in range(n):
            t = str(labels[j])
            rows = [(p, key(a, v), '', 16*s(a)+9*s(v)) for a, u, v, p in inputs if cells[a, u] == j]
            price, second[t], means[t] = fit(rows)
            cost += price[0]
            bits += price[1]
        if best is None or (cost, bits) < best[0]:
            best = (cost, bits), dict(f=enc, g=second), means
    return best


def priors(mode):
    masses = defaultdict(lambda: [0, 0])
    for u, w, d, a, b, c in product(B, repeat=6):
        r = ref(mode, d, u, w)
        label = str(a) if not c else '?'+str(r)
        masses[label][b] += weight(d, a ^ u, b ^ a, c)
    total = sum(map(sum, masses.values()))
    return {k: (F(sum(v), total), F(v[1], sum(v))) for k, v in sorted(masses.items())}


@cache
def finish(mode, partial):
    u = priors(mode)
    v = priors('E' if partial else 'L')
    cost, bits, maps = 3*F(7, 1024), 0, {}
    for x in B:
        books, values, labels = [], [], {}
        for (a, (m, pu)), (b, (n, pv)) in product(u.items(), v.items()):
            price, book, means = terminal(x, pu, pv)
            cost += price[0]*m*n/2
            bits += price[1]*m*n/2
            for k, old in enumerate(books):
                if book == old and (means in values[k] or len(values[k]) == 1):
                    break
            else:
                k = len(books)
                books.append(book)
                values.append([])
            if means not in values[k]:
                values[k].append(means)
            labels[a+'/'+b] = [k, values[k].index(means)]
        assert len(books) <= 8
        maps[x] = dict(labels=labels, books=books, values=values)
    return (cost, bits), maps


def trial(mode, method):
    partial = method != 'full'
    total = 0
    opening, middle = [0, 0], [0, 0]
    contexts = defaultdict(lambda: defaultdict(int))
    for x0, y0, d, e, u0, w0, dt, du, dw, dx, dy in product(B, repeat=11):
        n = weight(d, e, dt, du, dw, dx, dy)
        total += n
        x, u, w = x0 ^ d, u0 ^ du, w0 ^ dw
        f, h, j, r, v, a, pred = first(mode, method, d, e, u0, w0)
        opening[0] += n*81*((s(u0)+s(w0)-pred)**2+int(partial and e))
        opening[1] += n*(len(f)+2*len(h)+len(j)-4)
        ell = ref(mode, dt, x0, y0)
        f2 = 2 if dx else u ^ r
        h2 = 2 if dy else w ^ v
        middle[1] += n*((f2 != 0)+2*(h2 != 0))
        if dy:
            # On omission infer W1 from the shared W0 proxy.
            mean = F(3, 4)*s(v) if not partial or v else F(-7, 12)
            middle[0] += n*81*(s(w)-mean)**2
        k = key(x, y0 ^ e, v, h2, r if method == 'full' or (mode == 'E' and not method.startswith('sum')) else '')
        contexts[k][key(r, f2, w), key(a, ell), 9*(s(u)+s(w))] += n
    opening = F(opening[0], 1024*total)+F(opening[1], 40*total), F(opening[1], total)
    loss, bits = F(middle[0], 1024), middle[1]
    relay = {}
    for k, data in sorted(contexts.items()):
        rows = [(p, *args) for args, p in data.items()]
        keep = {i: int(i[1] == '2') for _, i, _, _ in rows}
        price, words, means = fit(rows, keep)
        relay[k] = dict(send=words, change={words[i]: keep[i] for i in words}, mean=means)
        loss += price[0]
        bits += price[1]
    middle = (loss+F(middle[1], 40))/total, F(bits, total)
    end, books = finish(mode, partial)
    phases = [opening, middle, end]
    bill = BASE+3*sum(r[0] for r in phases)
    return (bill, 3*sum(r[1] for r in phases)), phases, dict(mode=mode, method=method, relay=relay, final=books)


if __name__ == '__main__':
    trials, variants = {}, {}
    for mode, method in product('ER', ('full', 'raw', 'sum0', 'sum1', 'split0', 'split1')):
        price, phases, plan = trial(mode, method)
        name = mode+'-'+method
        trials[name] = dict(bill=price[0], bits=price[1], phases=phases)
        variants[name] = plan
        print(name, float(price[0]), [round(float(x), 8) for x, y in phases], flush=True)
    winner = min(trials, key=lambda k: (trials[k]['bill'], trials[k]['bits'], k))
    Path('trials.json').write_text(json.dumps(trials, indent=2, default=str)+'\n')
    Path('plan.json').write_text(json.dumps(variants[winner], indent=2, default=str)+'\n')
