"""Replay each local endpoint and integrate its squared discrepancy exactly."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json
import numpy as np

N = 1 << 18
I = range(6)
# Sign is a bit. Predictions use 400 units per sign, then scale by 224.
UNIT = 400
WORDS = ('0', '10', '11')


def check(book):
    for x in book:
        assert 1 <= len(x) <= 2 and set(x) <= set('01')
        assert all(not y.startswith(x) for y in book if x != y)


def sign(bits):
    return 2*bits.astype(np.int64)-1


def weighted(array, count):
    # Bin sums are exact signed integers. The final weighted sum uses Python ints.
    return sum(7**n*int(array[count == n].sum()) for n in range(13))


def equal(x, y):
    return np.array_equal(x, y)


def score(early, bits, count):
    def at(j, t):
        return bits[t][j % 6]

    def mean(x):
        return Q(weighted(x, count), 64 * 8**12)

    extras, delta = [0], [0]
    # t=0. Each local sign and the two plain receptions.
    mem = [[at(i-d, 0) for d in range(3)] for i in I]
    zero = np.zeros(N, dtype=np.int16)
    for t in (1, 2):
        sends = []
        for j in I:
            x, u = at(j, t), mem[j][2]
            assert equal(u, at(j-2, t-1))
            fixed = t == 1 and (j % 2 or not early)
            if fixed:
                word = 2*x+u
            else:
                a = x ^ mem[j][0]
                b = u ^ (mem[j][3] if t == 2 else zero)
                if j % 2:
                    a, b = b, a
                word = np.where(a, 2, b)
            sends.append((fixed, word))

        known = [[at(j, t)] for j in I]
        fresh, old, missing = [{} for _ in I], [{} for _ in I], [{} for _ in I]
        paid = zero.copy()
        for d in range(3):  # originated pair, first reception, second reception
            for i in I:
                j = (i-d) % 6
                fixed, word = sends[j]  # first reception relayed verbatim
                if d:
                    paid += 1 if fixed else word != 0
                assert word.min() >= 0 and word.max() <= (3 if fixed else 2)
                if fixed:
                    x, u, miss = word//2, word % 2, zero
                else:
                    # Decoder knows only its own register and the word.
                    first, second = (word == 2), (word == 1)
                    if j % 2:
                        first, second = second, first
                    x = mem[i][d] ^ first
                    u = (mem[i][3+d] if t == 2 else zero) ^ second
                    miss = (word == 2).astype(np.int16)
                assert equal(x if j % 2 == 0 else np.where(miss, at(j, t), x), at(j, t))
                assert equal(u if j % 2 else np.where(miss, at(j-2, t-1), u), at(j-2, t-1))
                if d:
                    known[i].append(x)
                fresh[i][d], old[i][d], missing[i][d] = x, u, miss
        assert np.all(paid == 2*sum(1 if f else (w != 0).astype(np.int16) for f, w in sends))
        extras.append(mean(paid))
        err = np.zeros(N, dtype=np.int64)
        for i in I:
            residual = 0
            for d in (1, 2):
                j = (i-d) % 6
                miss = missing[i][d]
                if j % 2:  # fresh odd input has weak weight
                    pred = np.where(miss, 300*sign(mem[i][d]), 400*sign(fresh[i][d]))
                    residual += 4*(pred-400*sign(at(j, t)))
                if d == 2 or i % 2 == 0:
                    pred = 400*sign(old[i][d])
                    if j % 2 == 0:
                        estimate = 300*sign(mem[i][3+d]) if t == 2 else 0
                        pred = np.where(miss, estimate, pred)
                    residual += 81*(pred-400*sign(at(j-2, t-1)))
            err += residual**2
        delta.append(mean(err)/(224*UNIT)**2)
        if t == 1:
            mem = [known[i]+[np.where(missing[i][d], 0, old[i][d])
                             for d in range(3)] for i in I]
        else:
            out = []
            for i in I:
                a, b = (1, 2) if i % 2 else (2, 1)
                out.append([known[i][0], fresh[i][a], fresh[i][b],
                            missing[i][b], old[i][b]])
            mem = out
        assert all(len(reg) <= 6 and all(z.min() >= 0 and z.max() <= 1 for z in reg)
                   for reg in mem)

    # t=3. Every individual discrepancy uses one current sign of each parity.
    # Marginalize the two independent flips, sharing draws across outputs.
    first = [mem[i][1+i % 2] for i in I]
    loss = cost = 0
    for fx, fy in ((0, 0), (0, 1), (1, 0), (1, 1)):
        mass = Q(7**(2-fx-fy), 64)
        paid, err = zero.copy(), np.zeros(N, dtype=np.int64)
        for j in (0, 2, 4):
            # A_j (numbered by site) sends the sum to j+1, which relays first[j].
            r, s = mem[j], mem[j+1]
            assert equal(r[0], s[1]) and equal(r[4], s[4])
            x, v = at(j, 2) ^ fx, first[j-1]
            fav = r[0]+r[4]
            total = x+v
            word = np.where(total == fav, 0, 1+total-(total > fav))
            assert word.min() >= 0 and word.max() <= 2
            paid += word != 0
            ref = s[1]+s[4]
            decoded = np.where(word == 0, ref, word-1+(word-1 >= ref))
            assert equal(decoded, total)
            mid = 192*(s[1].astype(np.int64)-s[4])
            a = np.where(decoded == 1, 2*mid, 400*(decoded-1))
            b = np.where(decoded == 1, -2*mid, 400*(decoded-1))
            # Odd output at j+1
            d = 112*(a-400*sign(x))+81*(b-400*sign(at(j-3, 2)))
            d += 4*(np.where(s[3], 225, 300)*sign(s[2])-400*sign(at(j-1, 2) ^ fy))
            err += d**2
            # Even output at j. First[j-2] is the relayed older even input.
            assert equal(first[j-2], at(j-4, 2))
            d = 81*400*(sign(first[j-1])-sign(at(j-3, 2)))
            d += 4*(300*sign(r[1])-400*sign(at(j-2, 2) ^ fx))
            d += 4*(np.where(r[3], 225, 300)*sign(r[2])-400*sign(at(j-1, 2) ^ fy))
            err += d**2
        loss += mass*mean(err)/(224*UNIT)**2
        cost += mass*mean(paid)
    delta.append(loss)
    extras.append(cost)
    service = Q(5589, 1024)+sum(delta)
    bill = service+Q(3, 4)+sum(extras)/40
    return dict(excess_by_request=delta, seconds_by_request=extras,
                loss=service, storage=Q(3, 4), wiring=0, seconds=sum(extras),
                fee=sum(extras)/40, bill=bill, above_edit=bill-Q(5199, 784))


def main():
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    for book in (WORDS, ('0', '1'), ('00', '01', '10', '11')):
        check(book)
    bits = [[((np.arange(N) >> (6*t+i)) & 1).astype(np.int16) for i in I]
            for t in range(3)]
    count = sum((bits[t][i] == bits[t-1][i]).astype(np.int16)
                for t in (1, 2) for i in I)
    assert weighted(np.ones(N, dtype=np.int16), count) == 64*8**12
    result = {n: score(n == 'Early', bits, count) for n in ('Early', 'Late')}
    result['Switch'] = dict(loss=Q(495, 784), storage=0, wiring=6, seconds=0,
                            fee=0, bill=Q(5199, 784))
    Path('bills.json').write_text(json.dumps(result, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
