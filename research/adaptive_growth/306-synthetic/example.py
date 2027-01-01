"""Enumerate hidden directions and independent noise for the protocol example."""
from collections import Counter
from fractions import Fraction
from itertools import product


def probabilities():
    mass = Counter()
    for hidden, *noise in product((1, -1), repeat=5):
        word = "".join("+" if hidden == flip else "-" for flip in noise)
        weight = 7**noise.count(1)
        for i in range(5):
            mass[word[:i]] += weight
    assert mass[""] == 2*8**4
    for h in ("+", "++", "+-", "+++", "++-", "+-+", "+--"):
        yield h, Fraction(mass[h+"+"], mass[h])


if __name__ == "__main__":
    for prefix, p in probabilities():
        print(prefix, p)
