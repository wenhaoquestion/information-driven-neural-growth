"""Independent packed-state replay of both releases and transfer accounting."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import numpy as np

from certify import read, S, DEN, EDIT

N = 1 << 18
INDEX = np.arange(N)
# Unconditional integer mass by sign history, with site-major order.
X = [[((INDEX >> (3*i+t)) & 1).astype(np.int16) for i in range(6)]
     for t in range(3)]
COUNT = sum((X[t][i] == X[t-1][i]).astype(np.int16)
            for i, t in product(range(6), (1, 2)))
BINS = [np.flatnonzero(COUNT == j) for j in range(13)]
BINARY, PRIORITY, RAW = ('0', '1'), ('0', '10', '11'), ('00', '01', '10', '11')


def mean(values):
    # Multiply after reduction to avoid an int64 overflow.
    return F(sum(int(values[b].sum(dtype=np.int64))*7**j for j, b in enumerate(BINS)),
             64*8**12)


def sign(bits):
    return 2*bits.astype(np.int64)-1


def pack(*bits):
    assert len(bits) <= 6
    assert all(b.min() >= 0 and b.max() <= 1 for b in bits)
    return sum(b.astype(np.int16) << j for j, b in enumerate(bits))


def bit(reg, k):
    return (reg >> k) & 1


def sent(book, labels):
    assert labels.min() >= 0 and labels.max() < len(book)
    return np.array([len(w)-1 for w in book])[labels]


def toggle(i, t):
    return INDEX ^ (1 << (3*(i % 6)+t))


def final_table():
    # Enumerate nominal conditional means in 1/400 units without fallbacks.
    enc = np.empty((2, 2, 3), dtype=np.int16)
    dec = np.empty((2, 2, 3), dtype=np.int64)
    for a, b in product(range(2), repeat=2):
        mass, val = [0]*3, [0]*3
        for x, y in product(range(2), repeat=2):
            w = 7**((x == a)+(y == b))
            mass[x+y] += w
            val[x+y] += w*(112*(2*x-1)+81*(2*y-1))
        order = sorted(range(3), key=lambda j: (j != mass.index(max(mass)), j))
        assert order[0] == a+b
        for k, j in enumerate(order):
            enc[a, b, j] = k
            q = F(400*val[j], mass[j])
            assert q.denominator == 1
            dec[a, b, k] = int(q)
    return enc, dec


def trace(name, bill, lower):
    # t=0 sends and updates. Register slots run from local to two hops back.
    state = [pack(X[0][i], X[0][i-1], X[0][i-2]) for i in range(6)]
    rate = [[F(0), F(0)] for _ in range(4)]
    risk = [[F(0), F(0)] for _ in range(4)]
    for t in (1, 2):
        words = []
        for j, r in enumerate(state):
            x, u = X[t][j], bit(r, 2)
            assert np.array_equal(u, X[t-1][j-2])
            raw = t == 1 and (name == 'Late' or j % 2)
            if raw:
                book, k = RAW, 2*x+u
            else:
                a, b = x ^ bit(r, 0), u ^ bit(r, 3)
                # Priority applied to the fresh A or the older B component.
                if j % 2:
                    a, b = b, a
                book, k = PRIORITY, np.array([0, 1, 2, 2])[2*a+b]
            words.append((book, k))
            rate[t][j % 2] += 2*mean(sent(book, k))  # same book and word at relay
            # Actual cells under fresh flips. Only odd origins at t=2
            # can lose their fresh sign. Both hops then lose it together.
            erased = k == k[toggle(j, t)]
            expected = (u != bit(r, 3)) if t == 2 and j % 2 else np.zeros(N, bool)
            assert np.array_equal(erased, expected)
            if j % 2 == 0:
                assert np.array_equal(k, k[toggle(j+1, t)])
            else:
                assert np.array_equal(k, k[toggle(j-3, t-1)])
        nxt = []
        for i, r in enumerate(state):
            fresh, older, lost = [], [], []
            delta = np.zeros(N, dtype=np.int64)
            for d in range(3):
                j = (i-d) % 6
                book, k = words[j]  # own word or received verbatim
                if book == RAW:
                    x, u, omit = k//2, k & 1, np.zeros(N, bool)
                else:
                    a, b, omit = k == 2, k == 1, k == 2
                    if j % 2:
                        a, b = b, a
                    x, u = bit(r, d) ^ a, bit(r, d+3) ^ b
                fresh.append(x)
                older.append(u)
                lost.append(omit)
                assert np.array_equal(x, np.where(omit & bool(j % 2), X[t-1][j], X[t][j]))
                assert np.array_equal(u, np.where(omit & bool(1-j % 2),
                                                  bit(r, d+3), X[t-1][j-2]))
                if not d:
                    continue
                if j % 2:
                    delta += 4*(np.where(omit, 3, 4)*sign(x)-4*sign(X[t][j]))
                if d == 2 or i % 2 == 0:
                    estimate = np.where(omit & bool(1-j % 2), 0 if t == 1 else 3, 4)
                    delta += 81*(estimate*sign(u)-4*sign(X[t-1][j-2]))
            risk[t][i % 2] += mean(delta**2)/(16*DEN)
            if t == 1:
                # Bit zero is the replacement sign in the sealed design.
                nxt.append(pack(*fresh, *older))
            else:
                odd = 1+i % 2
                nxt.append(pack(X[t][i], fresh[3-odd], fresh[odd],
                                lost[odd], older[odd]))
        state = nxt
        if t == 1:
            for i in range(6):
                for d in (1, 2):
                    assert np.array_equal(bit(state[i], 3+d), bit(state[i-d], 3))

    enc, dec = final_table()
    first = [bit(r, 1+i % 2) for i, r in enumerate(state)]
    for i, r in enumerate(state):
        # The first word cannot depend on a last-request fresh sign.
        # The even fresh route is intact. An omitted odd sign must stay lost.
        assert mean(sent(BINARY, first[i])) == 0
        erased = first[i] == first[i][toggle(i-2, 2)]
        assert mean(erased) == (F(1, 8) if i % 2 else 0)
        assert np.array_equal(erased, (bit(r, 3) == 1) & bool(i % 2))
        for d, e in product(range(2), repeat=2):
            # Each output needs only the two immediate fresh signs.
            prob = F(7**(2-d-e), 64)
            x, z = X[2][i-1] ^ d, X[2][i-2] ^ e
            prev = np.where(bit(r, 3), 225, 300)*sign(bit(r, 2))
            if i % 2 == 0:
                # Own first reception and the one relayed by its odd neighbor.
                delta = 4*(prev-400*sign(x)+300*sign(bit(r, 1))-400*sign(z))
                delta += 400*81*(sign(first[i-1])+sign(first[i-2])
                                 -sign(X[2][i-3])-sign(X[2][i-4]))
            else:
                sender = state[i-1]
                a, b = bit(sender, 0), bit(sender, 4)
                assert np.array_equal(a, bit(r, 1)) and np.array_equal(b, bit(r, 4))
                k = enc[a, b, x+first[i-2]]
                rate[3][1] += prob*mean(sent(PRIORITY, k))
                delta = dec[bit(r, 1), bit(r, 4), k]-400*(112*sign(x)+81*sign(X[2][i-4]))
                delta += 4*(prev-400*sign(z))
            risk[3][i % 2] += prob*mean(delta**2)/(400**2*DEN)

    assert list(map(F, bill['seconds_by_request'])) == list(map(sum, rate))
    assert list(map(F, bill['excess_by_request'])) == list(map(sum, risk))
    cost = F(6357, 1024)+sum(map(sum, risk))+sum(map(sum, rate))/40
    assert cost == F(bill['bill']) and cost > EDIT
    # Check all six aggregate inequalities with the full-mask prices.
    # t=2 odd origins erase a fresh sign on an older change. The Y branch
    # receives its credit, and the previous block pays for future Y loss.
    p = read()
    mid = [p[63, 2, i] for i in (0, 2, 4)]
    last = [p[63, 3, i] for i in (0, 2, 4)]
    credit = sum(F(r.same+r.diff, 16*S) for r in mid)
    route = sum(F(r.B, 8*S) for r in last)
    projected = F(7*81**2, 16*DEN)
    reserved = sum((r.c*projected-r.D)/(8*S) for r in last)
    mixed = sum(F(r.M, S) for r in last)
    shift = [(0, 0), (0, 0), (reserved-credit, credit+route), (mixed-reserved, -mixed-route)]
    # Reserve only the unavoidable component. Any excess reserved error
    # is put back into the later even bill as nonnegative slack.
    margins = []
    for t in (1, 2, 3):
        row = []
        for k in (0, 1):
            actual = risk[t][k]+rate[t][k]/40+shift[t][k]
            terms = [lower['intercepts']['63'][f'{t}{i}'][k] for i in (0, 2, 4)]
            row.append(actual-sum(F(sum(cuts), len(cuts)*S) for cuts in terms))
        assert min(row) >= 0
        margins.append(row)
    assert sum(map(sum, margins)) == cost-F(lower['storage'][63])
    return dict(seconds=rate, discrepancy=risk, slacks=margins, bill=cost)


def main():
    for book in (BINARY, RAW, PRIORITY):
        assert all(not a.startswith(b) for a in book for b in book if a != b)
    assert mean(np.ones(N, dtype=np.int16)) == 1
    prior = Path('prior')
    for line in Path('PROTOCOL.md').read_text().split('~~~text\n')[1].split('~~~')[0].splitlines():
        digest, path = line.split()
        assert sha256((prior/path).read_bytes()).hexdigest() == digest
    bills = json.loads((prior/'bills.json').read_text())
    lower = json.loads(Path('lower.json').read_text())
    results = {name: trace(name, bills[name], lower) for name in ('Early', 'Late')}
    old = min(map(F, json.loads((prior/'bound.json').read_text())['cap_two']['storage']))
    storage = list(map(F, lower['storage']))
    bottom = min(storage)
    upper = min(r['bill'] for r in results.values())
    assert bottom > old and min(storage[:-1]) > EDIT > bottom
    results['comparison'] = dict(previous=old, improvement=bottom-old, width=upper-bottom,
                                 switch=EDIT, proper_gap=min(storage[:-1])-EDIT,
                                 remaining=EDIT-bottom, lower=bottom, upper=upper)
    print(results['comparison'])
    Path('audit.json').write_text(json.dumps(results, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
