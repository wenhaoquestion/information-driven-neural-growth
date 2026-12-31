"""Execute sealed maps on paid states. Independent of synthesis and projected losses."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import numpy as np

base = Path('prior/124-discovery')
spec = importlib.util.spec_from_file_location('released', base/'replay.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
# Reuse the pinned original prefix, sign histories and target-order scorer.
word, bit, sign = old.WORDS, old.bit, old.sign
apply, tabulate, charge = old.apply, old.tabulate, old.weighted
even, sites = old.EVEN, old.SITES
ABC = ('0', '10', '11')


def read(file):
    return json.loads(Path(file).read_text())


def check_seal():
    for f in (Path('seal.sha256'), base/'seal.sha256'):
        for line in f.read_text().splitlines():
            digest, name = line.split()
            assert sha256((f.parent/name).read_bytes()).hexdigest() == digest


def report(code, ref):
    return '?' if code == 2 else str(ref ^ code)


def middle(reg, relay):
    for book in relay.values():
        old.check_book(book['encode'].values())
    fresh = old.Z[2]
    first = []
    for i, r in enumerate(reg):
        # Operands are local registers and new signs only.
        first.append(np.where(fresh[i] == bit(r, 0), bit(r, 2) ^ bit(r, 3), 2))
    bits = sum(charge(c > 0) for c in first)
    losses, recovered = [None]*6, {}
    names = sorted(relay)
    for i in even:
        j, k = i+1, (i+2) % 6
        f, h = first[i], first[j]
        # Endpoints choose J's table separately from their own views.
        def select(key, offset):
            r, sent = divmod(key, 3)
            w = bit(r, offset+2)
            fields = (bit(r, offset), bit(r, offset+3), w, int(sent == 2), report(sent, w))
            return names.index(''.join(map(str, fields)))
        send = apply(3*reg[j]+h, lambda k: select(k, 1))
        recv = apply(3*reg[k]+h, lambda k: select(k, 2))
        assert np.array_equal(send, recv)

        def transmit(key):
            t, a = divmod(key, 6)
            return word.index(relay[names[t]]['encode'][ABC[a//2]+str(a % 2)])
        reply = apply(6*send+2*f+bit(reg[j], 2), transmit)
        bits += charge(reply >= 2)+charge(first[i-1] > 0)

        def predict(key):
            t, a = divmod(key, 24)
            e, u = divmod(a, 6)
            rec = relay[names[t]]
            x = rec['fresh'][word[u]]
            m = Q(rec['mean'][str(e//2)+word[u]])
            return x, (m+4*(sign(x)+sign(e % 2)))/224
        y = bit(reg[k], 1) ^ (h == 2)
        ids, vals = tabulate(24*recv+12*bit(reg[k], 3)+6*y+reply, predict)
        recovered[k] = np.array([x for x, _ in vals], np.int32)[ids]
        assert np.array_equal(recovered[k], fresh[i])
        losses[k] = old.original(2, k, ids, [p for _, p in vals])
        # The even relay forwards its first reception verbatim.
        g = first[i-1]
        x = bit(reg[j], 1) ^ (f == 2)
        z = bit(reg[j], 2) ^ (g == 2)
        v = bit(reg[j], 5) ^ (g == 1)
        y4 = 448*sign(x)+16*sign(z)+81*sign(v)*np.where(g == 2, 3, 4)
        ids, vals = tabulate(896+y4, lambda a: Q(a-896, 896))
        losses[j] = old.original(2, j, ids, vals)
    return first, recovered, losses, bits


def boundary(reg, first, recovered, tables):
    state = [None]*6
    for i in even:
        j = i+1
        def write(key, offset):
            r, a = divmod(key, 18)
            X, h = divmod(a, 9)
            f, g = divmod(h, 3)
            z = bit(r, offset+1) ^ (g == 2)
            u, v = bit(r, 3+offset), bit(r, 4+offset)
            key = report(f, u)+str(u)+report(g, v)+str(v)
            k, d = tables[str(X)]['label'][key]
            assert 0 <= k < 8 and d in (0, 1)
            return X+2*z+4*k+32*d*offset

        pair = 3*first[i]+first[i-1]
        x = bit(reg[j], 1) ^ (first[i] == 2)
        left = apply(18*reg[i]+9*old.Z[2][i]+pair, lambda k: write(k, 0))
        right = apply(18*reg[j]+9*x+pair, lambda k: write(k, 1))
        assert np.array_equal(left, right % 32)
        state[i], state[j] = left+32*recovered[i], right
    assert all(0 <= r.min() and r.max() < 64 for r in state)
    return state


def terminal(state, tables):
    for tab in tables.values():
        for b in tab['books']:
            old.check_book(b['first'].values())
            for book in b['second'].values():
                old.check_book(book.values())

    def book(r):
        return tables[str(bit(r, 0))]['books'][(r >> 2) & 7]

    def even_first(k):
        r, new = divmod(k, 2)
        return word.index(book(r)['first'][str(new)+str(bit(r, 5))])

    def even_second(k):
        r, a = divmod(k, 24)
        j, key = divmod(a, 4)
        return word.index(book(r)['second'][word[j]][f'{key:02b}'])

    def raw_second(k):
        r, a = divmod(k, 6)
        values = {int(s[1]) for s, w in book(r)['first'].items() if w == word[a]}
        assert len(values) == 1
        return values.pop()

    def predict(k):
        r, a = divmod(k, 36)
        f, g = divmod(a, 6)
        m = tables[str(bit(r, 0))]['means'][(r >> 2) & 7][bit(r, 5)]
        return (Q(m[word[f]][word[g]])+3*sign(bit(r, 1)))/224

    losses, bits = [None]*6, Q(0)
    for i in even:
        j, k = i+1, (i+2) % 6
        m, n = state[i], state[j]
        assert np.array_equal(m % 32, n % 32)
        sums = [Q(0), Q(0)]
        residual = defaultdict(Q)
        for d, p in [(0, Q(7, 8)), (1, Q(1, 8))]:
            new = bit(m, 0) ^ d
            f = apply(2*m+new, even_first)
            g = apply(24*m+4*f+2*new+bit(state[i-1], 1), even_second)
            bits += p*(charge(f >= 2)+charge(g >= 2))
            raw = apply(6*n+f, raw_second)
            assert np.array_equal(raw, bit(m, 5))
            # The second transmission from j has the same value for either d.
            if not d:
                h = bit(n, 1)
                code = 4*state[k]+2*h+raw
                def estimate(key):
                    u, ab = divmod(key, 4)
                    return Q(81*(sign(ab//2)+sign(ab % 2))
                             +3*(sign(bit(u, 1))+sign(bit(u, 5))), 224)
                ids, estimates = tabulate(code, estimate)
                losses[k], post = old.original(3, k, ids, estimates)
                assert all(y == mass*v for y, mass, v in post.values())
            code = 36*n+6*f+g
            ids, estimates = tabulate(code, predict)
            values, post = old.original(3, j, ids, estimates, d)
            for a in (0, 1):
                sums[a] += p*values[a]
            seen = np.flatnonzero(np.bincount(code))
            for idx, (y, mass, v) in post.items():
                residual[int(seen[idx//2]), idx % 2] += p*(y-mass*v)
        assert set(residual.values()) == {0}
        losses[j] = sums
    return losses, bits


def run(name, obj):
    original = read(base/'replay.json')[name]['joint']
    assert obj['relay'] == read(base/'programs.json')[name]['joint']['relay']
    assert obj['a'] == obj['b'] == 1
    reg, losses, prefix, digest = old.prefix(name == 'Early')
    assert digest == original['prefix_register_sha256']
    first, recovered, row, bits = middle(reg, obj['relay'])
    result = {}
    for mode, tables in obj['terminal'].items():
        state = boundary(reg, first, recovered, tables)
        last, n = terminal(state, tables)
        panel = losses+[row, last]
        words = [0, prefix, bits, n]
        total = sum((a+27*b)/28 for pairs in panel for a, b in pairs)
        cost = total+sum(words)/40+Q(3, 4)
        result[mode] = dict(panel=panel, seconds=words, loss=total, bill=cost,
                            boundary_sha256=sha256(b''.join(
                                r.astype('uint8').tobytes() for r in state)).hexdigest(),
                            reached=[len(np.unique(r)) for r in state])
        print(name, mode, cost, float(cost))
    return dict(prefix_register_sha256=digest, variants=result)


def main():
    check_seal()
    recorded = {name: run(name, obj) for name, obj in read('programs.json').items()}
    # Only after execution compare results with the design and prior bounds.
    for name, entry in recorded.items():
        ref = read(base/'replay.json')[name]['joint']
        for mode, row in entry['variants'].items():
            assert row['panel'][:3] == [[[Q(v) for v in pair] for pair in r]
                                         for r in ref['losses_by_time_site_order'][:3]]
            assert row['seconds'][:3] == list(map(Q, ref['bits'][:3]))
            plan = read('search.json')[name]['memory'][mode]
            assert (row['bill'], row['loss'], sum(row['seconds'])) == tuple(
                Q(plan[k]) for k in ('bill', 'loss', 'bits'))
        upper = entry['variants']['3']['bill']
        lower = Q(read(base/'bounds.json')[name]['lower'])
        joint = Q(ref['bill'])
        assert Q(5199, 784) < lower < upper < joint == entry['variants']['0']['bill']
        assert upper == min(row['bill'] for row in entry['variants'].values())
        entry.update(interval=[lower, upper], width=upper-lower, saving=joint-upper,
                     above_switch=upper-Q(5199, 784))
    Path('replay.json').write_text(json.dumps(recorded, default=str, sort_keys=True,
                                              indent=2)+'\n')


if __name__ == '__main__':
    main()
