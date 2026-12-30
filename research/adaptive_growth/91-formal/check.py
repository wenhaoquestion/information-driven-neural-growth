"""Exact d=3 noisy replay, using a row expansion independent of the release."""

from fractions import Fraction
from itertools import product
from math import comb


def row(i, j, b):
    values = bytearray()
    for u in [None, *range(8)]:
        active = i if u is None else j if i == u else 0
        for k in range(3):
            x = (active >> k) & 1
            values.extend((x, 1-x))
    for u, v, tag in product(range(8), range(8), range(16)):
        if (i, j) == (u, v):
            values.extend((b, b))
        else:
            x = (tag >> (j - int(j > v))) & 1 if i == u else 0
            values.extend((x, 1-x))
    return bytes(values)


def checks(address, masks):
    return tuple((address & mask).bit_count() % 2 for mask in masks)


def decode_counts(masks, repeats):
    """Counts of noisy outputs grouped by number of ones per repeated mask."""
    words = [checks(a, masks) for a in range(8)]
    distances = {sum(x != y for x, y in zip(a, b))*repeats
                 for a, b in product(words, repeat=2) if a != b}
    assert len(set(words)) == 8
    kernel = [[0]*8 for _ in words]
    ties = [0]*8
    for counts in product(range(repeats+1), repeat=len(masks)):
        multiplicity = 1
        for v in counts:
            multiplicity *= comb(repeats, v)
        mismatch = [sum(repeats-v if bit else v for bit, v in zip(word, counts))
                    for word in words]
        nearest = min(mismatch)
        a = mismatch.index(nearest)
        for true, errors in enumerate(mismatch):
            weight = multiplicity * 7**(repeats*len(masks)-errors)
            kernel[true][a] += weight
            if mismatch.count(nearest) > 1:
                ties[true] += weight
    length = repeats*len(masks)
    assert all(sum(counts) == 8**length for counts in kernel)
    return kernel, length, sorted(distances), ties


def majority_errors():
    # Direct enumeration of the final seven independent flips.
    bad = sum(7**(7-sum(bits)) for bits in product((0, 1), repeat=7) if sum(bits) >= 4)
    return bad


def replay(rows, masks, repeats):
    kernel, length, distances, ties = decode_counts(masks, repeats)
    bad = majority_errors()
    if repeats == 7:
        assert distances == [7, 14, 21] and max(ties) == 0
        for a in range(8):
            assert kernel[a][a] == (8**7-bad)**3
    else:
        assert distances == [12] and min(ties) > 0
        assert 7*Fraction(7, 16)**6 < Fraction(1, 8)
    fees = 2*length + 7
    assert fees == 49
    print(f"masks={masks} repeats={repeats} distance={distances} fees={length}+{length}+7")
    print(f"  address tie mass={Fraction(max(ties), 8**length)}")
    totals = [[], []]
    for (i, j, b), values in rows.items():
        # Scoring reads the original row only. Parities use the true address fields.
        delta = sum(values) - 1051
        assert delta == (2*b-1)*16
        addresses = [sum(values[6*g+2*k] << k for k in range(3)) for g in range(9)]
        assert addresses[0] == i
        errors = 0
        for u, outer_count in enumerate(kernel[addresses[0]]):
            active = addresses[1+u]
            assert active == (j if i == u else 0)
            assert checks(active, masks) == (checks(j, masks) if i == u else (0,)*len(masks))
            for v, inner_count in enumerate(kernel[active]):
                bit = values[54 + 32*(8*u+v)]
                assert bit == (b if (u, v) == (i, j) else 0)
                wrong_count = bad if bit == int(delta > 0) else 8**7-bad
                errors += outer_count*inner_count*wrong_count
        prob = Fraction(errors, 8**fees)
        if not b:
            assert prob == Fraction(bad, 8**7)
        totals[b].append(fees + abs(delta)*prob)
    for b in (0, 1):
        print(f"  b={b} min={min(totals[b])} max={max(totals[b])}")
    assert max(totals[1]) > max(totals[0]) > 8
    return max(totals[1])


def lower_example():
    # One possible clean block at d=8. Two bit reads and a probe at 128.
    # Exclude the latter target. Off-target tag 511 has no bit above position 8.
    n, target, budget = 256, 128, 4
    pool = range(target+1, n)
    assert n >= budget*(1+budget*7)
    truths = {j: (j & 1, (j >> 1) & 1, (511 >> (j-1)) & 1) for j in pool}
    assert all(z[2] == 0 for z in truths.values())
    for j in pool:
        # Even after any three last probes, at least one nearby target survives.
        assert sum((j ^ k).bit_count() == 1 for k in pool) > budget-1
    minimum = 1
    for y in product((0, 1), repeat=3):
        weights = [7**sum(a == b for a, b in zip(t, y)) for t in truths.values()]
        # Give the learner the three heaviest targets and perfect final answers.
        total = sum(weights)
        miss = total - sum(sorted(weights)[-3:])
        assert total <= (1+budget*7)*miss and n*miss >= budget*total
        minimum = min(minimum, Fraction(miss, total))
    print(f"d=8 conditional example all 8 replies, minimum uncovered mass={minimum}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    rows = {s: row(*s) for s in product(range(8), range(8), range(2))}
    assert len(set(rows.values())) == 128
    cols = set(map(bytes, zip(*rows.values())))
    assert len(cols) == 2102 and all(set(c) == {0, 1} for c in cols)
    print(f"d=3 rows={len(rows)} columns={len(cols)} T=1051 margin=16 fair guess=8")
    print(f"majority error={Fraction(majority_errors(), 8**7)}")
    plain = replay(rows, [1, 2, 4], 7)
    coded = replay(rows, list(range(1, 8)), 3)
    print(f"worst plain minus coded={plain-coded}")
    lower_example()
