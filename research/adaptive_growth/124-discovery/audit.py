"""Join the register and cost checks after replay. No policy or price imports."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json

from boundary import registers


def register_hash(early):
    # Rebuild each register from the two original rows, independent of word IDs.
    # Replay orders histories little-endian with the third row varying slowest.
    packed = [bytearray() for _ in range(6)]
    for history in range(4096):
        row = [(history >> j) & 1 for j in range(12)]
        for j, reg in enumerate(registers(row[:6], row[6:], early)):
            packed[j].append(sum(x << k for k, x in enumerate(reg)))
    return sha256(b''.join(b*64 for b in packed)).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


if __name__ == '__main__':
    scores, bounds = load('replay.json'), load('bounds.json')
    controls, search = load('original/bills.json'), load('search.json')
    free = Q(load('prior/112-discovery/lower.json')['storage'][63])
    switch = Q(controls['Switch']['bill'])
    ref0 = 3-3*Q(112**2+3*4**2, 224**2)
    ref1 = ref0-9*Q(81**2, 224**2)
    assert ref0+3*ref1 == Q(5589, 1024)
    for name in ('Early', 'Late'):
        previous = controls[name]
        digest = register_hash(name == 'Early')
        floor = Q(bounds[name]['lower'])
        assert free < switch < floor
        assert Q(bounds[name]['gap']) == floor-switch
        by_relay = {}
        for relay in ('joint', 'repeat'):
            d = scores[name][relay]
            assert digest == d['prefix_register_sha256']
            assert list(map(Q, d['weighted_losses'][:2])) == [
                ref0, ref1+Q(previous['excess_by_request'][1])]
            assert list(map(Q, d['bits'][:2])) == list(map(Q, previous['seconds_by_request'][:2]))
            charge = Q(d['bits'][1])/40+Q(d['weighted_losses'][1])-ref1
            assert charge == Q(bounds[name]['spent_above_projection'])
            panel = d['losses_by_time_site_order']
            assert len(panel) == 4 and all(len(block) == 6 for block in panel)
            loss = sum((Q(a)+27*Q(b))/28 for block in panel for a, b in block)
            assert loss == Q(d['loss'])
            assert floor <= loss+Q(3, 4)+sum(map(Q, d['bits']))/40 == Q(d['bill'])
            cells = {(r['a'], r['b']): Q(r['bill']) for r in search[name] if r['relay'] == relay}
            assert len(cells) == 16 and len(set(cells.values())) == 16
            assert min(cells.values()) == Q(d['bill']) == cells[1, 1] < Q(previous['bill'])
            by_relay[relay] = cells
        a, b = by_relay.values()
        assert all(a[k] <= b[k] for k in a)
        assert {k for k in a if a[k] == b[k]} == {(0, 3), (1, 3), (2, 3)}
        print(name, 'registers and loss verified, interval', floor, a[1, 1])
