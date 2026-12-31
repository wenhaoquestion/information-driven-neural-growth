"""Rebuild both starts, including replacement bits, and check six archived bills."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name).read_text())


def registers(history, early):
    first = [(history >> j) & 1 for j in range(6)]
    new = [(history >> (j+6)) & 1 for j in range(6)]
    vals = [first[j-2] if j % 2 or not early or first[j] == new[j] else 0
            for j in range(6)]
    return tuple(sum((new[j-d]+8*vals[j-d]) << d for d in range(3)) for j in range(6))


def residual(early):
    states = [registers(j, early) for j in range(4096)]
    digest = sha256(b''.join(bytes(site)*64 for site in zip(*states))).hexdigest()
    out = []
    for j in range(6):
        old = (j-2) % 6
        flip = (1 << old)+(1 << (old+6))
        groups = [defaultdict(lambda: [0, 0]) for _ in range(3)]
        collided = [0]*3
        for k, row in enumerate(states):
            w = 7**(6-((k ^ (k >> 6)) & 63).bit_count())
            a, b = row[(j+1) % 6], row[(j+2) % 6]
            other = states[k ^ flip]
            u, v = other[(j+1) % 6], other[(j+2) % 6]
            for d, (r, s) in enumerate([(a, u), (b, v), ((a, b), (u, v))]):
                groups[d][r][(k >> old) & 1] += w
                collided[d] += w*(r == s)
        n = 64*8**6
        actual = [sum(Q(4*x*y, n*(x+y)) for x, y in tab.values()) for tab in groups]
        revealed = [Q(m, n) for m in collided]
        assert all(v >= u for u, v in zip(revealed, actual))
        assert revealed == [Q(int(early and j % 2 == 0), 8)]*3
        out.append(dict(origin=j, collision=revealed, register_variance=actual))
    return digest, out


def main():
    old = read('original/bills.json')
    replay = read('continuations/replay.json')
    fixed = read('prior/124-discovery/bounds.json')
    bound = read('bound.json')
    lower = Q(bound['lower'])
    previous = Q(read('prior/112-discovery/lower.json')['storage'][63])
    switch = Q(old['Switch']['bill'])
    assert previous < lower < switch
    data = {}
    best = 10
    for name in ('Early', 'Late'):
        digest, rows = residual(name == 'Early')
        spend = Q(old[name]['seconds_by_request'][1])/40+Q(old[name]['excess_by_request'][1])
        assert spend == Q(fixed[name]['spent_above_projection'])
        # Both starts preserve all fresh signs. Only Early incurs a full collision.
        bonus = Q(1, 40)*sum(row['collision'][2] for row in rows[::2])
        assert spend+bonus >= 3*Q(sum(bound['opening']), 2*10**9)
        bills = {'original': Q(old[name]['bill'])}
        for label, entry in replay[name].items():
            assert entry['prefix_register_sha256'] == digest
            panel = entry['losses_by_time_site_order']
            assert len(panel) == 4 and all(len(r) == 6 for r in panel)
            loss = sum((Q(x)+27*Q(y))/28 for t in panel for x, y in t)
            assert loss == Q(entry['loss'])
            bits = sum(map(Q, entry['bits']))
            bills[label] = loss+bits/40+Q(3, 4)
            assert bills[label] == Q(entry['bill'])
        floor = Q(fixed[name]['lower'])
        assert switch < floor <= bills['joint'] < bills['repeat'] < bills['original']
        data[name] = dict(rows=rows, spend=spend, full_charge=bonus, bills=bills)
        best = min(best, *bills.values())
    data.update(previous=previous, gain=lower-previous, interval=[lower, best],
                switch=switch, shortfall=switch-lower)
    Path('controls.json').write_text(json.dumps(data, default=str, indent=2)+'\n')
    print('Both starts and all six bills verified. Interval', lower, best)


if __name__ == '__main__':
    main()
