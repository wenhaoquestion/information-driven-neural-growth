"""Exact raw-triple check of the two-request diagnostic in PROTOCOL.md."""
from fractions import Fraction as F
from itertools import product


def triples(world):
    for x, z, y in product((-1, 1), repeat=3):
        yield x, z, y, (7 if (x, z)[world] == y else 1)


def loss(x, z, y, a, b):
    return (y-F(3*(a*x+b*z), 4*(a+b)))**2


def main():
    mass = buy = rents = installed = 0
    error = F(0)
    for i, j in product((0, 1), repeat=2):
        prior = (9, 7)[i]*(9, 7)[j]
        for (x, z, y, l), (v, _, t, r) in product(triples(i), triples(j)):
            order = x == z and v != t
            before = loss(x, z, y, 9, 7)+loss(v, 0, t, 9, 7)
            a, b = 9*(7 if x == y else 1), 7*(7 if z == y else 1)
            c, d = 9*(7 if v == t else 1), 7*4
            for (u, w, s, p), (g, h, f, q) in product(triples(i), triples(j)):
                weight = prior*l*r*p*q
                mass += weight
                buy += weight*order
                rents += weight*(1+order+(not order))
                installed += weight*order
                after = loss(u, w if order else 0, s, a, b)+loss(g, h, f, c, d)
                error += weight*(before+after)
    assert mass == 16**2*32**4
    bill = error/mass+F(2, 16)+F(16*buy+9*rents+5*installed, 32*mass)
    print("P, rentals, installed, error, bill")
    print(F(buy, mass), F(rents, mass), F(installed, mass), error/mass, bill)


if __name__ == "__main__":
    main()
