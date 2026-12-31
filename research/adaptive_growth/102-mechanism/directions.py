"""Select best single directions for H even when the old pair will be kept."""
import json
from collections import defaultdict
from fractions import Fraction as F

from inputs import HERE
from optimize import NAMES, options, load


def history(plan):
    masses = defaultdict(F)
    for key in plan.split(', '):
        scores, code = key.split()
        a, b = (int(i) for i in scores.split('-'))
        for i in range(a, b+1):
            for w, r, pair in list(options(i))[NAMES.index(code)]:
                if pair:
                    masses[r] += w/99
    return masses


def run():
    table = load()
    plan = json.loads((HERE/'policy.json').read_text())['fixed H']['first']
    mass = history(plan)
    for g in ('ll', 'hh'):
        a = b = 0
        for r, (_, row) in table.items():
            k = mass[r]-mass[1-r]
            left = row[g+'_u_lo']-row[g+'_v_hi']
            right = row[g+'_u_hi']-row[g+'_v_lo']
            a += min(k*left, k*right)
            b += max(k*left, k*right)
        assert a > 0 if g == 'll' else b < 0
        print(g, 'unconditional sum minus difference moment',
              f'[{float(a)-1e-13:.12g}, {float(b)+1e-13:.12g}]')


if __name__ == '__main__':
    run()
