"""Exact finite replay using full noisy-word enumeration and uniform ties."""

from fractions import Fraction
from itertools import product
from math import lcm


def word(x, masks):
    return sum(((x & m).bit_count() % 2) << k for k, m in enumerate(masks))


def confusion(h, masks):
    # Integer weights include a common factor for splitting all ties exactly.
    size, length = 1 << h, len(masks)
    assert all(0 < m < size for m in masks)
    codes = [word(x, masks) for x in range(size)]
    common = lcm(*range(1, size+1))
    counts = [[0]*size for _ in codes]
    ties = [0]*size
    for y in range(1 << length):
        distances = [(c ^ y).bit_count() for c in codes]
        best = min(distances)
        choices = [i for i, d in enumerate(distances) if d == best]
        for x, d in enumerate(distances):
            mass = common * 7**(length-d)
            if len(choices) > 1:
                ties[x] += mass
            for a in choices:
                counts[x][a] += mass // len(choices)
    denom = common * 8**length
    assert all(sum(row) == denom for row in counts)
    assert len(set(ties)) == 1
    assert all(counts[x][a] == counts[0][x ^ a] for x, a in product(range(size), repeat=2))
    return counts, denom, Fraction(ties[0], denom)


def majority(r):
    assert r % 2
    return Fraction(sum(7**(r-y.bit_count()) for y in range(1 << r)
                        if 2*y.bit_count() > r), 8**r)


def costs(d, fees, both, flip):
    penalty = 2 << d
    # The probe is zero on a wrong address even when the true bit is one.
    wrong_one = both*flip + (1-both)*(1-flip)
    return fees + penalty*flip, fees + penalty*wrong_one


def original(i, j, b):
    # d=4. Emit the original fields and all tags, without extra checks.
    row = bytearray()
    for value in [i, *(j if u == i else 0 for u in range(16))]:
        for pos in range(4):
            v = (value >> pos) & 1
            row.extend((v, 1-v))
    row.extend(bytes([0, 1]) * (i*16*32))
    for v in range(16):
        for tag in range(32):
            if v == j:
                row.extend((b, b))
            else:
                x = (tag >> (j-int(j > v))) & 1
                row.extend((x, 1-x))
    row.extend(bytes([0, 1]) * ((15-i)*16*32))
    return bytes(row)


def four():
    states = list(product(range(16), range(16), range(2)))
    rows = [original(*s) for s in states]
    assert len(set(rows)) == 512
    assert all(len(row) == 16520 and sum(row) - 8260 == (2*b-1)*32
               for row, (_, _, b) in zip(rows, states))
    pairs = [a for a in range(16) if a.bit_count() == 2]
    singles = [1, 2, 4, 8]
    designs = {
        "single": singles*3,
        "paired": (singles+[3, 12])*2,
        "overlap": singles+pairs+[3, 12],
        "even": pairs*2,
        "full": list(range(4, 16)),
    }
    flip = majority(9)
    group, denom, _ = confusion(2, [1, 1, 2, 2, 3, 3])
    g = Fraction(group[0][0], denom)
    assert g == Fraction(14749, 16384) and flip == Fraction(166583, 67108864)
    print(f"d=4 rows={len(rows)} score threshold=8260 guess=16 group={g} final_error={flip}")
    for name, masks in designs.items():
        width = max(m.bit_count() for m in masks)
        assert len(masks) == 12
        table, den, ties = confusion(4, masks)
        correct = Fraction(table[0][0], den)
        fees = 2*len(masks) + 9
        if name == "paired":
            assert correct == g*g
        if name == "even":
            assert correct <= Fraction(1, 2) and ties == 1
        predicted = costs(4, fees, correct**2, flip)
        for (i, j, b), row in zip(states, rows):
            # Read the selected block before noise, then use its exact
            # confusion row. Inactive blocks are noisy measurements of zero.
            fields = [sum(row[8*u+2*k] << k for k in range(4)) for u in range(17)]
            assert fields[0] == i
            bad = 0
            for u, a in enumerate(table[fields[0]]):
                active = fields[1+u]
                assert active == (j if i == u else 0)
                assert word(active, masks) == (word(j, masks) if i == u else 0)
                for v, c in enumerate(table[active]):
                    first = row[136 + 64*(16*u+v)]
                    assert first == (b if (u, v) == (i, j) else 0)
                    errors = flip.numerator if first == b else flip.denominator-flip.numerator
                    bad += a*c*errors
            actual = fees + Fraction(32*bad, den*den*flip.denominator)
            assert actual == predicted[b]
        assert predicted[1] >= predicted[0] > 16
        print(f"  {name} s={width} fees={fees} address={correct} ties={ties} "
              f"b0={predicted[0]} b1={predicted[1]}")


def eight():
    # Two four-bit tiles per address. Independent group decodes are exactly
    # uniform over the nearest words because the minimizing sets factor.
    flip = majority(17)
    print(f"d=8 guess=256 final_error={flip}")
    for name, h, masks in [("single", 1, [1]*6), ("paired", 2, [1, 2, 3]*4)]:
        table, den, ties = confusion(h, masks)
        g = Fraction(table[0][0], den)
        both = g**(16//h)
        fees = 16//h * len(masks) + 17
        assert fees == 113
        b0, b1 = costs(8, fees, both, flip)
        print(f"  {name} s={h} fees={fees} group={g} ties={ties} b0={b0} b1={b1}")


def check_counts():
    # Every 5-bit mask on the high half. Flip one low bit from each of
    # two disjoint pairs. Check the incidence and output distance bounds.
    for j, mask in product(range(16, 32), range(1, 32)):
        width = mask.bit_count()
        mass = 0
        for a, b in product([1, 2], [4, 8]):
            k = j ^ a ^ b
            changed = (mask & (j ^ k)).bit_count()
            assert int(word(j, [mask]) != word(k, [mask])) <= changed
            mass += changed
        assert mass <= 2*width
    for d in range(3, 257):
        m = (d-1)//10
        D = m*m
        assert D*(1 + D*7**(2*m)) <= 2**d
        for s in range(1, d+1):
            floor = max(1, d//4, (D+s-1)//s)
            groups = (d+s-1)//s
            upper = min(2**d, 8*d*groups+10*d+4*groups+3)
            assert floor <= upper
            assert d*d <= 400*s*floor and s*upper <= 30*d*d
    print("all 496 high-address/mask combinations and all widths d=3..256 passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    four()
    eight()
    check_counts()
