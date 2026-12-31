"""Execute the sealed local rules. Only the scorer sees either target order."""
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


def one(reg, modes, caps):
    def code(j, d):
        if modes[j] != 'L':
            return ABC
        return LONG if caps[(j+d) % 6] == 3 else RAW

    def send(j, d, ref, fresh, lag):
        book = code(j, d)
        check(book, caps[(j+d) % 6])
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
        scaled = (112 if i % 2 else 4)*sign(x)+4*sign(y)+81*loss[2]
        if i % 2 == 0:
            scaled += 81*loss[1]
        panel.append(score(1, i, scaled))
        after.append(pack(*now, *held))
    rates = [[fee(row[i-1], caps[i]) for i in sites] for row in (first, second)]
    return after, panel, rates


def two(reg, maps, caps):
    fresh = old.Z[2]
    first = [np.where(fresh[i] == bit(r, 0), bit(r, 2) ^ bit(r, 3), 2) for i, r in enumerate(reg)]
    check(ABC, 2)
    n = [old.weighted(f > 0) for f in first]
    rates = [[n[i-1] for i in sites], [n[i-2] for i in sites]]
    recovered, panel = {}, [None]*6
    for i in evens:
        j, k = i+1, (i+2) % 6
        f, h, g = first[i], first[j], first[i-1]
        tables = maps[str(i)]['relay']
        names = sorted(tables)
        for book in tables.values():
            check(book['encode'].values(), caps[k])

        def select(key, d):
            r, a = divmod(key, 3)
            fields = bit(r, d), bit(r, d+3), bit(r, d-1), bit(r, d+2), a
            return names.index(''.join(map(str, fields)))

        left = apply(3*reg[j]+h, lambda z: select(z, 1))
        right = apply(3*reg[k]+h, lambda z: select(z, 2))
        assert np.array_equal(left, right)

        def transmit(key):
            t, a = divmod(key, 6)
            return WORDS.index(tables[names[t]]['encode'][str(a//2)+str(a % 2)])

        reply = apply(6*left+2*f+bit(reg[j], 2), transmit)
        rates[1][k] = fee(reply, caps[k])

        def decode(key):
            t, a = divmod(key, 4*N)
            ell, y, word = a//(2*N), (a//N) % 2, WORDS[a % N]
            table = tables[names[t]]
            x = table['fresh'][word]
            m = Q(table['mean'][str(ell)+word])
            return x, (m+4*(sign(x)+sign(y)))/224

        y = bit(reg[k], 1) ^ (h == 2)
        ids, vals = tabulate(N*(4*right+2*bit(reg[k], 3)+y)+reply, decode)
        recovered[k] = np.array([x for x, _ in vals], np.int32)[ids]
        assert np.array_equal(recovered[k], fresh[i])
        panel[k] = old.original(2, k, ids, [v for _, v in vals])
        x = bit(reg[j], 1) ^ (f == 2)
        z = bit(reg[j], 2) ^ (g == 2)
        v = bit(reg[j], 5) ^ (g == 1)
        value = 448*sign(x)+16*sign(z)+81*sign(v)*np.where(g == 2, 3, 4)
        panel[j] = score(2, j, value, 896)
    return first, recovered, panel, rates


def boundary(reg, first, recovered, maps):
    after = [None]*6
    for i in evens:
        j = i+1
        tables = maps[str(i)]['terminal']

        def write(key, d):
            r, h = divmod(key, 18)
            x, f, g = h//9, (h//3) % 3, h % 3
            z = bit(r, d+1) ^ (g == 2)

            def pair(code, ref):
                return ('?' if code == 2 else str(code ^ ref))+str(ref)
            label = pair(f, bit(r, 3+d))+pair(g, bit(r, 4+d))
            k, private = tables[str(x)]['label'][label]
            assert 0 <= k < 8 and private in (0, 1)
            return x+2*z+4*k+32*d*private

        received = 3*first[i]+first[i-1]
        own = apply(18*reg[i]+9*old.Z[2][i]+received, lambda a: write(a, 0))
        x = bit(reg[j], 1) ^ (first[i] == 2)
        right = apply(18*reg[j]+9*x+received, lambda a: write(a, 1))
        after[i], after[j] = own+32*recovered[i], right
        assert np.array_equal(own, right % 32)
    return after


def three(reg, maps, caps):
    rates = [[Q(0)]*6 for _ in range(2)]
    panel = [None]*6
    for i in evens:
        j, k = i+1, (i+2) % 6
        m, n = reg[i], reg[j]
        tables = maps[str(i)]['terminal']
        for tab in tables.values():
            for rule in tab['books']:
                check(rule['first'].values(), caps[j])
                for g in rule['second'].values():
                    check(g.values(), caps[j])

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
            return (Q(cell[WORDS[t//N]][WORDS[t % N]])+3*sign(bit(r, 1)))/224

        assert np.array_equal(m % 32, n % 32)
        sums = [Q(0), Q(0)]
        for d, p in [(0, Q(7, 8)), (1, Q(1, 8))]:
            fresh = bit(m, 0) ^ d
            f = apply(2*m+fresh, send)
            g = apply(4*(m*N+f)+2*fresh+bit(reg[i-1], 1), reply)
            for t, word in enumerate((f, g)):
                rates[t][j] += p*fee(word, caps[j])
            raw = apply(n*N+f, relay)
            assert np.array_equal(raw, bit(m, 5))
            if not d:
                val = 81*(sign(bit(n, 1))+sign(raw))+3*(sign(bit(reg[k], 1))+sign(bit(reg[k], 5)))
                ids, predictions = tabulate(300+val, lambda a: Q(a-300, 224))
                panel[k], _ = old.original(3, k, ids, predictions)
            ids, predictions = tabulate(N*(N*n+f)+g, predict)
            losses, _ = old.original(3, j, ids, predictions, d)
            for r in (0, 1):
                sums[r] += p*losses[r]
        panel[j] = sums
    return panel, rates


def execute(plan):
    modes = ''.join(m+'L' for m in plan['modes'])
    caps = [2+(str(i) in plan['ports']) for i in sites]
    maps = plan['maps']
    initial = [pack(old.Z[0][i], old.Z[0][i-1], old.Z[0][i-2]) for i in sites]
    panel = [[score(0, i, (112 if i % 2 else 4)*sign(bit(r, 1))+4*sign(bit(r, 2)))
              for i, r in enumerate(initial)]]
    after, row, rate = one(initial, modes, caps)
    panel.append(row)
    first, recovered, row, middle = two(after, maps, caps)
    panel.append(row)
    last = boundary(after, first, recovered, maps)
    row, end = three(last, maps, caps)
    panel.append(row)
    extras = [[[Q(0)]*6 for _ in range(2)], rate, middle, end]
    bits = sum(v for t in extras for part in t for v in part)
    errors = [sum(cell[j] for t in panel for cell in t) for j in (0, 1)]
    cost = (errors[0]+27*errors[1])/28+bits/40+Q(3, 4)
    return dict(states=list(map(state, (initial, after, last))), panel=panel, extras=extras,
                errors=errors, bits=bits, bill=cost, minus_edit=cost-Q(5199, 784))


def main():
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    plans = json.loads(Path('plans.json').read_text())
    costs = {name: execute(p) for name, p in plans.items()}
    projected = json.loads(Path('search.json').read_text())['cases']
    for name, result in costs.items():
        mode = plans[name]['modes']
        print(name, mode, float(result['bill']), result['minus_edit'])
        assert [result['bill'], result['bits']] == list(map(Q, projected[name]['rows'][mode]))
    Path('replay.json').write_text(json.dumps(costs, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
