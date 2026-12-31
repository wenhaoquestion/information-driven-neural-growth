"""Delete sends from the time-expanded graph and check the disclosures in the proof."""
from itertools import product
from functools import cache
from fractions import Fraction as Q

from bound import partitions, widths, even_lines, odd_lines

SITES = range(6)


def solve(mask):
    @cache
    def propagate(relay, deleted):
        state = [set() for _ in SITES]
        before, inputs, out = {}, {}, {}
        for t in range(4):
            fresh = [state[j] | {(j, t)} for j in SITES]
            for r in (1, 2):
                sends = []
                for i in SITES:
                    tag = i, t, r
                    before[tag] = fresh[(i+1) % 6]
                    raw = state[i] | first[i-1] if relay and r == 2 and t else fresh[i]
                    inputs[tag] = raw
                    sends.append(set() if tag in deleted else raw)
                if r == 1:
                    first = sends
                fresh = [s | sends[i-1] for i, s in enumerate(fresh)]
            for i in SITES:
                out[i, t] = fresh[i]
                state[i] = fresh[i] if mask >> i & 1 else set()
        return before, inputs, out

    # Inspect every mask. Other blocks follow by rotation.
    for t in range(1, 4):
        f, j, h, g = (0, t, 1), (1, t, 2), (5, t, 1), (0, t, 2)
        x, z, u, v = (0, t), (5, t), (4, t-1), (3, t-1)
        hidden = {x, z, u, v, (4, t), (3, t)}
        before, inputs, out = propagate(False, ())
        assert inputs[f] & hidden <= {x, u}
        assert inputs[h] & hidden <= {z, v, u}
        assert not before[f] & hidden and not before[j] & hidden
        assert before[h] & hidden <= {x, u} and before[g] & hidden <= {x, u}
        assert not propagate(False, (f,))[1][j] & hidden
        assert propagate(False, (h,))[1][g] & hidden <= {x, u}
        assert not propagate(False, (j,))[2][2, t] & hidden
        assert not propagate(False, (f, g))[2][1, t] & hidden
        assert (u in inputs[f]) == bool(mask & 1)
        assert (v in inputs[h]) == bool(mask & 32)
        if t < 3:
            # Fresh signs must pass these same second sends to the new origins.
            for send, fresh, old, midpoint in [(j, x, z, 2), (g, z, x, 1)]:
                next_send = midpoint, t+1, 1
                assert (fresh in inputs[next_send]) == bool(mask >> midpoint & 1)
                assert fresh not in propagate(False, (send,))[1][next_send]
                if send == j:
                    assert old not in inputs[send]
            # With relays the odd fresh sign cannot take an alternate route
            # to the even receiver three steps away, even with all registers.
            assert z not in propagate(True, (h,))[2][2, t+1]
            assert (5, t+1) not in out[2, t+1]
        assert x not in propagate(True, (f,))[2][1, t]
    propagate.cache_clear()


def books():
    # Independent Kraft check for all integer masses 1..4 on 1..4 cells.
    for n in range(1, 5):
        lengths = [d for d in product((1, 2), repeat=n) if sum(4 >> a for a in d) <= 4]
        for counts in product(range(1, 5), repeat=n):
            for variable in (False, True):
                options = [sum((a-1)*m for a, m in zip(d, counts))
                           for d in lengths if variable or min(d) == max(d)]
                assert min(options) == widths(tuple(range(n)), counts, variable)
    # Check partition generator against all functions on at most eight inputs.
    for n in range(1, 9):
        canonical = set()
        for word in product(range(4), repeat=n):
            names = list(dict.fromkeys(word))
            canonical.add(tuple(names.index(x) for x in word))
        assert len(canonical) == len(partitions(n)) and canonical == set(partitions(n))
    # Free capacity checks of the local tables.
    for x0, u0 in product((-1, 1), (-1, 0, 1)):
        assert min(r for _, r, _, _ in even_lines(x0, u0, True)) == 0
        assert min(r for r, _, _ in odd_lines(x0, x0, u0, False, False, True)) == 0
        blocked = min(r for r, _, _ in odd_lines(x0, x0, u0, True, True, True))
        assert blocked == Q(81**2, 224**2)*(1-Q(9, 16)*u0**2)


if __name__ == '__main__':
    for mask in range(64):
        solve(mask)
    books()
    print('All masks, dependency deletions, partitions and length checks passed.')
