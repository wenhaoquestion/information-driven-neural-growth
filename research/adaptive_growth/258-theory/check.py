"""Independent checks of the finite arithmetic, service and stopping costs."""
from collections import defaultdict
import csv
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, sqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
L = (1-sqrt(10)/6)/.96
m = .96
w = (62443/6400-2*3321/400*L)/(25/128*18*m*(1-m*L))
assert .886 < w < .887
signs = (-1, 1)


def toy():
    # Charge every continued prefix its joint probability times the fee.
    def loss(word, adapt, cap):
        masses = [Q(3**word.count(i), 2*4**len(word)) for i in range(2)]
        if len(word) == cap:
            return min(masses)
        buy = sum(masses)/32+sum(loss(word+(i,), adapt, cap) for i in range(2))
        return min(buy, *masses) if adapt else buy
    fixed = [loss((), False, i) for i in range(4)]
    opt = loss((), True, 3)
    assert fixed == [Q(1, 2), Q(9, 32), Q(5, 16), Q(1, 4)] and opt == Q(59, 256)
    print("Three-reply bit example. Fixed 0 to 3:", *fixed, "adaptive:", opt)


def data(name):
    with (root/name).open() as f:
        return list(csv.reader(f))[1:]


def bill(y, fit, install):
    # Positive probe orientation. Sum 64 actual expected losses and all service fees.
    value = install*(.5+64/32)
    for a, x, z, flip in product(signs, repeat=4):
        pred = 3/8*((1+fit)*x+install*(1-fit)*z)
        label = (x if a == 1 else z)*flip
        value += (1+a*y)*(7 if flip == 1 else 1)*(pred-label)**2
    return value


def reprice():
    # Use posterior Bayes bills directly, instead of the tangent improvement formula.
    tables = defaultdict(lambda: [defaultdict(float), defaultdict(float)])
    for name, r, _, weight, a, b, i, j, f, mass, u in data("tests.csv"):
        t = float(Q(u)) if (a, b) == (i, j) else 1-float(Q(u))
        for sign in signs:
            tables[name, f, sign*int(i), sign*int(j)][int(r)][t] += float(Q(weight)*Q(mass)/2)

    for mode, flag, ceiling, fee in data("upper.csv"):
        total = 0.
        for (name, f, _, _), (left, right) in tables.items():
            if f != flag or not mode.startswith(name):
                continue

            def terminal(x, y):
                p = (1-L)*x+L*y
                if not p:
                    return 0., 0.
                mu = m*L*y/p
                return p, p*min(bill(mu, mu, b) for b in (0, 1))

            @cache
            def cell(k, j):
                return terminal(*(sum(p*t**j*(1-t)**(k-j) for t, p in row.items())
                                  for row in (left, right)))

            def adaptive(k=0, j=0):
                p, cost = cell(k, j)
                if k < int(mode[-1]):
                    cost = min(cost, .01*p+adaptive(k+1, j)+adaptive(k+1, j+1))
                return cost

            mass = cell(0, 0)[0]
            if mode == "batch":
                contracts = [.01*k*mass+sum(comb(k, j)*cell(k, j)[1] for j in range(k+1))
                             for k in range(76)]
                exact = sum(terminal(left.get(t, 0), right.get(t, 0))[1]
                            for t in left.keys() | right.keys())
                cost = min(*contracts, .76*mass+exact)
            else:
                cost = adaptive()
            total += cost
        saving = (bill(m*L, m*L, 1)-total/(21 if int(flag) else 107))*1e6
        assert int(ceiling)-1 < saving < int(ceiling) < int(fee)
        print(mode, "warning", flag, "gross millionths %.3f" % saving)

def replay(rows, t, cap):
    # Keep probability mass after each continuation. Check that cumulative
    # reach charges equal the expected count at the leaves.
    layer = {0: Q(1)}
    bought = length = both = single = Q(0)
    for k in range(cap+1):
        new = defaultdict(Q)
        for j, p in layer.items():
            c, b, a = rows.get((k, j), (1, 0, 0))
            both += p*b
            single += p*a
            length += k*p*(a+b)
            bought += p*c
            if c:
                new[j] += p*c*(1-t)
                new[j+1] += p*c*t
        layer = new
    assert not layer and length == bought and both+single == 1
    return float(both), float(bought)


def positive():
    # Legal fair populations. Delete eight negative units at r=0, else
    # eight positive. Deliver half to each product, symmetric orientations.
    for name, cap, base, shift, margin in [
        ("fixed", 16, .26357, .008478, .0001),
        ("policy", 21, 0., .063335, .00023),
    ]:
        tables = defaultdict(dict)
        for row in data(name+".csv"):
            s, k, j, c, b, a = map(int, row if cap == 16 else [-1]+row)
            tables[s][k, j] = tuple(Q(z, 10**6) for z in (c, b, a))
        if cap == 21:
            tables[1][0, 0] = (0, 0, 1)  # Stop immediately on positive products.
        outcomes = {}
        for s in signs:
            for u in map(Q, ("0", ".1", ".25", ".75", ".9", "1")):
                B, N = replay(tables[s], u, cap)
                if cap == 16:
                    print("fixed", s, float(u), "%.6f %.6f" % (B, N))
                outcomes[s, float(u)] = B, N
        for r in (0, .5, 1):
            tau = .001
            skip_one = (w+tau*(shift-(1-base)))/(1-tau)
            assert 0 <= skip_one <= 1

            def service(prob, adjust=0.):
                install = bill(m*r, m*(L-adjust), 1)
                one = bill(m*r, m*(L+adjust), 0)
                return prob*install+(1-prob)*one

            paid = .01
            for s in signs:
                intact = 16+9*r*s-8*(s == (1 if r else -1))
                for units, t in [(intact, .1), (4, .9)]:
                    prob, count = outcomes[s, t]
                    adjust = .03 if cap == 21 and s == -1 else 0.
                    paid += units*(.01*count+service(prob, adjust))/128
            paid += 96/128*service(base)
            saved = (service(1-w)-(1-tau)*service(1-skip_one))/tau-paid
            assert saved > margin-.684*r*(1-r)
            print(name, "r", r, "sample net per paid record %.8f" % saved)


if __name__ == "__main__":
    toy()
    reprice()
    positive()
