"""Independent float audit with dense interpolation and entry-by-entry programs."""
from itertools import product
from pathlib import Path
import json
import numpy as np

BASE=Path('../221-mechanism')
D=range(-5,6,2)
LABELS=list(product(D,D))
REP=sorted({(max(abs(a),abs(b)),min(abs(a),abs(b))*(1 if a*b>0 else -1)) for a,b in LABELS})
IDX=np.array([REP.index((max(abs(a),abs(b)),min(abs(a),abs(b))*(1 if a*b>0 else -1)))
              for a,b in LABELS])
N=np.bincount(IDX)
REV=[REP.index((a,-b)) for a,b in REP]
MIX=np.array([[a,b,4-a-b,0] for a in range(5) for b in range(5-a)]+[[0,0,0,4]])/4
PAIRS=[(a,b) for a,b in product(range(16),repeat=2) if a!=b or max(MIX[a,:2])<1]
SCALE=1e6/99


def match(x,y,tol=5e-8):
    assert np.max(abs(np.asarray(x)-y))<tol,(x,y)


def alignment():
    # Count *labeled count vectors*, deduplicating pairs which meet both
    # distances. Enumerate assignments for a single orbit before convolution.
    totals={(0,0):1}
    for n in N:
        mask=range(1<<int(n))
        ways={}
        for i,j in product(range(int(n)+1),repeat=2):
            ds=[(a^b).bit_count() for a,b in product(mask,repeat=2)
                if a.bit_count()==i and b.bit_count()==j]
            step=(min(ds),int(n)-max(ds))
            assert step==(abs(i-j),abs(i+j-n))
            for (u,v),w in totals.items():
                k=min(2,u+step[0]),min(2,v+step[1])
                ways[k]=ways.get(k,0)+w
        totals=ways
    assert sum(totals.values())==int(np.prod(N+1))**2
    count=sum(w for (a,b),w in totals.items() if min(a,b)<=1)
    assert count==423731201
    print('Labeled count pairs within one',count)


def read(file):
    return np.genfromtxt(file,delimiter=',',names=True,dtype=None,encoding='utf8')


def bills():
    fits=read(BASE/'policy.csv')
    lines=read('lines.csv')
    gate=[]
    u=[]
    for i in range(50,100):
        for kind in ['Gate','Flag'] if 60<=i<=69 else ['Gate']:
            r=fits[(fits['kind']==kind)&(fits['score']==i)]
            a,b=np.array(REP).T/5
            P,Q,U,V=[r[k] for k in 'PQUV']
            old=(a*a+b*b)*(P+Q)-2*(a*(U+V)+b*(U-V))
            pay=P/2+(P+Q)*i/200
            fixed=6.605+.02*r['ask'][0]+2e-7
            if kind=='Gate':
                gate.append(fixed+sum(old+pay*r['new_pos']+(P+Q-pay)*r['new_neg']))
            else:
                arr=[]
                for s in (1,-1):
                    q=lines[(lines['score']==i)&(lines['sign']==s)]
                    assert np.array_equal(q['orbit'],range(12))
                    arr.append((old+pay*q['pos']+(P+Q-pay)*q['neg'])/N)
                u.append([fixed,*arr])
    return np.array(gate),u


def inputs():
    def arrays(f):
        return np.loadtxt(f,skiprows=1,delimiter=',')
    table=arrays('../197-mechanism/fine.csv')[:,:54].copy()
    for row in arrays('../209-mechanism/tight.csv'):
        i=int(2*(row[0]-50)+row[1])
        assert row[5]==table[i,5]
        table[i,6:30]=row[6:]
    for row in arrays('tail.csv'):
        i=int(2*(row[0]-50))
        assert row[5]==table[i,5]
        table[i,30:54]=row[6:]
    for row in arrays('prices.csv'):
        i=int(2*(row[0]-50)+1)
        table[i,5:]=row[7:]
    return table


def expenses(table,gate,x):
    # Explicit enumeration in each full and reflected branch, no winner test.
    count=len(x)
    both=np.vstack([x,x[:,REV]])/N
    out=np.zeros(2*count)
    inside=np.zeros(count)
    for j in range(50):
        score=np.inf
        diff=np.full(len(both),np.inf)
        for r in table[j*2:j*2+2]:
            z=r[5]+6.604999+.02*r[1]
            menu=r[6:].reshape(4,12).T @ MIX.T
            score=min(score,z-menu.sum(axis=0).max())
            left=(both @ menu).T.copy()
            right=menu.sum(axis=0)[:,None]-left
            v=np.full(len(both),-np.inf)
            for m,n in PAIRS:
                np.maximum(v,left[m]+right[n],out=v)
            diff=np.minimum(diff,z-v)
        step=np.minimum(max(0,score-gate[j]),diff-gate[j])
        if j==0:
            step[count:]=0
        if 10<=j<=19:
            inside+=step[:count]
            step[:count]=0
        out+=step
    return (out[:count]+out[count:])*SCALE,inside*SCALE


