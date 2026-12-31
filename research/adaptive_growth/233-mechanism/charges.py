"""Half-copy data on the same scale as the released common-bit calculation."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'221-mechanism'
sys.path.insert(0,str(SOURCE))
from common import read, floor, F, GATE, FLIP, SIZE, CODES, SCALE, units, micro
from bills import fitted
from gate import UPPER

BAND = range(60,70)
H = tuple(n if b<=-3 else 0 for n,(_,b) in zip(SIZE,CODES))
FEE = 99*SCALE//10**6


def dot(x, y):
    return sum(a*b for a,b in zip(x,y))


def flip(x):
    return tuple(x[k] for k in FLIP)


def complement(x):
    return tuple(n-q for n,q in zip(SIZE,x))


def count_distance(x,y):
    direct = sum(abs(a-b) for a,b in zip(x,y))
    return min(direct,sum(abs(a-b) for a,b in zip(x,complement(y))))


def band_lines(root):
    with (root/'lines.csv').open() as f:
        t = {(int(r['score']),int(r['orbit']),int(r['sign'])):(F(r['pos']),F(r['neg']))
             for r in csv.DictReader(f)}
    assert len(t)==240
    u = {i:[units(F('6.625')+UPPER),[]] for i in BAND}
    with (SOURCE/'policy.csv').open() as f:
        for row in csv.DictReader(f):
            if row['kind']!='Flag':
                continue
            i,k = int(row['score']),int(row['code'])
            assert int(row['ask'])==1 and k==len(u[i][1])
            a,b = (F(v,5) for v in CODES[k])
            p = F(i,100)
            P,Q,A,B = [F(row[j]) for j in 'PQUV']
            old = (P+Q)*(a*a+b*b)-2*((a+b)*A+(a-b)*B)
            def cost(s):
                X,Y = t[i,k,s]
                return old+(P*X+Q*Y+(P+Q)*(p*X+(1-p)*Y))/2
            plus,minus = cost(1),cost(-1)
            u[i][0] += units(plus)
            u[i][1].append(units((minus-plus)/SIZE[k]))
    return u


class Data:
    def __init__(self,root=HERE):
        self.lines = band_lines(root)
        self.ch, lower, _, _ = read()
        self.score = {i:units(row['Score']) for i,row in lower.items()}
        fits = fitted(SOURCE)
        self.gate = {i:units(v[1]+UPPER) for i,v in fits['Gate'].items()}
        for i in BAND:
            base,cost = self.lines[i]
            assert base+dot(cost,H) == units(fits['Flag'][i][1]+UPPER)

    def upper(self,i,x):
        base,cost = self.lines[i]
        return base+min(0,dot(cost,x))+min(0,dot(cost,complement(x)))

    def lower(self,i,x):
        return min(floor(*self.ch[i,q],x)[0] for q in (0,1))

    def conditional(self,i,x):
        diff = min(floor(*self.ch[i,q],x)[1] for q in (0,1))
        return min(max(0,self.score[i]-self.gate[i]),diff-self.gate[i])
