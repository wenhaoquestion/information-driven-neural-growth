"""Independent floating-point reconstruction on physical entries and table mixtures."""
from fractions import Fraction as Q
from pathlib import Path
import json
import os
import sys
import numpy as np

PREV = Path('../245-mechanism').resolve()
sys.path.insert(0,str(PREV))
from verify import (OLD, IDX, LABELS, N, REV, SCALE, bills, expenses,
                    inputs, maps, point, prices, read, schedule, close)
from audit import MIX


def candidates(X,cap,rate,cost):
    # Compute a suffix knapsack over twelve *final* counts, with a column
    # for each orientation and prefix. Visit any child that can qualify.
    b,p,m = cost
    fixed = (b.sum()+p.sum())*SCALE
    idx = [list(IDX).index(i) for i in range(12)]
    price = rate[idx]
    v = np.vstack([np.zeros(12),np.cumsum(m-p,axis=0)[:,idx]*SCALE])
    weight = np.hstack([v.T,-v.T])
    base = np.r_[np.zeros(11),v@N]
    result = []
    left = np.arange(7)
    for x,limit in zip(X,cap):
        steps = []
        dp = np.zeros((13,7,22))
        for j in range(11,-1,-1):
            choices = []
            for n in range(N[j]+1):
                move = abs(n-x[j])
                value = n*weight[j]+price[j]*move
                choices.append((n,move,value))
                z = value+dp[j+1,np.maximum(left-move,0)]
                z[:move] = np.inf
                if not n:
                    dp[j] = z
                else:
                    np.minimum(dp[j],z,out=dp[j])
            steps.append(choices)
        stack = [((),6,base)]
        while stack:
            a,k,s = stack.pop()
            j = len(a)
            if (s+dp[j,k]).min()>limit-fixed-1.30+1e-8:
                continue
            if j==12:
                result.append((x,a))
                continue
            for n,move,term in steps[11-j]:
                if move<=k:
                    stack.append((a+(n,),k-move,s+term))
    arr = np.array(result)
    return arr[:,0],arr[:,1]


def outside(data,gate,X,Y):
    # All sixteen mixtures per table, excluding the two forbidden pairs
    # by maximizing over the second table at each first-table index.
    skip = np.array([4,14])
    assert np.all(MIX[skip,:2].max(axis=1)==1)
    raw = read('lines.csv')
    old = read('../221-mechanism/policy.csv')
    total = np.zeros((3,len(X)))
    for i in range(50,100):
        policy = old[(old['kind']=='Gate')&(old['score']==i)]
        a,b = np.array(LABELS).T/5
        P,Q0,U,V = [policy[t][IDX]/N[IDX] for t in 'PQUV']
        A = np.sum((P+Q0)*(a*a+b*b)-2*(abs(a+b)*U+abs(a-b)*V))
        def one(s):
            r = raw[(raw['kind']=='Gate')&(raw['score']==i)&(raw['sign']==s)]
            pos = P/2+(P+Q0)*i/200
            return r['pos'][IDX]*pos+r['neg'][IDX]*(P+Q0-pos)
        pos,neg = one(1),one(-1)
        B = 6.6050002+.02*policy['ask'][0]+A+pos.sum()
        coef = (neg-pos)*SCALE
        g = gate[i-50]
        # Batch both orientations as well as the three probe weights.
        x,y = np.vstack([X,X[:,REV]]),np.vstack([Y,Y[:,REV]])
        w = maps(x)
        ux = (B-g)*SCALE+np.minimum(0,w@coef)+np.minimum(0,(~w)@coef)
        sample = np.vstack([x,x+(y-x)/4,(x+y)/2,y])/N
        D,S = np.full(len(sample),np.inf),np.inf
        for row in data[2*i-100:2*i-98]:
            start = (row[5]+6.604999+.02*row[1]-g)*SCALE
            m = row[6:].reshape(4,12).T@MIX.T*SCALE
            L = (sample@m).T.copy()
            R = m.sum(axis=0)[:,None]-L
            S = min(S,start-m.sum(axis=0).max())
            alt = np.full(len(sample),-np.inf)
            top = R.max(axis=0)
            for j,l in enumerate(L):
                best = top if j not in skip else R[np.arange(16)!=j].max(axis=0)
                np.maximum(alt,l+best,out=alt)
            D = np.minimum(D,start-alt)
        diff = D.reshape(4,len(x))
        c = np.minimum(max(0,S),diff)
        a = np.minimum(np.maximum(0,S-ux),diff[1:]-ux)*np.array([[4],[2],[1]])
        cost = np.stack([c[0],4*c[1],a.max(axis=0)]).reshape(3,2,-1)
        if not 60<=i<70:
            total += cost[:,0]
        if i!=50:
            total += cost[:,1]
    return total


