"""Adapt #188 local replay to per-send caps, complete reports and two log types."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import importlib.util
import json
import numpy as np

spec = importlib.util.spec_from_file_location('cells', 'prior/124-discovery/replay.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sign, bit, tabulate, apply, pack = old.sign, old.bit, old.tabulate, old.apply, old.pack
sites, evens = old.SITES, old.EVEN
WORDS = [''.join(v) for n in range(1, 4) for v in product('01', repeat=n)]
N = len(WORDS)
ABC = ('0', '10', '11')
RAW = ('00', '01', '10', '11')
LONG = ('0', '10', '110', '111')


def check(book, cap):
    assert book
    for a in set(book):
        assert a in WORDS and len(a) <= cap
        assert not any(b != a and b.startswith(a) for b in book)


def state(reg):
    assert len(reg) == 6 and all(0 <= r.min() and r.max() < 64 for r in reg)
    return dict(sha256=sha256(b''.join(r.astype('uint8').tobytes() for r in reg)).hexdigest(),
                reached=[len(np.unique(r)) for r in reg])


def fee(word, cap):
    lengths = np.array(list(map(len, WORDS)))[word]
    assert 1 <= lengths.min() and lengths.max() <= cap
    return sum(old.weighted(lengths >= k) for k in (2, 3))


def score(t, site, scaled, denominator=224):
    scale = 2*denominator
    ids, estimates = tabulate(scaled+scale, lambda k: Q(k-scale, denominator))
    return old.original(t, site, ids, estimates)


def one(reg, modes, caps, weak, lag_weight):
    def code(j, d):
        if modes[j] != 'L':
            return ABC
        return LONG if caps[d-1][(j+d) % 6] == 3 else RAW

    def send(j, d, ref, fresh, lag):
        book = code(j, d)
        check(book, caps[d-1][(j+d) % 6])
        if book == ABC:
            index = np.where(fresh == ref, lag, 2)
        else:
            index = 2*(fresh ^ ref if book == LONG else fresh)+lag
        return np.array([WORDS.index(w) for w in book])[index]

    def recover(j, d, ref, word):
        book = code(j, d)
        symbol = apply(word, lambda n: book.index(WORDS[n]))
        if book == ABC:
            return ref ^ (symbol == 2), symbol % 2
        return (symbol//2 ^ ref if book == LONG else symbol//2), symbol % 2

    first = [send(i, 1, bit(r, 0), old.Z[1][i], bit(r, 2)) for i, r in enumerate(reg)]
    second = []
    for i, r in enumerate(reg):
        ref = bit(r, 1)
        fresh, lag = recover(i-1, 1, ref, first[i-1])
        second.append(send(i-1, 2, ref, fresh, lag))

    after, panel = [], []
    for i, r in enumerate(reg):
        x, p = recover(i-1, 1, bit(r, 1), first[i-1])
        y, q = recover(i-2, 2, bit(r, 2), second[i-1])
        now = [old.Z[1][i], x, y]
        raw = [bit(r, 2), p, q]
        # Initial bit one step behind each origin, from the local triple
        # or the complete report of the intervening odd site.
        other = [bit(r, 1), bit(r, 2), p]
        held, loss = [], []
        for d in (0, 1, 2):
            m = modes[i-d]
            omit = (now[d] != bit(r, d)) & (m != 'L')
            held.append(np.where(omit, 1-other[d] if m == 'R' else 0, raw[d]))
            loss.append(np.where(omit, 0, sign(raw[d])))
            assert np.array_equal(now[d], old.Z[1][i-d])
            lag = old.Z[0][i-d-2]
            fallback = 1-old.Z[0][i-d-1] if m == 'R' else 0
            assert np.array_equal(held[d], np.where(omit, fallback, lag))
        scaled = (112 if i % 2 else weak)*sign(x)+weak*sign(y)+lag_weight*loss[2]
        if i % 2 == 0:
            scaled += lag_weight*loss[1]
        panel.append(score(1, i, scaled))
        after.append(pack(*now, *held))
    rates = [[fee(row[i-1], caps[q][i]) for i in sites] for q, row in enumerate((first, second))]
    return after, panel, rates


def two(reg, maps, caps, full, weak, lag_weight):
    fresh = old.Z[2]
    rates = [[None]*6 for _ in range(2)]

    def wire(i, hop, indices):
        k = (i+hop) % 6
        c = caps[hop-1][k]
        book = (LONG if c == 3 else RAW) if full[i] else ABC
        check(book, c)
        sent = np.array([WORDS.index(w) for w in book])[indices]
        rates[hop-1][k] = fee(sent, c)
        return apply(sent, lambda j: book.index(WORDS[j]))

    first, forwarded = [], {}
    for i, r in enumerate(reg):
        dx = fresh[i] ^ bit(r, 0)
        du = bit(r, 2) ^ bit(r, 3)
        f = wire(i, 1, 2*dx+du if full[i] else np.where(dx, 2, du))
        first.append(f)
        for hop in (1, 2) if i % 2 else (1,):
            if hop == 2:
                f = wire(i, 2, f)
                forwarded[(i+1) % 6] = f
            peer = reg[(i+hop) % 6]
            assert np.array_equal(bit(peer, hop) ^ (f//2), fresh[i])
            assert np.array_equal(bit(peer, hop+3), bit(r, 3))
    recovered, panel = {}, [None]*6
    for i in evens:
        j, k = i+1, (i+2) % 6
        f, h, g = first[i], first[j], forwarded[i]
        tables = maps[str(i)]['relay']
        names = sorted(tables)
        for book in tables.values():
            check(book['encode'].values(), caps[1][k])

        def select(key, d):
            r, a = divmod(key, 4)
            fields = bit(r, d), bit(r, d+3), bit(r, d-1), bit(r, d+2), a
            return names.index(''.join(map(str, fields)))

        left = apply(4*reg[j]+h, lambda z: select(z, 1))
        right = apply(4*reg[k]+h, lambda z: select(z, 2))
        assert np.array_equal(left, right)

        def transmit(key):
            t, a = divmod(key, 8)
            return WORDS.index(tables[names[t]]['encode'][str(a//2)+str(a % 2)])

        reply = apply(8*left+2*f+bit(reg[j], 2), transmit)
        rates[1][k] = fee(reply, caps[1][k])

        def decode(key):
            t, a = divmod(key, 4*N)
            ell, y, word = a//(2*N), (a//N) % 2, WORDS[a % N]
            table = tables[names[t]]
            x = table['fresh'][word]
            m = Q(table['mean'][str(ell)+word])
            return x, (m+weak*(sign(x)+sign(y)))/224

        y = bit(reg[k], 1) ^ (h >= 2)
        ids, vals = tabulate(N*(4*right+2*bit(reg[k], 3)+y)+reply, decode)
        recovered[k] = np.array([x for x, _ in vals], np.int32)[ids]
        assert np.array_equal(recovered[k], fresh[i])
        panel[k] = old.original(2, k, ids, [v for _, v in vals])
        x = bit(reg[j], 1) ^ (f >= 2)
        z = bit(reg[j], 2) ^ (g >= 2)
        v = bit(reg[j], 5) ^ (g % 2)
        value = 448*sign(x)+4*weak*sign(z)+lag_weight*sign(v)*np.where((g == 2) & (not full[i-1]), 3, 4)
        panel[j] = score(2, j, value, 896)
    return first, recovered, panel, rates


def boundary(reg, first, recovered, maps, full):
    after = [None]*6
    for i in evens:
        j = i+1
        tables = maps[str(i)]['terminal']

        def write(key, d):
            r, h = divmod(key, 32)
            x, f, g = h//16, (h//4) % 4, h % 4
            z = bit(r, d+1) ^ (g >= 2)

            def pair(code, ref, origin):
                return ('?' if code == 2 and not full[origin] else str((code % 2) ^ ref))+str(ref)
            label = pair(f, bit(r, 3+d), i)+pair(g, bit(r, 4+d), i-1)
            k, private = tables[str(x)]['label'][label]
            assert 0 <= k < 8 and private in (0, 1)
            return x+2*z+4*k+32*d*private

        received = 4*first[i]+first[i-1]
        own = apply(32*reg[i]+16*old.Z[2][i]+received, lambda a: write(a, 0))
        x = bit(reg[j], 1) ^ (first[i] >= 2)
        right = apply(32*reg[j]+16*x+received, lambda a: write(a, 1))
        after[i], after[j] = own+32*recovered[i], right
        assert np.array_equal(own, right % 32)
    return after


def three(reg, maps, caps, weak, lag_weight):
    rates = [[Q(0)]*6 for _ in range(2)]
    panel = [None]*6
    for i in evens:
        j, k = i+1, (i+2) % 6
        m, n = reg[i], reg[j]
        tables = maps[str(i)]['terminal']
        for tab in tables.values():
            for rule in tab['books']:
                check(rule['first'].values(), caps[0][j])
                for g in rule['second'].values():
                    check(g.values(), caps[1][j])

        def book(r):
            return tables[str(bit(r, 0))]['books'][(r >> 2) & 7]

        def send(a):
            r, b = divmod(a, 2)
            return WORDS.index(book(r)['first'][str(b)+str(bit(r, 5))])

        def relay(a):
            r, t = divmod(a, N)
            lag, = {int(x[1]) for x, v in book(r)['first'].items() if v == WORDS[t]}
            return lag

        def reply(a):
            r, t = divmod(a, 4*N)
            fw, code = WORDS[t//4], format(t % 4, '02b')
            return WORDS.index(book(r)['second'][fw][code])

        def predict(a):
            r, t = divmod(a, N*N)
            cell = tables[str(bit(r, 0))]['means'][(r >> 2) & 7][bit(r, 5)]
            return (Q(cell[WORDS[t//N]][WORDS[t % N]])+(3*weak//4)*sign(bit(r, 1)))/224

        assert np.array_equal(m % 32, n % 32)
        sums = [Q(0), Q(0)]
        for d, p in [(0, Q(7, 8)), (1, Q(1, 8))]:
            fresh = bit(m, 0) ^ d
            f = apply(2*m+fresh, send)
            g = apply(4*(m*N+f)+2*fresh+bit(reg[i-1], 1), reply)
            for t, word in enumerate((f, g)):
                rates[t][j] += p*fee(word, caps[t][j])
            raw = apply(n*N+f, relay)
            assert np.array_equal(raw, bit(m, 5))
            if not d:
                val = lag_weight*(sign(bit(n, 1))+sign(raw))+(3*weak//4)*(sign(bit(reg[k], 1))+sign(bit(reg[k], 5)))
                ids, predictions = tabulate(300+val, lambda a: Q(a-300, 224))
                panel[k], _ = old.original(3, k, ids, predictions)
            ids, predictions = tabulate(N*(N*n+f)+g, predict)
            losses, _ = old.original(3, j, ids, predictions, d)
            for r in (0, 1):
                sums[r] += p*losses[r]
        panel[j] = sums
    return panel, rates


def run(plan, count):
    weak, lag = (28, 63) if count == '2' else (4, 81)
    seq = plan['eight']
    assert len(seq) == 8 and seq[:2] == seq[2]*2
    assert seq == '-'*8 or set(seq) <= set('012345')
    changes = sum(x != y for x, y in zip(seq, seq[1:]))
    caps = [[2+int(str(i) == k) for i in sites] for k in seq]
    modes = ''.join(m+'L' for m in plan['opening'])
    full = [bool(plan['complete'] >> i & 1) for i in sites]
    maps = plan['maps']
    r = [pack(old.Z[0][i], old.Z[0][i-1], old.Z[0][i-2]) for i in sites]
    panel = [[score(0, i, (112 if i % 2 else weak)*sign(bit(s, 1))+weak*sign(bit(s, 2)))
              for i, s in enumerate(r)]]
    after, row, rate = one(r, modes, caps[2:4], weak, lag)
    panel.append(row)
    first, recovered, row, middle = two(after, maps, caps[4:6], full, weak, lag)
    panel.append(row)
    last = boundary(after, first, recovered, maps, full)
    row, end = three(last, maps, caps[6:8], weak, lag)
    panel.append(row)
    fees = [[Q(0)]*6 for _ in range(2)]+rate+middle+end
    bits = sum(v for row in fees for v in row)
    errors = [sum(cell[j] for t in panel for cell in t) for j in (0, 1)]
    odds = 3 if count == '2' else 27
    bill = (errors[0]+odds*errors[1])/(1+odds)+Q(3, 4)+bits/40
    return dict(states=list(map(state, (r, after, last))), fees=fees, losses=panel,
                errors=errors, extras=bits, bill=bill, moves=changes)


def main():
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    data = json.loads(Path('policies.json').read_text())
    ledger = json.loads(Path('search.json').read_text())
    out = {}
    for n, plans in data.items():
        out[n] = {}
        for seq, plan in plans.items():
            item = run(plan, n)
            print(n, seq, item['moves'], item['extras'], float(item['bill']), flush=True)
            out[n][seq] = item
        for name, winner in ledger[n]['winners'].items():
            result = out[n][winner['six']]
            assert result['extras'] == Q(winner['extras'])
            assert result['bill'] == Q(winner['bill'])
            if name.isnumeric():
                assert result['moves'] == int(name)
    Path('replay.json').write_text(json.dumps(out, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