def interpolate(corners,cut):
    # Expand all 11,390,625 count vectors, even those rejected in the
    # certificate's recursive traversal.
    arr=corners.reshape([2]*12)
    for i,n in enumerate(N):
        t=np.linspace(0,1,n+1)
        arr=np.moveaxis(np.tensordot(np.array([1-t,t]).T,arr,axes=(1,i)),0,i)
    assert arr.size==11390625
    x=np.array(np.where(arr<=cut+1e-9)).T
    half=(len(x)+1)//2
    assert np.array_equal(x+x[::-1],np.broadcast_to(N,x.shape))
    return x[:half]


def strings(arr):
    return [''.join(str(u) for u in x) for x in arr]


def maps(x):
    # Use the same ordered entries in every row of a trial.
    seen=np.zeros(12)
    labels=[]
    for j in IDX:
        labels.append(x[:,j]>seen[j])
        seen[j]+=1
    return np.array(labels).T


def schedule(table,u):
    # Lower costs and attainable costs at every address and sign.
    rows=[]
    for j,(fixed,plus,minus) in enumerate(u):
        skip,active=table[20+2*j:22+2*j]
        A=active[6:].reshape(4,12)/N
        assert np.all(A[0]>A[2:]) and A[0].sum()>0
        base=6.624999+active[5]
        assert 6.604999+skip[5]-skip[6:].reshape(4,12).max(axis=0).sum()>base-A[0]@N
        rows.append([[base,fixed],[-A[0,IDX],plus[IDX]],[-A[1,IDX],minus[IDX]]])
    return tuple(np.array([r[j] for r in rows]) for j in range(3))


def point(x,costs):
    b,pos,neg=costs
    d=neg-pos
    return (b+pos.sum(axis=1)+np.minimum(0,x@d.T)+np.minimum(0,(1-x)@d.T)).sum(axis=1)


def paths(x,costs):
    # For every possible prefix, solve the 36-step, 19-budget problem.
    base,pos,neg=costs
    change=neg-pos
    assert np.all(np.diff(change,axis=0)>0) and np.all(change.sum(axis=1)>0)
    result=np.zeros((len(x),19))
    for v in np.cumsum(change,axis=0):
        for init in (x,~x):
            dp=np.zeros_like(result)
            for j,weight in enumerate(v):
                keep=init[:,j,None]*weight
                move=weight-keep
                dp[:,1:]=np.minimum(dp[:,1:]+keep,dp[:,:-1]+move)
                dp[:,0]+=keep[:,0]
            np.minimum(result,dp,out=result)
    return result+(base.sum()+pos.sum())


def test():
    alignment()
    data=inputs()
    g,u=bills()
    screen=json.loads(Path('screen.json').read_text())
    corner=np.array(list(product(*[(0,n) for n in N])))
    ext,act=expenses(data,g,corner)
    cap=-min(act)-.85
    match(cap,screen['outside_limit'])
    cand=interpolate(ext+act,0)
    off=interpolate(ext,cap)
    assert len(cand)==screen['common_interpolation'] and len(off)==screen['outside_interpolation']
    a,b=expenses(data,g,cand)
    cand=cand[a+b<=0]
    a,b=expenses(data,g,off)
    off,a=off[a<=cap],a[a<=cap]
    assert strings(cand)==screen['common_vectors'] and strings(off)==screen['outside_vectors']
    print('Common and outside retained',len(cand),len(off))
    base,pos,neg=schedule(data,u)
    low,high=[(base[:,j],pos[:,j],neg[:,j]) for j in range(2)]
    wins=[]
    for counts in (cand,cand[:,REV]):
        x=maps(counts)
        wins.append((point(x,low)[:,None]-paths(x,high))*SCALE)
    win=np.maximum(*wins)
    x=maps(off)
    best=np.minimum(point(x,high),sum(g[10:20])-a/SCALE)
    gain=(best[:,None]-paths(x,low))*SCALE
    # Separately test every single ordered change with both labels.
    checks=point(x,low)
    for j in range(36):
        y=x.copy()
        y[:,j]=~y[:,j]
        checks=np.minimum(checks,point(y,low))
    match((best-checks)*SCALE,gain[:,1])
    receipt=read('bounds.csv')
    match(np.maximum(0,win.min(axis=0)),receipt['lower_micro'])
    match(np.maximum(.85,gain[:,1:].max(axis=0)),receipt['upper_micro'][1:])
    assert np.array_equal((win<=1).sum(axis=0),receipt['uncertified'])
    print('One-change neighbors',len(x)*36,'largest retained cap %.8f'%gain[:,1].max())
    print('Six-change minimum %.8f unrestricted minimum %.8f'%(win[:,6].min(),win[:,-1].min()))
    print('All 19 budgets match')


if __name__=='__main__':
    test()