def table():
    start = Path.cwd()
    try:
        os.chdir(OLD)
        data = inputs()
        g,u = bills()
        b,p,m = schedule(data,u)
        os.chdir(PREV)
        _,rate,_ = prices(data)
    finally:
        os.chdir(start)
    upper,lower = [(b[:,j],p[:,j],m[:,j]) for j in (1,0)]
    orig = json.loads((OLD/'screen.json').read_text())['outside_vectors']
    X = np.array([list(map(int,s)) for s in orig])
    co,_ = expenses(data,g,X)
    gate = sum(g[10:20])*SCALE
    cap = np.minimum(gate-co,point(maps(X),upper)*SCALE)
    X,Y = candidates(X,cap,rate,lower)
    assert len(X)==23083 and len(np.unique(X,axis=0))==1014
    print('Independent suffix search',len(X),'pairs')
    x,y = maps(X),maps(Y)
    assert np.all((x!=y).sum(axis=1)<=6)
    use = point(x,upper)*SCALE
    toll = (x!=y)@rate
    c,a,v = outside(data,g,X,Y)
    test = read('upper.csv')
    for row in test:
        e = row['error_percent']/100
        begin = np.minimum(gate-(1-4*e)*c-e*a,use-e*v)
        inside = point(e*x+(1-e)*y,lower)*SCALE+(1-e)*toll
        top = max(begin-inside)
        close(top,row['retained']/990000000000,1e-7)
        close(max(top,1.3*(1-2*e))-1,row['net_micro'],1e-7)
    print('Optimized bounds at',len(test),'rates agree within 1e-7 millionths')
    # Regression test on the integer evaluator at fixed proportions.
    from converse import setup, different
    d,*_ = setup(PREV)
    for i in range(50,100):
        base = different(d,i,X[:100],1)
        for h in (2,4):
            gap = different(d,i,h*X[:100],h)-base*h
            assert min(gap)>=0 and max(gap)<h
    print('Identical proportions agree to the last rounded quarter')
    at13,at14 = (Q(int(test[test['error_percent']==e]['retained'][0]),990000000000)-1
                 for e in (13,14))
    tie = (13+at13/(at13-at14))/100
    assert at13>0>at14 and tie<Q('.13325')
    print('Refined tie ceiling',tie,round(float(tie),10))


def counts():
    for e,expected in [(Q(1,100),(Q(1,60),Q(89,59400))),(Q(1,2),(Q(5,594),Q(89,1188)))]:
        true = false = 0
        for i in range(1,100):
            for a,b in LABELS:
                init = a*b<0
                final = init and abs(a)+abs(b)>4
                if init!=final:
                    if 60<=i<70:
                        true += 1-e
                    else:
                        false += e
        assert (true/3564,false/3564)==expected
        print('Uniform ordered control',e,*expected)
    x = Q('.91063')
    assert x/(2*x+2)==Q(91063,382126)
    print('Endpoint ceiling',x/(2*x+2))
    for item in read('examples.csv'):
        panel = read('panel.csv')
        r = panel[(panel['fit']==item['fit'])&(panel['error']==item['error'])]
        t = (r['score']>=60)&(r['score']<=69)
        assert len(r)==99 and sum(t)==10
        value = (r['redraw']+r['copy'])/2+1e-6*(1+r['fire'])
        close(value.mean(),item['net_half'],1e-12)
        close([r['fire'][z].sum()/99 for z in (t,~t)],
              [item['true'],item['false']],1e-12)
    print('All six panel bills and trigger partitions match')


if __name__=='__main__':
    counts()
    table()
