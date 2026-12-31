"""Reconstruct the lower comparison at the limiting count vector."""
import sys
from common import csv, json, Path, read, CODES, SIZE, FLIP, units, micro, floor, SCALE, mean
from bills import fitted
from gate import UPPER
from hybrid import select


def write(root):
    receipts = json.loads((root/'bills.json').read_text())
    worst, = receipts['non_gate_minus_Flag_micro'][1]
    x = tuple(map(int, worst))
    rows, l, _, _ = read()
    policies = fitted(root)
    sg = sf = direct = 0
    gain = loss = 0
    hybrid = ceiling = 0
    with (root/'panel.csv').open('w') as stream:
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(['score','gate_upper','flag_upper','score_floor','different_floor',
                    'direct_micro','conditional_micro','gate_flag_micro'])
        for i in range(1,100):
            p = max(i,100-i)
            v = x if i>=50 else tuple(x[k] for k in FLIP)
            low, diff = [min(t) for t in zip(*(floor(*rows[p,q],v) for q in (0,1)))]
            ug, uf = [units(policies[name][p][1]+UPPER) for name in ('Gate','Flag')]
            if not 10<=p-50<=19:
                assert ug == uf
            # Reflect codes for low scores before using canonical charges.
            chosen = tuple(n if select(i,a,b if i>=50 else -b)<0 else 0
                           for (a,b),n in zip(CODES,SIZE))
            hl = min(floor(*rows[p,q],chosen)[0] for q in (0,1))
            assert units(l[p]['Flag']) <= hl <= uf
            hybrid += hl
            if 10<=p-50<=19:
                ceiling += ug-hl
            else:
                assert hl == units(l[p]['Gate'])
            score = units(l[p]['Score'])
            cond = min(max(0,score-uf),diff-uf)
            gf = max(0,units(l[p]['Gate'])-uf)
            assert (cond>0)==(gf>0)==(10<=p-50<=19)
            sg += gf
            sf += cond
            gain += max(0,cond)
            loss += min(0,cond)
            direct += low-uf
            w.writerow([i]+[f'{a/SCALE:.12f}' for a in (ug,uf,score,diff)]
                       +[f'{a*10**6/SCALE:.9f}' for a in (low-uf,cond,gf)])
    assert micro(sf) == receipts['non_gate_minus_Flag_micro'][0]
    assert micro(sg) == receipts['Gate_minus_Flag_micro'][0]
    print('Direct at limiting vector',micro(direct))
    print('Same-table fallback, positive and negative contributions',micro(gain),micro(loss))
    print('Hybrid lower',mean(hybrid))
    print('Bit minus Hybrid in millionths',micro(min(sf,sg)),micro(ceiling))


if __name__=='__main__':
    write(Path(sys.argv[1]))
