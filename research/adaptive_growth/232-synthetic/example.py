"""Enumerate the public diagnostic with eight equiprobable tickets per flip."""
from fractions import Fraction
from itertools import product


def example(votes):
    n = direction = next_positive = 0
    for d, i, j, k in product((1, -1), range(8), range(8), range(8)):
        a, b, c = (d if t else -d for t in (i, j, k))
        if (a, b) == votes:
            n += 1
            direction += d == 1
            next_positive += c == 1
    return Fraction(direction, n), Fraction(next_positive, n)


if __name__ == "__main__":
    for pair in [(1, 1), (1, -1), (-1, 1)]:
        p, q = example(pair)
        print(pair, p, q)
        expected = (Fraction(49, 50), Fraction(43, 50)) if pair == (1, 1) else (Fraction(1, 2),) * 2
        assert (p, q) == expected
