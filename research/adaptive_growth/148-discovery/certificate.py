"""Price two consequences of a common second-word rule. Integer billionths."""
from functools import cache
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from typing import NamedTuple
import json

import certify as base  # pinned 136-discovery module in the reproduction directory

old = base.old
S, BIT, SIGNS, ROW, P = base.S, base.BIT, base.SIGNS, base.ROW, base.P
Y_ONLY, CONSTANT = (0, 0, 1, 1), (0, 0, 0, 0)
W1 = old.weights(1, 0)


class Rates(NamedTuple):
    same: int
    different: int
    neighbor: int
    partial: int


TESTS = {
    'released': Rates(0, 0, 0, 0),
    'overlap_only': Rates(0, 0, 0, 1_800_000),
    'lost_only': Rates(3_900_000, 9_500_000, 350_000, 0),
    'no_neighbor': Rates(3_900_000, 9_500_000, 0, 1_800_000),
    'increment_only': Rates(3_500_000, 4_500_000, 350_000, 1_300_000),
    'joint': Rates(3_900_000, 9_500_000, 350_000, 1_800_000)
}


def first_cost(part, p, reserve):
    n = base.M*old.lost(part, p)
    return n+sum(p)*(base.D if reserve else -base.A*old.blind(part))


def j_cost(j, weights, target, reserve=False):
    return (old.down(old.risk(j, weights, target), S-base.C if reserve else S)
            +base.R.A*old.lost(j, weights))


def common_fee(f, g, p, q):
    # Separate label permutations but a single first book.
    size = max(len(set(f)), len(set(g)))
    if size <= 2:
        return 0
    if size == 4:
        return BIT*sum(p+q)
    def long(word, masses):
        return sum(masses)-max(sum(v for k, v in zip(word, masses) if k == a)
                               for a in set(word))
    return BIT*(long(f, p)+long(g, q))


@cache
def hidden(u, w, reserve):
    # At H=Y, condition on Y. Its offset is constant. X's reference is +.
    weights = tuple(old.mass(z, w)*n for z in SIGNS for n in old.weights(1, u))
    target = tuple(4*x+81*(v+z) for z in SIGNS for x, v in ROW)
    p, q = weights[:4], weights[4:]
    book = {(a, b): first_cost(a, p, reserve)+first_cost(b, q, reserve)
            +common_fee(a, b, p, q) for a, b in product(P, repeat=2)}
    free, tied = 10000*S, 10000*S
    for j in old.parts(8):
        second = BIT*old.extra(j, weights)+j_cost(j, weights, target, reserve)
        # Control. J may see W. f needs only refine J separately on each W.
        a, b = [old.choices(old.key(s)) for s in (j[:4], j[4:])]
        free = min(free, second+min(book[k] for k in product(a, b)))
    # A single J per Y. Every cell of f now maps to one word globally.
    for f in old.parts(8):
        first = (BIT*old.extra(f, weights)+first_cost(f[:4], p, reserve)
                 +first_cost(f[4:], q, reserve))
        for mapping in old.parts(1+max(f)):
            j = tuple(mapping[k] for k in f)
            second = BIT*old.extra(j, weights)+j_cost(j, weights, target, reserve)
            tied = min(tied, first+second)
    return free//sum(weights), tied//sum(weights)


@cache
def by_length(u, w):
    # Put repeating W first. u=0 denotes the repeat-only component with U fair.
    p = old.weights(1, u)
    branches = (w, -w) if u else (w,)
    wt = p*len(branches)
    target = tuple(4*x+81*(v+z) for z in branches for x, v in ROW)
    first = {j: min(BIT*old.extra(f, p)+base.M*old.lost(f, p)
                    for f in old.choices(j)) for j in P}
    result = {}
    for j in old.parts(len(wt)):
        cost = j_cost(j, wt, target)
        cost += sum(first[old.key(j[k:k+4])] for k in range(0, len(j), 4))
        # Pareto-sufficient lengths with up to four leaves. Include underfull
        # books so an actually long word cannot be excluded by a local optimum.
        for short in (([set(j)] if len(set(j)) <= 2 else [])
                      + [{k} for k in set(j) if len(set(j)) <= 3]+[set()]):
            pattern = tuple(int(k not in short) for k in j)
            n = sum(v*b for v, b in zip(wt, pattern))
            val = (cost+BIT*n)//sum(wt)
            key = pattern[:4]
            result[key] = min(result.get(key, S), val)
    return result


