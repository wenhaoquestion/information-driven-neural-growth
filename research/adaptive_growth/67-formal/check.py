"""Expand the released protocol as binary columns and solve a two-stage relaxation."""

from fractions import Fraction
from itertools import product


def matrix(d, m):
    n = 1 << d
    assert d >= 3 and 1 <= m <= 4*n
    ids = range(n)
    states = list(product(ids, ids, (0, 1)))
    cols = []
    flip = bytes.maketrans(b"\x00\x01", b"\x01\x00")
    for u in [None, *ids]:
        for a in range(d):
            mask = 1 << a
            values = bytes(bool((i if u is None else j) & mask) and (u is None or i == u)
                           for i, j, _ in states)
            cols.extend((values, values.translate(flip)))

    for u, v in product(ids, repeat=2):
        start = 2*(n*u + v)
        others = [j for j in ids if j != v]
        for tag in range(m):
            values = bytearray(len(states))
            for k, j in enumerate(others[:d+2]):
                if tag & (1 << k):
                    p = 2*(n*u + j)
                    values[p:p+2] = b"\x01\x01"
            inverted = values.translate(flip)
            values[start:start+2] = inverted[start:start+2] = b"\x00\x01"
            cols.extend((bytes(values), bytes(inverted)))

    threshold = d + n*d + n*n*m
    assert len(cols) == len(set(cols)) == 2*threshold
    for q, col in enumerate(cols):
        assert set(col) == {0, 1}
        # Detect blocks and pairs directly from changes in the expanded column.
        varying = [i for i in ids if len(set(col[2*n*i:2*n*(i+1)])) > 1]
        assert len(varying) <= 1
        pairs = [p for p, (lo, hi) in enumerate(zip(col[::2], col[1::2])) if lo != hi]
        if q < 2*d*(n+1):
            assert not pairs
        else:
            target = (q - 2*d*(n+1)) // (2*m)
            assert pairs == [target] and varying == [target // n]
    rows = list(map(bytes, zip(*cols)))
    assert len(rows) == len(set(rows)) == 2*n*n
    delta = [sum(row) - threshold for row in rows]
    assert delta == [-m, m] * (n*n)
    return rows, delta, threshold


def regret(diff, edit):
    return max(0, -diff if edit else diff)


def pay(row, diff, d, m, scan):
    # Only the batch interface can read the row. The price is the whole set.
    n = 1 << d
    bought = set()
    sizes = []

    def ask(indices):
        qs = tuple(indices)
        assert len(qs) == len(set(qs)) and bought.isdisjoint(qs)
        bought.update(qs)
        sizes.append(len(qs))
        return tuple(row[q] for q in qs)

    def decode(bits):
        return sum(b << a for a, b in enumerate(bits))

    i = decode(ask(range(0, 2*d, 2)))
    base = 2*d*(n+1) + 2*m*n*i
    if scan:
        edit = any(ask(base + 2*m*j for j in range(n)))
        assert sizes == [d, n]
    else:
        j = decode(ask(2*d*(1+i) + 2*a for a in range(d)))
        edit, = ask([base + 2*m*j])
        assert sizes == [d, d, 1]
    return sum(sizes) + regret(diff, edit)


def relaxed(rows, delta, d, m):
    # After the first subset, reveal i and resolve the entire row if i was
    # covered. Otherwise optimize the last subset for this i, then reveal j.
    # An uncovered pair can still choose either action given its transcript.
    n = 1 << d
    masks = range(1 << n)
    last = []
    for i in range(n):
        reps = [2*d*(n+1) + 2*m*(i*n+j) for j in range(n)]
        values = []
        for chosen in masks:
            qs = [q for j, q in enumerate(reps) if chosen & (1 << j)]
            cells = {}
            for k in range(2*n*i, 2*n*(i+1)):
                j = (k // 2) % n
                answers = tuple(rows[k][q] for q in qs)
                cells.setdefault((j, answers), []).append(delta[k])
            terminal = sum(min(sum(regret(z, a) for z in cell) for a in (0, 1))
                           for cell in cells.values())
            values.append(2*n*len(qs) + terminal)
        last.append((min(values), values.count(min(values))))
    assert len(set(last)) == 1
    initial = []
    for chosen in masks:
        fees = len(rows)*chosen.bit_count()
        future = sum(best for i, (best, _) in enumerate(last) if not chosen & (1 << i))
        initial.append(fees + future)
    value = Fraction(min(initial), len(rows))
    print(f"  relaxed={value} best_first={initial.count(min(initial))}/{len(masks)} "
          f"best_last_per_block={last[0][1]}/{len(masks)}")
    return value


def check(d, m):
    n = 1 << d
    rows, delta, threshold = matrix(d, m)
    policies = []
    for scan in (True, False):
        bills = {pay(row, diff, d, m, scan) for row, diff in zip(rows, delta)}
        assert len(bills) == 1
        policies.append(bills.pop())
    guess = {Fraction(regret(z, False) + regret(z, True), 2) for z in delta}
    assert guess == {Fraction(m, 2)}
    assert policies == [d+n, 2*d+1]
    print(f"d={d} M={m} rows={len(rows)} columns={len(rows[0])} T={threshold} "
          f"sums={min(map(sum, rows))},{max(map(sum, rows))}")
    print(f"  guess={guess.pop()} scan={policies[0]} three={policies[1]}")
    if d == 3:
        value = relaxed(rows, delta, d, m)
        assert value == min(n, Fraction(m, 2))
    if m >= 2*n:
        assert 2*d+1 < n <= min(d+n, Fraction(m, 2))
        print(f"  two_lower={n} two_upper={min(d+n, Fraction(m, 2))} "
              f"ratio_lower={Fraction(n, 2*d+1)}")
    else:
        assert m <= 2
        print(f"  both_optimal={Fraction(m, 2)}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for depth in (3, 4):
        for multiple in (2, 4):
            check(depth, multiple << depth)
    for margin in (1, 2):
        check(3, margin)
