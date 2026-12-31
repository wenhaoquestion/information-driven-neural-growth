"""Finite check of the single-request substitution, with either base policy."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name).read_text())


def book(long, reference):
    # Map actual fresh and older bits to a wire string.
    table = {(a, b): ('0', '10', '110', '111')[2*(a ^ reference)+b]
             if long else str(a)+str(b) for a, b in product(range(2), repeat=2)}
    assert len(set(table.values())) == 4
    for x, y in product(table.values(), repeat=2):
        assert 1 <= len(x) <= 2+long and not (x != y and x.startswith(y))
    return table, {word: pair for pair, word in table.items()}


def local(j, mask):
    k, h = (j+1) % 6, (j+2) % 6
    a, b = (mask >> k) & 1, (mask >> h) & 1
    rate = [Q(0), Q(0)]
    for initial in product(range(2), repeat=6):
        r = [tuple(initial[i-d] for d in range(3)) for i in range(6)]
        enc1, _ = book(a, r[j][0])
        _, dec1 = book(a, r[k][1])
        enc2, _ = book(b, r[k][1])
        _, dec2 = book(b, r[h][2])
        for fresh in (0, 1):
            p = Q(7 if fresh == r[j][0] else 1, 64*8)
            report = fresh, r[j][2]
            first = enc1[report]
            relay = dec1[first]
            second = enc2[relay]
            assert report == relay == dec2[second]
            for t, word in enumerate((first, second)):
                rate[t] += p*(len(word)-1)
    assert rate == [1-5*Q(a, 16), 1-5*Q(b, 16)]
    return sum(rate)


def main():
    for line in Path('recode.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    assert read('plans.json')['none']['modes'] == 'RRR'
    local_cells = read('replay.json')['none']
    early = read('prior/164-discovery/replay.json')['Early']['variants']['3']
    bills = {name: Q(data['bill']) for name, data in [('RRR', local_cells), ('Early', early)]}
    assert bills['RRR'] < bills['Early']
    assert sum(Q(v) for row in local_cells['extras'][1] for v in row) == Q(early['seconds'][1])
    switch = Q(5199, 784)
    by_count = {}
    for mask in range(64):
        new = sum(local(j, mask) for j in (1, 3, 5))
        gain = (6-new)/40
        k = mask.bit_count()
        assert gain == Q(k, 128)
        results = [v-gain for v in bills.values()]
        assert all((v < switch) == (k >= 2) and v != switch for v in results)
        assert results == by_count.setdefault(k, results)
    for k, costs in by_count.items():
        print(k, 'RRR and Early', *(float(v) for v in costs))
    print('Two receivers, RRR margin', switch-by_count[2][0])


if __name__ == '__main__':
    main()
