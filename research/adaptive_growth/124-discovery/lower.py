"""Exact two-request bound via the pinned paired-word calculation from #120."""
from fractions import Fraction as Q
from itertools import product
from hashlib import sha256
from pathlib import Path
import json
import sys


def check_pins():
    pins = Path('PROTOCOL.md').read_text().split('~~~text\n')[1].split('~~~')[0]
    for line in pins.splitlines():
        digest, name = line.split()
        assert sha256((Path('prior')/name).read_bytes()).hexdigest() == digest


def main():
    check_pins()
    sys.path.insert(0, 'prior/112-discovery')
    from certify import Price, ZERO, S, even, odd, EDIT
    # Repeated at all three even sites. Prices in billionths of a bill.
    assert S == 10**9
    p = Price(10000000, 0, 0, 0, 0, 12000000, 12000000, 11000000, 0, 1700000)
    q = Price(6700000, 50000000, 50000000, 790000000, 120000, 0, 0, 0, 0, 0)
    signs = (-1, 1)
    # 0 is a FAIR law on both signs, distinct from the stored replacement bit.
    e2 = [even(2, u, p, q, True, True, False) for u in (-1, 1, 0)]
    e3 = [min(even(3, u, q, ZERO, True, True, k) for k in (0, 1)) for u in signs]
    o2 = [odd(2, v, x, True, p, q, p, True) for v, x in product(signs, repeat=2)]
    o3 = [odd(3, v, x, True, q, ZERO, q, True) for v, x in product(signs, repeat=2)]
    assert p.same == p.diff and q.same == q.diff
    avg = lambda row: Q(sum(row), S*len(row))
    common = avg(e3)+avg(o2)+avg(o3)
    results = dict(scale=S, prices=[p, q], even2=e2, even3=e3, odd2=o2, odd3=o3)
    for early in (False, True):
        omit = Q(int(early), 8)
        law = (1-omit)*avg(e2[:2])+omit*Q(e2[2], S)
        spent = Q(19683, 401408)+Q(75, 320) if early else Q(12, 40)
        start = Q(6357, 1024)+spent
        no_refinement = start+3*(avg(e2[:2])+common)
        lower = start+3*(law+common)
        assert lower > EDIT
        assert not early or no_refinement < EDIT
        results['Early' if early else 'Late'] = dict(
            spent_above_projection=spent, ordinary=no_refinement,
            lower=lower, gap=lower-EDIT)
        print('Early' if early else 'Late', lower, float(lower), float(lower-EDIT))
    Path('bounds.json').write_text(json.dumps(results, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
