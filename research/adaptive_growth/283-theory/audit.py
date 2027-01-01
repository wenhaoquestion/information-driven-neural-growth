"""Exact cross-check. No imports from the bound or law constructors.

Represent x + y sqrt(10) by two integers. Keep one denominator per stage.
"""
from collections import defaultdict
import csv
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import lcm
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
cap = 16
prior = ((-6, 25), (150, -25))  # denominator 144
N = 75000
loss_scale = 25*(8*N)**2
scale = 144*loss_scale
signs = (-1, 1)


def add(a, b):
    return a[0]+b[0], a[1]+b[1]


def subtract(a, b):
    return a[0]-b[0], a[1]-b[1]


def multiply(a, b):
    x, y = a
    u, v = b
    return x*u+10*y*v, x*v+y*u


def times(n, a):
    return n*a[0], n*a[1]


def positive(a):
    x, y = a
    if not y:
        return x > 0
    if y > 0:
        return x >= 0 or 10*y*y > x*x
    return x > 0 and x*x > 10*y*y


def smaller(a, b):
    return b if positive(subtract(a, b)) else a


def ceiling(a, denominator):
    # Integer binary search, including negative numbers.
    left, right = -1, 1
    while positive(subtract(a, (right*denominator, 0))):
        right *= 2
    while not positive(subtract(a, (left*denominator, 0))):
        left *= 2
    while right-left > 1:
        mid = (left+right)//2
        if positive(subtract(a, (mid*denominator, 0))):
            left = mid
        else:
            right = mid
    return right


