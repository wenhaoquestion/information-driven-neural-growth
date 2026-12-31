"""Raw independent draws for the two-request diagnostic."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def draws(q):
    for x, z, y in product((-1, 1), repeat=3):
        for h, prior in enumerate((q, 1-q)):
            yield x, z, y, h, prior*F(7 if (x, z)[h] == y else 1, 32)


def risk(q, read):
    groups = defaultdict(lambda: [F(0), F(0)])
    for x, z, y, h, p in draws(q):
        pair = groups[x if "X" in read else 0, z if "Z" in read else 0]
        pair[0] += p
        pair[1] += p*y
    return sum(m-s*s/m for m, s in groups.values())


def main():
    masses = [[F(0), F(0)] for _ in range(2)]
    for x, z, y, h, p in draws(F(15, 31)):
        masses[int(x != y)][h] += p
    extra = F(1, 2)
    for event, pair in zip(("match", "miss"), masses):
        q = pair[0]/sum(pair)
        one = min(risk(q, s) for s in "XZ")
        both = risk(q, "XZ")+F(5, 32)
        print(event, "mass", sum(pair), "posterior", q, "two minus best single", both-one)
        extra += sum(pair)*min(0, both-one)
    print("order minus never", extra)
    assert extra == F(1, 2)


if __name__ == "__main__":
    main()
