"""Run the sealed rules on packed registers. Score each original order."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import importlib.util
import json
import numpy as np

spec = importlib.util.spec_from_file_location('history', 'prior/124-discovery/replay.py')
hist = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hist)
sign, bit, pack, z = hist.sign, hist.bit, hist.pack, hist.Z
R = range(6)
RAW, TWO, THREE, FOUR = ('0', '1'), ('00', '01', '10', '11'), ('0', '10', '11'), ('0', '10', '110', '111')


def cost(book, k, cap, event=None):
    for w in book:
        assert 0 < len(w) <= cap and not any(w != a and w.startswith(a) for a in book)
    if event is None:
        event = np.ones(len(k), dtype=bool)
    assert np.all(~event | ((0 <= k) & (k < len(book))))
    return sum((len(a)-1)*hist.weighted(event & (k == i)) for i, a in enumerate(book))


def score(t, site, numerator, scale=1, flip=None):
    offset = 400*scale
    ids, table = hist.tabulate(numerator+offset, lambda v: Q(v-offset, 224*scale))
    losses = hist.original(t, site, ids, table, flip)
    return losses[0] if t == 3 else losses


def check(r):
    assert all(0 <= min(a) and max(a) < 64 for a in r)
    return dict(counts=[len(np.unique(a)) for a in r],
                sha256=sha256(b''.join(a.astype('uint8').tobytes() for a in r)).hexdigest())


def middle(t, mode, r, a, b):
    wide = mode == 'wide'

    def book(i):
        if wide:
            return FOUR
        return TWO if t == 1 and mode[i % 2] == 'C' else THREE

    def send(i):
        x, y = z[t][i], bit(r[i], 2)
        dx, dy = x ^ bit(r[i], 0), y ^ bit(r[i], 3)
        if book(i) == TWO:
            return 2*x+y
        if wide:
            return 2*dx+dy
        return np.where(dx, 2, dy)

    first = [send(i) for i in R]
    # Forward each word unchanged. Charges indexed by the origin.
    bits = [cost(book(i), first[i], 2+wide) for i in R]
    after, panel = [], []
    for i in R:
        fresh, held, estimate = [], [], []
        for d in (0, 1, 2):
            j, w = i-d, first[i-d]
            prev, ref = bit(r[i], d), bit(r[i], d+3)
            if book(j) == TWO:
                x, y = w//2, w % 2
                e = 32*sign(y)
            elif wide:
                x, y = prev ^ (w//2), ref ^ (w % 2)
                e = 32*sign(y)
            else:
                x = prev ^ (w == 2)
                y = np.where(w == 2, prev if t == 1 else ref, ref ^ (w == 1))
                credit = 0 if t == 1 else 21 if mode[j % 2] == 'P' else 24
                e = sign(y)*np.where(w == 2, credit, 32)
            assert np.array_equal(x, z[t][j])
            assert np.array_equal(y, bit(r[j], 2) if book(j) != THREE else
                                  np.where(w == 2, bit(r[j], 0 if t == 1 else 3), bit(r[j], 2)))
            fresh.append(x)
            held.append(y)
            estimate.append(e)
        after.append(pack(*fresh, *held))
        n = 32*((112 if i % 2 else a)*sign(fresh[1])+a*sign(fresh[2]))
        panel.append(score(t, i, n+b*(estimate[2]+(0 if i % 2 else estimate[1])), 32))
    return after, panel, [bits, bits]


def ending(mode, r, a, b):
    wide = mode == 'wide'
    rates = [[Q(0)]*6 for _ in range(2)]
    panel = [None]*6
    # Raw first sends from odd origins, raw second sends from the same sites.
    h = [bit(s, 2) for s in r]
    for i in (0, 2, 4):
        j, k = i+1, (i+2) % 6
        x, u, v = bit(r[i], 0), bit(r[i], 3), bit(r[i], 4)
        prev, ref, other = bit(r[j], 1), bit(r[j], 4), bit(r[j], 5)
        for lhs, rhs in zip((x, u, v), (prev, ref, other)):
            assert np.array_equal(lhs, rhs)
        special = (x != v) & wide
        assert np.array_equal(special, (prev != other) & wide)
        U, V = bit(r[i], 2), h[i-1]
        risks = [Q(0), Q(0)]
        for flip, prob in enumerate((Q(7, 8), Q(1, 8))):
            X = x ^ flip
            f = np.where(special, U, np.where(U == u, flip, 2))
            fc = cost(RAW, f, 2, special)+cost(THREE, f, 2, ~special)
            relay = np.where(special, f, ref ^ (f == 2))
            assert np.array_equal(relay, U)
            single = ~special & (f != 2)
            joint = ~special & (f == 2)
            pair = 2*(X ^ x)+(V ^ v) if wide else 2*X+V
            g = np.where(special, np.where(X == V, 1+X, 0), np.where(single, V, pair))
            gc = cost(RAW, g, 2, single)+cost(THREE, g, 2, special)
            gc += cost(FOUR if wide else TWO, g, 2+wide, joint)
            rates[0][i] += prob*fc
            rates[1][i] += prob*gc
            dx = np.where(single, prev ^ f, (prev ^ (g//2)) if wide else g//2)
            dv = np.where(single, g, (other ^ (g % 2)) if wide else g % 2)
            assert np.all(special | ((dx == X) & (dv == V)))
            ordinary = 100*(112*sign(dx)+b*sign(dv))
            diag = np.where(g == 0, 96*(112-b)*sign(prev), 100*(112+b)*sign(g-1))
            n = np.where(special, diag, ordinary)+75*a*sign(bit(r[j], 2))
            for o, value in enumerate(score(3, j, n, 100, flip)):
                risks[o] += prob*value
            if not flip:
                # The relayed older bit is identical for both terminal flips.
                est = 4*b*(sign(relay)+sign(h[j]))+3*a*(sign(bit(r[k], 1))+sign(bit(r[k], 2)))
                panel[k] = score(3, k, est, 4)
        panel[j] = risks
    return panel, rates


def run(mode):
    wide = mode == 'wide'
    a, b, p = (4, 81, Q(27, 28)) if wide else (28, 63, Q(3, 4))
    r = [pack(z[0][i], z[0][i-1], z[0][i-2]) for i in R]
    states = [check(r)]
    panel = [[score(0, i, (112 if i % 2 else a)*sign(bit(s, 1))+a*sign(bit(s, 2)))
              for i, s in enumerate(r)]]
    fees = [[[0]*6, [0]*6]]
    for t in (1, 2):
        r, row, bits = middle(t, mode, r, a, b)
        panel.append(row)
        fees.append(bits)
        states.append(check(r))
    row, bits = ending(mode, r, a, b)
    panel.append(row)
    fees.append(bits)
    errors = [sum(cell[o] for row in panel for cell in row) for o in (0, 1)]
    count = sum(sum(r) for row in fees for r in row)
    bill = (1-p)*errors[0]+p*errors[1]+Q(3, 4)+count/40
    print(mode, count, bill, float(bill))
    return dict(bill=bill, count=count, errors=errors, charges=fees, losses=panel, states=states)


if __name__ == '__main__':
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    obj = {m: run(m) for m in ('CC', 'CP', 'PC', 'PP', 'wide')}
    Path('execution.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')
