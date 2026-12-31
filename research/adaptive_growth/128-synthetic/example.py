"""Raw sign and flip enumeration for the simultaneous bit diagnostic."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def main():
    joint = [0]*4
    beliefs = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    for w, prior in enumerate((9, 7)):
        for x, z, u, v, flip, other in product((-1, 1), repeat=6):
            y, t = (x, z)[w]*flip, (u, v)[w]*other
            weight = prior*(7 if flip == 1 else 1)*(7 if other == 1 else 1)
            a, b = int(x != z and x == y), int(u == t)
            joint[2*a+b] += weight
            beliefs[0][x, z, y, b][w] += weight
            beliefs[1][u, t, a][w] += weight
    assert sum(joint) == 16*16*8*8
    print("00 01 10 11", *(F(m, sum(joint)) for m in joint))
    for side, table in zip("AB", beliefs):
        cases = {F(left, left+right) for key, (left, right) in table.items()
                 if key[0] == key[1] and key[-1] == int(side == "A")}
        value, = cases
        print(side, "posterior", value)


if __name__ == "__main__":
    main()
