"""Bounds at a fixed alignment. Comparisons use integer units of 1e-44."""
import csv
import json
import sys
from pathlib import Path
from anchor import ANCHOR, BASE
from charges import (BAND, CODES, F, FEE, HERE, SIZE, SOURCE, Data, complement,
                     dot, flip, units)
from certificate import key, patch, prices, replace
from pilot import compare

TOLLS = (0,1,2,8,32,64,128)


def micro(value,factor=1):
    return float(F(value,FEE*factor))


def setup(root):
    d = Data()
    patch(d,HERE/'tail.csv')
    replace(d,HERE/'prices.csv')
    low = prices(d)
    # The assignment toll enters the old-code surplus, separately per
    # signed column. For the other two columns simply discard the toll.
    with (root/'anchor.csv').open() as stream:
        rows = list(csv.reader(stream))[1:]
    rate = [0]*12
    for i,r in zip(BAND,rows,strict=True):
        assert int(r[0])==i and int(r[1])==ANCHOR and len(r)==28
        z,(a,b,c,e) = d.ch[i,1]
        assert z==units(F('6.624999')+F(r[3]))
        aa,bb = [[units(F(t)/n) for t,n in zip(r[j:j+12],SIZE)] for j in (4,16)]
        extra = [min(u-v,w-y,u-s,u-m) for u,v,w,y,s,m in zip(a,aa,b,bb,c,e)]
        assert min(extra)>0
        skip,p = d.ch[i,0]
        free = skip-sum(max(col)*n for col,n in zip(zip(*p),SIZE))
        assert free>low[i][0]+dot(SIZE,extra)
        rate = [x+y for x,y in zip(rate,extra)]
    # Actual firing under the old Flag fit, multiplied by the anchor toll
    # in bill units. Sum across the band before selecting any changed entry.
    fixed = [0]*12
    with (SOURCE/'policy.csv').open() as stream:
        for r in csv.DictReader(stream):
            if r['kind']=='Flag':
                j = int(r['code'])
                fixed[j] += units((F(r['P'])+F(r['Q']))*F(ANCHOR,10**6*SIZE[j]))
    assert abs(micro(dot(fixed,SIZE))/ANCHOR-10/99)<1.e-14
    return d,low,fixed,rate


def lines(table):
    base = sum(b for b,_ in table.values())
    seq = [(0,)*12]
    for i in BAND:
        seq.append(tuple(a+b for a,b in zip(seq[-1],table[i][1])))
    return base,seq


def direct(table,x):
    return sum(b+min(0,dot(v,x))+min(0,dot(v,complement(x))) for b,v in table.values())


def offers(x,start,menu,rate):
    # Each offer uses one prefix and one group. Label that group one on
    # both maps. Number the individual entries within an orbit from zero.
    base,seq = menu
    for h,v in enumerate(seq):
        for u in (x,complement(x)):
            moves = []
            for j,(m,n,w) in enumerate(zip(u,SIZE,v)):
                # Positive saving from moving out of the group if w>0,
                # or into the group if w<0. No other move can help.
                for k in (range(m) if w>0 else range(m,n) if w<0 else ()):
                    moves.append((abs(w),rate[j],j,k))
            yield start-base-dot(u,v),moves,h,u


def best(options,num,den):
    # Price is num/den times the anchor. Earlier entries win ties.
    top = None
    for b,moves,h,u in options:
        active = [(v*den-r*num,v,r,j,k) for v,r,j,k in moves if v*den>r*num]
        active.sort(key=lambda z:-z[0])
        a = active[:6]
        gain = b+sum(row[1] for row in a)
        cost = sum(row[2] for row in a)
        objective = gain*den-cost*num
        if top is None or objective>top[0]:
            top = objective,gain,cost,h,u,[(j,k) for _,_,_,j,k in a]
    return top


def crossing(options,initial):
    # Maximize (gross - fee)/slope over finite options with <=6 edits.
    # At the current ratio, a strictly positive residual improves it.
    trial = initial
    if trial[1]<=FEE:
        return F(0),trial
    while True:
        num,den = trial[1]-FEE,trial[2]
        assert den>0
        other = best(options,num,den)
        gap = other[0]-FEE*den
        assert gap>=0
        if gap==0:
            return F(ANCHOR*num,den),trial
        trial = other


def witness(row):
    _,gain,cost,h,u,moves = row
    return dict(outside=key(u),prefix=h,flip=moves,
                gross_micro=micro(gain),coefficient=micro(cost)/ANCHOR)


def table(root):
    d,low,actual,rate = setup(root)
    screen = json.loads((HERE/'screen.json').read_text())
    assert screen['threshold']==.85
    cutoff = FEE*85//100
    gates = sum(d.gate[i] for i in BAND)
    out = dict(fixed_rates=[micro(v)/ANCHOR for v in actual],
               relaxed_coefficients=[micro(v)/ANCHOR for v in rate])
    results = {}
    for side,raw,rows,charge,pick in (
        ('lower','common',d.lines,actual,min),
        ('upper','outside',low,rate,max)):
        menu = lines(rows)
        pool = {t:[] for t in TOLLS}
        roots = []
        for label in screen[raw+'_vectors']:
            x = tuple(map(int,label))
            if side=='lower':
                options = [s for z in (x,flip(x))
                           for s in offers(z,direct(low,z),menu,charge)]
            else:
                total,inside = compare(d,x)
                use = min(gates-total+inside,direct(d.lines,x))
                options = list(offers(x,use,menu,charge))
            assert max(v[0] for v in options)<FEE
            for t in TOLLS:
                pool[t].append(best(options,t,ANCHOR))
            roots.append(crossing(options,pool[0][-1]))
        root_value,limiting = pick(roots,key=lambda z:z[0])
        print(side,'root',float(root_value),'limiting',witness(limiting),flush=True)
        record = dict(root_micro=float(root_value),ratio=str(root_value),
                      limiting=witness(limiting),points={})
        values = []
        for t in TOLLS:
            win = pick(pool[t],key=lambda z:z[0])
            bound = max(win[0],ANCHOR*(0 if side=='lower' else cutoff))
            values.append(bound)
            record['points'][t] = dict(net_micro=micro(bound-ANCHOR*FEE,ANCHOR),
                                      retained=witness(win))
        results[side] = values
        out[side] = record
    assert out['upper']['root_micro']<=ANCHOR
    with (HERE/'bounds.csv').open() as f:
        zero = list(csv.DictReader(f))[6]
    lo,hi = results.values()
    assert all(a<=b for a,b in zip(lo,hi))
    assert [micro(x[0],ANCHOR) for x in (lo,hi)]==[float(zero[k+'_micro']) for k in results]
    with (root/'bounds.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['toll_micro']+[f'{s}_{b}' for s in ['firing','band','episode']
                                 for b in ('lower','upper')])
        for t,l,h in zip(TOLLS,lo,hi):
            row = [t,micro(l-ANCHOR*FEE,ANCHOR),micro(h-ANCHOR*FEE,ANCHOR)]
            for k in (10,99):
                row.extend(micro(x[0]-ANCHOR*(FEE+k*t*(FEE//99)),ANCHOR) for x in (lo,hi))
            w.writerow(row)
            print(*row[:3])
    (root/'witness.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    table(Path(sys.argv[1]))
