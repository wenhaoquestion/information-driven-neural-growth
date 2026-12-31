"""Verify and use only the seven pinned artifacts from studies 90 and 114."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
LAST = HERE.parent/'114-mechanism'
GRID = HERE.parent/'90-mechanism'


def check():
    spec = (HERE/'PROTOCOL.md').read_text()
    for parent, names in [(LAST, ['PROTOCOL.md', 'paper.pdf', 'bills.json', 'menu.csv', 'menu.py']),
                          (GRID, ['cells.py', 'cells.csv'])]:
        for name in names:
            digest = sha256((parent/name).read_bytes()).hexdigest()
            assert f'../{parent.name}/{name}) | {digest} |' in spec


check()
sys.path[1:1] = [str(LAST), str(GRID)]
from menu import certify, FIRST, risks, ranges, menus, E, S, T

LINES, PLANS, CUTS, BASE = certify()
assert len(LINES) == 81
KEYS = sorted(risks())


def verify():
    with (LAST/'menu.csv').open() as stream:
        for i, row in enumerate(csv.DictReader(stream)):
            assert int(row['index']) == i
            assert row['second'] == ranges(PLANS[i])
            assert LINES[i][2] == F(row['slope'])
            for field, x in zip(('intercept_lo', 'intercept_hi'), LINES[i]):
                assert abs(F(row[field])-x) < F('6e-12')
        assert i == 80

    # Independently solve the published bit comparison by affine interpolation.
    def gap(f):
        x = F(7, 10)
        keep = (x-1)**2+(f-F(1, 3))**2
        d = ((x-F(1, 3))**2+(f-F(1, 3))**2-keep)/2
        a = ((x-1)**2+(f-1)**2-keep)/2
        return F('.00919946555')+LINES[36][2]*d-LINES[20][2]*a

    cut = -gap(0)/(gap(1)-gap(0))
    assert gap(cut) == 0 and gap(F('.620')) < 0 < gap(F('.625'))
    assert abs(cut-F('.6218097524')) < F('1e-10')
    print('Seven inputs and 81 lines matched. Released free-bit cutoff at b=.700:', cut)


if __name__ == '__main__':
    verify()