@cache
def loss(r, shift, both):
    # Service source mean at this endpoint is 24*r/25.
    # Working mean is 1-sqrt(10)/6 + (24/25)*shift/1000.
    fit = (N+72*shift, -12500)
    cost = (both*5*loss_scale//2, 0)
    for source, x, z, flip in product(signs, repeat=4):
        label = flip*(x if source == 1 else z)
        pred = add((3*N*(x+both*z), 0), times(3*(x-both*z), fit))
        error = subtract(pred, (8*N*label, 0))
        prob = (25+24*r*source)*(7 if flip == 1 else 1)
        cost = add(cost, times(prob, multiply(error, error)))
    return cost


def parse(path):
    # The two orientations have identical atoms after reflection.
    atoms = defaultdict(lambda: defaultdict(Q))
    with path.open() as f:
        for row in list(csv.reader(f))[1:]:
            _, r, _, w, a, b, c, d, f, mass, u = row
            t = Q(u) if (a, b) == (c, d) else 1-Q(u)
            atoms[int(f), int(c)*int(d), int(r)][t] += Q(mass)*Q(w)
    for f, W in enumerate((107, 21)):
        assert atoms[f, 0, 0] == atoms[f, 0, 1]
        for r in range(2):
            assert sum(sum(atoms[f, s, r].values()) for s in (-1, 0, 1)) == W
    return atoms


def prefixes(atoms, f):
    # Construct masses of full words, then sum suffixes backward.
    dist = {}
    for s in (-1, 0, 1):
        for r in (0, 1):
            values = [sum(w*t**i*(1-t)**(cap-i) for t, w in atoms[f, s, r].items())
                      for i in range(cap+1)]
            for k in range(cap, -1, -1):
                dist[s, r, k] = values
                values = [x+y for x, y in zip(values, values[1:])]
    den = lcm(*(v.denominator for layer in dist.values() for v in layer))
    rows = {s: [[(int(den*a), int(den*b)) for a, b in zip(dist[s, 0, k], dist[s, 1, k])]
                for k in range(cap+1)] for s in (-1, 0, 1)}
    return rows, den


def optimal(table, single, dual):
    # Put ALL reply fees at the leaf. For each committed final length n,
    # recover the bill at every earlier prefix by summing over suffixes.
    best = [None]*(cap+1)
    for n in range(cap+1):
        fee = [(n*(loss_scale//100), 0)]*2
        one, both = [[multiply(prior[r], add(fee[r], costs[r])) for r in (0, 1)]
                     for costs in (single, dual)]
        layer = [smaller(add(times(x, one[0]), times(y, one[1])),
                         add(times(x, both[0]), times(y, both[1]))) for x, y in table[n]]
        for k in range(n, 0, -1):
            best[k] = layer if best[k] is None else [smaller(a, b) for a, b in zip(best[k], layer)]
            layer = [add(x, y) for x, y in zip(layer, layer[1:])]
        if not n:
            best[0] = layer
    # Only the first length remains. Sum its optimized bills over prefix orders.
    choices = []
    for layer in best:
        while len(layer) > 1:
            layer = [add(x, y) for x, y in zip(layer, layer[1:])]
        choices.append(layer[0])
    winner = 0
    for index in range(1, cap+1):
        if positive(subtract(choices[winner], choices[index])):
            winner = index
    return choices[winner], winner


def quote(rows, den, f, p, q):
    single = [loss(r, p, False) for r in range(2)]
    dual = [loss(r, -q, True) for r in range(2)]
    reference = [loss(r, 0, True) for r in range(2)]
    W = (107, 21)[f]
    def average(cost):
        return add(*(multiply(a, b) for a, b in zip(prior, cost)))
    assert average(reference) == average([loss(r, 0, False) for r in range(2)])
    base = times(den*W, average(reference))
    zero = times(rows[0][0][0][0], smaller(average(single), average(dual)))
    value = subtract(base, zero)
    first = []
    for sign in (-1, 1):
        cost, k = optimal(rows[sign], single, dual)
        value = subtract(value, cost)
        first.append(k)
    return value, W*scale*den, first

def audit(atoms, f):
    rows, den = prefixes(atoms, f)

    @cache
    def micro(p, q):
        value, scale0, _ = quote(rows, den, f, p, q)
        return times(10**6, value), scale0

    with (root/"boxes.csv").open() as file:
        boxes = [tuple(map(int, r[1:])) for r in list(csv.reader(file))[1:] if int(r[0]) == f]
    # Each unit column must be tiled by intervals exactly once.
    for column in range(512):
        last = 0
        for low, high in sorted((y, y+w) for x, y, w, _, _ in boxes if x <= column < x+w):
            assert low == last < high
            last = high
        assert last == 512
    largest, highest = 0, 0
    for x, y, w, corner, limit in boxes:
        assert 0 <= x < x+w <= 512 and 0 <= y < y+w <= 512
        upper = best = -10**12
        for p, q in product((x, x+w), (y, y+w)):
            a, b = micro(p, q)
            best = max(best, ceiling(a, b))
            # The chord correction in millionths is (9/2)*(24/25)^2*w^2.
            value = add(times(1250, a), (9*24**2*w*w*b, 0))
            upper = max(upper, ceiling(value, 1250*b))
        assert best <= corner and upper <= limit < 10000
        largest = max(largest, upper)
        highest = max(highest, best)
    print("Warning", f, "boxes", len(boxes), "corners", micro.cache_info().currsize,
          "highest corner ceiling", highest, "largest corrected ceiling", largest)


def toy():
    data = [(Q(i, 3), Q(w, 8)) for i, w in enumerate((1, 3, 3, 1))]
    for fee in (Q(0), Q(1, 20)):
        choices = []
        for mask in product(range(2), repeat=4):
            loss0 = 0
            means = []
            for label in range(2):
                group = [(v, w) for (v, w), a in zip(data, mask) if a == label]
                if group:
                    mean = sum(v*w for v, w in group)/sum(w for v, w in group)
                    means.append(mean)
                    loss0 += sum(w*(v-mean)**2 for v, w in group)
            if len(means) == 1:
                choices.append((loss0, means))
            elif means[0] < means[1]:
                choices.append((loss0+fee*sum(w for (_, w), a in zip(data, mask) if a), means))
            # Pooling at a common mean dominates crossed means under the order constraint.
        opt, means = min(choices)
        assert means == [Q(1, 4), Q(3, 4)] and opt == (Q(11, 240) if fee else Q(1, 48))
        print("Score example, fee", fee, "loss", opt, "estimates", *means)


if __name__ == "__main__":
    toy()
    atoms = parse(root/"tests.csv")
    for flag in (0, 1):
        audit(atoms, flag)
