"""A rate interval for near optimizers at one, via auxiliary prices."""
from pathlib import Path
import csv
import json
import sys
from toll import (ANCHOR, BAND, F, FEE, HERE, SIZE, compare, complement,
                  direct, dot, lines, setup, units)

PROBES = (-128,-64,-32,-16,-8,-4,-1,2,4,8,16,32,48,64,96,128)
HURDLE = F('1.01916')  # strictly below the gross guarantee at one


def credit(d,low,root):
    slope = [0]*12
    with (root/'credit.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    for i,r in zip(BAND,rows,strict=True):
        assert int(r[0])==i and int(r[1])==-ANCHOR and len(r)==53
        z,(a,b,_,_) = d.ch[i,1]
        assert z==units(F(r[4])+F('6.624999'))
        pay = [[units(F(s)/n) for s,n in zip(r[j:j+12],SIZE)]
               for j in range(5,53,12)]
        step = [max(u-p,v-q,w-p,x-p) for p,q,u,v,w,x in zip(a,b,*pay)]
        assert min(step)>0
        skip,prices = d.ch[i,0]
        free = skip-sum(max(col)*n for col,n in zip(zip(*prices),SIZE))
        assert free-units(F(ANCHOR,10**6)) > low[i][0]
        slope = [u+v for u,v in zip(slope,step)]
    return slope


def run(root):
    d,low,_,rate = setup(root)
    hi = credit(d,low,root)
    with (root/'bounds.csv').open() as f:
        one = list(csv.DictReader(f))[1]
        assert int(one['toll_micro'])==1 and 1+F(one['firing_lower'])>HURDLE
    screen = json.loads((HERE/'screen.json').read_text())
    gate = sum(d.gate[i] for i in BAND)
    base,seq = lines(low)
    gains = {s:None for s in PROBES}
    for label in screen['outside_vectors']:
        x = tuple(map(int,label))
        total,inside = compare(d,x)
        use = min(gate-total+inside,direct(d.lines,x))
        for u in (x,complement(x)):
            for v in seq:
                start = ANCHOR*(use-base-dot(u,v))
                # All 36 moves, including those that would hurt at zero.
                moves = [(sign*ANCHOR*w,r,m)
                         for j,(w,r,m) in enumerate(zip(v,rate,hi))
                         for sign in [1]*u[j]+[-1]*(SIZE[j]-u[j])]
                for s in PROBES:
                    if s>0:
                        save = [a-s*r for a,r,_ in moves]
                    else:
                        save = [a-s*m for a,_,m in moves]
                    gain = start+sum(z for z in sorted(save,reverse=True)[:6] if z>0)
                    if gains[s] is None or gain>gains[s]:
                        gains[s] = gain
    with (root/'frequency.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['multiplier','gross_cap_micro','lower_rate','upper_rate'])
        for s,n in gains.items():
            h = F(n,FEE*ANCHOR)
            limit = float((HURDLE-h)/(s-1))
            w.writerow([s,float(h),limit if s>1 else '',limit if s<1 else ''])


if __name__=='__main__':
    run(Path(sys.argv[1]))
