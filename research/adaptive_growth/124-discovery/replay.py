"""Independent execution of the sealed tables. Score the original two cycles."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import numpy as np

SITES = range(6)
EVEN = (0, 2, 4)
ODD = (1, 3, 5)
ORDERS = [(0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3)]
# All 2^18 histories through t=2. Use bit-plane labels, not design probabilities.
N = 1 << 18
Z = [[((np.arange(N) >> (6*t+i)) & 1).astype(np.int32) for i in SITES]
     for t in range(3)]
REPEATS = sum((Z[t][j] == Z[t-1][j]).astype(np.int32) for t in (1, 2) for j in SITES)
MASS = np.array([7**i for i in range(13)], dtype=np.int64)[REPEATS]
TOTAL = int(MASS.sum())
assert TOTAL == 64*8**12
WORDS = ('0', '1', '00', '01', '10', '11')
PRIORITY = ('0', '10', '11')


def sign(b):
    return 2*b-1


def pack(*bits):
    assert len(bits) <= 6 and all(b.min() >= 0 and b.max() <= 1 for b in bits)
    return sum(b.astype(np.int32) << j for j, b in enumerate(bits))


def bit(r, j):
    return (r >> j) & 1


def tabulate(index, fn):
    # Each local function sees only a single packed input, never a history.
    seen = np.flatnonzero(np.bincount(index))
    ids = np.zeros(int(seen.max())+1, np.int32)
    ids[seen] = np.arange(len(seen))
    return ids[index], [fn(int(k)) for k in seen]


def apply(index, fn):
    ids, rows = tabulate(index, fn)
    return np.asarray(rows, dtype=np.int32)[ids]


def check_book(values):
    words = set(values)
    assert words and words <= set(WORDS)
    assert not any(x != y and x.startswith(y) for x in words for y in words)


def original(t, i, ids, predictions, fx=None):
    # Return loss by target order. At t=3 the only final sign a prediction
    # can use besides its local sign is the immediate even predecessor at B.
    # Enumerate that sign by flip, and the others by their exact transition.
    last = t == 3
    source = Z[min(t, 2)]
    if last:
        # Split every terminal view further by the site's own sign at t=2.
        # Its t=3 flip is independent, so these finer means suffice.
        ids = 2*ids+source[i]
        predictions = [p for p in predictions for _ in range(2)]
    n = len(predictions)
    hits = np.bincount(ids, minlength=n)
    conditional = [Q(0)]*n
    losses = []
    for order, posterior in zip(ORDERS, (Q(1, 28), Q(27, 28))):
        j = order.index(i)
        a, b = order[j-1], order[j-2]
        if fx is not None:
            assert a == i-1 and i in ODD
        keys = 4*ids+2*source[a]+source[b]
        # Exact integer additions even in binary64 since total mass is 2^42.
        counts = np.bincount(keys, weights=MASS, minlength=4*n).astype(np.int64)
        assert sum(map(int, counts)) == TOTAL
        masses = [0]*n
        law = [(0, 1)] if not last else [(0, 7), (1, 1)]
        first = law if fx is None else [(fx, 1)]
        scale = sum(v for _, v in first)*sum(v for _, v in law)
        residual = Q(0)
        for label, pred in enumerate(predictions):
            by_target = [0]*3
            for k in range(4):
                m = int(counts[4*label+k])
                for (d, p), (e, q) in product(first, law):
                    target = ((k//2) ^ d)+((k % 2) ^ e)-1
                    by_target[target+1] += m*p*q
            masses[label] = sum(by_target)
            if masses[label]:
                conditional[label] += posterior*Q(by_target[2]-by_target[0], masses[label])
                residual += sum(m*(pred-y)**2 for m, y in zip(by_target, (-1, 0, 1)))
        assert sum(masses) == TOTAL*scale
        losses.append(residual/(TOTAL*scale))
    if last:
        # The revealed even flip is determined by the shared X and sign
        # only if f reveals it. Return numerator data for combining both flips.
        view = {k: (Q(m, scale)*conditional[k], Q(m, scale), predictions[k])
                for k, m in enumerate(masses) if hits[k]}
        return losses, view
    return losses


def weighted(indicator):
    return Q(int(MASS[indicator].sum()), TOTAL)


def pair(r, fresh, raw):
    a, b = bit(r, 2), bit(r, 3)
    if raw:
        return 2*fresh+a
    return np.where(bit(r, 0) == fresh, a ^ b, 2)


def decode(r, d, word, raw=False):
    if raw:
        return word//2, word % 2
    return bit(r, d) ^ (word == 2), bit(r, d+3) ^ (word == 1)


def prefix(early):
    # t=0,1. The first two rounds are plain then each first word is relayed.
    state = [pack(Z[0][i], Z[0][i-1], Z[0][i-2]) for i in SITES]
    losses = [[], []]
    for i, r in enumerate(state):
        ids, preds = tabulate(r, lambda k: Q((112 if i % 2 else 4)*sign(bit(k, 1))
                                             +4*sign(bit(k, 2)), 224))
        losses[0].append(original(0, i, ids, preds))
    raw = [bool(i % 2 or not early) for i in SITES]
    sent = [pair(state[i], Z[1][i], raw[i]) for i in SITES]
    charged = 2*sum(1 if raw[i] else weighted(sent[i] != 0) for i in SITES)
    after = []
    for i, r in enumerate(state):
        now, prev = [], []
        for d in range(3):
            k = (i-d) % 6
            x, u = decode(r, d, sent[k], raw[k])
            assert np.array_equal(x, Z[1][k])
            missing = early and k % 2 == 0
            expected = Z[0][k-2]*(Z[1][k] == Z[0][k]) if missing else Z[0][k-2]
            assert np.array_equal(u, expected)
            now.append(x)
            prev.append(u)
        v = (112 if i % 2 else 4)*sign(now[1])+4*sign(now[2])+81*sign(prev[2])
        if i % 2 == 0:
            v += 81*sign(prev[1])
            if early:
                v -= 81*sign(prev[2])*(sent[i-2] == 2)
        ids, preds = tabulate(v+300, lambda k: Q(k-300, 224))
        losses[1].append(original(1, i, ids, preds))
        after.append(pack(*now, *prev))
    digest = sha256(b''.join(r.astype('uint8').tobytes() for r in after)).hexdigest()
    return after, losses, charged, digest


def shared(r, d, word):
    # d=1 at the sender, d=2 at the receiver. Recover the same book index.
    x, ref, w = bit(r, d), bit(r, 3+d), bit(r, 2+d)
    return f'{x}{ref}{w}{int(word == 2)}'+('?' if word == 2 else str(w ^ (word == 1)))


def middle(state, prog):
    sent = [pair(r, Z[2][j], False) for j, r in enumerate(state)]
    seconds = sum(weighted(word != 0) for word in sent)
    results, nxt = [None]*6, [None]*6
    for i in EVEN:
        k = (i+2) % 6
        a, b, c = state[i], state[i+1], state[k]
        f, h = sent[i], sent[i+1]
        relay = prog['relay']

        def send(key):
            r, rem = divmod(key, 9)
            hw, fw = divmod(rem, 3)
            book = relay[shared(r, 1, hw)]
            return WORDS.index(book['encode'][PRIORITY[fw]+str(bit(r, 2))])

        j = apply(b*9+h*3+f, send)
        seconds += weighted(j >= 2) + weighted(sent[i-1] != 0)
        # Same branch and input labels at the two ends of the J wire.
        left = apply(b*3+h, lambda k: list(relay).index(shared(k//3, 1, k % 3)))
        right = apply(c*3+h, lambda k: list(relay).index(shared(k//3, 2, k % 3)))
        assert np.array_equal(left, right)

        def receive(key):
            r, rem = divmod(key, 18)
            hw, jw = divmod(rem, 6)
            table = relay[shared(r, 2, hw)]
            X = table['fresh'][WORDS[jw]]
            Y = bit(r, 1) ^ (hw == 2)
            m = Q(table['mean'][str(bit(r, 3))+WORDS[jw]])
            return X, (4*(sign(X)+sign(Y))+m)/224

        ids, rows = tabulate(c*18+h*6+j, receive)
        recovered = np.array([v for v, _ in rows], np.int32)[ids]
        assert np.array_equal(recovered, Z[2][i])
        results[k] = original(2, k, ids, [m for _, m in rows])
        # g at i repeats the first word from i-1. The odd receiver has
        # both references from t=1, including the actual replacement bit.
        g = sent[i-1]
        x, _ = decode(b, 1, f)
        z, v = decode(b, 2, g)
        assert np.array_equal(x, Z[2][i]) and np.array_equal(z, Z[2][i-1])
        scaled = 448*sign(x)+16*sign(z)+81*np.where(g == 2, 3, 4)*sign(v)
        ids, preds = tabulate(scaled+896, lambda n: Q(n-896, 896))
        results[i+1] = original(2, i+1, ids, preds)

        def index(key, d):
            r, rem = divmod(key, 18)
            X, pair_id = divmod(rem, 9)
            fw, gw = divmod(pair_id, 3)
            def field(q, s):
                return '?' if q == 2 else str(bit(r, 3+s) ^ (q == 1))
            return prog['terminal'][str(X)]['label'][field(fw, d)+field(gw, d+1)]

        label = apply(18*a+9*Z[2][i]+3*f+g, lambda k: index(k, 0))
        other = apply(18*b+9*x+3*f+g, lambda k: index(k, 1))
        assert np.array_equal(label, other) and label.max() < 8
        fresh_z, _ = decode(a, 1, g)
        nxt[i] = Z[2][i]+2*fresh_z+4*label
        nxt[i+1] = x+2*z+4*other
        # Sixth bits are assigned after all simultaneous second sends.
        if i == 0:
            carries = {}
        carries[k] = recovered
    for i in EVEN:
        nxt[i] += 32*carries[i]
    assert all(0 <= r.min() and r.max() < 64 for r in nxt)
    return nxt, results, seconds


def terminal(state, policy):
    result, seconds, reached = [None]*6, Q(0), [0]*6
    def cell(r):
        return policy[str(bit(r, 0))]['cells'][str((r >> 2) & 7)]

    # Use a stable raw view ID in both flip branches.
    for i in EVEN:
        j = i+1
        m, n = state[i], state[j]
        assert np.array_equal(m % 32, n)
        terms = [Q(0), Q(0)]
        combined = defaultdict(Q)
        for d in range(2):
            weight = Q(1 if d else 7, 8)
            cur = bit(m, 0) ^ d
            f = apply(2*m+cur, lambda k: WORDS.index(
                cell(k//2)['first'][str(k % 2)+str(bit(k//2, 5))]))
            h = bit(state[i-1], 1)

            def even_send(key):
                r, rem = divmod(key, 24)
                fw, raw = divmod(rem, 4)
                table = cell(r)['second'][WORDS[fw]]
                return WORDS.index(table['encode'][str(raw//2)+str(raw % 2)])

            g = apply(24*m+4*f+2*cur+h, even_send)
            def odd_send(key):
                r, fw = divmod(key, 6)
                us = {int(k[1]) for k, v in cell(r)['first'].items() if v == WORDS[fw]}
                assert len(us) == 1
                return us.pop()
            raw = apply(6*n+f, odd_send)
            assert np.array_equal(raw, bit(m, 5))
            seconds += weight*(weighted(f >= 2)+weighted(g >= 2))

            def odd_estimate(key):
                r, rem = divmod(key, 36)
                fw, gw = divmod(rem, 6)
                mean = Q(cell(r)['second'][WORDS[fw]]['mean'][WORDS[gw]])
                return (mean+3*sign(bit(r, 1)))/224

            key = 36*n+6*f+g
            ids, preds = tabulate(key, odd_estimate)
            lookup = np.flatnonzero(np.bincount(key))
            losses, post = original(3, j, ids, preds, d)
            for k in range(2):
                terms[k] += weight*losses[k]
            for idx, (y, mass, pred) in post.items():
                tag = int(lookup[idx//2]), idx % 2
                combined[tag] += weight*(y-pred*mass)
            if not d:
                # Even site k receives a raw bit from j first and the
                # decoded U second. Neither depends on any final flip.
                k = (i+2) % 6
                reg = state[k]
                first = bit(n, 1)
                ids, preds = tabulate(4*reg+2*first+raw, lambda v: Q(
                    81*(sign(bit(v, 0))+sign(bit(v, 1)))+
                    3*(sign(bit(v, 3))+sign(bit(v, 7))), 224))
                result[k], post = original(3, k, ids, preds)
                assert all(y == mass*pred for y, mass, pred in post.values())
                reached[k] = len(post)
        assert set(combined.values()) == {0}
        reached[j] = len(combined)
        result[j] = terms
    return result, seconds, reached


def report(name, version, prog, row, old):
    assert prog['a'] == prog['b'] == row['a'] == row['b'] == 1
    for record in prog['relay'].values():
        check_book(record['encode'].values())
    for phase in prog['terminal'].values():
        for cell in phase['cells'].values():
            check_book(cell['first'].values())
            for rec in cell['second'].values():
                check_book(rec['encode'].values())
    reg, losses, prefix_bits, digest = prefix(name == 'Early')
    reg, second, bits2 = middle(reg, prog)
    last, bits3, counts = terminal(reg, prog['terminal'])
    losses = losses+[second, last]
    by_time = [sum((a+27*b)/28 for a, b in each) for each in losses]
    bits = [0, prefix_bits, bits2, bits3]
    assert list(map(Q, row['seconds'])) == bits and prefix_bits == Q(old['seconds_by_request'][1])
    assert Q(row['loss']) == sum(by_time)
    cost = sum(by_time)+Q(3, 4)+sum(bits)/40
    assert cost == Q(row['bill']) < Q(old['bill'])
    print(name, version, cost, float(cost))
    return dict(prefix_register_sha256=digest, losses_by_time_site_order=losses,
                terminal_checks=counts, weighted_losses=by_time, loss=sum(by_time),
                bits=bits, total_bits=sum(bits), fee=sum(bits)/40, registers='3/4', edit=0,
                bill=cost, saving_vs_release=Q(old['bill'])-cost, above_switch=cost-Q(5199,784))


if __name__ == '__main__':
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    prog = json.loads(Path('programs.json').read_text())
    search = json.loads(Path('search.json').read_text())
    controls = json.loads(Path('prior/100-discovery/bills.json').read_text())
    records = {}
    for name in ('Early', 'Late'):
        records[name] = {}
        for version in ('joint', 'repeat'):
            rows = [r for r in search[name] if r['relay'] == version]
            row = min(rows, key=lambda r: (Q(r['bill']), Q(r['bits'])))
            records[name][version] = report(name, version, prog[name][version], row, controls[name])
    Path('replay.json').write_text(json.dumps(records, default=str, indent=2)+'\n')
