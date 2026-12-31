"""Build the complete bounds and the feasible policy ledger."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
from bounds import ct, P, axes
from certify import Curves, S, PAD, control, demand
from policies import Planner, lower, PLUS, CODE


def regime(lib, c, shared, indexed, writer):
    rows = Planner(lib, c.pair[1]).run(shared, indexed)
    assert not any(t[4] for t in rows)
    visit = np.mean([t[1] for t in rows])+2
    q1 = sum(t[3] for t in rows)
    cost = np.mean([t[2] for t in rows])+2
    low = c.interp(c.base+4*c.sides[:, 8])
    total = 0
    for i, row in enumerate(rows):
        total += low(np.where(indexed & (PLUS == 0), 1-row[8], row[8])) @ row[7][:, :2].sum(axis=1)
        for j, pair in enumerate(CODE):
            writer.writerow([int(shared), int(indexed), c.buy, i+1, row[3], j,
                             *[format(t, '.16g') for t in (*row[6][j, 2:], *row[7][j], row[8][j])]])
    lo, hi = total/99+2-PAD, cost+PAD
    assert lo <= hi
    fixed = 2*visit+q1*.02/99+.605
    return dict(old_visit=visit, first_clues=q1, second_clues=0,
                new_with_increment=[lo, hi], feasible=[fixed+lo-PAD, fixed+hi+PAD])


def main(lib, folder):
    path = Path(folder)
    obj = ct.CDLL(str(Path(lib).resolve()))
    c, buyer = [Curves(path/'lines', b) for b in (0, 1)]
    result = {'transfers': demand(obj, c, buyer)}
    print(result, flush=True)
    writerfile = (path/'ledger.csv').open('w')
    w = csv.writer(writerfile, lineterminator='\n')
    w.writerow('shared indexed buy score ask orbit pos neg P Q U V new_prior'.split())
    for cur in [c, buyer]:
        opt = control(cur)
        limits = lower(lib, cur)
        cn = opt['old']+opt['new']+6.605
        result[f'control_{cur.buy}'] = dict(missing=opt['missing'], other=opt['other'],
                                            allocations=opt['allocations'], bill=cn.tolist())
        for shared in (0, 1):
            for indexed in (0, 1):
                key = f'{shared}{indexed}{cur.buy}'
                item = regime(lib, cur, shared, indexed, w)
                lo = limits[shared]+6.605
                hi = item['feasible'][1]
                if not shared:
                    if not indexed:
                        lo, hi = cn
                    else:
                        assert hi < cn[0] - .00003
                assert lo < hi
                item['optimum'] = [lo, hi]
                print(key, item, flush=True)
                result[key] = item
    writerfile.close()
    (path/'bills.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
