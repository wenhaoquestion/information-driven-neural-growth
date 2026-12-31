"""Projected schedule search. No target scorer import or realization of service."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
import json
import sys

sys.path.insert(0, 'prior/188-discovery')
import design as d

B = (0, 1)
SITES = range(6)
PAIRS = list(product(SITES, repeat=2))
EVEN = (0, 2, 4)
ZERO = (Q(0), Q(0))
AB = {2: (28, 63), 3: (4, 81)}
sign, prob = d.sign, d.prob


def flag(mask, i):
    return (mask >> (i % 6)) & 1


def word(full, change, lag):
    return 2*change+lag if full or not change else 2


def extra(full, index, cap):
    return int(index > 0) if not full else 1 if cap == 2 else min(index, 2)


def opening(n, modes, a, b):
    bits = Q(0)
    for i in SITES:
        full = i % 2 or modes[i//2] == 'L'
        for j, k in enumerate((a, b), 1):
            bits += Q(11, 16) if full and (i+j) % 6 == k else Q(1) if full else Q(9, 16)
    loss = Q(7221 if n == 2 else 6357, 1024)
    loss += (3-modes.count('L'))*Q(AB[n][1]**2, 8*d.UNIT)
    return loss+bits/40, bits


@cache
def fit(rows, choices, cap):
    cost, table = d.fit(rows, cap, dict(choices))
    table['fresh'] = {table['encode'][i]: val for i, val in choices}
    return cost, table


@cache
def relay(n, left, right, ef, oh, cap):
    # Index the first reports by their semantic rows. Their fees are
    # computed separately, independent of the code on this relay.
    b = AB[n][1]
    rows, keep = defaultdict(lambda: defaultdict(Q)), defaultdict(dict)
    for (x, y, w, r, u, ell), mass in d.history(left, right).items():
        for W, dx, dy in product(B, repeat=3):
            p = mass*prob(w ^ W)*prob(dx)*prob(dy)
            f, h = word(ef, dx, u ^ r), word(oh, dy, W ^ w)
            k, key = d.string(x, r, y, w, h), d.string(f, W)
            keep[k][key] = x ^ dx
            rows[k][key, str(ell), b*(sign(u)+sign(W))] += p
    # Omitted odd lag at the odd output two hops from its origin.
    cost = Q(0) if oh else Q(7*b*b, 128*d.UNIT)
    total = (cost, Q(0))
    tables = {}
    for k, group in rows.items():
        mass = sum(group.values())
        data = tuple(sorted((p/mass, *key) for key, p in group.items()))
        val, tables[k] = fit(data, tuple(sorted(keep[k].items())), cap)
        total = d.add(total, d.times(mass, val))
    return total, tables


@cache
def charge(mode, full, cap):
    # Lag mismatch is independent of the fresh change.
    mismatch = Q(1, 8) if mode == 'L' else Q(11, 64)
    return sum(prob(x)*(mismatch if y else 1-mismatch)*extra(full, word(full, x, y), cap)
               for x, y in product(B, repeat=2))


@cache
def last(n, x, p, q, c1, c2):
    b = AB[n][1]
    rows = [(prob(a ^ x)*(p if u else 1-p)*(q if v else 1-q), a, u, v)
            for a, u, v in product(B, repeat=3)]
    data = [(m, d.string(a, u), '', 0) for m, a, u, _ in rows]
    keep = {d.string(a, u): u for a, u in d.PAIRS}
    best = None
    for fee, enc in d.encoders(data, keep, c1):
        cells = defaultdict(list)
        for m, a, u, v in rows:
            cells[enc[d.string(a, u)]].append((m, d.string(a, v), '', 112*sign(a)+b*sign(v)))
        cost = fee/40, fee
        second, means = {}, {}
        for j, group in cells.items():
            price, tab = d.fit(group, c2)
            cost = d.add(cost, price)
            second[j] = tab['encode']
            means[j] = tab['mean']
        if best is None or cost < best[0]:
            best = cost, dict(first=enc, second=second), means
    return best


@cache
def law(mode, full):
    # Probability of the summary (reported value or ?, reference).
    out = defaultdict(Q)
    for initial, other, change, lag, dx in product(B, repeat=5):
        r = d.reference(mode, change, initial, other)
        key = str(lag) if full or not dx else '?'
        out[key+str(r)] += prob(change)*prob(lag ^ initial)*prob(dx)/4
    assert sum(out.values()) == 1
    return out


@cache
def pack(n, mode, ef, oh, c1, c2):
    cost = Q(3*7*AB[n][0]**2, 16*d.UNIT), Q(0)
    out = {}
    for x in B:
        books, means, labels = [], [], {}
        for a, r, b, v in product(('0', '1', '?'), B, ('0', '1', '?'), B):
            left, right = a+str(r), b+str(v)
            mass = law(mode, ef).get(left, 0)*law('L', oh).get(right, 0)/2
            if not mass:
                continue
            item, enc, dec = last(n, x, d.belief(mode, left), d.belief('L', right), c1, c2)
            cost = d.add(cost, d.times(mass, item))
            for k, book in enumerate(books):
                if book == enc and (dec in means[k] or len(means[k]) == 1):
                    break
            else:
                k = len(books)
                books.append(enc)
                means.append([])
            if dec not in means[k]:
                means[k].append(dec)
            labels[left+right] = [k, means[k].index(dec)]
        out[str(x)] = dict(books=books, means=means, label=labels)
    return cost, out, max(len(t['books']) for t in out.values())


@cache
def terminal(n, mode, ef, oh, c1, c2):
    allowed = []
    for a, b in product(range(2, c1+1), range(2, c2+1)):
        cost, tab, width = pack(n, mode, ef, oh, a, b)
        if width <= 8:
            allowed.append((cost, a, b, tab))
    return min(allowed) if allowed else None


def maps(n, modes, mask, schedule):
    a, b, c, e = schedule[2:]
    result = {}
    for i in EVEN:
        mode = modes[i//2]
        k = (i+2) % 6
        _, rel = relay(n, mode, modes[k//2], flag(mask, i), flag(mask, i+1), 2+(b == k))
        _, cf, cg, term = terminal(n, mode, flag(mask, i), flag(mask, i-1),
                                   2+(c == i+1), 2+(e == i+1))
        result[str(i)] = dict(relay=rel, terminal=term, applied=[cf, cg])
    return result


@cache
def block(n, i, left, right, ef, oh, prev):
    middle, end = [], []
    k = (i+2) % 6
    for a, b in PAIRS:
        fee = (charge(left, ef, 2+(a == i+1))+charge('L', oh, 2+(a == k))
               +charge('L', oh, 2+(b == (k+1) % 6)))
        cost = relay(n, left, right, ef, oh, 2+(b == k))[0]
        middle.append(d.add(cost, (fee/40, fee)))
        slot = terminal(n, left, ef, prev, 2+(a == i+1), 2+(b == i+1))
        end.append(slot[0] if slot else None)
    return middle, end


def options(n):
    for modes in map(''.join, product('ELR', repeat=3)):
        op = [opening(n, modes, *p) for p in PAIRS]
        for mask in range(64):
            data = [block(n, i, modes[i//2], modes[(i//2+1) % 3],
                          flag(mask, i), flag(mask, i+1), flag(mask, i-1)) for i in EVEN]
            phases = [op]
            for stage in zip(*data):
                phases.append([None if None in r else d.add(r[0], d.add(r[1], r[2]))
                               for r in zip(*stage)])
            yield (modes, mask), phases


def schedule(ids):
    return sum((PAIRS[k] for k in ids), ())


def choose(n):
    data = list(options(n))
    assert len(data) == 1728 and all(None not in row for _, table in data for row in table)
    # For no purchase, the no-cap entries at two and three may differ
    # from all actual schedules. Calculate that case separately.
    scale = 1
    for _, table in data:
        for row in table:
            for v, e in row:
                scale = lcm(scale, v.denominator, e.denominator)
    costs = []
    for key, table in data:
        costs.append((key, [[int(v*scale) for v, _ in row] for row in table]))
    # Strict pruning only. Even the most favourable combination of
    # three receiver pairs must have a chance against each comparator.
    ordered = sorted(range(len(costs)), key=lambda j: sum(min(r) for r in costs[j][1]))
    kept, dead = [], []
    for k in ordered:
        for j in kept:
            if sum(min(a-b for a, b in zip(x, y)) for x, y in zip(costs[k][1], costs[j][1])) > 0:
                dead.append((k, j))
                break
        else:
            kept.append(k)
    print('count', n, 'retained', len(kept), 'of', len(ordered), flush=True)
    best, ties, digest = {}, defaultdict(int), sha256()
    compact = [(k, *costs[k][1]) for k in kept]
    for ids in product(range(36), repeat=3):
        a, b, c = ids
        v = min(x[a]+y[b]+z[c] for k, x, y, z in compact)
        eligible = [k for k, x, y, z in compact if x[a]+y[b]+z[c] == v]
        e, key = min((sum(data[k][1][i][m][1] for i, m in enumerate(ids)), data[k][0])
                     for k in eligible)
        seq = schedule(ids)
        digest.update(f'{ids} {v} {e} {key} {len(eligible)}\n'.encode())
        r = sum(x != y for x, y in zip(seq, seq[1:]))
        groups = [str(r)]
        if r == 0:
            groups.append('odd' if seq[0] % 2 else 'even')
        for g in groups:
            if g not in best or v < best[g][0]:
                ties[g] = 0
            if g not in best or v <= best[g][0]:
                ties[g] += len(eligible)
                item = (v, e, seq, key, len(eligible))
                best[g] = min(best.get(g, item), item)
    out, saved = {}, {}
    for g, (v, e, seq, key, nt) in sorted(best.items()):
        label = ''.join(map(str, seq))
        print(n, g, label, key, float(Q(v, scale)), ties[g])
        out[g] = dict(six=label, bill=Q(v, scale), extras=e, opening=key[0],
                      complete=key[1], tied_in_schedule=nt, tied_in_group=ties[g])
        saved[label] = dict(eight=label[0]*2+label, opening=key[0], complete=key[1],
                            maps=maps(n, *key, seq))
    # A separate, genuinely narrow option. Add a dummy receiver pair.
    PAIRS.append((-1, -1))
    block.cache_clear()
    try:
        small = [(sum(r[-1][0] for r in table), sum(r[-1][1] for r in table), key)
                 for key, table in options(n)]
        v, e, key = min(small)
        nt = sum(val == v for val, _, _ in small)
        print(n, 'none', key, float(v), nt)
        out['none'] = dict(six='------', bill=v, extras=e, opening=key[0], complete=key[1],
                           tied_in_schedule=nt, tied_in_group=nt)
        saved['------'] = dict(eight='--------', opening=key[0], complete=key[1],
                               maps=maps(n, *key, (-1,)*6))
    finally:
        PAIRS.pop()
        block.cache_clear()
    return dict(scale=scale, survivors=kept, pruned=len(dead), digest=digest.hexdigest(),
                winners=out), saved


if __name__ == '__main__':
    ledger, policies = {}, {}
    for n in (2, 3):
        ledger[n], policies[n] = choose(n)
    for name, obj in [('search', ledger), ('policies', policies)]:
        Path(name+'.json').write_text(json.dumps(obj, indent=2, default=str, sort_keys=True)+'\n')
