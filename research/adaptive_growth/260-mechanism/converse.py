"""Screen by the noiseless gain, then price the noisy assignments. All bounds use integer arithmetic."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parent.parent
PREV = BASE/'245-mechanism'
sys.path.insert(0,str(PREV))
from toll import (setup, lines, F, FEE, SOURCE, HERE, SIZE, CODES, ANCHOR,
                  BAND, units, dot, direct, key)
from charges import GATE, UPPER, FLIP
from common import SCALE

DIV = 10**30
assert SCALE==DIV*10**14 and FEE%DIV==0
ONE = FEE//DIV
N = np.array(SIZE)
CUT = 130*ONE//100
GRID = [0,1,2,4,6,8,10,11,12,13,14,15,16,17,18,19,20,25]


def feasible(root,d):
    with (root/'lines.csv').open() as f:
        table = {(int(r['score']),int(r['code']),int(r['sign'])):
                 (F(r['pos']),F(r['neg'])) for r in csv.DictReader(f) if r['kind']=='Gate'}
    bill = {}
    with (SOURCE/'policy.csv').open() as f:
        for r in csv.DictReader(f):
            if r['kind']!='Gate':
                continue
            i,j = int(r['score']),int(r['code'])
            a,b = [F(x,5) for x in CODES[j]]
            p = F(i,100)
            pos,neg,u,v = [F(r[x]) for x in 'PQUV']
            start,delta = bill.setdefault(i,[units(F('6.605')+F(r['ask'])/50+UPPER),[]])
            assert j==len(delta)
            def value(sign):
                X,Y = table[i,j,sign]
                return ((pos+neg)*(a*a+b*b)-2*((a+b)*u+(a-b)*v)
                        +(pos*X+neg*Y+(pos+neg)*(p*X+(1-p)*Y))/2)
            bill[i][0] = start+units(value(1))
            delta.append(units((value(-1)-value(1))/SIZE[j]))
    for i,(b,v) in bill.items():
        assert b+(dot(GATE,v) if i<=63 else 0)==d.gate[i]
    return bill


def ceil(x):
    return -(-x//DIV)


def different(d,i,Y,h):
    # Outward rounding after centering the four columns at plus.
    # Sum at most 36 entries, absolute values < 1 before rescaling.
    both = []
    for q in (0,1):
        z,T = d.ch[i,q]
        a = T[0]
        p = np.array([[ceil(t-u) for t,u in zip(col,a)] for col in T]).T.copy()
        assert abs(p).max()<10**14
        left = Y@p
        right = h*(N@p)-left
        l,r = left.max(1),right.max(1)
        base = h*((z-dot(a,SIZE)-d.gate[i])//DIV)-l-r
        for k in (0,1):
            match = (l==left[:,k]) & (r==right[:,k])
            def loss(m):
                return np.minimum((m[:,k]-np.maximum(m[:,1-k],m[:,2]))//4,
                                  m[:,k]-m[:,3])
            base += np.where(match,np.minimum(loss(left),loss(right)),0)
        both.append(base)
    return np.minimum(*both)


def band(d,low,X,rate):
    base,pref = lines(low)
    delta = np.array([[v//DIV for v in row] for row in pref])
    # For negative increments the *whole* coefficient is rounded down
    # before taking any dot products with nonnegative fractional counts.
    toll = np.array([v//(DIV*ANCHOR) for v in rate])
    gate = ceil(sum(d.gate[i] for i in BAND)-base)
    use = np.array([ceil(direct(d.lines,x)-base) for x in X.tolist()])
    return gate,use,delta,toll


def moves(x,v,toll,need):
    # A cancelling pair within an orbit changes neither effective count.
    # Ignore its positive toll. Enumerate the remaining signed counts.
    seq = []
    for j,n in enumerate(SIZE):
        if x[j]:
            seq.append((int(v[j]-toll[j]),j,-1,int(x[j])))
        if x[j]<n:
            seq.append((int(-v[j]-toll[j]),j,1,int(n-x[j])))
    seq.sort(reverse=True)
    y = x.copy()

    def descend(m,k,t,used):
        if t<=0:
            yield tuple(y)
        while k and m<len(seq):
            val,j,s,n = seq[m]
            if max(0,val)*k<t:
                break
            if j not in used:
                for r in range(1,min(n,k)+1):
                    y[j] += s
                    yield from descend(m+1,k-r,t-val*r,used+(j,))
                y[j] -= s*min(n,k)
            m += 1
    yield from descend(0,6,need,())


def qualify(d,X,gate,use,delta,toll):
    from pilot import compare
    cg = []
    for x in X.tolist():
        total,inside = compare(d,x)
        cg.append((total-inside)//DIV)
    start = np.minimum(gate-np.array(cg),use)
    group,masked = [],[]
    for i,x in enumerate(X):
        keep = set()
        for v in delta:
            for row,price in ((x,v),(N-x,-v)):
                need = CUT-start[i]+row@v
                keep.update(moves(x,price,toll,need))
        for y in sorted(keep):
            group.append(i)
            masked.append(y)
    return np.array(group),np.array(masked),np.array(cg)


def probe(d,bill,X,Y):
    # Compare to Gate at h=4 and to X separately by score at h=1,2,4.
    probes = (1,2,4)
    coords = [np.vstack([h*X+Y-X,(h*X+Y-X)[:,FLIP]]) for h in probes]
    cg,cx = [np.zeros(len(X),dtype=np.int64) for _ in range(2)]
    for i in range(50,100):
        full = [different(d,i,t,h).reshape(2,len(X)) for t,h in zip(coords,probes)]
        score = (d.score[i]-d.gate[i])//DIV
        base,v = bill[i]
        V = np.array([ceil(t) for t in v])
        for k,A in enumerate((X,X[:,FLIP])):
            if (not k and i in BAND) or (k and i==50):
                continue
            u = ceil(base-d.gate[i])+np.minimum(A@V,0)+np.minimum((N-A)@V,0)
            cg += np.minimum(max(0,4*score),full[-1][k])
            cx += np.maximum.reduce([np.minimum(h*np.maximum(0,score-u),f[k]-h*u)
                                     for f,h in zip(full,probes)])
    return cg,cx


def prepare(root):
    d,low,_,rate = setup(PREV)
    modes = json.loads((HERE/'screen.json').read_text())
    X = np.array([list(map(int,t)) for t in modes['outside_vectors']])
    assert len(X)==3966
    gate,use,delta,toll = band(d,low,X,rate)
    group,Y,cg = qualify(d,X,gate,use,delta,toll)
    print(len(set(group)),len(Y),flush=True)
    X,cg,use = X[group],cg[group],use[group]
    ga,xa = probe(d,feasible(root,d),X,Y)
    return X,Y,cg,gate,use,delta,toll,ga,xa


def search(data,e):
    assert 0<=e<=25
    X,Y,cg,gate,use,delta,toll,ga,xa = data
    start = np.minimum(100*gate-(100-4*e)*cg-e*ga,100*use-e*xa)
    inside = (100-e)*Y+e*X
    extra = (100-e)*(np.abs(Y-X)@toll)
    gain = np.zeros(len(X),dtype=np.int64)
    for v in delta:
        gain = np.maximum(gain,np.maximum(-inside@v,(inside-100*N)@v))
    raw = start+gain-extra
    pos = int(raw.argmax())
    threshold = (100-2*e)*CUT
    return [e,int(raw[pos]),threshold,max(int(raw[pos]),threshold)/(100*ONE)-1,
            key(X[pos]),key(Y[pos])]


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = prepare(root)
    with (root/'upper.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('error_percent retained discarded net_micro x y'.split())
        for e in GRID:
            row = search(data,e)
            print(*row)
            w.writerow(row)
