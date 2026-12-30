"""Raw exact enumeration of the two-request diagnostic in PROTOCOL.md."""
from fractions import Fraction as F
from itertools import product


def events(source):
    for x, z, y in product((-1, 1), repeat=3):
        yield x, z, y, F(7 if y == (x, z)[source] else 1, 32)


def totals():
    mass = loss = buy = F(0)
    for w, prior in enumerate((F(9, 16), F(7, 16))):
        for x, _, y, p in events(w):
            # X match has likelihoods 7/8 and 1/2. Miss has 1/8 and 1/2.
            a, b = 9*(7 if x == y else 1), 7*4
            for u, v, t, r in events(w):
                m = prior*p*r
                mass += m
                buy += m*(x != y)
                fit = F(3, 4)*F(a*u+b*v, a+b)
                loss += m*((y-F(27, 64)*x)**2 + (t-fit)**2)
    assert mass == 1
    print("Squared error", loss)
    print("Policy P U rental bill")
    for name, orders, uses in (("D0", buy, buy), ("D1", buy, 0), ("Copy", 0, 0)):
        rent = 1-uses
        bill = loss+F(1, 16)+F(1, 2)*orders+(5*uses+9*rent)*F(1, 32)
        print(name, orders, uses, rent, bill)


if __name__ == "__main__":
    totals()