@cache
def overlap(w):
    a, b, e = (by_length(u, w) for u in (-1, 1, 0))
    # Equal lengths on the repeating W histories. Balanced components
    # condition on P. Repeat-only components condition on P xor U.
    best = S
    for i, j in product(a, b):
        repeat = i[0], j[1], i[2], j[3]
        flip = j[0], i[1], j[2], i[3]
        if repeat in e and flip in e:
            # P is fair in the balanced part. The repeat-only part
            # discloses a transition of U, with probabilities 7/8 and 1/8.
            best = min(best, (4*(a[i]+b[j])+21*e[repeat]+3*e[flip])//32)
    return best


def margins(release):
    routes, splits = [], []
    for item in release['middle']:
        y, w, x = item['context']
        odd = {h: base.second_odd(h, y, w, x) for h in P}
        other, prior = [], []
        for u, floor, split in zip(SIGNS, item['ordinary'], item['partial']):
            single = min(base.block(2, u, y, w, k)[0] for k in ('ordinary', 'reserved'))
            single += odd[CONSTANT]
            free, tied = (min(a, b)+odd[Y_ONLY] for a, b in
                          zip(hidden(u, w, False), hidden(u, w, True)))
            assert single > tied >= free >= floor
            routes.append(dict(context=[u, y, w, x], floor=floor, constant=single,
                               free=free, tied=tied, gain=tied-floor, increment=tied-free))
            mix = base.block(2, u, y, 0, 'mixed')
            rpt = base.block(2, 0, y, w, 'repeat')
            cost = {h: odd[h]+(a+3*b)//4 for h, a, b in zip(P, mix, rpt)}
            assert min(cost.values()) == cost[Y_ONLY] == split
            other.append(min(v for h, v in cost.items() if h != Y_ONLY))
            prior.append(split)
        # At least one P has H other than Y, or both have H=Y.
        different = min(other[0]+prior[1], prior[0]+other[1])//2
        same = overlap(w)+odd[Y_ONLY]
        new = min(different, same)
        splits.append(dict(context=[y, w, x], ordinary=sum(item['ordinary'])//2,
                           partial=sum(prior)//2, other=different, tied=same, new=new,
                           gain=(2*new-sum(item['ordinary']))//2-base.PART,
                           increment=(2*new-sum(prior))//2))
    return routes, splits


@cache
def odd_open(f, w, rates):
    # w denotes the predecessor of Z at request one in X-reflected coordinates.
    # h tables use their own simultaneous reflection to set Z's reference to +.
    extra = tuple(rates.same-rates.neighbor if p == w else rates.different for p in SIGNS)

    def charge(h, k, mixed):
        return base.odd_cost(h, 0, 1, mixed, base.B+extra[k])

    if old.lost(f, (1,)*4) or f[0] != f[1]:
        return sum(min(charge(h, k, f[k] == f[k+2])+base.T.get(h, 0) for h in P)
                   for k in (0, 1))//2
    best = S
    for (a, b), (tariff, _, choices) in zip(product(P, repeat=2), base.coupled_options()):
        repeat = charge(a, 0, False)+charge(b, 1, False)
        for g, (val, original) in zip(base.conditional_g((a, b)), choices, strict=True):
            event = [base.trigger(a, b, g, v) for v in (0, 1)]
            # No additional d_Z charge on either reference event.
            lost = sum(extra[k] for k, v in product(range(2), repeat=2)
                       if not event[v] and g[4*k+v] == g[4*k+v+2])//4
            change = val+original+lost+rates.partial*event.count(base.PART)//2
            best = min(best, (8*tariff+7*repeat+2*change)//16)
    return best


@cache
def even_open(y, h):
    b = old.weights(y, 0)
    costs = [0]*len(base.ALL)
    for group in base.groups(h, range(4)):
        part = base.second_send(1, 0, y, 0, group, False)
        costs = [v+sum(b[i] for i in group)*n for v, n in zip(costs, part)]
    return costs


def opening(rates):
    first = {(w, f): BIT*old.extra(f, W1)//16+odd_open(f, w, rates)
             for w, f in product(SIGNS, P)}
    result, witnesses = [], []
    for y in SIGNS:
        values = []
        for h in P:
            debit = base.T.get(base.comparable(h, y), 0)
            if y == 1:  # preceding even and odd signs agree
                debit -= rates.neighbor*old.lost(h, old.weights(y, 0))//16
            for k, value in enumerate(even_open(y, h)):
                a, b = P[k//15], P[k % 15]
                val = (value+8*(first[-1, a]+first[1, b]))//16-debit
                values.append((val, [h, a, b]))
        m = min(v for v, _ in values)
        result.append(m)
        witnesses.append([key for v, key in values if v == m])
    return result, witnesses


def main():
    release = json.loads(Path('bound.json').read_text())
    floor = Q(release['lower'])
    assert floor == Q(10599410079, 1600000000)
    routes, splits = margins(release)
    records = {}
    for name, rates in TESTS.items():
        key = 'increment' if name == 'increment_only' else 'gain'
        assert 0 <= rates.neighbor <= rates.same
        for row in routes:
            u, _, w, _ = row['context']
            assert row[key] >= (rates.same if u == w else rates.different)
        assert all(row[key] >= rates.partial for row in splits)
        first, choices = opening(rates)
        if name == 'released':
            assert first == release['opening']
        increase = 3*(base.mean(first)-base.mean(release['opening']))
        lower = floor+increase
        records[name] = dict(prices=rates, opening=first, minimizing_rows=choices,
                             increase=increase, lower=lower, shortfall=old.EDIT-lower)
        print(name, first, increase, float(lower), old.EDIT-lower)
    result = dict(routes=routes, overlap=splits, tests=records)
    Path('certificate.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
