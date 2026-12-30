"""Enumerate the frozen two-request payment diagnostic in PROTOCOL.md."""
from fractions import Fraction as F
from itertools import product


def triples(world):
    for x, z, y in product((-1, 1), repeat=3):
        yield x, z, y, F(7 if (x, z)[world] == y else 1, 32)


def price(delay):
    mass = installs = uses = loss = F(0)
    for world, prior in enumerate((F(4, 5), F(1, 5))):
        for x, _, y, first in triples(world):
            install = x != y
            active = install and not delay
            for u, v, t, second in triples(world):
                weight = prior*first*second
                forecast = F(3, 8)*(u+v) if active else (F(3, 8) if install else F(21, 32))*u
                mass += weight
                installs += weight*install
                uses += weight*active
                loss += weight*((y-F(3, 5)*x)**2 + (t-forecast)**2)
    assert mass == 1 and installs == F(1, 5)
    assert uses == (0 if delay else installs)
    return loss + installs/2 + 5*uses/32


if __name__ == "__main__":
    immediate, delayed = price(0), price(1)
    assert (immediate, delayed) == (F(8771, 6400), F(8751, 6400))
    print("Installation 1/5, immediate", immediate, "delayed", delayed)
