"""An unchanged common Gate fit. Each score uses its Gate row, including 60 to 69."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import sys

DATA = Path(__file__).resolve().parent.parent


def read(name):
    with (DATA/name).open() as f:
        yield from csv.DictReader(f)


def moments():
    m = {(int(r['score']),int(r['code'])):tuple(F(r[k]) for k in 'PQUV')
         for r in read('221-mechanism/policy.csv') if r['kind']=='Gate'}
    lines = {(int(r['score']),int(r['code']),int(r['sign'])):(F(r['pos']),F(r['neg']))
             for r in read('260-mechanism/lines.csv') if r['kind']=='Gate'}
    assert len(m)==600 and len(lines)==1200
    return m,lines


Z = F(0)
EPS = F(1,1000000)
TYPES = [(a,b) for a in (1,3,5) for b in range(-a,a+1,2)]


def episode(m,lines,i,mode):
    flip = -1 if i<50 else 1
    j = max(i,100-i)
    p = F(j,100)
    yes = 60<=i<=69
    ask = int(j<=82)
    old = redraw = copy = 2
    query = negative = unchanged_yes = change = total = Z
    for a,b in product(range(-5,6,2),repeat=2):
        mag = max(abs(a),abs(b))
        tail = min(abs(a),abs(b))*(1 if a*b>0 else -1)
        k = TYPES.index((mag,flip*tail))
        P,Q,U,V = [x/(2 if abs(a)==abs(b) else 4) for x in m[j,k]]
        mass = P+Q
        total += mass
        # Each old visit includes both outputs with their original gains.
        old += F(a*a+b*b,50)*mass-F(abs(a+flip*b),5)*U-F(abs(a-flip*b),5)*V
        off = a*b<0
        on = off and abs(a)+abs(b)>4
        buy = mode=='compulsory' or (mode=='selective' and off!=on)
        address = on if buy and yes else off
        if buy:
            query += mass
            if not yes:
                negative += mass
            elif address==off:
                unchanged_yes += mass
            else:
                change += mass
        sign = 1 if j>63 and (not yes or mode=='never') else flip*(-1 if address else 1)
        pos,neg = lines[j,k,sign]
        redraw += mass*(p*pos+(1-p)*neg)
        copy += P*pos+Q*neg
    assert abs(total-1)<F(1,10**12) and query==negative+unchanged_yes+change
    fees = F(605+20*ask,1000)+EPS*(4*query+change)
    bill = 2*old+(redraw+copy)/2+fees
    return (F(ask),old,redraw,copy,query,negative,unchanged_yes,change,fees,bill)


def run(root):
    m,lines = moments()
    header = 'first_clue old_per_visit new_redraw new_copy query negative unchanged_yes override fees half'.split()
    with (root/'scores.csv').open('w') as f,(root/'example.csv').open('w') as g:
        out,avg = [csv.writer(h,lineterminator='\n') for h in (f,g)]
        out.writerow(['mode','score',*header])
        avg.writerow(['mode',*header,'saving_micro'])
        for mode in ('never','selective','compulsory'):
            rows = [episode(m,lines,i,mode) for i in range(1,100)]
            for i,row in enumerate(rows,1):
                out.writerow([mode,i,*map(float,row)])
            means = [sum(col)/99 for col in zip(*rows)]
            assert means[2]>means[3]
            if mode=='never':
                common = means[-1]
            avg.writerow([mode,*map(float,means),float((common-means[-1])/EPS)])


if __name__=='__main__':
    run(Path(sys.argv[1]))
