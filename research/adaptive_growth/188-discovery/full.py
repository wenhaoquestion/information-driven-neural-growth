"""Reconstruct the accuracy-preserving control at every receiver subset."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

SITES = range(6)
A, B = (5, 0, 1, 2, 3, 4), (3, 0, 5, 2, 1, 4)  # predecessor
BOOKS = (('00', '01', '10', '11'), ('0', '10', '110', '111'))
SIGNS = tuple(product(range(2), repeat=4))


def mass(bits):
    return 7**sum(a == b for a, b in zip(bits, bits[1:]))


@cache
def send(t, long):
    book = BOOKS[long]
    assert max(map(len, book)) <= 2+long
    assert not any(a != b and b.startswith(a) for a, b in product(book, repeat=2))
    fee = weight = 0
    for x, u in product(SIGNS, repeat=2):
        a, b = x[t-1], u[t-2] if t > 1 else 0
        word = book[2*(x[t] ^ a)+(u[t-1] ^ b)]
        f, v = divmod(book.index(word), 2)
        assert (a ^ f, b ^ v) == (x[t], u[t-1])
        n = mass(x)*mass(u)
        fee += n*(len(word)-1)
        weight += n
    assert weight == (2*8**3)**2
    return Q(fee, weight)


def trace(mask):
    mem = [set() for _ in SITES]
    extras, views = Q(0), []
    for t in range(4):
        local = [s | {(i, t)} for i, s in enumerate(mem)]
        for hop in (1, 2):
            arrived = []
            for i in SITES:
                j = (i-hop) % 6
                payload = {(j, t)}
                if t:
                    payload.add(((j-2) % 6, t-1))
                    refs = {(j, t-1)}
                    if t >= 2:
                        refs.add(((j-2) % 6, t-2))
                    assert refs <= mem[i-1] & mem[i]
                    extras += send(t, mask >> i & 1)
                assert payload <= local[i-1]
                arrived.append(payload)
            local = [s | a for s, a in zip(local, arrived)]
        views.append(local)
        for i in SITES:
            row = {((i-d) % 6, t) for d in range(3)}
            if t:
                row.update(((i-d) % 6, t-1) for d in range(2, 5))
            assert row <= local[i] and len(row) <= 6
            mem[i] = row if t < 3 else set()
    return views, extras


def coefficient(w, i, j):
    return Q(int(j in (w[i], w[w[i]])), 2)


def risk(views, p):
    # Loss on each true order by expanding the square per independent source.
    value = [Q(0), Q(0)]
    for t, local in enumerate(views):
        for i, view in enumerate(local):
            for j in SITES:
                a, b = coefficient(A, i, j), coefficient(B, i, j)
                age = min((t-s for h, s in view if h == j), default=None)
                rho = 0 if age is None else Q(3, 4)**age
                pred = ((1-p)*a+p*b)*rho
                for k, c in enumerate((a, b)):
                    value[k] += c*c+pred*pred-2*c*pred*rho
    return value, (1-p)*value[0]+p*value[1]


def main():
    digest, name = Path('full.sha256').read_text().split()
    assert sha256(Path(name).read_bytes()).hexdigest() == digest
    bounds = json.loads(Path('bounds.json').read_text())['rows']
    released = json.loads(Path('prior/88-discovery/bills.json').read_text())['full']
    expected, _ = trace(0)
    control = {}
    for p, n in ((Q(3, 4), 2), (Q(27, 28), 3)):
        pair, value = risk(expected, p)
        print('Count', n, 'order risks', *pair, 'mixed', value)
        assert value == Q(released['k'+str(n)]['loss'])
        control[n] = value+Q(3, 4)
    for m in range(64):
        views, bits = trace(m)
        assert views == expected
        k = m.bit_count()
        assert bits == 36-k*Q(51, 16)
        assert control[3]+bits/40 == Q(bounds[k]['full'])
        assert control[2]+bits/40 == Q(7221, 1024)+bits/40
    print('64 masks and both target orders verified.')


if __name__ == '__main__':
    main()
