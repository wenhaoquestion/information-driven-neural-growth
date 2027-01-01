"""Execute only local maps. Compare their 24 outputs to both actual target orders."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import numpy as np

for line in Path('seal.sha256').read_text().splitlines():
    digest, file = line.split()
    assert sha256(Path(file).read_bytes()).hexdigest() == digest
plan = json.loads(Path('plan.json').read_text())
assert (plan['mode'], plan['method']) == ('E', 'sum1')
sites = range(6)
orders = [(0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3)]
words = ['0', '1', '00', '01', '10', '11']
raw, pair, short = words[:2], words[2:], ['0', '10', '11']
B = (0, 1)


def s(b):
    return 2*b-1


def cat(*args):
    return ''.join(map(str, args))


def pack(*bits):
    assert len(bits) <= 6 and set(bits) <= set(B)
    return sum(b << i for i, b in enumerate(bits))


def unpack(n):
    assert 0 <= n < 64
    return [(n >> i) & 1 for i in sites]


def terminal(m):
    return plan['final'][str(m[0])], (m[2]+2*m[3]+4*m[4])


def common(m, h, odd):
    i = 1 if odd else 2
    return plan['relay'][cat(m[i], m[i-1], m[i+2], short.index(h))]


def send(t, odd, m, b):
    if not t:
        return str(b)
    if t <= 2:
        return '11' if m[0] != b else short[m[2] ^ (m[3] if t == 2 else 0)]
    if odd:
        return str(m[1])
    tab, k = terminal(m)
    return tab['books'][k]['f'][cat(b, m[5])]


def again(t, odd, m, b, r):
    own = send(t, odd, m, b)
    if not t or (not odd and t <= 2):
        return r
    if t == 1:
        return r if own != '11' else ('11' if r == '11' else pair[short.index(r)+m[2]])
    if t == 2:
        return common(m, own, True)['send'][cat(m[4], short.index(r), m[2])]
    tab, k = terminal(m)
    book = tab['books'][k]
    if odd:
        v, = {a[1] for a, w in book['f'].items() if w == r}
        return v
    return book['g'][own][cat(b, r)]


def act(t, odd, m, b, r, j):
    # Returns one estimate, one next register, and a diagnostic fresh pair.
    if t == 0:
        x, y = int(r), int(j)
        return F((16 if odd else 4)*s(x)+4*s(y), 32), pack(b, x, y), (x, y)
    if t == 3:
        if odd:
            tab, k = terminal(m)
            v = F(tab['values'][k][m[5]][r][j])+3*s(m[1])
        else:
            v = 9*(s(int(r))+s(int(j)))+3*(s(m[1])+s(m[5]))
        return F(v, 32), 0, None
    x = m[1] ^ (r == '11')
    y = m[2] ^ (j == '11')
    own = send(t, odd, m, b)
    if t == 1:
        l, a = int(own == '10'), int(r == '10')
        if odd or r != '11':
            q = int(j == '10')
            lag = (0 if odd else s(a))+(0 if j == '11' else s(q))
        else:
            q = int(j in ('01', '10'))
            lag = 0 if j == '11' else 2*pair.index(j)-2
        v = (16 if odd else 4)*s(x)+4*s(y)+9*lag
        return F(v, 32), pack(b, x, y, l, a, q), (x, y)
    if odd:
        q = s(m[5] ^ (j == '10')) if j != '11' else (F(3, 4) if m[5] else F(-7, 12))
        v = 16*s(x)+4*s(y)+9*q
        a, z, f, h = x, y, r, j
    else:
        table = common(m, r, False)
        y = m[2] ^ table['change'][j]
        v = 4*(s(x)+s(y))+F(table['mean'][cat(m[5], m[3], j)])
        a, z, f, h = b, x, own, r

    def tag(word, bit):
        return '?'+str(bit) if word == '11' else str(bit ^ (word == '10'))

    l = 3+int(odd)
    name = tag(f, m[l])+'/'+tag(h, m[l+1])
    k, d = plan['final'][str(a)]['labels'][name]
    assert k in range(8)
    state = pack(a, z, k & 1, (k >> 1) & 1, k >> 2, d if odd else y)
    return F(v, 32), state, (x, y)


def book(values):
    group = set(values)
    assert group and group <= set(words)
    assert all(not b.startswith(a) for a in group for b in group if a != b)


def certify():
    for t in plan['relay'].values():
        book(t['send'].values())
        for a, w in t['send'].items():
            assert t['change'][w] == int(a[1] == '2')
    for t in plan['final'].values():
        for b in t['books']:
            book(b['f'].values())
            for g in b['g'].values():
                book(g.values())


def lookup(idx, fun):
    used = np.flatnonzero(np.bincount(idx))
    ids = np.zeros(int(used[-1])+1, dtype=np.int32)
    ids[used] = np.arange(len(used))
    return ids[idx], [fun(int(k)) for k in used]


def drive(idx, fun):
    ids, rows = lookup(idx, fun)
    return np.asarray(rows, dtype=np.int32)[ids]


def history(t):
    # Each row has exact integer mass. Counts and totals below 2^53.
    h = np.arange(1 << (6*(t+1)), dtype=np.int32)
    signs = [[(h >> (6*d+i)) & 1 for i in sites] for d in range(t+1)]
    repeats = sum((a == b).astype(np.int32) for row, nxt in zip(signs, signs[1:]) for a, b in zip(row, nxt))
    return signs, 7**(np.zeros(len(h), dtype=np.int64)+repeats)


def charge(mass, w):
    return F(int(mass[w >= 2].sum()), int(mass.sum()))


def counts(idx, mass, n):
    assert int(mass.sum()) < 2**53
    return np.bincount(idx, weights=mass, minlength=n).astype(np.int64)


def evaluate(t, i, ids, rows, signs, mass, change):
    # For terminal odds condition on the observed predecessor flip only.
    # Merge equal full views before any refit. Own final flip is independent
    # as a flip event. Include the observed sign in the actual view.
    n = len(rows)
    hist = []
    for order in orders:
        j = order.index(i)
        a, b = order[j-1], order[j-2]
        c = counts(4*ids+2*signs[min(t, 2)][a]+signs[min(t, 2)][b], mass, 4*n)
        table = [[0]*3 for _ in rows]
        for l, total in enumerate(c):
            if not total:
                continue
            label, q = divmod(l, 4)
            pa = [(0, 1)] if t < 3 else ([(change, 1)] if i % 2 else [(0, 7), (1, 1)])
            pb = [(0, 1)] if t < 3 else [(0, 7), (1, 1)]
            if t == 3 and i % 2:
                assert a == i-1
            for (da, na), (db, nb) in product(pa, pb):
                table[label][((q//2) ^ da)+((q % 2) ^ db)] += int(total)*na*nb
        hist.append(table)
    return hist


def simulate():
    certify()
    frames, mass = history(2)
    assert int(mass.sum()) == 2**42
    reg = [np.zeros(len(mass), dtype=np.int32) for _ in sites]
    fees, losses, gains, states = [], [], [], []
    for t in range(4):
        next_reg, line, improvements = [], [], []
        fees.extend([[F(0)]*6 for _ in B])
        for i in sites:
            odd = i % 2
            pool = {}
            # The output view uses two predecessors. At three the odd
            # predecessor sends only from memory. The even predecessor's
            # fresh sign matters only for the odd output.
            for own_flip, flip in product(B if t == 3 else [0], B if t == 3 and odd else [0]):
                p = F(7 if flip == 0 else 1, 8) if t == 3 and odd else F(1)
                if t == 3:
                    p *= F(7 if not own_flip else 1, 8)

                def local(d):
                    b = frames[min(t, 2)][i-d]
                    return 2*reg[i-d]+(b ^ (own_flip if d == 0 else flip if d == 1 else 0))

                def initial(d):
                    return drive(local(d), lambda k: words.index(send(t, (i-d) % 2, unpack(k//2), k % 2)))

                r, g = initial(1), initial(2)
                j = drive(6*local(1)+g, lambda k: words.index(again(
                    t, not odd, unpack(k//12), (k//6) % 2, words[k % 6])))
                fees[2*t][i] += p*charge(mass, r)
                fees[2*t+1][i] += p*charge(mass, j)
                view = 36*local(0)+6*r+j
                ids, rows = lookup(view, lambda k: (k, *act(
                    t, odd, unpack(k//72), (k//36) % 2, words[(k//6) % 6], words[k % 6])))
                if t < 3:
                    next_reg.append(np.array([v[2] for v in rows], dtype=np.int32)[ids])
                    for d in (1, 2):
                        assert np.array_equal(np.array([v[3][d-1] for v in rows])[ids], frames[t][i-d])
                if t == 3 and not odd:
                    # g may depend on d=2 fresh, but the relayed lag cannot.
                    alt = drive(6*local(1)+drive(local(2) ^ 1, lambda k: words.index(
                        send(3, False, unpack(k//2), k % 2))), lambda k: words.index(
                            again(3, True, unpack(k//12), (k//6) % 2, words[k % 6])))
                    assert np.array_equal(alt, j)
                    assert np.array_equal(reg[i] % 32, reg[i+1] % 32)
                a, b = evaluate(t, i, ids, rows, frames, mass, flip)
                for k, (label, v, _, _) in enumerate(rows):
                    hist = pool.setdefault((label, v), [0]*6)
                    for z, n in enumerate(a[k]+b[k]):
                        hist[z] += n*p
            totals = [sum(sum(h[z:z+3]) for h in pool.values()) for z in (0, 3)]
            assert totals[0] == totals[1]
            err = [sum((s0-v)**2*h[z+s0+1] for (_, v), h in pool.items() for s0 in (-1, 0, 1))/totals[j]
                   for j, z in enumerate((0, 3))]
            gain = 0
            for (_, v), h in pool.items():
                m = [h[j]+3*h[j+3] for j in range(3)]
                gain += sum(m)*(v-(m[2]-m[0])/sum(m))**2
            line.append(err)
            improvements.append(gain/(4*totals[0]))
        reg = next_reg
        states.append([len(np.unique(r)) for r in reg])
        gains.append(improvements)
        losses.append(line)
    totals = [sum(e[z] for row in losses for e in row) for z in B]
    bits = sum(map(sum, fees))
    cost = F(3, 4)+bits/40
    bill = cost+(totals[0]+3*totals[1])/4
    result = dict(states=states, extras=fees, losses=losses, refit=gains, totals=totals,
                  bits=bits, hardware=F(3, 4), lease=0, moves=0, bill=bill)
    design = json.loads(Path('trials.json').read_text())['E-sum1']
    print('order errors', *map(float, totals), 'bits', bits, 'bill', float(bill),
          'refit', float(sum(map(sum, gains))))
    assert bill == F(design['bill']) and bits == F(design['bits'])
    Path('score.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    simulate()
