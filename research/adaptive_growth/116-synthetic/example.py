"""Exact two-request disclosure diagnostic, integrating raw sign triples."""
from fractions import Fraction as F
from itertools import product


def triples(world):
    for x, z, y in product((-1, 1), repeat=3):
        yield x, y, 7 if (x, z)[world] == y else 1


def predict(x, *events):
    a, b = 9, 7
    for first, outcome, _ in events:
        a *= 7 if first == outcome else 1
        b *= 4
    return F(3*a*x, 4*(a+b))


def main():
    mass = 0
    private = shared = F(0)
    for world, prior in enumerate((9, 7)):
        for left, right, (u, y, l), (v, z, r) in product(triples(world), repeat=4):
            w = prior*left[2]*right[2]*l*r
            mass += w
            start = sum((predict(x)-t)**2 for x, t, _ in (left, right))
            private += w*(start+(predict(u, left)-y)**2+(predict(v, right)-z)**2)
            shared += w*(start+(predict(u, left, right)-y)**2+(predict(v, left, right)-z)**2)
    assert mass == 16*32**4
    print("Private", private/mass, "disclosed", shared/mass, "fee", (private-shared)/mass)


if __name__ == "__main__":
    main()
